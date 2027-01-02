"""Optimize the passive tree of any PoE2 build.
python respec/optimize.py BUILD [--points N] [--refund N] [--weight 0..1] [--skill "Name"] [--combo "Skill A, Skill B x4"] [--clear "Skill A, Skill B"] [--auto] [--want "Skill A, Skill B"] [--gem N] [--secs N] [--free] [--fresh] [--quest N] [--out DIR]
BUILD: pobb.in or poe.ninja/poe2/pob link, a PoB code, or a PoB .xml. weight 1 = all damage, 0 = all life, and without it damage counts for 80%.
--combo is what you press on a boss, --clear what you press on packs while you walk. --auto works those out, with the skills in --want in them, and the gems, buffs, items, ascendancy and later levels too.
--fresh gets the character from pathofexile.com first (see connect.py). --quest is how many passive points came from quests, so that the free ones follow from your level."""
import argparse,copy,hashlib,json,math,os,sys,threading
from concurrent.futures import Future,ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import connect
from advice import gains,gearlist,gemlist,joined,keys,trade
from ask import ascend,better,buffs,deeper,grow,missing,names,packed,pick,priority,rewards,shopping,settle,sockets,supports,toohigh,wearable,worth
from calc import CALCS,MATH,ROOT,WEIGHT,lua,quiet,read,rush,warm
from report import report,scores
from search import Search,columns,ids,moved
from trees import buildfile,picture,placed,tree
CREW=max(2,min(5,CALCS-1)) # how many look for the tree
LATE,BURST=80,4 # the later level to plan for, and the seconds a one-shot may take
def keep(O,name,key): return os.path.join(os.path.dirname(O),'%s-%s.json'%(name,hashlib.sha1(json.dumps([MATH,key]).encode()).hexdigest()[:12]))
def kept(O,name,key,make):
    """An answer that is still right for the next plan, so that the next click is quicker. Kept next to the plans."""
    f=keep(O,name,key)
    if not os.path.isfile(f): q=make(); json.dump(q,open(f+'.tmp','w',encoding='utf8')); connect.swap(f+'.tmp',f)
    return json.load(open(f,encoding='utf8'))
def marks(IN,boss,pack,w):
    """What the advice about items and the ascendancy rests on. As long as that stays, a few more levels or passives change little about it."""
    if not IN.endswith('.json'): return {}
    c=json.load(open(IN,encoding='utf8')); T=tree()['nodes']; use=[MATH,sorted(names(boss)),sorted(names(pack)),w]
    return dict(gear=[*use,c.get('equipment'),c.get('jewels')],asc=[*use,sorted(h for h in c['passives']['hashes'] if (T.get(str(h)) or {}).get('ascendancyName'))])
def goal(want,now): return [now['who'],max(LATE,min(95,now['level']+5)),sorted(want),12]
def late(IN,O,want,w,L,n):
    """The same character at level 80: its strongest burst, what it needs for that, and the big passives. Only to look forward to: the plan for today does not wait for it or follow it."""
    A=grow(IN,O+'/late0.xml',LEVEL=L,NEW='any'); suited={}; alone,*_=supports(O+'/late0.xml',w,suited=suited); have=[n for n in want if n in A['new'] or n in A['have']]
    near={}; boss,pack=pick(O+'/late0.xml',None,None,BURST,have,near=near,SUP=each(alone,suited)); use=names(boss[0],pack[0])
    best={}; [best.setdefault((kind,*sorted(names(c))),c) for (kind,c),_ in sorted(near.items(),key=lambda x:-x[1])]; others=[c for k,c in best.items() if k[0]=='boss' and {*k[1:]}!={*names(boss[0])}][:3]; every={*use,*names(*others)} # another ascendancy may need other skills, like one that has nothing that Poisons by itself
    new=[n for n in A['new'] if n in use]; B=grow(IN,O+'/late.xml',LEVEL=L,NEW='|'.join(n for n in A['new'] if n in every),SUP=packed({n:x for n,x in alone.items() if n in every})); pts=max(1,L-1+24-B['used'])
    S=Search(n,IN=O+'/late.xml',POINTS=pts,W=w,COMBO=boss[0],CLEAR=pack[0],SHOT=BURST); _,plan=S.best(pts,20,15); p=S.done(plan,O+'/late').result(); S.close()
    return dict(level=L,need=B['need'],boss=boss[0],pack=pack[0],new={n:A['new'][n] for n in new},asc={k:v for k,v in ascend(O+'/late.xml',n,ALSO='|'.join('boss:'+c for c in others),COMBO=boss[0],CLEAR=pack[0],W=w,SHOT=BURST).items() if k!='prior'},big=list(dict.fromkeys(n['name'] for n in p['take'] if n['notable'])) if p['legal'] and not p['lost'] else [])
def character(IN):
    """The build without what changes all the time and moves nothing, like experience."""
    t=open(IN,encoding='utf8').read()
    if not IN.endswith('.json'): return t
    c=json.loads(t); return [c.get(x) for x in('class','level','equipment','skills','jewels','passives')]
def earlier(last,want):
    """The combos and gems of the last plan, if they were worked out for the same wishes. After an update they are still a good place to start from, see deeper_look()."""
    try: Q=json.load(open(last+'/road.json',encoding='utf8'))
    except (TypeError,OSError,ValueError): return None
    return Q if sorted(Q['want'])==sorted(want) else None
def single(IN,a): return [character(IN),a.gem,a.weight,11]
def apart(IN,a,O):
    """The best supports of every skill, each on its own: for both fights, and for each alone."""
    def make(): s={}; return *supports(IN,a.weight,NEW='any',GEM=a.gem,RAISE=1,suited=s),s
    return kept(O,'supports',single(IN,a),make)
