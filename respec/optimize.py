"""Optimize the passive tree of any PoE2 build.
python respec/optimize.py BUILD [--points N] [--refund N] [--weight 0..1] [--skill "Name"] [--combo "Skill A, Skill B x4"] [--clear "Skill A, Skill B"] [--auto] [--want "Skill A, Skill B"] [--gem N] [--secs N] [--seeds N] [--free] [--fresh] [--quest N] [--out DIR]
BUILD: pobb.in or poe.ninja/poe2/pob link, a PoB code, or a PoB .xml. weight 1 = all damage, 0 = all defence.
--combo is what you press on a boss, --clear what you press on packs while you walk. --auto works those out, with the skills in --want in them, and the gems, buffs, items, ascendancy and later levels too.
--fresh gets the character from pathofexile.com first (see connect.py). --quest is how many passive points came from quests, so that the free ones follow from your level."""
import argparse,hashlib,json,os,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import connect
from advice import gains,gearlist,gemlist,keys,trade
from ask import ascend,better,buffs,grow,missing,names,packed,pick,priority,rated,rewards,shopping,supports,worth
from calc import ROOT,lua,read,warm
from report import report
from trees import buildfile,picture,placed,tree
LATE,BURST=80,4 # the later level to plan for, and the seconds a one-shot may take
def keep(O,name,key): return os.path.join(os.path.dirname(O),'%s-%s.json'%(name,hashlib.sha1(json.dumps(key).encode()).hexdigest()[:12]))
def kept(O,name,key,make):
    """An answer that is still right for the next plan, so that the next click is quicker. Kept next to the plans."""
    f=keep(O,name,key)
    if not os.path.isfile(f): q=make(); json.dump(q,open(f+'.tmp','w',encoding='utf8')); os.replace(f+'.tmp',f)
    return json.load(open(f,encoding='utf8'))
def goal(want,now): return [now['who'],max(LATE,min(95,now['level']+5)),sorted(want),8]
def late(IN,O,want,w,L):
    """The same character at level 80: its strongest burst, what it needs for that, and the big passives. Only to look forward to: the plan for today does not wait for it or follow it."""
    A=grow(IN,O+'/late0.xml',LEVEL=L,NEW='any'); alone,*_=supports(O+'/late0.xml',w); have=[n for n in want if n in A['new'] or n in A['have']]
    boss,pack=pick(O+'/late0.xml',None,None,BURST,have,SUP=packed(alone)); use=names(boss[0],pack[0])
    new=[n for n in A['new'] if n in use]; B=grow(IN,O+'/late.xml',LEVEL=L,NEW='|'.join(new),SUP=packed({n:x for n,x in alone.items() if n in use})); pts=max(1,L-1+24-B['used'])
    vals=rated(O+'/late.xml',O,W=w,COMBO=boss[0],CLEAR=pack[0],SHOT=BURST)
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda i:lua('opt.lua',VALS=vals,IN=O+'/late.xml',OUT=O+'/late%d'%i,SEED=i,SECS=45,POINTS=pts,R=20,W=w,COMBO=boss[0],CLEAR=pack[0],SHOT=BURST),(1,2,3)))
    ps=[json.load(open(O+'/late%d.json'%i,encoding='utf8')) for i in(1,2,3)]; p=max((p for p in ps if p['legal'] and not p['lost']),key=lambda p:p['score'],default=None)
    return dict(level=L,boss=boss[0],pack=pack[0],new={n:A['new'][n] for n in new},asc=ascend(O+'/late.xml',COMBO=boss[0],CLEAR=pack[0],W=w,SHOT=BURST),big=list(dict.fromkeys(n['name'] for n in p['take'] if n['notable'])) if p else [])
