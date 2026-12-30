"""Optimize the passive tree of any PoE2 build.
python respec/optimize.py BUILD [--points N] [--refund N] [--weight 0..1] [--skill "Name"] [--combo "Skill A, Skill B x4"] [--clear "Skill A, Skill B"] [--auto] [--want "Skill A, Skill B"] [--gem N] [--secs N] [--free] [--fresh] [--quest N] [--out DIR]
BUILD: pobb.in or poe.ninja/poe2/pob link, a PoB code, or a PoB .xml. weight 1 = all damage, 0 = all defence.
--combo is what you press on a boss, --clear what you press on packs while you walk. --auto works those out, with the skills in --want in them, and the gems, buffs, items, ascendancy and later levels too.
--fresh gets the character from pathofexile.com first (see connect.py). --quest is how many passive points came from quests, so that the free ones follow from your level."""
import argparse,copy,hashlib,json,math,os,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import connect
from advice import gearlist,gemlist,keys,trade
from ask import ascend,better,buffs,grow,missing,names,packed,pick,priority,rewards,shopping,supports,worth
from calc import CALCS,ROOT,lua,read,warm
from report import report
from search import Search,ids,moved
from trees import buildfile,picture,placed,tree
LATE,BURST=80,4 # the later level to plan for, and the seconds a one-shot may take
def keep(O,name,key): return os.path.join(os.path.dirname(O),'%s-%s.json'%(name,hashlib.sha1(json.dumps(key).encode()).hexdigest()[:12]))
def kept(O,name,key,make):
    """An answer that is still right for the next plan, so that the next click is quicker. Kept next to the plans."""
    f=keep(O,name,key)
    if not os.path.isfile(f): q=make(); json.dump(q,open(f+'.tmp','w',encoding='utf8')); connect.swap(f+'.tmp',f)
    return json.load(open(f,encoding='utf8'))
AGAIN='May still change, checking combos'
def goal(want,now): return [now['who'],max(LATE,min(95,now['level']+5)),sorted(want),11]
def late(IN,O,want,w,L):
    """The same character at level 80: its strongest burst, what it needs for that, and the big passives. Only to look forward to: the plan for today does not wait for it or follow it."""
    A=grow(IN,O+'/late0.xml',LEVEL=L,NEW='any'); alone,*_=supports(O+'/late0.xml',w); have=[n for n in want if n in A['new'] or n in A['have']]
    boss,pack=pick(O+'/late0.xml',None,None,BURST,have,SUP=packed(alone)); use=names(boss[0],pack[0])
    new=[n for n in A['new'] if n in use]; B=grow(IN,O+'/late.xml',LEVEL=L,NEW='|'.join(new),SUP=packed({n:x for n,x in alone.items() if n in use})); pts=max(1,L-1+24-B['used'])
    S=Search(CALCS,IN=O+'/late.xml',POINTS=pts,W=w,COMBO=boss[0],CLEAR=pack[0],SHOT=BURST); _,plan=S.best(pts,20,15); p=S.done(plan,O+'/late').result(); S.close()
    return dict(level=L,boss=boss[0],pack=pack[0],new={n:A['new'][n] for n in new},asc=ascend(O+'/late.xml',COMBO=boss[0],CLEAR=pack[0],W=w,SHOT=BURST),big=list(dict.fromkeys(n['name'] for n in p['take'] if n['notable'])) if p['legal'] and not p['lost'] else [])
def character(IN):
    """The build without what changes all the time and moves nothing, like experience."""
    t=open(IN,encoding='utf8').read()
    if not IN.endswith('.json'): return t
    c=json.loads(t); return [c.get(x) for x in('class','level','equipment','skills','jewels','passives')]
def earlier(last,want,gem):
    """The combos and gems of the last plan, if they were worked out for the same wishes."""
    try: Q=json.load(open(last+'/road.json',encoding='utf8'))
    except (TypeError,OSError,ValueError): return None
    return Q if sorted(Q['want'])==sorted(want) and Q['k'].get('GEM')==gem else None