def each(alone,suited): return {kind:packed({**alone,**suited.get(kind,{})}) for kind in('boss','pack')}
def combos(IN,a,A,want,alone,suited,near,was=None,fixed=(None,None),**k):
    """The best combos out of every skill that this character could make now, each with its own best supports."""
    return pick(IN,*fixed,None,[n for n in want if n in A['new'] or n in A['have']],was=was,near=near,EXTRA='|'.join(A['new']),SUP=each(alone,suited),NEW='any',GEM=a.gem,RAISE=1,**k)
def unlike(sets,want=(),n=12):
    """The best sets of skills of which no two share more than one skill, so that one good pair does not fill the whole list."""
    out=[]
    for s in sorted(sets,key=lambda s:(-sets[s],sorted(s))):
        if len(out)<n and all(len((s&x)-{*want})<2 for x in out): out.append(s)
    return out
def fitted(IN,a,A,want,alone,suited,close,near,sets,*first):
    """The best combos once more, each with the supports that are best inside it. Before this every skill has the ones that are best when you press nothing else, and that is often wrong: Viper Strike and Cobra Lash went from 9 packs a minute to 13 with others.
    first: the best combo for a boss and for packs so far. Returns the best ones now. What it finds goes into near, and into alone and close, so that the next steps know those supports too."""
    def fit(kind,c,sup):
        use=names(c); K={'NEW':'|'.join(n for n in use if n in A['new']),'GEM':a.gem,'RAISE':1}; sup={n:x for n,x in sup.items() if n in use}; press=lambda c:pick(IN,*((c,'') if kind=='boss' else ('',c)),SAME=1,SUP=packed(sup),**K)[kind!='boss']; c=press(c)[0] or c # a support can look bad only because the presses are
        for n in use: sup.update(supports(IN,a.weight,1,[n],SUP=packed(sup),**{'COMBO' if kind=='boss' else 'CLEAR':c},**K)[0])
        x=press(c)
        while x[0] and x[0]!=c: c=x[0]; x=press(c) # what every press and skill costs is a part of what the combo you start from does, so only combos that were their own start can be compared
        return kind,x,sup
    todo=[]
    for kind,x in zip(('boss','pack'),first):
        mine={s:v for (k,s),v in sets.items() if k==kind}; most=max(mine.values(),default=0); mine={s:v for s,v in mine.items() if v>most/4}; top={}; [top.setdefault(frozenset(names(c)),c) for (k,c),_ in sorted(near.items(),key=lambda x:-x[1]) if k==kind]; todo+=[(kind,c,{**alone,**suited.get(kind,{})}) for c in dict.fromkeys([*filter(None,x[:1]),*[*top.values()][:8],*(top.get(s,', '.join(sorted(s))) for s in unlike(mine,want))])] # other supports made a set 2.8 times as good at most
    best=lambda L,kind:sorted((x for x in L if x[0]==kind),key=lambda x:-x[1][2])
    with ThreadPoolExecutor(CALCS) as ex:
        got=[*ex.map(lambda x:fit(*x),todo)]; got+=ex.map(lambda x:fit(x[0],x[1][0],x[2]),[x for kind in('boss','pack') for x in best(got,kind)[:3]]) # the supports of one skill depend on those of the others, so the best ones get a second look
    for kind in('pack','boss'):
        for _,x,sup in best(got,kind)[::-1]:
            near[kind,x[0]]=x[2]
            for n,y in sup.items(): alone[n]=y; close[n]=','.join(dict.fromkeys(filter(None,(y[0]+','+close.get(n,'')).split(','))))
    return tuple(best(got,kind)[0][1] if best(got,kind) else x for kind,x in zip(('boss','pack'),first))
def ordered(k,sup,up,add,off): return dict(NEW=k['NEW'],FINAL=packed(sup),UP='|'.join('%s=%d'%(n,t) for n,(_,t) in up.items()),ADD='|'.join(add),OFF='|'.join(off))
def meant(alone,sup,use,every):
    """The supports for every skill while a buff is judged. A skill in use that is not in sup keeps what it has now. It once got the ones that are best alone, and Plague Bearer looked 59% better on packs than it was."""
    return {**{n:x for n,x in alone.items() if n in every and n not in use},**{n:x for n,x in sup.items() if n in use}}