def road(IN,a,O,show=lambda **k:None):
    """What to press and which gems to put in: the best combos out of every skill this character could make now. Each skill gets its best supports first, so a good one is not missed for coming without."""
    want=[x.strip() for x in (a.want or '').split(',') if x.strip()]; warm(8); k=dict(NEW='any',GEM=a.gem,RAISE=1); src=open(IN,encoding='utf8').read()
    if IN.endswith('.json'): c=json.loads(src); src=[c.get(x) for x in('class','level','equipment','skills','jewels','passives')] # experience changes all the time, and moves nothing here
    with ThreadPoolExecutor(2) as ex: A=ex.submit(grow,IN,O+'/could.xml',WANT='|'.join(want),**k); alone,close,_=kept(O,'supports',[src,a.gem,a.weight,8],lambda:supports(IN,a.weight,**k)); warm(7); A=A.result()
    if a.quest is not None: a.points=max(0,a.quest+A['level']-1-A['used'])
    have=[n for n in want if n in A['new'] or n in A['have']]; new='|'.join(A['new'])
    boss,pack=pick(IN,None,None,None,have,EXTRA=new,SUP=packed(alone),**k)
    could=sorted(set(A['new'])|{n for n,(_,on) in A['have'].items() if not on}); wait={n:v for n,v in A['want'].items() if n not in have}
    show(level=A['level'],press=dict(boss=boss[0],pack=pack[0]),worth=[boss[1],pack[1]],want=want,wait={n:v for n,(v,_) in wait.items()},could=could,ask=dict(points=a.points,refund=a.refund,gem=a.gem,quest=A['used']+a.points-A['level']+1),keys=keys(names(pack[0],boss[0]),A['kind']),steps=[],mana=[boss[3],pack[3]],busy='Next: support gems')
    use=names(boss[0],pack[0]); first=[boss[1],pack[1]]; new={n:v for n,v in A['new'].items() if n in use}; k=dict(NEW='|'.join(new),GEM=a.gem,RAISE=1); warm(8)
    # the same sockets again, now inside the combos: a support that is good alone may add nothing there
    with ThreadPoolExecutor(1) as ex:
        on=ex.submit(buffs,IN,COMBO=boss[0],CLEAR=pack[0],W=a.weight,**{**k,'SUP':packed({n:x for n,x in alone.items() if n in use})})
        sup,_,idle=supports(IN,a.weight,5,use,ONLY=packed({n:x for n,x in close.items() if n in use}),COMBO=boss[0],CLEAR=pack[0],**k); on=on.result()
    on,off,soon=on; add=[d['skill'] for d in on if not d['has']]; k['NEW']='|'.join([*new,*add]); up={**{n:v for n,v in A['raised'].items() if n in use},**{d['skill']:(d['has'],d['to']) for d in on if 0<d['has']<d['to']}}
    k['OFF']='|'.join(off); warm(3)
    for again in(True,False): # the best support for one skill depends on those of the others, so everything gets a second look from the finished setup
        with ThreadPoolExecutor(2) as ex: B=ex.submit(grow,IN,O+'/next.xml',SUP=packed(sup),**k); boss,pack=pick(IN,boss[0],pack[0],None,have,SUP=packed(sup),**k); B=B.result()
        if not again: break
        use=names(boss[0],pack[0]); more,*_=supports(O+'/next.xml',a.weight,5,use,ONLY=packed({n:x for n,x in close.items() if n in use}),COMBO=boss[0],CLEAR=pack[0],GEM=a.gem); more={n:x for n,x in more.items() if x[2]+x[3]>.02}
        if not more: break
        for n,(every,_,b,p) in more.items(): mine=A['have'].get(n,([],0))[0]; new_=[x for x in every.split(',') if x not in mine]; was=sup.get(n,('','',0,0)); sup[n]=(every,','.join(new_),(1+was[2])*(1+b)-1,(1+was[3])*(1+p)-1)
        warm(3)
    steps=priority(IN,W=a.weight,COMBO=boss[0],CLEAR=pack[0],GEM=a.gem,NEW=k['NEW'],FINAL=packed(sup),UP='|'.join('%s=%d'%(n,t) for n,(_,t) in up.items()),ADD='|'.join(add),OFF='|'.join(off))
    hold=[d['skill'] for d in steps if d['kind']=='up' and d['boss']+d['pack']+d['life']<-.002]; steps=[d for d in steps if d['kind']!='up' or d['skill'] not in hold]
    if hold: grow(IN,O+'/next.xml',SUP=packed(sup),HOLD='|'.join(hold),**k) # a higher level that costs more mana than it is worth stays out
    return dict(boss=boss[0],pack=pack[0],first=first,alone=alone,who=A['who'],score=[boss[1],pack[1]],new=new,sup=sup,idle=idle,buffs=on,off=off,more=soon,steps=steps,drop=[(s,n) for n,(ss,_) in A['have'].items() if n in use for s in ss if s.startswith('Ambrosia')],mana=[boss[3],pack[3]],raised={n:v for n,v in up.items() if n not in hold},have=B['have'],could=could,want=want,wait=wait,level=A['level'])
def upgrade(IN,a,R,league):
    """Skills your level allows but your uncut gems do not, when one of them would make a clearly better combo."""
    if not a.gem: return []
    A=grow(IN,os.path.join(os.path.abspath(a.out),'could.xml'),NEW='any',RAISE=1); more=[n for n in A['new'] if n not in R['could']]
    if not more: return []
    alone,*_=supports(IN,a.weight,3,more,NEW='any',RAISE=1); got=pick(IN,None,None,None,[n for n in R['want'] if n in R['could']],2,NEW='any',RAISE=1,EXTRA='|'.join(A['new']),SUP=packed({**R['alone'],**alone}))
    return [dict(skill=n,why='needs a level %d uncut gem. %s damage %+.0f%%'%(A['new'][n][0],k,(g[1]/w-1)*100),url=trade(league,A['level'],type=n) if league else None) for g,w,k in zip(got,R['first'],('Boss','Pack')) for n in more if n in names(g[0]) and g[1]>w*1.15]
