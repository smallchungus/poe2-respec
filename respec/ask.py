"""One function for each question to the calculator: which combo, which gems, what a passive or an item adds."""
import json,re,subprocess
from concurrent.futures import ThreadPoolExecutor
from calc import CALCS,lua,meet
def better(IN,text,kind='boss'):
    """A stronger combo from skills the build already has, or None. Both ways of playing it must agree that it is stronger. The plan does not depend on it."""
    try: t=lua('combos.lua',IN=IN,KIND=kind,**{'CLEAR' if kind=='pack' else 'COMBO':text})
    except (SystemExit,subprocess.TimeoutExpired): return None
    m=re.search(r'^COMBO\|(.*)',t,re.M)
    if not m: return None
    c,now,best,time,still,mine,two,twonow=m[1].split('|'); now,best=float(now),float(best)
    if best<now*1.02 or now and float(two)<float(twonow)*1.02 or not now and ',' not in c: return None
    return dict(text=c,now=now,best=best,time=float(time),still=float(still),mine=float(mine),fill=(re.search(r'^FILL\|(.*?)\s*$',t,re.M) or ['',''])[1],adds=sorted(((n,float(v)) for n,v in re.findall(r'^ADDS\|(.*)\|(.*?)\s*$',t,re.M)),key=lambda x:-x[1]))
def pick(IN,combo,clear,shot=None,want=(),parts=3,was=None,near=None,sets=None,**k):
    """The combo for a boss and the one for packs that this build should press, each with its score. A typed one is only replaced by a stronger one. Without one, every set of skills gets a look. was: the combos of the last plan, which stay unless something is 2% better. near: a dictionary that gets every combo that comes close, and how close. sets: one that gets every set of skills that got a quick score. SUP can be one for each kind of fight. '' instead of a combo: nothing for that fight."""
    def one(x):
        text,kind,i,n=x
        q=dict(k,SUP=k['SUP'][kind]) if isinstance(k.get('SUP'),dict) else k
        try: t=lua('combos.lua',turn[kind],IN=IN,KIND=kind,SHOT=shot if kind=='boss' else None,WITH='|'.join(want),**{'SHARE' if text else 'PART':i},OF=n,LAST=None if text else dict(zip(('boss','pack'),was or ())).get(kind),LOOSE=1,**{'CLEAR' if kind=='pack' else 'COMBO':text,'CAP':60 if not text else 20 if not k else 5,**q})
        except BaseException: turn[kind].stop(); raise
        m=re.search(r'^COMBO\|(.*?)\|(.*?)\|(.*?)\|',t,re.M); o=re.search(r'^RANK\|(.*?)\s*$',t,re.M); low=[float(x) if x else None for x in re.search(r'^MANA\|(.*?)\|(.*?)\s*$',t,re.M).groups()] if m else [None]
        L=[(float(v),c) for v,c in re.findall(r'^LIST\|(.*?)\|.*?\|(.*?)\s*$',t,re.M)] if near is not None and m else []
        for v,c in L: near[kind,c]=max(v,near.get((kind,c),0))
        for x in re.findall(r'^SETS\|(.*?)\s*$',t,re.M) if sets is not None else (): sets.update({(kind,frozenset(c.split(', '))):float(v) for v,_,c in (y.partition('=') for y in x.split('|') if y)})
        old=re.search(r'^LAST\|(.*?)\|(.*?)\|(.*?)\s*$',t,re.M)
        if old: last[kind]=(dict(zip(('boss','pack'),was))[kind],float(old[2]),float(old[1]),float(old[3]) if old[3] else None)
        return (text or '',0,0,None) if not m else (text,float(m[2]),float(o[1])*float(m[2])/max(float(m[3]),1e-9),low[0]) if text and float(m[3])<float(m[2])*1.02 else (m[1],float(m[3]),float(o[1]),low[1])
    last={}; turn={}; jobs=[]
    with ThreadPoolExecutor(parts*2) as ex:
        for t,kind,n in((combo,'boss',parts+1),(clear,'pack',max(1,parts-1))):
            if t=='': continue
            n=1 if k.get('SAME') else n; turn[kind]=meet(n,k.get('front') or bool(k.get('SAME'))); jobs+=[(kind,ex.submit(one,(t,kind,i,n))) for i in range(n)]
        got=[(kind,j.result()) for kind,j in jobs]
    return tuple(max([g for q,g in got if q==kind]+[last[kind] for _ in 'x' if kind in last],key=lambda g:g[2]*(1.02 if g is last.get(kind) else 1),default=('',0,0,None)) for kind in('boss','pack'))