def road(IN,a,O,show=lambda **k:None,Q=None,fixed=(None,None),deep=False):
    """What to press and which gems to put in: the best combos out of every skill this character could make now. Each skill gets its best supports first, so a good one is not missed for coming without. Q: the same for the last plan. The supports it found for a skill are good enough to compare that skill with others. fixed: the combos to start from, instead of a look at all of them. deep: take the time for sets of three on top of 150 pairs, and for fitted()."""
    want=[x.strip() for x in (a.want or '').split(',') if x.strip()]; warm(8); k=dict(NEW='any',GEM=a.gem,RAISE=1)
    old=Q and Q.get('near') and not os.path.isfile(keep(O,'supports',single(IN,a)))
    with ThreadPoolExecutor(2) as ex: A=ex.submit(grow,IN,O+'/could.xml',WANT='|'.join(want),**k); S=None if old else ex.submit(apart,IN,a,O); A=A.result(); old=old and A['who']==Q['who']; alone,close,suited=(Q and Q.get(x) for x in('alone','near','suited'))
    skills=[*A['new'],*A['have']]; same=old and {*names(Q['boss'],Q['pack'])}<={*skills}-{*A['plain']} and not any(fixed) # the skills of the last plan are where this one starts. All others get their look when it is finished, see deeper_look(). A plain attack is not in there for good, see EXTRA in combos.lua
    if old: # only the skills that are new since then
        new=[n for n in skills if n not in Q['skills']]
        if new and not same: s={}; x,y,_=supports(IN,a.weight,5,new,suited=s,**k); alone,close,suited={**alone,**x},{**close,**y},{q:{**(suited or {}).get(q,{}),**s.get(q,{})} for q in('boss','pack')}
    else: alone,close,_,suited=S.result() if S else apart(IN,a,O)
    suited=suited or {}
    if a.quest is not None: a.points=max(0,a.quest+A['level']-1-A['used'])
    have=[n for n in want if n in A['new'] or n in A['have']]
    first,near={},{}
    def inside(boss,pack,was=None):
        """The gems for these two combos, and the combos for those gems. was: the last plan, when it had the same skills. Its gems are where this starts, instead of a first look."""
        use=names(boss[0],pack[0]); new={n:v for n,v in A['new'].items() if n in use}; k=dict(GEM=a.gem,RAISE=1); warm(8); mine=lambda n:A['have'].get(n,([],0))[0]; missing_=lambda n,every_:','.join(x for x in every_.split(',') if x not in mine(n))
        def spirit(sup,L,**k): # a combo made for one buff makes all others look bad, so each buff may choose among the combos that come close, which are in L
            rest=[(q,c) for q in('boss','pack') for c in [c for _,kind,c in sorted(L,reverse=True) if kind==q][:4]]; every={*names(boss[0],pack[0],*(c for _,c in rest))}
            return buffs(IN,ALSO='|'.join('%s:%s'%x for x in rest),COMBO=boss[0],CLEAR=pack[0],W=a.weight,GEM=a.gem,RAISE=1,NEW='|'.join(n for n in A['new'] if n in every),SUP=packed(meant(alone,sup,use,every)),**k)
        sign=lambda on:([(d['skill'],d['to'],d['has']>0) for d in on[0]],sorted(on[1])); by=lambda L:[(v,q,c) for (q,c),v in L.items()]; fresh=again=not was
        if was: sup={n:(x[0],missing_(n,x[0]),*x[2:]) for n,x in was['sup'].items() if n in use}; idle=[]; on=[dict(d,has=A['at'].get(d['skill'],0)) for d in was['buffs']],was['off'],was['more']
        else: # the same sockets again, now inside the combos: a support that is good alone may add nothing there
            with ThreadPoolExecutor(1) as ex: on=ex.submit(spirit,alone,by(first)); sup,_,idle=supports(IN,a.weight,5,use,ONLY=packed({n:x for n,x in close.items() if n in use}),COMBO=boss[0],CLEAR=pack[0],NEW='|'.join(new),**k); on=on.result()
        for turn_ in range(3): # the best support for one skill depends on those of the others, and the best combo on all of them, so everything gets a second look from the finished setup
            add=[d['skill'] for d in on[0] if not d['has']]; up={**{n:v for n,v in A['raised'].items() if n in use},**{d['skill']:(d['has'],d['to']) for d in on[0] if 0<d['has']<d['to']}}; k.update(NEW='|'.join([*new,*add]),OFF='|'.join(on[1]))
            warm(8); grow(IN,O+'/next.xml',SUP=packed(sup),**k); near.clear(); use=names(boss[0],pack[0]); at=dict(COMBO=boss[0],CLEAR=pack[0]); same=True
            with ThreadPoolExecutor(3) as ex:
                P=ex.submit(pick,IN,boss[0],pack[0],None,have,2,near=near,SUP=packed(sup),**k,**({'SAME':1} if was else {})); H=ex.submit(toohigh,O+'/next.xml',up,W=a.weight,**at); F=was and ex.submit(spirit,sup,was['close'])
                more,_,none=supports(O+'/next.xml',a.weight,5,use,ONLY=packed({n:x for n,x in close.items() if n in use}),GEM=a.gem,**at); boss,pack=P.result(); hold=H.result()
                if again: F=ex.submit(spirit,sup,by(near),AMONG='|'.join([d['skill'] for d in [*on[0],on[2]] if d]+on[1])) # the first look had no supports for most combos, so the buffs that did well there get another one
            if was: idle=[(n,x) for n,x in none if x in mine(n)]
            if F: same=sign(on)==sign(F.result()); on=F.result(); was=again=None
            for n,(every_,_,b,p) in more.items():
                if b+p>.02: x=sup.get(n,('','',0,0)); sup[n]=(every_,missing_(n,every_),(1+x[2])*(1+b)-1,(1+x[3])*(1+p)-1)
            if same and (fresh and turn_ or {*names(boss[0],pack[0])}<={*use}): break
        return k,boss,pack,up,hold,new,sup,idle,*on,add
    if same: boss,pack=((Q[k],Q['score'][i],0,Q['mana'][i]) for i,k in enumerate(('boss','pack')))
    elif deep: sets={}; boss,pack=combos(IN,a,A,want,alone,suited,first,sets=sets,PAIRS=150); boss,pack=fitted(IN,a,A,want,alone,suited,close,first,sets,boss,pack)
    else: boss,pack=combos(IN,a,A,want,alone,suited,first,Q and (Q['boss'],Q['pack']),fixed)
    could=sorted(set(A['new'])|{n for n,(_,on) in A['have'].items() if not on}); wait={n:v for n,v in A['want'].items() if n not in have}
    shown=dict(level=A['level'],press=dict(boss=boss[0],pack=pack[0]),worth=[boss[1],pack[1]],want=want,wait={n:v for n,(v,_) in wait.items()},could=could,ask=dict(points=a.points,limit=a.refund,gem=a.gem,quest=A['used']+a.points-A['level']+1),keys=keys(names(pack[0],boss[0]),A['kind']),steps=[],mana=[boss[3],pack[3]],busy='Next: support gems'); show(**shown)
    got=inside(boss,pack,Q if same else None)
    k,boss,pack,up,hold,new,sup,idle,on,off,soon,add=got; use=names(boss[0],pack[0]); up={n:v for n,v in up.items() if n not in hold}
    if sup: sup={n:x for n,x in sup.items() if n not in settle(IN,W=a.weight,COMBO=boss[0],CLEAR=pack[0],GEM=a.gem,**ordered(k,sup,up,add,off))}
    k.update(SUP=packed(sup),HOLD='|'.join(hold) or None); B=grow(IN,O+'/next.xml',**k); on=[dict(d,to=B['at'].get(d['skill'],d['to'])) for d in on]
    if same: first={(q,c):v for v,q,c in Q['close']}
    close_,close=close,sorted(((v/max(x for (q,_),x in L.items() if q==kind),kind,c) for L in(near,first) for (kind,c),v in L.items()),reverse=True) # combos that come close to the best one, in the finished setup and in the first look
    return dict(math=MATH,old=bool(Q) and not any(fixed),plain=A['plain'],k=k,close=close,shown=shown,used=A['used'],xml=open(O+'/next.xml',encoding='utf8').read(),boss=boss[0],pack=pack[0],alone=alone,suited=suited,near=close_,skills=skills,add=add,who=A['who'],score=[boss[1],pack[1]],new=new,sup=sup,idle=idle,buffs=on,off=off,more=soon,steps=[],drop=[(s,n) for n,(ss,_) in A['have'].items() if n in use for s in ss if s.startswith('Ambrosia')],mana=[boss[3],pack[3]],raised=up,have=B['have'],could=could,want=want,wait=wait,level=A['level'])