def road(IN,a,O,show=lambda **k:None,was=None,fixed=(None,None)):
    """What to press and which gems to put in: the best combos out of every skill this character could make now. Each skill gets its best supports first, so a good one is not missed for coming without. fixed: the combos to start from, instead of a look at all of them."""
    want=[x.strip() for x in (a.want or '').split(',') if x.strip()]; warm(8); k=dict(NEW='any',GEM=a.gem,RAISE=1)
    with ThreadPoolExecutor(2) as ex: A=ex.submit(grow,IN,O+'/could.xml',WANT='|'.join(want),**k); alone,close,_=kept(O,'supports',[character(IN),a.gem,a.weight,8],lambda:supports(IN,a.weight,**k)); warm(7); A=A.result()
    if a.quest is not None: a.points=max(0,a.quest+A['level']-1-A['used'])
    have=[n for n in want if n in A['new'] or n in A['have']]; new='|'.join(A['new'])
    wide,near={},{}; boss,pack=pick(IN,*fixed,None,have,was=was,near=wide,EXTRA=new,SUP=packed(alone),**k)
    could=sorted(set(A['new'])|{n for n,(_,on) in A['have'].items() if not on}); wait={n:v for n,v in A['want'].items() if n not in have}
    shown=dict(level=A['level'],press=dict(boss=boss[0],pack=pack[0]),worth=[boss[1],pack[1]],want=want,wait={n:v for n,(v,_) in wait.items()},could=could,ask=dict(points=a.points,limit=a.refund,gem=a.gem,quest=A['used']+a.points-A['level']+1),keys=keys(names(pack[0],boss[0]),A['kind']),steps=[],mana=[boss[3],pack[3]],busy='Next: support gems'); show(**shown)
    use=names(boss[0],pack[0]); first=[boss[1],pack[1]]; new={n:v for n,v in A['new'].items() if n in use}; k=dict(NEW='|'.join(new),GEM=a.gem,RAISE=1); warm(8)
    # the same sockets again, now inside the combos: a support that is good alone may add nothing there
    with ThreadPoolExecutor(1) as ex:
        on=ex.submit(buffs,IN,COMBO=boss[0],CLEAR=pack[0],W=a.weight,**{**k,'SUP':packed({n:x for n,x in alone.items() if n in use})})
        sup,_,idle=supports(IN,a.weight,5,use,ONLY=packed({n:x for n,x in close.items() if n in use}),COMBO=boss[0],CLEAR=pack[0],**k); on=on.result()
    on,off,soon=on; add=[d['skill'] for d in on if not d['has']]; k['NEW']='|'.join([*new,*add]); up={**{n:v for n,v in A['raised'].items() if n in use},**{d['skill']:(d['has'],d['to']) for d in on if 0<d['has']<d['to']}}
    k['OFF']='|'.join(off); warm(3)
    for again in(True,False): # the best support for one skill depends on those of the others, so everything gets a second look from the finished setup
        with ThreadPoolExecutor(2) as ex: B=ex.submit(grow,IN,O+'/next.xml',SUP=packed(sup),**k); near.clear(); boss,pack=pick(IN,boss[0],pack[0],None,have,near=near,SUP=packed(sup),**k); B=B.result()
        if not again: break
        use=names(boss[0],pack[0]); more,*_=supports(O+'/next.xml',a.weight,5,use,ONLY=packed({n:x for n,x in close.items() if n in use}),COMBO=boss[0],CLEAR=pack[0],GEM=a.gem); more={n:x for n,x in more.items() if x[2]+x[3]>.02}
        if not more: break
        for n,(every,_,b,p) in more.items(): mine=A['have'].get(n,([],0))[0]; new_=[x for x in every.split(',') if x not in mine]; was=sup.get(n,('','',0,0)); sup[n]=(every,','.join(new_),(1+was[2])*(1+b)-1,(1+was[3])*(1+p)-1)
        warm(3)
    steps=priority(IN,W=a.weight,COMBO=boss[0],CLEAR=pack[0],GEM=a.gem,NEW=k['NEW'],FINAL=packed(sup),UP='|'.join('%s=%d'%(n,t) for n,(_,t) in up.items()),ADD='|'.join(add),OFF='|'.join(off))
    hold=[d['skill'] for d in steps if d['kind']=='up' and d['boss']+d['pack']+d['life']<-.002]; steps=[d for d in steps if d['kind']!='up' or d['skill'] not in hold]
    k.update(SUP=packed(sup),HOLD='|'.join(hold) or None)
    if hold: grow(IN,O+'/next.xml',**k) # a higher level that costs more mana than it is worth stays out
    close=sorted(((v/max(x for (q,_),x in L.items() if q==kind),kind,c) for L in(near,wide) for (kind,c),v in L.items()),reverse=True) # combos that come close to the best one, in the finished setup and in the first look
    return dict(k=k,close=close,shown=shown,used=A['used'],xml=open(O+'/next.xml',encoding='utf8').read(),boss=boss[0],pack=pack[0],first=first,alone=alone,who=A['who'],score=[boss[1],pack[1]],new=new,sup=sup,idle=idle,buffs=on,off=off,more=soon,steps=steps,drop=[(s,n) for n,(ss,_) in A['have'].items() if n in use for s in ss if s.startswith('Ambrosia')],mana=[boss[3],pack[3]],raised={n:v for n,v in up.items() if n not in hold},have=B['have'],could=could,want=want,wait=wait,level=A['level'])