def grow(IN,OUT,**k):
    """Saves the build with other gems, or as it could be at a later level. Says what it has then."""
    t=lua('grow.lua',IN=IN,OUT=OUT,**k); level,used=map(int,re.search(r'^GROWN\|(\d+)\|(\d+)\|',t,re.M).groups())
    return dict(level=level,used=used,plain=re.findall(r'^PLAIN\|(.*?)\s*$',t,re.M),need={n:int(v) for n,v in re.findall(r'^NEED\|(\w+)\|(\d+)',t,re.M)},at={n:int(l) for n,l in re.findall(r'^HAVE\|(.*?)\|(\d+)\|',t,re.M)},new={n:(int(t),int(v)) for n,t,v in re.findall(r'^NEW\|(.*?)\|\d+\|(\d+)\|(\d+)',t,re.M)},raised={n:(int(f),int(t)) for n,f,t in re.findall(r'^RAISE\|(.*?)\|(\d+)\|(\d+)',t,re.M)},kind=dict(re.findall(r'^KIND\|(.*?)\|(\w+)',t,re.M)),have={n:([x for x in s.split(',') if x],k=='on') for n,s,k in re.findall(r'^HAVE\|(.*?)\|\d+\|(.*?)\|(\w+)',t,re.M)},want={n:(int(v),d) for n,v,d in re.findall(r'^WANT\|(.*?)\|\d+\|(\d+)\|(.*?)\s*$',t,re.M)},who=re.search(r'^WHO\|(.*?)\s*$',t,re.M)[1])
def names(*combos): return list(dict.fromkeys(re.sub(r'\s+x\d+$','',x.strip()) for c in combos for x in (c or '').split(',') if x.strip() and not x.strip().lower().startswith('dodge')))
ROOM={} # how many support sockets each of your gems has, if that is more than the 2 that every gem has
def sockets(IN):
    """Counts the support sockets of the gems in a character file into ROOM. A build from anywhere else does not say."""
    for s in json.load(open(IN,encoding='utf8')).get('skills') or [] if IN.endswith('.json') else ():
        n=len(s.get('gemSockets') or ()); n>ROOM.get(s['typeLine'],2) and ROOM.update({s['typeLine']:n})
def supports(IN,w,n=7,only=None,suited=None,**k):
    """The best support gems: {skill: (all of them, the new ones, gain on a boss, gain on packs)}, which ones came close, and which of yours do nothing. For the skills in only, or for all. suited: a dictionary that gets the best ones of every skill for a boss alone and for packs alone, when there is no combo."""
    with ThreadPoolExecutor(n) as ex: t='\n'.join(ex.map(lambda i:lua('gems.lua',IN=IN,W=w,**{'ROOM':'|'.join('%s=%d'%x for x in sorted(ROOM.items())),'PART':i,'OF':n,'GEMS':'all',**({'GEMS':i} if only else {}),**k}),only or range(n)))
    for n,kind,l in re.findall(r'^FOR\|(.*?)\|(.*?)\|(.*?)\s*$',t,re.M) if suited is not None else (): suited.setdefault(kind,{})[n]=[l]
    return {m[0]:(m[1],m[2],float(m[3]),float(m[4])) for m in re.findall(r'^SUP\|(.*?)\|(.*?)\|(.*?)\|(.*?)\|(.*?)\s*$',t,re.M)},dict(re.findall(r'^TOP\|(.*?)\|(.*?)\s*$',t,re.M)),re.findall(r'^IDLE\|(.*?)\|(.*?)\s*$',t,re.M)