def begin(IN,a,O,show,Q):
    """road() from the last plan. One from an older version may lack something, and then it starts from nothing."""
    try: return road(IN,a,O,show,Q)
    except (Exception,SystemExit):
        if not Q or Q.get('math')==MATH: raise
        return road(IN,a,O,show)
def deeper_look(IN,a,O,p,press):
    """A plan starts from the skills of the last one, since that is quick. This looks at every skill, support and combo from nothing, each with a tree of its own. Returns where the next plan starts from, and if that beats the finished plan p."""
    # press: the combos of p
    a=copy.copy(a); os.makedirs(O,exist_ok=True); D=road(IN,a,O,deep=True); first=before(a.last)
    while True:
        open(O+'/next.xml','w',encoding='utf8').write(D['xml']); a.combo,a.clear=D['boss'],D['pack']; wide,also=rivals(IN,a,O,D); q,tree_,S=seek(O+'/next.xml',a,O,True,first,also=also,wide=wide)
        if q: break
        D=dict(road(IN,a,O,Q=D,fixed=(a.combo,a.clear)),close=[]); first=[tree_]
    S.next[1].result(); S.close(); ln=lambda x,y:math.log(max(x,1e-9)/max(y,1e-9)); real=lambda x,c:x['after']*(1-.1*bool({*names(c)}&{*D['plain']})); gain=a.weight*sum(ln(real(x,c),real(y,d)) for x,y,c,d in zip(q['skills'],p['skills'],(a.combo,a.clear),press))/2+(1-a.weight)*(ln(q['after']['ehp'],p['after']['ehp'])+ln(q['after']['hit'],p['after']['hit']))/2
    return dict(D,boss=a.combo,pack=a.clear,tree=tree_,tested=True,deep=True),gain
def then(q,R):
    """What late() found, in words."""
    return [[n,('From level %d. '%v if v>R['level'] else '')+d+('' if n in names(q['boss'],q['pack']) else ' The combos below are without it.')] for n,(v,d) in R['wait'].items()]+[['Boss at level %d, about %d seconds'%(q['level'],BURST),q['boss']],['Packs at level %d'%q['level'],q['pack']]]+[[n,'From level %d'%v] for n,(_,v) in q['new'].items() if v>R['level'] and n not in R['wait']]+[['Get by then','75% fire, cold and lightning resistance, 40% chaos, and boots with 30% movement speed. That is how it was worked out.'+(' Your gear and passives still lack '+', '.join('%d%% %s'%(v,n) for n,v in q['need'].items() if v)+'.' if any(q['need'].values()) else '')]]+([['Ascendancy by then',', '.join(q['asc']['plan'][-1]['big']).replace('Target: ','')]] if q['asc']['plan'] else [])+([['Big passives on the way',', '.join(q['big'])]] if q['big'] else [])
def wish(IN,boss,pack,want):
    """What it costs to keep a skill in the combo only because you asked for it: the best order of the other ones, when that does more."""
    less=[', '.join(x for x in c.split(', ') if not {*names(x)}&{*want}) for c in(boss,pack)]; less=[l if names(l) else c for l,c in zip(less,(boss,pack))]
    if less==[boss,pack]: return []
    with ThreadPoolExecutor(2) as ex: now,then=ex.map(lambda x:pick(IN,*x,SAME=1),((boss,pack),less))
    return [dict(skill=' and '.join(n for n in want if n in names(c)),on=on,combo=y[0],gain=y[1]/x[1]-1) for c,l,x,y,on in zip((boss,pack),less,now,then,('a boss','packs')) if l!=c and y[1]>x[1]*1.02]