def upgrade(IN,a,R,league):
    """Skills your level allows but your uncut gems do not, when one of them would make a clearly better combo."""
    if not a.gem: return []
    A=grow(IN,os.path.join(os.path.abspath(a.out),'could.xml'),NEW='any',RAISE=1); more=[n for n in A['new'] if n not in R['could']]
    if not more: return []
    alone,*_=supports(IN,a.weight,3,more,NEW='any',RAISE=1); got=pick(IN,None,None,None,[n for n in R['want'] if n in R['could']],2,NEW='any',RAISE=1,EXTRA='|'.join(A['new']),SUP=packed({**R['alone'],**alone}))
    return [dict(skill=n,why='needs a level %d uncut gem. %s damage %+.0f%%'%(A['new'][n][0],k,(g[1]/w-1)*100),url=trade(league,A['level'],type=n) if league else None) for g,w,k in zip(got,R['first'],('Boss','Pack')) for n in more if n in names(g[0]) and g[1]>w*1.15]
def before(last):
    """What the last plan said, as plans to start from: its steps, and then one more of its next levels each time."""
    try: L=json.load(open(last+'/plan.json',encoding='utf8'))['steps']; now=[x for x in L if len(x)<6]; far=[x for x in L if len(x)>5]; return [','.join('%s%d'%('-'*(x[0]=='refund'),x[3]) for x in now+far[:n]) for n in range(len(far),-1,-1)]
    except (TypeError,OSError,ValueError,KeyError,IndexError): return []