def buffs(IN,n=3,**k):
    """The buffs worth your Spirit, best first, as many as fit, whether you have them or not. "has" and "now" are your own level and what it gives. Then the ones to turn off, and the best one for the next 30 Spirit."""
    with ThreadPoolExecutor(n) as ex: t='\n'.join(ex.map(lambda i:lua('buffs.lua',IN=IN,PART=i,OF=n,**k),range(n)))
    rows=[x.strip().split('|') for x in t.splitlines()]; now={x[1]:dict(zip(('boss','pack','life'),map(float,x[3:]))) for x in rows if x[0]=='OWN'}; left=free=float(re.search(r'^FREE\|(.*?)\s*$',t,re.M)[1]); got,late=[],[]
    for m in sorted((x for x in rows if x[0]=='BUFF'),key=lambda x:-float(x[4])):
        fit=float(m[3])<=left and not('(' in m[1] and any('(' in d['skill'] for d in got)); left-=float(m[3])*fit; (got if fit else late).append(dict(skill=m[1],level=int(m[2]),spirit=int(m[3]),free=int(free),boss=float(m[5]),pack=float(m[6]),life=float(m[7]),has=int(m[8]),to=int(m[9]),now=now.get(m[1])))
    return got,[n for n in now if n not in [d['skill'] for d in got]],next((d for d in late if d['spirit']<=left+30),None)
def priority(IN,**k):
    """Which gem to get first: every support, level and buff that is still missing, the best next one on top of the others first."""
    return [dict(skill=m[1],kind=m[2],what=m[3],boss=float(m[4]),pack=float(m[5]),life=float(m[6])) for m in (x.strip().split('|') for x in lua('buffs.lua',IN=IN,ORDER=1,**k).splitlines() if x.startswith('STEP|'))]
def settle(IN,**k):
    """The skills that are as good with the supports they have now. Asked at the very end, with the final combos."""
    return re.findall(r'^KEEP\|(.*?)\s*$',lua('buffs.lua',IN=IN,ORDER=1,CHECK=1,**k),re.M)
def toohigh(IN,up,**k):
    """The skills whose higher level costs more mana than it is worth. up: {skill: (your level, the higher one)}"""
    return re.findall(r'^HOLD\|(.*?)\s*$',lua('buffs.lua',IN=IN,LEVELS='|'.join('%s=%d'%(n,v) for n,(v,_) in up.items()),**k),re.M) if up else []
def ascend(IN,n=CALCS,prior='',old=(),ALSO='',**k):
    """Where the ascendancy points belong, out of every set of big passives of every ascendancy of the class: your points now if they should move, the next two, and all 8.
    "others" is the best that each other ascendancy could do, and "for" how many points a line is about. "prior" is what it learned, which makes the next look with the same combos quicker. "orders" are the combos of the best sets, like "boss:Skill A, Skill B": as "old" they halve the next look."""
    turn=meet(n,True) # nothing takes as long in one go, so it may start before what is shorter
    def one(i):
        try: return lua('buffs.lua',turn,IN=IN,ASC=1,PART=i,OF=n,PRIOR=prior,LEAN=1 if old else None,ALSO='|'.join(filter(None,[ALSO,*old])),**k)
        except BaseException: turn.stop(); raise
    with ThreadPoolExecutor(n) as ex: rows=[x.strip('\r\n').split('|') for t in ex.map(one,range(n)) for x in t.splitlines()]
    _,mine,used,own=next(x for x in rows if x[0]=='OWN'); used=int(used); own=[x for x in own.split(';') if x]; best={}
    for x in rows:
        if x[0]=='SET': d=dict(name=x[2],points=int(x[3]),big=x[4].split(';'),v=float(x[5]),boss=float(x[6]),pack=float(x[7]),life=float(x[8]),miss=x[9],set=x[10],press=x[11:13]); d['for']=int(x[1]); o=best.get((d['for'],x[2])); best[d['for'],x[2]]=max(o,d,key=lambda d:(d['v'],d['big'])) if o else d
    prior='|'.join(next(x for x in rows if x[0]=='LEARNED')[1:])
    orders=sorted({'%s:%s'%x for d in best.values() for x in zip(('boss','pack'),d['press']) if x[1]})
    if not best: return dict(used=used,plan=[],others=[],prior=prior,orders=orders)
    last=max(s for s,_ in best); mine=mine if any(a==mine for _,a in best) else max((d for (s,_),d in best.items() if s==last),key=lambda d:d['v'])['name']; plan=[]; has=own
    for s in sorted({s for s,_ in best}):
        d=best[s,mine]; plain=[x.split(' (')[0] for x in d['big']]
        if s==used and d['v']<.02: continue
        d['take']=', '.join(x for x,p in zip(d['big'],plain) if s==last or p not in has and x not in has); gone=[x for x in has if x not in plain and x.split(' (')[0] not in plain]
        if s!=last and gone: d['take']+=', instead of '+', '.join(gone)
        if d['take']: plan.append(d); has=d['big']
    return dict(used=used,plan=plan,prior=prior,orders=orders,others=[dict(d,gap=d['v']-(best[s,mine]['v'] if s!=used or best[s,mine]['v']>=.02 else 0)) for (s,a),d in sorted(best.items(),key=lambda x:x[0]) if a!=mine])