def before(last):
    """What the last plan said, as plans to start from: its steps, and then one more of its next levels each time."""
    try: L=json.load(open(last+'/plan.json',encoding='utf8'))['steps']; now=[x for x in L if len(x)<6]; far=[x for x in L if len(x)>5]; return [','.join('%s%d'%('-'*(x[0]=='refund'),x[3]) for x in now+far[:n] if x[0]!='change') for n in range(len(far),-1,-1)]
    except (TypeError,OSError,ValueError,KeyError,IndexError): return []
def recent(last,levels=5):
    """What the last plans said to take and to refund, as {passive: level}, a refunded one with a minus. After a few levels it is forgotten."""
    try: q=json.load(open(last+'/plan.json',encoding='utf8')); said={**{int(i):l for i,l in q.get('told',{}).items()},**{k*n['id']:q['level'] for k,x in((1,'take'),(-1,'refund')) for n in q[x]}}; return {i:l for i,l in said.items() if q['level']-l<levels and said.get(-i,-1)<l}
    except (TypeError,OSError,ValueError,KeyError): return {}
def seek(IN,a,O,free,first=(),also=None,wide=None,told=None):
    """The best tree for this build, written to plan.xml. Returns the plan, the same as text, and the calculators that are still open.
    also: the combos are not settled yet, and these (kind, combo) come close to them. All of them look for a tree in one search, in the build wide, which has the gems for all. a gets the combos that win. If those have other skills there is no plan, only the tree. told: gets the combos as soon as it is likely that they stay, or None when other skills are ahead."""
    said=recent(a.last); TOLD=','.join(map(str,said)) or None; mine={*names(a.combo,a.clear)}; also is None and told and told((a.combo,a.clear)); S=Search(CREW,also or (),IN=wide or IN,POINTS=a.points,W=a.weight,SKILL=a.skill,COMBO=a.combo,CLEAR=a.clear,FREE=1 if free else None,FLOOR=None if also is None else .3,TOLD=TOLD); rush(1); [x.result() for x in S.up]
    get=lambda plans:(S.real(plans,a.points,a.refund) or (0,''))[1]; start=get(list(first))
    if also is not None: # How often to press what is worked out for the tree you have, and the tree for those presses, so each can keep the other from a much better one. So first comes a tree that may cost one of the two fights a lot, then the best presses on that tree, and then the tree for those
        _,loose=S.best(a.points,a.refund,10,start=start,rough=True); two=S.pair(loose); tops=S.top(12,a.points,a.refund); win=dict(S.combos[i] for i in two); S.play({*two}|S.near(.03),.03); fresh=S.ex.submit(S.values,loose) # what each passive does is only worked out for combos that still can win, since that takes the longest
        new=dict(zip(('boss','pack'),pick(wide or IN,win.get('boss'),win.get('pack'),SAME=1,TREE=loose or None))); fresh.result(); rush(0) # from here on the list only needs the helpers of the search, until the very end
        for j in two:
            kind,c=S.combos[j]
            if new[kind][0]!=c: S.swap(next((i for i,(k,_) in enumerate(S.combos) if k==kind and i not in S.live),j),new[kind][0],j)
        now=[win.get(k) and new[k][0] or '' for k in('boss','pack')]; told and told(tuple(now) if {*names(*now)}<=mine else None); start=get([*tops,*first])
    _,plan=S.best(a.points,a.refund,a.secs,start=start); rest=[plan]+[x for x in S.top(3,a.points,a.refund) if x!=plan]
    if also is not None:
        two=S.pair(plan); win=dict(S.combos[i] for i in two); a.combo,a.clear=win.get('boss',''),win.get('pack','')
        if len(S.live)>len(two): S.play(two,.03)
        Search.rows=columns(Search.rows,two)
        if not {*names(a.combo,a.clear)}<=mine: S.close(); return None,plan,None
    def real(x): lua('opt.lua',front=True,IN=IN,OUT=O+'/try',TAKE=x,POINTS=a.points,W=a.weight,SKILL=a.skill,COMBO=a.combo,CLEAR=a.clear,FREE=1 if free else None,TOLD=TOLD); return json.load(open(O+'/try.json',encoding='utf8'))
    while True:
        open(O+'/moves.txt','w').write(Search.rows); val=S.worth(plan); fit,close={},{} # close: it breaks a limit by very little, which is better than no plan at all
        if a.auto: S.next=plan,S.ex.submit(further,a,plan,S) # the next levels, while the plan is still being checked
        for x in rest: # for real, with a choice for every attribute passive
            p=real(x)
            if not p['lost'] and p['over']<.03: (fit if p['legal'] else close)[x]=p['score']-p['over']
            if x in fit and abs(p['score']-p['search'])<.04*a.weight+.02*sum(n['name'] in('Strength','Dexterity','Intelligence') for n in p['take'])+.02*len(p['change']): break
        else: # the search was off for all of them, for example because faster attacks make the fight fall out another way. What counts is how good they really are
            fit=fit or close or {'':0}; x=max(fit,key=fit.get); p=real(x)
        if not a.auto or not p['refund']: break
        if x!=plan: S.next[1].result(); S.next=x,S.ex.submit(further,a,x,S)
        new=S.next[1].result()[1]; again=new&{n['id'] for n in p['refund']}
        if not again: break
        # A passive that the next levels would take right back is not refunded in the first place. With only that one kept, another one would go in its place and come back too. So everything stays that a tree with those levels still has when all of it may move.
        _,far=S.best(a.points+10,a.refund,10,start=','.join(map(str,sorted((ids(x)|new)-again-{-i for i in again}))),rough=True); S.keep(again|{n['id'] for n in p['orig']}-{-i for i in ids(far)}); _,plan=S.best(a.points,a.refund,6,start=(S.top(1,a.points,a.refund) or [''])[0]); rest=[plan]+[y for y in S.top(3,a.points,a.refund) if y!=plan]
    connect.swap(O+'/try.xml',O+'/plan.xml'); os.remove(O+'/try.json')
    for n in p['take']+p['refund']+p['orig']: n['val']=val.get(n['id'],0)
    p['told']=said; return p,x,S