def ahead(IN,R,O,w,points,vals=None,last=None,secs=15,n=5):
    """The free points and the ones of the next levels as one plan, so that a big passive a few steps away is seen. None if there is nothing to take. What the last plan said stays, unless something is clearly better."""
    try: first=','.join(str(x[3]) for x in json.load(open(last+'/plan.json',encoding='utf8'))['steps'] if x[0]=='take')
    except (TypeError,OSError,ValueError,KeyError,IndexError): first=''
    def f(i): lua('opt.lua',FIRST=first if i==1 else None,IN=IN,OUT=O+'/ahead%d'%i,SEED=i,SECS=secs,POINTS=points,R=0,VALS=vals,W=w,COMBO=R['boss'],CLEAR=R['pack']); return json.load(open(O+'/ahead%d.json'%i,encoding='utf8'))
    with ThreadPoolExecutor(n) as ex: return max(((p['score']+.01*bool(first and i==1),-i,p) for i,p in enumerate(ex.map(f,range(1,n+1)),1) if p['legal'] and not p['lost'] and not p['refund'] and p['take']),default=(0,0,None))[2]
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('build')
    for f,t,d in(('points',int,0),('refund',int,10),('weight',float,.5),('skill',str,None),('combo',str,None),('clear',str,None),('want',str,None),('gem',int,None),('quest',int,None),('secs',int,15),('seeds',int,max(2,min(6,(os.cpu_count() or 4)//2))),('last',str,None),('out',str,'out')): a.add_argument('--'+f,type=t,default=d)
    a.add_argument('--auto',action='store_true',help='also work out what to press, on a boss and on packs, and plan the tree for that')
    a.add_argument('--fresh',action='store_true',help='get the character from pathofexile.com first'); a.add_argument('--free',action='store_true',help='also allow refunding nodes the calculator sees no value in'); a=a.parse_args()
    if not os.path.isfile(ROOT+'/pob/runtime/lua51.dll'): raise SystemExit('Path of Building is missing. Run the setup commands in README.md first.')
    os.makedirs(a.out,exist_ok=True); O=os.path.abspath(a.out); note=''
    if a.fresh and a.build.endswith('.json'):
        try: c=connect.character(json.load(open(a.build,encoding='utf8'))['name']); a.build=O+'/input.json'; json.dump(c,open(a.build+'.tmp','w',encoding='utf8')); os.replace(a.build+'.tmp',a.build)
        except SystemExit as e: note=str(e)+' This plan uses the character from last time.'
    if a.gem and a.build.endswith('.json'): a.gem=max(a.gem,connect.gemlevel(json.load(open(a.build,encoding='utf8'))))
    IN=read(a.build,O)
    R=C=None; nxt=[]
    def put(**k):
        """plan.json grows while the rest is still being worked out, so that the overlay can already show what is there."""
        shown.update(k); json.dump(shown,open(O+'/plan.tmp','w',encoding='utf8')); os.replace(O+'/plan.tmp',O+'/plan.json')
    shown=dict(note=note)
    if a.auto:
        league=json.load(open(IN,encoding='utf8')).get('league') if IN.endswith('.json') else None; src=IN; R=road(IN,a,O,put); IN,a.combo,a.clear=O+'/next.xml',R['boss'],R['pack']; C=dict(gems=gemlist(R,R['level'],league))
        put(press=dict(boss=a.combo,pack=a.clear),worth=R['score'],mana=R['mana'],coach=C,busy='Next: your passive tree')
        def goods():
            with ThreadPoolExecutor(3) as ex: shop,up,asc=ex.submit(shopping,IN,a.combo,a.clear,a.weight),ex.submit(upgrade,src,a,R,league),ex.submit(ascend,IN,COMBO=a.combo,CLEAR=a.clear,W=a.weight); return dict(gear=gearlist(shop.result(),R['level'],league),buy=up.result(),asc=[dict(d,gain=gains(d)) for d in asc.result()])
    a.seeds=min(a.seeds,3) if R else a.seeds; pre=[O+'/seed%d'%i for i in range(1,a.seeds+1)]
    vals=rated(IN,O,W=a.weight,SKILL=a.skill,COMBO=a.combo,CLEAR=a.clear,FREE=1 if a.free or R else None)
    with ThreadPoolExecutor(max(2,min(6,(os.cpu_count() or 4)//2))+3) as ex:
        far=ex.submit(ahead,IN,R,O,a.weight,a.points+10,vals,a.last) if R else None # while the others look for refunds
        find=ex.submit(better,IN,a.combo) if not R and (a.combo or not (a.skill or a.clear)) else None; walk=ex.submit(better,IN,a.clear,'pack') if not R and (a.clear or not a.skill) else None; gaps=ex.submit(missing,IN,a.combo,a.clear); gifts=ex.submit(rewards,IN,a.combo,a.clear)
        list(ex.map(lambda i:lua('opt.lua',VALS=vals,IN=IN,OUT=pre[i],SEED=i+1,SECS=a.secs,POINTS=a.points,R=a.refund,W=a.weight,SKILL=a.skill,COMBO=a.combo,CLEAR=a.clear,FREE=1 if a.free or R else None),range(a.seeds)))
        find=find and find.result(); walk=walk and walk.result(); gaps=gaps.result(); shown['quests']=gifts.result(); far=far and far.result()
    ps=[json.load(open(x+'.json',encoding='utf8')) for x in pre]; good=[i for i,p in enumerate(ps) if p['legal'] and not p['lost'] and abs(p['score']-p['search'])<.02+.02*sum(n['name'] in('Strength','Dexterity','Intelligence') for n in p['take'])]
    assert good,'no plan survived being applied'
    i=max(good,key=lambda i:ps[i]['score']); p=ps[i]; T=tree(p['class'],p['ascendancy']); steps,clicks=placed(p,T); won=pre[i]
    if far and not p['refund']: # nothing to refund: spend the free points on the way to what the next levels bring
        s,every=placed(far,T); now=min(a.points,len(s))
        if now:
            lua('opt.lua',IN=IN,OUT=O+'/now',TAKE=','.join(str(n['id']) for _,n in s[:now]),POINTS=a.points,R=0,W=a.weight,COMBO=a.combo,CLEAR=a.clear); q=json.load(open(O+'/now.json',encoding='utf8'))
            if q['legal'] and not q['lost']: p,steps,clicks,won=q,s[:now],every[:now],O+'/now'
        if len(p['take'])==now: nxt=[(n,x) for (_,n),x in zip(s[now:],every[now:])]
    os.replace(won+'.xml',O+'/plan.xml')
    for x in pre+[O+'/now']:
        for e in('.xml','.json'):
            if os.path.exists(x+e): os.remove(x+e)
    if R:
        put(**p,steps=clicks,busy='Next: your next levels and items')
        with ThreadPoolExecutor(1) as ex:
            g=ex.submit(goods); far=None if nxt else ahead(O+'/plan.xml',R,O,a.weight,10,None,a.last)
            if far: s,every=placed(far,T); nxt=[(n,x) for (_,n),x in zip(s,every)]
            C.update(g.result())
    to=[n.get('to') or '' for _,n in steps]+[n.get('to') or '' for n,_ in nxt]; nxt=[x+['Point %d from your next levels'%k if k>1 else 'Next level'] for k,(_,x) in enumerate(nxt,1)]; every=clicks+nxt
    each=[dict(d,to=t) for d,t in zip(worth(IN,every,a.combo,a.clear),to)] if a.combo or a.clear else []
    put(**{**p,'coach':C,'each':each,'press':dict(boss=a.combo or '',pack=a.clear or ''),'better':find,'better_clear':walk,'missing':gaps,'steps':every,'busy':'Next: a look at level %d'%LATE if R else ''}); buildfile(p,steps,T,O+'/plan.build'); pic=picture(p,steps,T,O+'/plan.svg')
    if R: # the first time this takes a minute or two, and nothing above waits for it
        aim=goal(R['want'],R); q=kept(O,'late',aim,lambda:late(src,O,R['want'],a.weight,aim[1]))
        C['later']=[[n,('From level %d. '%v if v>R['level'] else '')+d+' It is not in the math yet, so the combos below are without it.'] for n,(v,d) in R['wait'].items()]+[['Boss at level %d, about %d seconds'%(q['level'],BURST),q['boss']],['Packs at level %d'%q['level'],q['pack']]]+[[n,'From level %d'%v] for n,(_,v) in q['new'].items() if v>R['level'] and n not in R['wait']]+([['Ascendancy by then',', then '.join(d['name'].replace('Target: ','') for d in q['asc'])]] if q.get('asc') else [])+([['Big passives on the way',', '.join(q['big'])]] if q['big'] else []); put(busy='')
    report(O,IN,a,p,steps,each,nxt,C,gaps,walk,find,pic)
if __name__=='__main__': main()