def packed(d,i=0): return '|'.join('%s=%s'%(n,x[i] if isinstance(x,(tuple,list)) else x) for n,x in d.items())
def shopping(IN,combo,clear,w,n=4,dull=()):
    """Lines and uniques to look for, best first, per piece of gear. "dull" are the lines that change nothing, which makes the next look with the same combos quicker."""
    with ThreadPoolExecutor(n) as ex: t='\n'.join(ex.map(lambda i:lua('items.lua',IN=IN,COMBO=combo,CLEAR=clear,W=w,SHARD=i,OF=n,DULL='|'.join(dull)),range(n)))
    L=[x.strip().split('|') for x in t.splitlines()]; return dict(finer=[dict(on=x[1],kind=x[2],v=float(x[3]),dmg=float(x[4]),life=float(x[5])) for x in L if x[0]=='QUALITY'],dull=[x[1] for x in L if x[0]=='DULL'],small=[dict(slot=x[1],text=x[2],v=float(x[3]),dmg=float(x[4]),life=float(x[5])) for x in L if x[0]=='SMALL'],kinds=sorted({x[1] for x in L if x[0]=='KIND'}),worth=[dict(kind=x[1],what=x[2],n=int(x[3]),dmg=float(x[4]),life=float(x[5]),v=float(x[6]),pack=float(x[7])) for x in L if x[0]=='WORTH'],facts=next((x[1] for x in L if x[0]=='FACTS'),''),runes=[dict(slot=x[1],name=x[2],text=x[3],v=float(x[4]),dmg=float(x[5]),life=float(x[6]),empty=int(x[7]),bought=x[8]=='1',was=x[9]) for x in L if x[0]=='RUNE'],lines=sorted((dict(slot=x[1],text=x[2],v=float(x[3]),dmg=float(x[4]),life=float(x[5])) for x in L if x[0]=='LINE'),key=lambda d:-d['v']),jewels=sorted((dict(slot=x[1],text=x[2],v=float(x[3]),dmg=float(x[4]),life=float(x[5])) for x in L if x[0]=='JEWEL'),key=lambda d:-d['v']),socket=next(([int(x[1]),x[2]] for x in L if x[0]=='SOCKET'),None),uniques=sorted((dict(slot=x[1],name=x[2],base=x[3],level=int(x[4]),v=float(x[5]),dmg=float(x[6]),life=float(x[7]),line=x[8],many=int(x[9])) for x in {x[2]:x for x in L if x[0]=='UNIQUE'}.values()),key=lambda d:-d['v']))
ORBS={2:("Lesser Jeweller's Orb",25),3:("Greater Jeweller's Orb",45),4:("Perfect Jeweller's Orb",65)} # which one gives a gem with so many sockets another, and the level from which it drops
def deeper(IN,combo,clear,w,level,near):
    """What one more support socket does for each skill you press, with the support that belongs in it."""
    use=[n for n in names(combo,clear) if ROOM.get(n,2) in ORBS and ORBS[ROOM.get(n,2)][1]<=level]
    sup=supports(IN,w,4,use,ONLY=packed({n:x for n,x in near.items() if n in use}),COMBO=combo,CLEAR=clear,ROOM='|'.join('%s=%d'%(n,ROOM.get(n,2)+1) for n in use))[0] if use else {}
    return [dict(on=n,orb=ORBS[ROOM.get(n,2)][0],sup=new.split(','),v=w*(b+p)/2,dmg=(b+p)/2,life=0) for n,(every,new,b,p) in sup.items() if len(every.split(','))>ROOM.get(n,2)]