def rivals(src,a,O,R):
    """Combos of other skills that come close, and the build with the gems for all of them."""
    D=O+'/rival'; os.makedirs(D,exist_ok=True); seen={('boss',*sorted(names(R['boss']))),('pack',*sorted(names(R['pack'])))}; also=[]
    for v,kind,c in R['close']:
        k=(kind,*sorted(names(c)))
        if v>.6 and k not in seen and sum(x==kind for x,_ in also)<3 and all(n in R['sup'] or n in R['alone'] or n in R['have'] for n in names(c)) and not {n for n in R['want'] if n in names(R[kind])}-{*names(c)}: seen.add(k); also.append((kind,c))
    more=[n for n in names(*(c for _,c in also)) if n not in names(R['boss'],R['pack']) and n in R['alone']] # the skills of the best combos keep the gems that the plan gives them, or the tree would be for another build
    if more: grow(src,D+'/next.xml',front=True,**dict(R['k'],NEW='|'.join(filter(None,[R['k']['NEW'],*(n for n in more if n not in R['have'])])),SUP=packed({**R['sup'],**{n:R['alone'][n] for n in more}})))
    return D+'/next.xml' if more else O+'/next.xml',also
def later(far,start):
    """What far takes on top of start. That can be a passive that start refunds, see seek()."""
    a,b=ids(far),ids(start); return {i for i in a-b if i>0}|{-i for i in b-a if i<0}
def further(a,plan,S):
    """The free points and the ones of the next levels as one plan, so that a big passive a few steps away is seen. With refunds in the plan it starts after those. What the last plan said stays, unless something is clearly better."""
    back=sum(i<0 for i in ids(plan)); start=plan if back else ''
    try: old=[x[3] for x in json.load(open(a.last+'/plan.json',encoding='utf8'))['steps'] if x[0]=='take' and -x[3] not in ids(start)]
    except (TypeError,OSError,ValueError,KeyError,IndexError): old=[]
    return start,later(S.best(a.points+10,back,10,start=start,hold=True,rough=True,stay=','.join(map(str,sorted(ids(start)|set(old)))) if old else None)[1],start)