def seek(IN,a,O,free,first=()):
    """The best tree for this build, written to plan.xml. Returns the plan, the same as text, and the calculators that are still open."""
    S=Search(CALCS,IN=IN,POINTS=a.points,W=a.weight,SKILL=a.skill,COMBO=a.combo,CLEAR=a.clear,FREE=1 if free else None); got=[]
    def full(plan): got.append((plan,O+'/try%d'%len(got))); return S.done(*got[-1]) # for real, with a choice for every attribute passive
    def fine(p): return p['legal'] and not p['lost'] and abs(p['score']-p['search'])<.02+.02*sum(n['name'] in('Strength','Dexterity','Intelligence') for n in p['take'])
    # The last plan is often still the best one. So it gets worked out while the others look for a better one.
    [x.result() for x in S.up]; old=S.real(first,a.points,a.refund) if first else None; good=old and old[0]>0; plan=old[1] if good else max(first,key=lambda p:S.tried[p][0]) if first else ''
    jobs=[full(plan)] if good else []; _,more=S.best(a.points,a.refund,a.secs,start=plan); jobs+=[full(more)] if more!=plan or not jobs else []; warm(8)
    open(O+'/moves.txt','w').write(Search.rows); ps=[(j.result(),x) for j,x in zip(jobs,got)]
    if not any(fine(p) for p,_ in ps): ps+=[(full(x).result(),got[-1]) for x in S.top(5,a.points,a.refund) if x not in(plan,more)][:2]
    ps=[x for x in ps if fine(x[0])]; assert ps,'no plan survived being applied'; p,(plan,out)=max(ps,key=lambda x:x[0]['score']-.0003*len(x[0]['refund'])); connect.swap(out+'.xml',O+'/plan.xml')
    for _,x in got:
        for e in('.xml','.json'):
            if os.path.exists(x+e): os.remove(x+e)
    return p,plan,S
def total(p,w):
    """How good the finished plan is by itself, to compare plans for different combos of the same character."""
    q=p['after']; return w*sum(x['weight']*math.log(max(x['after'],1e-9)) for x in p['skills'])+(1-w)*(math.log(q['ehp'])+math.log(q['hit']))/2-.0003*len(p['refund'])
def presses(IN,a,O):
    """How often to press what is worked out for the tree you have, and the tree for those presses, so each can keep the other from a much better one. So first comes a tree that may cost one of the combos a lot, and then the best presses on that tree. Returns those and the tree."""
    D=O+'/rival'; os.makedirs(D,exist_ok=True); S=Search(CALCS,IN=IN,POINTS=a.points,W=a.weight,COMBO=a.combo,CLEAR=a.clear,FREE=1,FLOOR=.3); _,loose=S.best(a.points,a.refund,10); S.done(loose,D+'/loose').result(); S.close()
    boss,pack=pick(D+'/loose.xml',a.combo,a.clear,SAME=1); return boss[0],pack[0],loose
def rival(src,a,O,R,p,most=2):
    """Combos of other skills that come close, and the other presses for the same ones, get their own gems and tree too. Returns the combos and the plan if that is better, or None."""
    best=total(p,a.weight)+.01; got=None; D=O+'/rival'; start=','.join([str(n['id']) for n in p['take']]+['-%d'%n['id'] for n in p['refund']]); todo=list(R['also']); key=lambda x:[sorted(names(c)) for c in x]; seen=[key((a.combo,a.clear))]
    boss,pack=pick(D+'/loose.xml',a.combo,a.clear,None,[n for n in R['want'] if n in R['sup'] or n in R['have']],SUP=None) # the tree can also make other skills better
    if key((boss[0],pack[0])) not in seen: seen.append(key((boss[0],pack[0]))); todo.append((boss[0],pack[0]))
    for v,kind,c in R['close']:
        now=(c,a.clear) if kind=='boss' else (a.combo,c)
        if v>.75 and key(now) not in seen and len(todo)<len(R['also'])+most: seen.append(key(now)); todo.append(now)
    for now in todo:
        if list(now)==[a.combo,a.clear]: continue
        b=copy.copy(a); b.combo,b.clear=now; b.secs=4; more=[n for n in names(*now) if n not in R['sup'] and n in R['alone']]; IN=O+'/next.xml'
        try:
            if more: IN=D+'/next.xml'; grow(src,IN,**dict(R['k'],NEW='|'.join(filter(None,[R['k']['NEW'],*(n for n in more if n not in R['have'])])),SUP=packed({**R['sup'],**{n:R['alone'][n] for n in more}})))
            q,text,S=seek(IN,b,D,True,[start,R['loose']]); S.close()
        except (SystemExit,AssertionError): continue # it does not work out for this character
        if total(q,a.weight)>best: best,got=total(q,a.weight),(*now,text)
    return got