def wearable(IN,combo,clear,w,n=4,**k):
    """Which kinds of weapons and armour suit the build, each weapon with the combo that is best for it, and uniques that bring a skill along."""
    with ThreadPoolExecutor(n) as ex: L=[x.strip('\r\n').split('|') for t in ex.map(lambda i:lua('gear.lua',IN=IN,COMBO=combo,CLEAR=clear,W=w,PART=i,OF=n,**k),range(n)) for x in t.splitlines()]
    num=lambda x:dict(v=float(x[0]),boss=float(x[1]) if combo else 0,pack=float(x[2]) if clear else 0,life=float(x[3])); best=lambda l:sorted(l,key=lambda d:(-d['v'],d['name'],d['slot']))
    return dict(bases=best(dict(num(x[4:]),slot=x[1],name=x[2],level=int(x[3]),why=x[8],press=x[9:11],dps=float(x[11]),own=float(x[12])) for x in L if x[0]=='BASE'),
        uniques=best(dict(num(x[5:]),slot=x[1],name=x[2],base=x[3],level=int(x[4]),dmg=(float(x[6])+float(x[7]))/2,line=x[9],many=1,press=x[10:12]) for x in L if x[0]=='UNIQUE'),
        armour=best(dict(slot=x[1],kind=x[2],name=x[3],level=int(x[4]),v=float(x[5]),dmg=float(x[6]),life=float(x[7]),own=x[8]=='1') for x in L if x[0]=='ARMOUR'))
def worth(IN,steps,combo,clear):
    """What each step does for this character, on top of the ones before it."""
    q=','.join(dict(take='+',refund='-',change='=')[k]+str(i)+(':'+n.split()[-1] if n.split()[-1] in('Strength','Dexterity','Intelligence') else '') for k,n,_,i,*_ in steps)
    try: rows=[x.strip('\r\n').split('|') for x in lua('steps.lua',front=True,IN=IN,STEPS=q,COMBO=combo,CLEAR=clear).splitlines() if x.startswith('STEP|')] if q else []
    except (SystemExit,subprocess.TimeoutExpired): return []
    return [moved(x[1:],combo,clear) for x in rows]
def moved(x,combo,clear): return dict(boss=[float(x[0]),float(x[1])] if combo or not clear else None,pack=[float(x[2]),float(x[3])] if clear else None,life=[float(x[4]),float(x[5])],stats=[s.split('=') for s in x[6].split(';') if s],dead=x[7].split(' / ') if x[7] else [])
def rewards(IN,combo,clear):
    """What every quest reward does for this character, option by option, and which ones it has. See quests.py for where they are."""
    try: t=[x.strip('\r\n').split('|') for x in lua('steps.lua',IN=IN,QUESTS=1,COMBO=combo,CLEAR=clear).splitlines()]
    except (SystemExit,subprocess.TimeoutExpired): return None
    return dict(asc=next(int(x[1]) for x in t if x[0]=='ASC'),list=[dict(moved(x[5:],combo,clear),id=int(x[1]),have=bool(x[2]),name=x[3],text=x[4]) for x in t if x[0]=='QUEST'])
def missing(IN,combo,clear,sure=()):
    """What this character has that the score leaves out: [where, line, why]. And what the score knows, which can go in sure the next time for the same combos."""
    try: t=lua('audit.lua',IN=IN,COMBO=combo,CLEAR=clear,SURE='\n'.join(sure)); return [m.split('|') for m in re.findall(r'^MISS\|(.*?)\s*$',t,re.M)],re.findall(r'^KNOWN\|(.*?)\s*$',t,re.M)
    except (SystemExit,subprocess.TimeoutExpired): return None,[]