def ahead(IN,a,O,plan,S):
    """What further() found, worked out as a plan. None if there is nothing to take."""
    start,new=S.next[1].result(); start,new=(start,new) if S.next[0]==plan else further(a,plan,S)
    if not new: return None
    lua('opt.lua',front=True,IN=O+'/plan.xml' if start else IN,OUT=O+'/ahead',TAKE=','.join(map(str,sorted(new))),TURN=1,POINTS=a.points+10,W=a.weight,COMBO=a.combo,CLEAR=a.clear); q=json.load(open(O+'/ahead.json',encoding='utf8'))
    return q if q['legal'] and not q['lost'] and q['take'] else None
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('build')
    for f,t,d in(('points',int,0),('refund',int,99),('weight',float,WEIGHT),('skill',str,None),('combo',str,None),('clear',str,None),('want',str,None),('gem',int,None),('quest',int,None),('secs',int,40),('last',str,None),('out',str,'out')): a.add_argument('--'+f,type=t,default=d)
    a.add_argument('--auto',action='store_true',help='also work out what to press, on a boss and on packs, and plan the tree for that')
    a.add_argument('--fresh',action='store_true',help='get the character from pathofexile.com first'); a.add_argument('--free',action='store_true',help='also allow refunding nodes the calculator sees no value in'); a=a.parse_args(); a.stands=False # stands: some advice is still the one of the last plan
    if not os.path.isfile(ROOT+'/pob/runtime/lua51.dll'): raise SystemExit('Path of Building is missing. Run the setup commands in README.md first.')
    os.makedirs(a.out,exist_ok=True); O=os.path.abspath(a.out); note=''
    if a.fresh and a.build.endswith('.json'):
        try: c=connect.character(json.load(open(a.build,encoding='utf8'))['name']); a.build=O+'/input.json'; json.dump(c,open(a.build+'.tmp','w',encoding='utf8')); connect.swap(a.build+'.tmp',a.build)
        except SystemExit as e: note=str(e)+' This plan uses the character from last time.'
    IN=read(a.build,O); sockets(IN)
    shown=dict(note=note)
    one=threading.Lock()
    def put(**k):
        """plan.json grows while the rest is still being worked out, so that the overlay can already show what is there."""
        with one: shown.update(k); json.dump(shown,open(O+'/plan.tmp','w',encoding='utf8')); connect.swap(O+'/plan.tmp',O+'/plan.json')
    def plan(IN,R,C,first=(),gems=None,done=None,**k):
        """The tree and the next levels, and with R (a combo and gems from road) all other advice, for one setup. Only the tree if other combos win, see seek()."""
        nxt=[]; p,text,S=seek(IN,a,O,a.free or R,first or before(a.last),**k)
        if not p: return text
        if R: R.update(boss=a.combo,pack=a.clear); put(press=dict(boss=a.combo,pack=a.clear))
        T=tree(p['class'],p['ascendancy']); steps,clicks=placed(p,T)
        if R and p['refund']: put(**p,steps=clicks,each=[],sure=True,busy='your next levels') # with nothing to refund, the next levels decide where the free points go
        if done and p['refund']: done.set_result(p)
        with ThreadPoolExecutor(8) as ex:
            each=ex.submit(lambda:put(each=worth(IN,clicks,a.combo,a.clear))) if R and p['refund'] else None; far=ex.submit(ahead,IN,a,O,text,S) if R else None
            find=ex.submit(better,IN,a.combo) if not R and (a.combo or not (a.skill or a.clear)) else None; walk=ex.submit(better,IN,a.clear,'pack') if not R and (a.clear or not a.skill) else None
            far=far and far.result(); S.close(); each and each.result()
            if far: s,every=placed(far,T)
            if far and not p['refund']: # nothing to refund: spend the free points on the way to what the next levels bring
                now=min(a.points,len(s))
                if now:
                    lua('opt.lua',front=True,IN=IN,OUT=O+'/now',TAKE=','.join(str(n['id']) for _,n in s[:now]),POINTS=a.points,W=a.weight,COMBO=a.combo,CLEAR=a.clear); q=json.load(open(O+'/now.json',encoding='utf8'))
                    if q['legal'] and not q['lost']: p=q; steps,clicks=(x+y[:now] for x,y in zip(placed(dict(q,take=[],refund=[]),T),(s,every))); connect.swap(O+'/now.xml',O+'/plan.xml')
                if len(p['take'])==now: nxt=[(n,x) for (_,n),x in zip(s[now:],every[now:])]
            elif far: nxt=[(n,x) for (_,n),x in zip(s,every)]
            if done and not done.done(): done.set_result(p)
            to=[n.get('to') or '' for _,n in steps]+[n.get('to') or '' for n,_ in nxt]; nxt=[x+['Point %d from your next levels'%k if k>1 else 'Next level'] for k,(_,x) in enumerate(nxt,1)]; every=clicks+nxt
            each=[dict(d,to=t) for d,t in zip(worth(IN,every,a.combo,a.clear),to)] if a.combo or a.clear else []; rush(0)
            find=find and find.result(); walk=walk and walk.result()
        gems and gems.result(); put(**{**p,'coach':C,'each':each,'press':dict(boss=a.combo or '',pack=a.clear or ''),'better':find,'better_clear':walk,'steps':every,**(dict(sure=True,busy='the rest') if R else dict(busy=''))}); buildfile(p,steps,T,O+'/plan.build')
        return O,IN,a,p,steps,each,nxt,C,[],walk,find,picture(p,steps,T,O+'/plan.svg')
    def note(C,**k):
        with one: C.update(k)
        put(coach=C)
    try: said=json.load(open(a.last+'/plan.json',encoding='utf8'))['coach']
    except (TypeError,OSError,ValueError,KeyError): said={}
    def others(IN,boss,pack,C,R=None,wide=None,also=(),done=None,quick=False):
        """Everything that does not change the list: items, the ascendancy, what the area gives, and lines the calculator cannot read. Most of it only needs the combos and their gems, so with R it is worked out while others look for the tree. Shows nothing if the tree brings other combos.
        done: brings the finished plan. The ascendancy waits for that: a small lead that a set has on your old tree can be gone on the new one.
        quick: what the last plan said about items and the ascendancy stands for now, if you wear the same and press the same skills. Then it is worked out again after the plan is finished."""
        try: seen=json.load(open(a.last+'/seen.json',encoding='utf8')); seen=seen if seen['for']==[boss,pack,MATH] else {k:seen[k] for k in('orders','dull','mark') if k in seen} # what changes nothing is tried eight at a time, so that is safe for any combo
        except (TypeError,OSError,ValueError): seen={}
        old=[x for x in seen.get('orders',[]) if {*names(x.split(':',1)[1])}<={*names(boss,pack)}]; now={'for':[boss,pack,MATH],'round':seen.get('round',0)+1} # what it learned about the lines and passives of this character, so that the next plan has less to try
        still=lambda:not R or (boss,pack)==(a.combo,a.clear); now['mark']=mark=marks(src,boss,pack,a.weight) if R else {}; stands={k for k in mark if quick and k in said and mark[k]==seen.get('mark',{}).get(k)}
        with ThreadPoolExecutor(8) as ex:
            also='|'.join('%s:%s'%x for x in also or ()); ready=lambda:done.result() if done else True
            def rises():
                p=ready(); f=O+'/plan.xml'
                if not p or not still(): return None
                if done and wide and wide!=IN: lua('opt.lua',front=True,IN=wide,OUT=O+'/rival/plan',TAKE=','.join(['%d'%x['id'] for x in p['take']]+['-%d'%x['id'] for x in p['refund']]),TURN=1,POINTS=a.points,W=a.weight,COMBO=a.combo,CLEAR=a.clear); f=O+'/rival/plan.xml'
                return kept(O,'asc',[open(f,encoding='utf8').read(),a.combo,a.clear,a.weight,also,6],lambda:ascend(f,4,seen.get('asc',''),old,ALSO=also,COMBO=a.combo,CLEAR=a.clear,W=a.weight,ROUND=now['round']))
            if R:
                asc=None if 'asc' in stands else ex.submit(rises); gaps,gifts=ex.submit(missing,IN,boss,pack,seen.get('sure',())),ex.submit(rewards,IN,boss,pack)
            if R:
                cost=ex.submit(lambda:ready() and wish(O+'/plan.xml',a.combo,a.clear,R['want'])); now.update({k:seen[k] for k in('dull','asc','orders') if k in seen})
                if 'gear' not in stands: shop=ex.submit(shopping,IN,boss,pack,a.weight,dull=seen.get('dull',())); more=ex.submit(deeper,IN,boss,pack,a.weight,R['level'],R['near']); kinds=ex.submit(kept,O,'gear',[open(wide or IN,encoding='utf8').read(),boss,pack,a.weight,also,1],lambda:wearable(wide or IN,boss,pack,a.weight,ALSO=also)); v=gearlist(joined(dict(shop.result(),deeper=more.result()),kinds.result()),R['level'],league,R.get('more') and dict(R['more'],gain=gains(R['more']))); still() and note(C,gear=v); now.update(dull=shop.result()['dull'])
                v=cost.result(); still() and note(C,wish=v)
                if asc: v=asc.result(); still() and note(C,asc=v); now.update(asc=(v or {}).get('prior',''),orders=(v or {}).get('orders') or old)
                if stands and still(): note(C,**{k:said[k] for k in stands}); a.stands=True
            gaps,now['sure']=gaps.result(); json.dump(now,open(O+'/seen.json','w',encoding='utf8')); gifts=gifts.result(); still() and put(missing=gaps,quests=gifts); return gaps
    try: Search.rows=open(a.last+'/moves.txt').read(); Search.known=','.join(moved(Search.rows)) # what each passive did for the last plan
    except (TypeError,OSError): pass
    if not a.auto: got=plan(IN,None,None); return report(*got[:8],others(IN,a.combo,a.clear,{}),*got[9:])
    src,league=IN,json.load(open(IN,encoding='utf8')).get('league') if IN.endswith('.json') else None; want=[x.strip() for x in (a.want or '').split(',') if x.strip()]; key=[character(IN),a.gem,a.weight,sorted(want),16]
    def full(R,first=(),**k):
        """The whole plan for the combo and the gems in R."""
        if a.quest is not None: a.points=max(0,a.quest+R['level']-1-R['used'])
        open(O+'/next.xml','w',encoding='utf8').write(R['xml']); a.combo,a.clear=R['boss'],R['pack']; C={}
        put(**{**R['shown'],'level':R['level'],'ask':dict(points=a.points,limit=a.refund,gem=a.gem,quest=R['used']+a.points-R['level']+1),'press':dict(boss=a.combo,pack=a.clear),'worth':R['score'],'mana':R['mana'],'steps':shown.get('steps') or [],'busy':'Next: your passive tree'})
        if not R.get('tested'): k['wide'],k['also']=(O+'/next.xml',[]) if R['old'] else rivals(src,a,O,R) # the others are for deeper_look()
        def gems(boss,pack): # which gem to get first. The list does not depend on it, so it comes from one calculator while the others look for the tree
            if not R['steps']: R['steps']=priority(src,front=True,W=a.weight,COMBO=boss,CLEAR=pack,GEM=a.gem,**ordered(R['k'],R['sup'],R['raised'],R['add'],R['off']))
            note(C,gems=gemlist(R,R['level'],league))
        rush(CREW+1); IN=O+'/next.xml'; was,mid=(a.combo,a.clear),Future() # the search gets its places first. mid: the press orders can still change for the new tree, and items and the like depend on them, so those wait until that is settled
        with ThreadPoolExecutor(3) as ex:
            done=Future(); rest=ex.submit(lambda:mid.result() and others(IN,*mid.result(),C,R,k.get('wide'),k.get('also'),done,True))
            try: got=plan(IN,R,C,first,ex.submit(gems,*was),done=done,told=mid.set_result,**k)
            finally: mid.done() or mid.set_result(None); done.done() or done.set_result(None)
            if isinstance(got,str): rush(0); return got
            nums=ex.submit(scores,O,IN,a,got[3]); gaps=rest.result() if mid.result()==(a.combo,a.clear) else others(IN,a.combo,a.clear,C,R,quick=True)
            return *got[:8],gaps,*got[9:],nums.result()
    R=kept(O,'road',key,lambda:begin(src,a,O,put,earlier(a.last,want))); got=full(R,[R['tree'],*before(a.last)] if R.get('tree') else ())
    if isinstance(got,str): # Combos of other skills are better once they have their own tree. Now they get the supports that are best for them together
        R=dict(road(src,a,O,Q=R,fixed=(a.combo,a.clear)),close=[]); got=full(R,[got])
    save=lambda R:[json.dump(R,open(f,'w',encoding='utf8')) for f in(keep(O,'road',key),O+'/road.json')]; R['tested']=True; save(R); C=got[7]
    aim=goal(want,R); known=os.path.isfile(keep(O,'late',aim)); look=lambda:then(kept(O,'late',aim,lambda:late(src,O,want,a.weight,aim[1],4)),R)
    try: C['later']=look() if known else json.load(open(a.last+'/plan.json',encoding='utf8'))['coach']['later'] # what the last plan said about it, until the new look is there
    except (TypeError,OSError,ValueError,KeyError): pass
    report(*got); put(coach=C,busy='',done=True) # the plan is finished here. What follows is for later, and stays out of the way
    if known and R.get('deep') and not a.stands: return
    quiet(CREW)
    if a.stands: p=Future(); p.set_result(got[3]); others(got[1],a.combo,a.clear,C,R,done=p)
    if not R.get('deep'): # after a first plan too: that one saw every skill, but fewer sets of three, and only with the supports that are best alone
        D,gain=deeper_look(src,a,O+'/deep',got[3],(a.combo,a.clear)); save(D if gain>.01 else dict(R,old=False,deep=True,**{k:D[k] for k in('alone','suited','near','close','skills')}))
        if gain>.01: put(more='A deeper look found a plan that is about %d%% better. Press Optimize to get it.'%round((math.exp(gain)-1)*100))
    if not known: C['later']=look()
    report(*got); put(coach=C)
if __name__=='__main__': main()