def later(far,start):
    """What far takes on top of start. That can be a passive that start refunds: with more points it may be worth taking again."""
    a,b=ids(far),ids(start); return {i for i in a-b if i>0}|{-i for i in b-a if i<0}
def ahead(IN,a,O,p,plan,S):
    """The free points and the ones of the next levels as one plan, so that a big passive a few steps away is seen. With refunds in the plan it starts after those. None if there is nothing to take. What the last plan said stays, unless something is clearly better."""
    start=plan if p['refund'] else ''
    try: old=[x[3] for x in json.load(open(a.last+'/plan.json',encoding='utf8'))['steps'] if x[0]=='take' and -x[3] not in ids(start)]
    except (TypeError,OSError,ValueError,KeyError,IndexError): old=[]
    _,far=S.best(a.points+10,len(p['refund']),10,start=start,hold=True,stay=','.join(map(str,sorted(ids(start)|set(old)))) if old else None); new=later(far,start)
    if not new: return None
    lua('opt.lua',IN=O+'/plan.xml' if start else IN,OUT=O+'/ahead',TAKE=','.join(map(str,sorted(new))),TURN=1,POINTS=a.points+10,W=a.weight,COMBO=a.combo,CLEAR=a.clear); q=json.load(open(O+'/ahead.json',encoding='utf8'))
    return q if q['legal'] and not q['lost'] and q['take'] else None
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('build')
    for f,t,d in(('points',int,0),('refund',int,99),('weight',float,.5),('skill',str,None),('combo',str,None),('clear',str,None),('want',str,None),('gem',int,None),('quest',int,None),('secs',int,40),('last',str,None),('out',str,'out')): a.add_argument('--'+f,type=t,default=d)
    a.add_argument('--auto',action='store_true',help='also work out what to press, on a boss and on packs, and plan the tree for that')
    a.add_argument('--fresh',action='store_true',help='get the character from pathofexile.com first'); a.add_argument('--free',action='store_true',help='also allow refunding nodes the calculator sees no value in'); a=a.parse_args()
    if not os.path.isfile(ROOT+'/pob/runtime/lua51.dll'): raise SystemExit('Path of Building is missing. Run the setup commands in README.md first.')
    os.makedirs(a.out,exist_ok=True); O=os.path.abspath(a.out); note=''
    if a.fresh and a.build.endswith('.json'):
        try: c=connect.character(json.load(open(a.build,encoding='utf8'))['name']); a.build=O+'/input.json'; json.dump(c,open(a.build+'.tmp','w',encoding='utf8')); connect.swap(a.build+'.tmp',a.build)
        except SystemExit as e: note=str(e)+' This plan uses the character from last time.'
    if a.gem and a.build.endswith('.json'): a.gem=max(a.gem,connect.gemlevel(json.load(open(a.build,encoding='utf8'))))
    IN=read(a.build,O)
    shown=dict(note=note)
    def put(**k):
        """plan.json grows while the rest is still being worked out, so that the overlay can already show what is there."""
        shown.update(k); json.dump(shown,open(O+'/plan.tmp','w',encoding='utf8')); connect.swap(O+'/plan.tmp',O+'/plan.json')
    def plan(IN,R,C,after='',first=()):
        """The tree, the next levels, and with R (a combo and gems from road) the items and all other advice, for one setup."""
        nxt=[]; p,text,S=seek(IN,a,O,a.free or R,first or [*before(a.last),*(R and R.get('loose') and [R['loose']] or [])]); T=tree(p['class'],p['ascendancy']); steps,clicks=placed(p,T)
        if R and p['refund']: put(**p,steps=clicks,each=[],busy='Next: your next levels') # with nothing to refund, the next levels decide where the free points go
        with ThreadPoolExecutor(8) as ex:
            each=ex.submit(lambda:put(each=worth(IN,clicks,a.combo,a.clear))) if R and p['refund'] else None; far=ex.submit(ahead,IN,a,O,p,text,S) if R else None
            find=ex.submit(better,IN,a.combo) if not R and (a.combo or not (a.skill or a.clear)) else None; walk=ex.submit(better,IN,a.clear,'pack') if not R and (a.clear or not a.skill) else None
            far=far and far.result(); S.close(); each and each.result()
            if far: s,every=placed(far,T)
            if far and not p['refund']: # nothing to refund: spend the free points on the way to what the next levels bring
                now=min(a.points,len(s))
                if now:
                    lua('opt.lua',IN=IN,OUT=O+'/now',TAKE=','.join(str(n['id']) for _,n in s[:now]),POINTS=a.points,W=a.weight,COMBO=a.combo,CLEAR=a.clear); q=json.load(open(O+'/now.json',encoding='utf8'))
                    if q['legal'] and not q['lost']: p,steps,clicks=q,s[:now],every[:now]; connect.swap(O+'/now.xml',O+'/plan.xml')
                if len(p['take'])==now: nxt=[(n,x) for (_,n),x in zip(s[now:],every[now:])]
            elif far: nxt=[(n,x) for (_,n),x in zip(s,every)]
            to=[n.get('to') or '' for _,n in steps]+[n.get('to') or '' for n,_ in nxt]; nxt=[x+['Point %d from your next levels'%k if k>1 else 'Next level'] for k,(_,x) in enumerate(nxt,1)]; every=clicks+nxt
            each=[dict(d,to=t) for d,t in zip(worth(IN,every,a.combo,a.clear),to)] if a.combo or a.clear else []
            find=find and find.result(); walk=walk and walk.result()
        put(**{**p,'coach':C,'each':each,'press':dict(boss=a.combo or '',pack=a.clear or ''),'better':find,'better_clear':walk,'steps':every,'busy':after}); buildfile(p,steps,T,O+'/plan.build')
        return O,IN,a,p,steps,each,nxt,C,[],walk,find,picture(p,steps,T,O+'/plan.svg')
    def others(got,R=None):
        """Everything that does not change the list: items, what the area gives, and lines the calculator cannot read. So it waits until the list is final."""
        IN,C=got[1],got[7]
        with ThreadPoolExecutor(4) as ex:
            gaps,gifts=ex.submit(missing,IN,a.combo,a.clear),ex.submit(rewards,IN,a.combo,a.clear)
            if R: shop,up=ex.submit(shopping,IN,a.combo,a.clear,a.weight),ex.submit(upgrade,src,a,R,league); C.update(gear=gearlist(shop.result(),R['level'],league),buy=up.result()); put(coach=C)
            put(missing=gaps.result(),quests=gifts.result()); return (*got[:8],gaps.result(),*got[9:])
    try: Search.rows=open(a.last+'/moves.txt').read(); Search.known=','.join(moved(Search.rows)) # what each passive did for the last plan
    except (TypeError,OSError): pass
    if not a.auto: return report(*others(plan(IN,None,None)))
    src,league=IN,json.load(open(IN,encoding='utf8')).get('league') if IN.endswith('.json') else None; want=[x.strip() for x in (a.want or '').split(',') if x.strip()]; key=[character(IN),a.gem,a.weight,sorted(want),12]
    def full(R,after,first=()):
        """The whole plan for the combo and the gems in R, which next.xml already has."""
        if a.quest is not None: a.points=max(0,a.quest+R['level']-1-R['used'])
        a.combo,a.clear=R['boss'],R['pack']; C=dict(gems=gemlist(R,R['level'],league))
        put(**{**R['shown'],'level':R['level'],'ask':dict(points=a.points,limit=a.refund,gem=a.gem,quest=R['used']+a.points-R['level']+1),'press':dict(boss=a.combo,pack=a.clear),'worth':R['score'],'mana':R['mana'],'coach':C,'steps':shown.get('steps') or [],'busy':'Next: your passive tree'})
        if after: # not tested yet
            R['also']=[[a.combo,a.clear]]; a.combo,a.clear,R['loose']=presses(O+'/next.xml',a,O); R.update(boss=a.combo,pack=a.clear); put(press=dict(boss=a.combo,pack=a.clear))
        json.dump(R,open(O+'/road.json','w',encoding='utf8')); return plan(O+'/next.xml',R,C,after,first)
    # When something changed since the last plan, like a level or a ring, its combo is most likely still the best one. So that comes first, and then the long look at every combo.
    new=not os.path.isfile(keep(O,'road',key)); Q=earlier(a.last,want,a.gem) if new else None; got=None
    if Q:
        warm(9)
        try: A=grow(src,O+'/next.xml',**Q['k']); Q.update(level=A['level'],used=A['used']); got=full(Q,AGAIN) if A['who']==Q['who'] else None
        except SystemExit: pass # it does not fit this character any more
    R=kept(O,'road',key,lambda:road(src,a,O,*((lambda **k:None,(Q['boss'],Q['pack'])) if got else (put,)))); ask='' if R.get('tested') else AGAIN
    if got and ask and Q['k']==R['k'] and sorted(names(Q['boss'],Q['pack']))==sorted(names(R['boss'],R['pack'])): Q['also'].append([R['boss'],R['pack']]); R.update({k:Q[k] for k in('boss','pack','loose','also')}) # the same skills and gems, so the first list stands
    elif not got or any(Q[k]!=R[k] for k in('k','boss','pack')): open(O+'/next.xml','w',encoding='utf8').write(R['xml']); got=full(R,ask)
    if ask:
        other=rival(src,a,O,R,got[3])
        if other and set(names(*other[:2]))<=set(names(R['boss'],R['pack'])): R.update(boss=other[0],pack=other[1])
        elif other: R=road(src,a,O,fixed=other[:2])
        R['tested']=True; json.dump(R,open(keep(O,'road',key),'w',encoding='utf8'))
        if other: open(O+'/next.xml','w',encoding='utf8').write(R['xml']); got=full(R,'',other[2:])
    # these take a while the first time, and nothing above waits for them
    put(final=True,busy='items'); got=others(got,R); C=got[7]; key=[open(got[1],encoding='utf8').read(),a.combo,a.clear,a.weight,2]; put(busy='' if os.path.isfile(keep(O,'asc',key)) else 'your ascendancy'); C['asc']=kept(O,'asc',key,lambda:ascend(got[1],COMBO=a.combo,CLEAR=a.clear,W=a.weight)); put(coach=C)
    aim=goal(want,R); put(busy='' if os.path.isfile(keep(O,'late',aim)) else 'level %d'%LATE); q=kept(O,'late',aim,lambda:late(src,O,want,a.weight,aim[1]))
    C['later']=[[n,('From level %d. '%v if v>R['level'] else '')+d+' It is not in the math yet, so the combos below are without it.'] for n,(v,d) in R['wait'].items()]+[['Boss at level %d, about %d seconds'%(q['level'],BURST),q['boss']],['Packs at level %d'%q['level'],q['pack']]]+[[n,'From level %d'%v] for n,(_,v) in q['new'].items() if v>R['level'] and n not in R['wait']]+([['Ascendancy by then',', '.join(q['asc']['plan'][-1]['big']).replace('Target: ','')]] if q['asc']['plan'] else [])+([['Big passives on the way',', '.join(q['big'])]] if q['big'] else []); put(coach=C,busy='')
    report(*got)
if __name__=='__main__': main()
