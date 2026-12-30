"""Optimize the passive tree of any PoE2 build.
python optimize.py BUILD [--points N] [--refund N] [--weight 0..1] [--skill "Name"] [--combo "Skill A, Skill B x4"] [--clear "Skill A, Skill B"] [--auto] [--want "Skill A, Skill B"] [--gem N] [--secs N] [--seeds N] [--free] [--fresh] [--quest N] [--out DIR]
BUILD: pobb.in or poe.ninja/poe2/pob link, a PoB code, or a PoB .xml. weight 1 = all damage, 0 = all defence.
--combo is what you press on a boss, --clear what you press on packs while you walk. --auto works those out, with the skills in --want in them, and the gems, buffs, items, ascendancy and later levels too.
--fresh gets the character from pathofexile.com first (see connect.py). --quest is how many passive points came from quests, so that the free ones follow from your level."""
import argparse,atexit,base64,gzip,hashlib,html,json,math,os,re,subprocess,sys,urllib.error,urllib.parse,urllib.request,zlib
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
def load(src,out):
    if os.path.isfile(src):
        if src.endswith('.json'): return os.path.abspath(src)
        x=open(src,encoding='utf8').read()
        if x.lstrip().startswith('<'): return os.path.abspath(src)
        src=x.strip()
    m=re.fullmatch(r'https://(pobb\.in|poe\.ninja/poe2/pob)/([\w-]+)',src)
    if m:
        u='https://pobb.in/pob/'+m[2] if m[1]=='pobb.in' else 'https://poe.ninja/poe2/pob/raw/'+m[2]
        src=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read(2_000_000).decode().strip()
    d=zlib.decompressobj(); x=d.decompress(base64.urlsafe_b64decode(src+'='*(-len(src)%4)),20_000_000).decode('utf8')
    assert '<PathOfBuilding2' in x[:300],'not a PoE2 Path of Building code'
    p=os.path.join(out,'input.xml'); open(p,'w',encoding='utf8').write(x); return p
def read(src,out):
    try: p=load(src,out)
    except urllib.error.URLError as e: raise SystemExit('Could not download that build (%s). Check the link and your internet.'%getattr(e,'reason',e))
    except Exception: raise SystemExit('Could not read that build. Use a pobb.in or poe.ninja/poe2/pob link, or a Path of Building code for PoE 2.')
    if p.endswith('.xml'):
        x=open(p,encoding='utf8').read(); v=re.findall(r'<Spec\b[^>]*?treeVersion="(\w+)"',x); a=re.search(r'<Tree\b[^>]*?activeSpec="(\d+)"',x)
        if v and v[min(int(a[1]) if a else 1,len(v))-1]!='1_0': raise SystemExit('That build uses an old passive tree. Open it in Path of Building, convert it to the current tree, and use the new code.')
    return p
IDLE=[]
def warm(n):
    """Starts calculators ahead of time. Loading Path of Building takes one about two seconds, and it can do that while others work."""
    while len(IDLE)<n: IDLE.append(subprocess.Popen([sys.executable,'-I',H+'/pob.py',H+'/pob','-'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=0x4000))
atexit.register(lambda:[p.kill() for p in IDLE])
def lua(script,**env):
    if not IDLE: warm(1)
    p=IDLE.pop(0)
    try: out,err=p.communicate(json.dumps([H+'/'+script,{k:str(v) for k,v in env.items() if v is not None}]).encode()+b'\n',timeout=600)
    except subprocess.TimeoutExpired: p.kill(); raise
    r=argparse.Namespace(stdout=out,stderr=err,returncode=p.returncode)
    t=r.stdout.decode('utf8','replace')
    m=re.search(r'USERMSG (.*)',t)
    if m: raise SystemExit(m[1].strip())
    if r.returncode or 'LUA ERROR' in t: raise SystemExit('calculator failed: '+(t+r.stderr.decode('utf8','replace'))[-600:])
    return t
def better(IN,text,kind='boss'):
    """A stronger combo from skills the build already has, or None. Both ways of playing it must agree that it is stronger. The plan does not depend on it."""
    try: t=lua('combos.lua',IN=IN,KIND=kind,**{'CLEAR' if kind=='pack' else 'COMBO':text})
    except (SystemExit,subprocess.TimeoutExpired): return None
    m=re.search(r'^COMBO\|(.*)',t,re.M)
    if not m: return None
    c,now,best,time,still,mine,two,twonow=m[1].split('|'); now,best=float(now),float(best)
    if best<now*1.02 or now and float(two)<float(twonow)*1.02 or not now and ',' not in c: return None
    return dict(text=c,now=now,best=best,time=float(time),still=float(still),mine=float(mine),fill=(re.search(r'^FILL\|(.*?)\s*$',t,re.M) or ['',''])[1],adds=sorted(((n,float(v)) for n,v in re.findall(r'^ADDS\|(.*)\|(.*?)\s*$',t,re.M)),key=lambda x:-x[1]))
def pick(IN,combo,clear,shot=None,want=(),parts=3,**k):
    """The combo for a boss and the one for packs that this build should press, each with its score. A typed one is only replaced by a stronger one. Without one, every set of skills gets a look."""
    def one(x):
        text,kind,i=x; t=lua('combos.lua',IN=IN,KIND=kind,SHOT=shot if kind=='boss' else None,WITH='|'.join(want),PART=None if text else i,OF=parts,CAP=8 if not text else 20 if not k else 5,**{'CLEAR' if kind=='pack' else 'COMBO':text},**k)
        m=re.search(r'^COMBO\|(.*?)\|(.*?)\|(.*?)\|',t,re.M); o=re.search(r'^RANK\|(.*?)\s*$',t,re.M); low=[float(x) if x else None for x in re.search(r'^MANA\|(.*?)\|(.*?)\s*$',t,re.M).groups()] if m else [None]
        return (text or '',float(m[2]) if m else 0,0,low[0]) if not m or text and float(m[3])<float(m[2])*1.02 else (m[1],float(m[3]),float(o[1]),low[1])
    jobs=[(t,kind,i) for t,kind in((combo,'boss'),(clear,'pack')) for i in range(1 if t else parts)]
    with ThreadPoolExecutor(len(jobs)) as ex: got=list(zip(jobs,ex.map(one,jobs)))
    return tuple(max((g for j,g in got if j[1]==kind),key=lambda g:g[2]) for kind in('boss','pack'))
def grow(IN,OUT,**k):
    """Saves the build with other gems, or as it could be at a later level. Says what it has then."""
    t=lua('grow.lua',IN=IN,OUT=OUT,**k); level,used=map(int,re.search(r'^GROWN\|(\d+)\|(\d+)\|',t,re.M).groups())
    return dict(level=level,used=used,new={n:(int(t),int(v)) for n,t,v in re.findall(r'^NEW\|(.*?)\|\d+\|(\d+)\|(\d+)',t,re.M)},raised={n:(int(f),int(t)) for n,f,t in re.findall(r'^RAISE\|(.*?)\|(\d+)\|(\d+)',t,re.M)},kind=dict(re.findall(r'^KIND\|(.*?)\|(\w+)',t,re.M)),have={n:([x for x in s.split(',') if x],k=='on') for n,s,k in re.findall(r'^HAVE\|(.*?)\|\d+\|(.*?)\|(\w+)',t,re.M)},want={n:(int(v),d) for n,v,d in re.findall(r'^WANT\|(.*?)\|\d+\|(\d+)\|(.*?)\s*$',t,re.M)},who=re.search(r'^WHO\|(.*?)\s*$',t,re.M)[1])
def names(*combos): return list(dict.fromkeys(re.sub(r'\s+x\d+$','',x.strip()) for c in combos for x in (c or '').split(',') if x.strip() and not x.strip().lower().startswith('dodge')))
def supports(IN,w,n=7,only=None,**k):
    """The best support gems: {skill: (all of them, the new ones, gain on a boss, gain on packs)}, which ones came close, and which of yours do nothing. For the skills in only, or for all."""
    with ThreadPoolExecutor(n) as ex: t='\n'.join(ex.map(lambda i:lua('gems.lua',IN=IN,W=w,**{'PART':i,'OF':n,'GEMS':'all',**({'GEMS':i} if only else {}),**k}),only or range(n)))
    return {m[0]:(m[1],m[2],float(m[3]),float(m[4])) for m in re.findall(r'^SUP\|(.*?)\|(.*?)\|(.*?)\|(.*?)\|(.*?)\s*$',t,re.M)},dict(re.findall(r'^TOP\|(.*?)\|(.*?)\s*$',t,re.M)),re.findall(r'^IDLE\|(.*?)\|(.*?)\s*$',t,re.M)
def buffs(IN,n=3,**k):
    """The buffs worth your Spirit, best first, as many as fit, whether you have them or not. "has" and "now" are your own level and what it gives. Then the ones to turn off, and the best one for the next 30 Spirit."""
    with ThreadPoolExecutor(n) as ex: t='\n'.join(ex.map(lambda i:lua('buffs.lua',IN=IN,PART=i,OF=n,**k),range(n)))
    rows=[x.strip().split('|') for x in t.splitlines()]; now={x[1]:dict(zip(('boss','pack','life'),map(float,x[3:]))) for x in rows if x[0]=='OWN'}; left=free=float(re.search(r'^FREE\|(.*?)\s*$',t,re.M)[1]); got,late=[],[]
    for m in sorted((x for x in rows if x[0]=='BUFF'),key=lambda x:-float(x[4])):
        fit=float(m[3])<=left; left-=float(m[3])*fit; (got if fit else late).append(dict(skill=m[1],level=int(m[2]),spirit=int(m[3]),free=int(free),boss=float(m[5]),pack=float(m[6]),life=float(m[7]),has=int(m[8]),to=int(m[9]),now=now.get(m[1])))
    return got,[n for n in now if n not in [d['skill'] for d in got]],next((d for d in late if d['spirit']<=left+30),None)
def priority(IN,**k):
    """Which gem to get first: every support, level and buff that is still missing, the best next one on top of the others first."""
    return [dict(skill=m[1],kind=m[2],what=m[3],boss=float(m[4]),pack=float(m[5]),life=float(m[6])) for m in (x.strip().split('|') for x in lua('buffs.lua',IN=IN,ORDER=1,**k).splitlines() if x.startswith('STEP|'))]
def ascend(IN,**k):
    """The order for your ascendancy points, 8 in the end."""
    return [dict(name=m[1],points=int(m[2]),take=m[3],boss=float(m[5]),pack=float(m[6]),life=float(m[7]),miss=m[8]) for m in (x.strip('\r\n').split('|') for x in lua('buffs.lua',IN=IN,ASC=8,**k).splitlines() if x.startswith('ASC|'))]
def gains(d): return ', '.join('%s %+.0f%%'%(n,d[k]*100) for k,n in(('boss','boss'),('pack','packs'),('life','life')) if abs(d.get(k,0))>=.005)
def packed(d,i=0): return '|'.join('%s=%s'%(n,x[i] if isinstance(x,(tuple,list)) else x) for n,x in d.items())
def shopping(IN,combo,clear,w,n=4):
    """Lines and uniques to look for, best first, per piece of gear."""
    with ThreadPoolExecutor(n) as ex: t='\n'.join(ex.map(lambda i:lua('items.lua',IN=IN,COMBO=combo,CLEAR=clear,W=w,SHARD=i,OF=n),range(n)))
    L=[x.strip().split('|') for x in t.splitlines()]; return dict(kinds=sorted({x[1] for x in L if x[0]=='KIND'}),bases=[dict(slot=x[1],name=x[2],level=int(x[3]),v=float(x[4]),life=float(x[6]),why=x[7],boss=float(x[8]) if combo else 0,pack=float(x[9]) if clear else 0) for x in L if x[0]=='BASE'],runes=[dict(slot=x[1],name=x[2],text=x[3],v=float(x[4]),dmg=float(x[5]),life=float(x[6]),empty=int(x[7])) for x in L if x[0]=='RUNE'],lines=sorted((dict(slot=x[1],text=x[2],v=float(x[3]),dmg=float(x[4]),life=float(x[5])) for x in L if x[0]=='LINE'),key=lambda d:-d['v']),uniques=sorted((dict(slot=x[1],name=x[2],base=x[3],level=int(x[4]),v=float(x[5]),dmg=float(x[6]),life=float(x[7]),line=x[8],many=int(x[9])) for x in {x[2]:x for x in L if x[0]=='UNIQUE'}.values()),key=lambda d:-d['v']))
def trade(league,level,**what):
    """A link to the official trade site for things you can use at this level. The last part of such a link is the search itself, zipped."""
    q={'status':{'option':'securable'},**what,'filters':{'req_filters':{'filters':{'lvl':{'max':level}}}}}
    return 'https://www.pathofexile.com/trade2/search/poe2/%s/%s'%(urllib.parse.quote(league),base64.urlsafe_b64encode(b'\x1f\x8b\x08'+bytes(6)+b'\3'+gzip.compress(json.dumps(q,separators=(',',':')).encode())[10:]).decode().rstrip('='))
def keys(use,kind):
    """Which key for which skill: the stab you use most under your left hand's rest, on the mouse, and what you press once in a while around WASD."""
    free=['Left mouse','Right mouse','Q','E','R','T','F','Middle mouse']; out={}
    for k,at in(('melee',('Left mouse','Right mouse')),('other',('Right mouse','Left mouse')),('stealth',('Q',)),('trap',('E','R','T','F'))):
        for n in use:
            if kind.get(n,'other')==k and n not in out: x=next((x for x in(*at,*free[2:],*free) if x in free),None); x and (free.remove(x),out.update({n:x}))
    return sorted(([x,n] for n,x in out.items()),key=lambda x:['Left mouse','Right mouse','Middle mouse','Q','E','R','T','F'].index(x[0]))
def gemlist(R,level,league):
    """One entry for each skill you press: what goes in it, and what of that you still have to get."""
    use=names(R['boss'],R['pack']); idle=[(s,n) for n,s in R['idle']]; spare=idle+[(s,n) for n,(ss,on) in R['have'].items() if n not in use and not on for s in ss]; out=[]
    for n in use:
        every,add,b,p=R['sup'].get(n) or (','.join(R['have'].get(n,([],))[0]),'',0,0); t=[]
        for x in filter(None,every.split(',')): src=next((k for k in spare if k[0]==x),None) if x in add.split(',') else None; src and spare.remove(src); t.append([x,'from '+src[1] if src else 'new' if x in add.split(',') else 'idle' if (x,n) in idle else ''])
        out.append(dict(skill=n,new=R['new'][n][0] if n in R['new'] else None,up=R['raised'].get(n),free=len(t)<2,url=trade(league,level,type=n) if league and n in R['new'] else None,sup=t,boss=b,pack=p))
    kind={(d['skill'],x[0]):x[1] for d in out for x in d['sup']}; todo=[dict(text='Cut '+d['skill'],gain='',note='Uncut skill gem, level %d or higher'%d['new'],url=d['url']) for d in out if d['new']]+[dict(text='Take %s out of %s'%x,gain='mana',note='It empties your mana flask, one drink for every use',url=None) for x in R['drop']]
    for d in R['steps']:
        src=kind.get((d['skill'],d['what']),''); g=gains(d) or 'small'
        if d['kind']=='sup': todo.append(dict(text='%s in %s'%(d['what'],d['skill']),gain=g,note='. '.join(x for x in('Move it '+src if src.startswith('from ') else '','%s then costs life, not mana'%d['skill'] if d['what']=='Lifetap' else '') if x),url=None))
        elif d['kind']=='up': todo.append(dict(text='Raise %s from %d to %s'%(d['skill'],R['raised'][d['skill']][0],d['what']),gain=g,note='Uncut spirit gem' if d['skill'] in [b['skill'] for b in R['buffs']] else 'Uncut skill gem',url=None))
        else: todo.append(dict(text='Cut %s and turn it on'%d['skill'],gain=g,note='Uncut spirit gem, level %s'%d['what']+('. Turn off '+', '.join(R['off']) if R['off'] else ''),url=trade(league,level,type=d['skill']) if league else None))
    return dict(list=out,todo=todo,buffs=[dict(d,gain=gains(d['now'] or d)) for d in R['buffs']],more=R.get('more') and dict(R['more'],gain=gains(R['more'])),unused=[n for n,(_,on) in R['have'].items() if n not in use and not on])
def gearlist(shop,level,league):
    """What to look for on each piece of gear, runes for its sockets, and uniques you can wear now. Each with what it adds."""
    pct=lambda d:' '.join(f for v,f in((d['dmg'],'%+.0f%% damage'%(d['dmg']*100)),(d['life'],'%+.0f%% life'%(d['life']*100))) if abs(v)>=.005); called={'Weapon 1':'Main hand','Weapon 2':'Off hand','Weapon 1 Swap':'Second weapon set'}
    same={} # boots, helmet and body armour often want the same lines
    for s in dict.fromkeys(d['slot'] for d in shop['lines']): same.setdefault(tuple((d['text'],pct(d)) for d in [d for d in shop['lines'] if d['slot']==s and max(d['dmg'],d['life'])>=.03][:2]),[]).append(called.get(s,s))
    q=[]; runes={}
    for d in sorted(shop['uniques'],key=lambda d:-d['v']-d['dmg']/2): len(q)<5 and sum(x['slot']==d['slot'] for x in q)<2 and q.append(d) # damage counts a bit more here, since that is what people look for in a unique
    for s in dict.fromkeys(d['slot'] for d in shop['runes']): # the best rune for damage and the best one for life, for each piece
        mine=[d for d in shop['runes'] if d['slot']==s]
        for d in {d['name']:d for k in('dmg','life') for d in sorted(mine,key=lambda d:-d[k])[:1] if d[k]>.035}.values(): runes.setdefault((d['name'],d['text']),[]).append((d['empty']<1,called.get(s,s),pct(d)))
    kind={}
    for d in sorted(shop.get('bases',[]),key=lambda d:-d['v']): d['v']>.01 and kind.setdefault(d['slot'],d)
    return dict(bases=[dict(name=d['name'],slot=called.get(d['slot'],d['slot']),gain=gains(d),why=d['why'],url=trade(league,level,type=d['name']) if league else None) for d in kind.values()],search=vendor(shop),lines=[dict(slot=', '.join(v),want=k) for k,v in same.items() if k],runes=[dict(name=n,text=t,gain=sorted(v)[0][2],empty=[s for no,s,_ in sorted(v) if not no],slots=[s for no,s,_ in sorted(v) if no]) for (n,t),v in sorted(runes.items(),key=lambda x:sorted(x[1]))],uniques=[dict(name=d['name'],slot=called.get(d['slot'],d['slot']),gain=pct(d),why=d['line'],url=trade(league,level,name=d['name'],type=d['base']) if league else None) for d in q])
def atleast(n):
    """A search pattern for numbers from about n up. Rounded down to the first digit of n, to keep it short. A longer number is found by its last digits."""
    n=str(max(1,int(n))); k=len(n); return r'\d'*k if n[0]=='1' else '(%s|%s)'%(('9' if n[0]=='9' else '[%s-9]'%n[0])+r'\d'*(k-1),r'\d'*(k+1))
def vendor(shop):
    """What to paste in a vendor's search box, so that things with a line you want light up. A line counts from about 60% of the best roll at your level. The game reads each line of an item by itself, upper and lower case are the same, and the box takes 250 letters."""
    out=[]; kinds='|'.join(dict(Warstaff='quarterst',Staff='sta',Focus='foci',Shield='tower|targe|crest').get(k,k.lower()) for k in shop.get('kinds',[]))
    for what,weapon in(('Weapons',True),('Armour and jewellery',False)):
        top='"s: (%s)" '%kinds if weapon and kinds else ''; every={d['name'].lower():d['name'].lower() for d in shop.get('bases',[]) if weapon and d['v']>.01}
        for d in shop['lines']:
            t=d['text'].lower(); n=list(re.finditer(r'\d+(\.\d+)?',t)); adds=t.startswith('adds')
            if d['slot'].startswith('Weapon')!=weapon or d['v']<.025 or len(n)!=1+adds: continue # two numbers are two lines on the item, and each has its own entry
            rest=('to ' if adds else '')+'%s'+re.sub(r'([+().*?|])',r'\\\1',t[n[-1].end():]).replace('%','%%'); s='|'.join([*every.values(),rest%atleast(float(n[-1][0])*.6)])
            if rest not in every and len(top)+len(s)+2<=250: every[rest]=rest%atleast(float(n[-1][0])*.6)
        if every: out.append([what,top+'"'+'|'.join(every.values())+'"'])
    return out
def fits(d): return '. '.join(t+', '.join(x) for t,x in(('Empty socket: ',d['empty']),('Needs a socket first: ',d['slots'])) if x)
def told(C):
    """The same lists as text, for the written plan."""
    g,i=C.get('gems'),C.get('gear'); L={}
    if g: L['Gems to get and move']=['%s%s: %s%s'%(d['skill'],' (new, uncut skill gem level %d or higher)'%d['new'] if d['new'] else ' (raise it from level %d to %d)'%tuple(d['up']) if d.get('up') else '',', '.join(x+(' (%s)'%dict(idle='does nothing here').get(s,s) if s else '') for x,s in d['sup']) or 'no support gems','' if not(d['boss'] or d['pack']) else '  [boss %+.0f%%, packs %+.0f%%]'%(d['boss']*100,d['pack']*100)) for d in g['list']]+(['Not pressed any more: '+', '.join(g['unused'])] if g['unused'] else [])
    if g and g.get('todo'): L['Do these in order']=['%d. %s%s%s'%(k,d['text'],': '+d['gain'] if d['gain'] else '','. '+d['note'] if d['note'] else '') for k,d in enumerate(g['todo'],1)]
    if g and g.get('buffs'): L['Buffs to keep on']=['%s (%d of your %d Spirit): %s'%(d['skill'],d['spirit'],d['free'],d['gain']) for d in g['buffs']]
    if C.get('asc'): L['Ascendancy points, in this order']=['%s: %s'%(d['take'],d['gain'] or 'nothing the math can see')+('. Not in the math: '+d['miss'] if d['miss'] else '') for d in C['asc']]
    if C.get('buy'): L['Worth getting']=['%s: %s'%(d['skill'],d['why']) for d in C['buy']]
    if i: L['Items to look for']=['Better kind of weapon: %s, %s, with the same lines as yours: %s%s'%(d['name'],d['slot'].lower(),d['gain'],'. '+d['why'] if d['why'] else '') for d in i.get('bases') or []]+['%s: %s'%(d['slot'],'; '.join('%s (%s)'%tuple(x) for x in d['want'])) for d in i['lines']]+['%s: %s (%s each). %s'%(d['name'],d['text'],d['gain'],fits(d)) for d in i.get('runes') or []]+['Unique: %s, %s. %s'%(d['name'],d['slot'],d['gain']) for d in i['uniques']]
    if i and i.get('search'): L['Paste this in the search box of a vendor']=['%s: %s'%tuple(x) for x in i['search']]
    if C.get('later'): L['Late game']=['%s: %s'%tuple(x) for x in C['later']]
    return L
LATE,BURST=80,4 # the later level to plan for, and the seconds a one-shot may take
def keep(O,name,key): return os.path.join(os.path.dirname(O),'%s-%s.json'%(name,hashlib.sha1(json.dumps(key).encode()).hexdigest()[:12]))
def kept(O,name,key,make):
    """An answer that is still right for the next plan, so that the next click is quicker. Kept next to the plans."""
    f=keep(O,name,key)
    if not os.path.isfile(f): q=make(); json.dump(q,open(f+'.tmp','w',encoding='utf8')); os.replace(f+'.tmp',f)
    return json.load(open(f,encoding='utf8'))
def goal(want,now): return [now['who'],max(LATE,min(95,now['level']+5)),sorted(want),7]
def late(IN,O,want,w,L):
    """The same character at level 80: its strongest burst, what it needs for that, and the tree. The tree of today then only takes passives that are in it."""
    A=grow(IN,O+'/late0.xml',LEVEL=L,NEW='any'); alone,*_=supports(O+'/late0.xml',w); have=[n for n in want if n in A['new'] or n in A['have']]
    boss,pack=pick(O+'/late0.xml',None,None,BURST,have,SUP=packed(alone)); use=names(boss[0],pack[0])
    new=[n for n in A['new'] if n in use]; B=grow(IN,O+'/late.xml',LEVEL=L,NEW='|'.join(new),SUP=packed({n:x for n,x in alone.items() if n in use})); pts=max(1,L-1+24-B['used'])
    vals=rated(O+'/late.xml',O,W=w,COMBO=boss[0],CLEAR=pack[0],SHOT=BURST)
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda i:lua('opt.lua',VALS=vals,IN=O+'/late.xml',OUT=O+'/late%d'%i,SEED=i,SECS=45,POINTS=pts,R=20,W=w,COMBO=boss[0],CLEAR=pack[0],SHOT=BURST),(1,2,3)))
    ps=[json.load(open(O+'/late%d.json'%i,encoding='utf8')) for i in(1,2,3)]; p=max((p for p in ps if p['legal'] and not p['lost']),key=lambda p:p['score'],default=None)
    return dict(level=L,boss=boss[0],pack=pack[0],new={n:A['new'][n] for n in new},asc=ascend(O+'/late.xml',COMBO=boss[0],CLEAR=pack[0],W=w,SHOT=BURST),goal=','.join(str(f['id']) for f in p['final']) if p else None,big=list(dict.fromkeys(n['name'] for n in p['take'] if n['notable'])) if p else [])
def road(IN,a,O,show=lambda **k:None):
    """What to press and which gems to put in: the best combos out of every skill this character could make now. Each skill gets its best supports first, so a good one is not missed for coming without."""
    want=[x.strip() for x in (a.want or '').split(',') if x.strip()]; warm(8); k=dict(NEW='any',GEM=a.gem,RAISE=1); src=open(IN,encoding='utf8').read()
    if IN.endswith('.json'): c=json.loads(src); src=[c.get(x) for x in('class','level','equipment','skills','jewels','passives')] # experience changes all the time, and moves nothing here
    with ThreadPoolExecutor(2) as ex: A=ex.submit(grow,IN,O+'/could.xml',WANT='|'.join(want),**k); alone,close,_=kept(O,'supports',[src,a.gem,a.weight,7],lambda:supports(IN,a.weight,**k)); warm(7); A=A.result()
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
def rated(IN,O,n=6,**k):
    """What every passive in reach does by itself, worked out by several calculators together. All searches of one build start from it."""
    with ThreadPoolExecutor(n) as ex: t='\n'.join(ex.map(lambda i:lua('opt.lua',IN=IN,RATE='%d/%d'%(i,n),**k),range(n)))
    open(O+'/rated.txt','w',encoding='utf8').write('\n'.join(re.findall(r'^RATE\|.*',t,re.M))); return O+'/rated.txt'
def ahead(IN,R,O,w,points,vals=None,last=None,secs=15,n=5):
    """The free points and the ones of the next levels as one plan, so that a big passive a few steps away is seen. None if there is nothing to take. What the last plan said stays, unless something is clearly better."""
    try: first=','.join(str(x[3]) for x in json.load(open(last+'/plan.json',encoding='utf8'))['steps'] if x[0]=='take')
    except (TypeError,OSError,ValueError,KeyError,IndexError): first=''
    def f(i): lua('opt.lua',FIRST=first if i==1 else None,IN=IN,OUT=O+'/ahead%d'%i,SEED=i,SECS=secs,POINTS=points,R=0,VALS=vals,GOAL=R['goal'],W=w,COMBO=R['boss'],CLEAR=R['pack']); return json.load(open(O+'/ahead%d.json'%i,encoding='utf8'))
    with ThreadPoolExecutor(n) as ex: return max(((p['score']+.01*bool(first and i==1),-i,p) for i,p in enumerate(ex.map(f,range(1,n+1)),1) if p['legal'] and not p['lost'] and not p['refund'] and p['take']),default=(0,0,None))[2]
def worth(IN,steps,combo,clear):
    """What each step does for this character, on top of the ones before it."""
    q=','.join(('+' if k=='take' else '-')+str(i)+(':'+n if n in('Strength','Dexterity','Intelligence') else '') for k,n,_,i,*_ in steps)
    try: rows=[x.strip('\r\n').split('|') for x in lua('steps.lua',IN=IN,STEPS=q,COMBO=combo,CLEAR=clear).splitlines() if x.startswith('STEP|')] if q else []
    except (SystemExit,subprocess.TimeoutExpired): return []
    return [moved(x[1:],combo,clear) for x in rows]
def moved(x,combo,clear): return dict(boss=[float(x[0]),float(x[1])] if combo or not clear else None,pack=[float(x[2]),float(x[3])] if clear else None,life=[float(x[4]),float(x[5])],stats=[s.split('=') for s in x[6].split(';') if s],dead=x[7].split(' / ') if x[7] else [])
def rewards(IN,combo,clear):
    """What every quest reward does for this character, option by option, and which ones it has. See quests.py for where they are."""
    try: t=[x.strip('\r\n').split('|') for x in lua('steps.lua',IN=IN,QUESTS=1,COMBO=combo,CLEAR=clear).splitlines()]
    except (SystemExit,subprocess.TimeoutExpired): return None
    return dict(asc=next(int(x[1]) for x in t if x[0]=='ASC'),list=[dict(moved(x[5:],combo,clear),id=int(x[1]),have=bool(x[2]),name=x[3],text=x[4]) for x in t if x[0]=='QUEST'])
SAYS=(('Magnitude of Poison','Poison a second'),('Poison Duration','Poison lasts'),('Impale Magnitude','Each Impale'),('Critical Damage','Crit damage'),('Critical Hit Chance','Crit chance'),('Evasion','Evasion'),('Energy Shield','Energy Shield'),('Armour','Armour'),('taken from Mana','Hit taken by mana'),('Mana Regeneration','Mana back a second'),('maximum Life','Life'),('maximum Mana','Mana'),('Movement Speed','Movement speed'),('Stun Threshold','Stun threshold'),('Ailment Threshold','Ailment threshold'),('Spirit','Spirit'),*[(x+' Resistance',x+' resistance') for x in('Fire','Cold','Lightning','Chaos')],*[(x,x) for x in('Strength','Dexterity','Intelligence')],('Damage','One '))
def lines(text,d):
    """Every line of a passive, with the number behind it for this character."""
    for l in text.split(' / '):
        if d and l.replace('\n',' ') in d['dead']: yield l,'not counted'; continue
        k=next((k for w,k in SAYS if w in l),None); s=next((s for s in d['stats'] if s[0]==k or k=='One ' and s[0].startswith(k)),None) if d and k else None; yield l,(s[0]+' ' if k=='One ' else '')+'%s \u2192 %s'%tuple(s[1:]) if s else ''
def changes(d):
    """What a step does in the end: [what, before and after, percent]."""
    return [[t,f%d[k][0]+' \u2192 '+f%d[k][1] if '.' in f else format(round(d[k][0]),',')+' \u2192 '+format(round(d[k][1]),','),(d[k][1]/d[k][0]-1)*100] for k,t,f in(('boss','Boss damage','%d'),('pack','Packs a minute','%.1f'),('life','Effective life','%d')) if d.get(k) and d[k][0]>0 and abs(d[k][1]/d[k][0]-1)>=.005]
def missing(IN,combo,clear):
    """What this character has that the score leaves out: [where, line, why]."""
    try: return [m.split('|') for m in re.findall(r'^MISS\|(.*?)\s*$',lua('audit.lua',IN=IN,COMBO=combo,CLEAR=clear),re.M)]
    except (SystemExit,subprocess.TimeoutExpired): return None
def order(p):
    """Click order where the tree stays connected and points never run out."""
    if p['take'] and not p['refund'] and all(n.get('turn') for n in p['take']): return [('take',n) for n in sorted(p['take'],key=lambda n:n['turn'])] # already worked out with real scores
    L={n['id']:n['links'] for k in('orig','take') for n in p[k]}; mode={n['id']:n['mode'] for n in p['final']}; S=set(p['starts'])
    cur={n['id'] for n in p['orig']}; take={n['id']:n for n in p['take']}; ref={n['id']:n for n in p['refund']}
    need={n['id']:n.get('needs') or [] for k in('orig','take') for n in p[k]}; adj={}
    for a,l in L.items():
        for b in l: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    def seen(s):
        v=set(S);q=list(S);wait=set()
        while q:
            a=q.pop()
            for b in adj.get(a,()):
                if b in s and b not in v and (not mode.get(a) or mode.get(a)==mode.get(b)): wait.add(b)
            for b in [b for b in wait if all(x in v for x in need.get(b,()))]: wait.discard(b); v.add(b); q.append(b)
        return v-S
    assert seen(cur)==cur,'start tree not connected'
    pts,steps,lent,kept=p['points'],[],{},{n['id']:n for n in p['orig'] if n['id'] not in ref and not mode.get(n['id'])}
    while take or ref or lent:
        if not take and not ref: take,lent=lent,{}
        c=[i for i in take if i in seen(cur|{i})] if pts>0 else []
        if c:
            i=max(c,key=lambda i:take[i]['val']); steps.append(('take',take.pop(i))); cur.add(i); pts-=1; continue
        c=[i for i in ref if seen(cur-{i})==cur-{i}]
        if not c: # swaps that depend on each other: borrow a point from a kept branch tip, retake it at the end
            c=[i for i in kept if i in cur and seen(cur-{i})==cur-{i} and not any(i in L[t] or t in L[i] for t in take)]
            assert c,'no legal click order'
            i=min(c,key=lambda i:kept[i]['val']); lent[i]=kept[i]; steps.append(('refund',{**kept[i],'name':kept[i]['name']+' (borrowed, you retake it at the end)'})); cur.discard(i); pts+=1; continue
        i=min(c,key=lambda i:ref[i]['val']); steps.append(('refund',ref.pop(i))); cur.discard(i); pts+=1
    want={f['id'] for f in p['final']}; assert seen(cur)==cur and cur<=want and all(n['id'] in cur for n in p['take']) and not any(n['id'] in cur for n in p['refund']),'plan does not reach its target'; return steps
def tree(*who):
    """The passive tree as one character sees it. Classes that share a start have other passives in the same spots, so name the class and ascendancy."""
    T=json.load(open(H+'/pob/src/TreeData/1_0/tree.json',encoding='utf8'))
    for n in T['nodes'].values():
        for w in who if n.get('isSwitchable') else (): n.update({k:v for k,v in n['options'].get(w,{}).items() if k!='id'})
    return T
def buildfile(p,steps,T,path):
    N=T['nodes']; note={n['id']:'<green>{Step %d of %d}'%(k,len(steps))+('\nPick '+n['name'] if n['name'] in('Strength','Dexterity','Intelligence') else '') for k,(a,n) in enumerate(steps,1) if a=='take'}
    asc=next((a.get('internalId') or a['id'] for c in T['classes'] for a in c['ascendancies'] if a['name']==p['ascendancy']),None)
    ps=[]
    for f in p['final']:
        sid=N.get(str(f['id']),{}).get('stringId')
        if not sid: continue
        o={'id':sid}
        if f['mode']: o['weapon_set']=f['mode']
        if f['id'] in note: o['additional_text']=note[f['id']]
        ps.append(o if len(o)>1 else sid)
    b={'name':'Optimized '+(p['ascendancy'] or p['class']),'description':'Refund in order: '+', '.join(n['name'] for a,n in steps if a=='refund'),'passives':ps}
    if asc: b['ascendancy']=asc
    json.dump(b,open(path,'w',encoding='utf8'),indent=1)
def layout(T):
    """Where every passive sits, and which ones are joined."""
    N,G,C=T['nodes'],T['groups'],T['constants']; P={}
    for k,n in N.items():
        if 'group' not in n or n.get('ascendancyName') or n.get('ascendancyId') or not G[n['group']-1]: continue
        g=G[n['group']-1]; a=C['orbitAnglesByOrbit'][n['orbit']][n['orbitIndex']]; r=C['orbitRadii'][n['orbit']]; P[int(k)]=(g['x']+math.sin(a)*r,g['y']-math.cos(a)*r)
    return P,{tuple(sorted((int(k),c['id']))) for k,n in N.items() for c in n.get('connections',[]) if int(k) in P and c['id'] in P}
def landmark(i,own,T,P):
    """The big passive to look for: searching the game's tree for its name lights up one spot. One you already have is easier to see."""
    x,y=P[i]; far=lambda k:math.dist(P[k],(x,y))*(1 if k in own else 1.5); return min((int(k) for k,n in T['nodes'].items() if n.get('isNotable') and int(k) in P and int(k)!=i),key=far,default=None)
def where(i,own,T,P):
    """Many passives share a name, so say which big one it is next to."""
    near=landmark(i,own,T,P) if i in P else None
    if near is None: return ''
    (x,y)=P[i]; dx,dy=x-P[near][0],y-P[near][1]; a=(['','right','left'][(dx>0)-(dx<0)] if abs(dx)>abs(dy)*.4 else ''); b=(['','below','above'][(dy>0)-(dy<0)] if abs(dy)>abs(dx)*.4 else '')
    return '%s %s%s'%(' and '.join(filter(None,(b,a)))+(' of' if a else ''),T['nodes'][str(near)]['name'],', which you have' if near in own else '')
def placed(p,T):
    """The steps in click order, each with its passive and a hint where that is."""
    steps=order(p); P=layout(T)[0]; own={n['id'] for n in p['orig']}
    for k,n in steps: n['where']=where(n['id'],own,T,P); own.add(n['id']) if k=='take' else own.discard(n['id'])
    return steps,[[k,n['name'],n['text'],n['id'],n['where']] for k,n in steps]
def picture(p,steps,T,path):
    N=T['nodes']; P,E=layout(T); used={i for e in E for i in e}
    own={n['id'] for n in p['orig']}|set(p['starts']); want={f['id'] for f in p['final']}|set(p['starts'])
    ch=[n['id'] for _,n in steps if n['id'] in P]
    if not ch: return False
    m=900; X=[P[i][0] for i in ch];Y=[P[i][1] for i in ch]; x0,x1,y0,y1=min(X)-m,max(X)+m,min(Y)-m,max(Y)+m
    K,A,R='#d8b45a','#3ddc84','#ff5c5c'; k=max(1,(x1-x0)/6000); num={n['id']:j for j,(_,n) in enumerate(steps,1)}
    o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="1600" font-family="sans-serif" font-weight="bold" text-anchor="middle"><rect x="%d" y="%d" width="100%%" height="100%%" fill="#12141a"/>'%(x0,y0,x1-x0,y1-y0,x0,y0)]
    for z in(0,1):
        for a,b in E:
            i,w=a in want and b in want,a in own and b in own
            if z!=i: continue
            c,t=(K,22) if i and w else (A,22) if i else (R,14) if w else ('#2b303b',7)
            o.append('<path d="M%d %dL%d %d" stroke="%s" stroke-width="%d"%s/>'%(*P[a],*P[b],c,t*k,' stroke-dasharray="40 25"' if w and not i else ''))
    for i in sorted(used,key=lambda i:i in num):
        x,y=P[i]
        if not(x0<x<x1 and y0<y<y1): continue
        c=K if i in own and i in want else A if i in want else R if i in own else '#3a404d'
        o.append('<circle cx="%d" cy="%d" r="%d" fill="%s"/>'%(x,y,(52 if i in num else 36 if c==K else 20)*k,c))
        if i in num: o.append('<text x="%d" y="%d" font-size="%d" fill="#0b0c10">%d</text>'%(x,y+18*k,52*k,num[i]))
    far=lambda n:P[n['id']][0]>x1-(x1-x0)*.25
    for a,n in steps:
        if n['notable'] and n['id'] in P: o.append('<text x="%d" y="%d" font-size="%d" fill="%s" stroke="#12141a" stroke-width="%d" paint-order="stroke" text-anchor="%s">%s</text>'%(P[n['id']][0]+(-70 if far(n) else 70)*k,P[n['id']][1]+28*k,80*k,A if a=='take' else R,24*k,'end' if far(n) else 'start',html.escape(n['name'])))
    for j,(c,t) in enumerate(((A,'Take'),(R,'Refund'),(K,'Keep'))): o.append('<text x="%d" y="%d" font-size="%d" fill="%s" text-anchor="start">%s</text>'%(x0+60*k,y0+(j+1)*110*k,90*k,c,t))
    open(path,'w',encoding='utf8').write('\n'.join(o)+'</svg>'); return True
def page(L,svg,path):
    """The same plan as one web page: picture on top, then the text of plan.md."""
    o=[];end=''
    for l in L:
        t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',html.escape(l)); k=re.match(r'\d+\. |- |\| |#+ ',l); k=k[0] if k else ''
        want='ol' if k[:1].isdigit() else {'- ':'ul','| ':'table'}.get(k,'')
        if l.startswith('|--') or (not l and end!='table'): continue
        if want!=end: o+=['</%s>'%end]*bool(end)+['<%s>'%want]*bool(want); end=want
        if want=='table': o.append('<tr>'+''.join('<td>%s</td>'%c.strip() for c in t.strip('|').split('|'))+'</tr>')
        elif want: o.append('<li>'+t[len(k):]+'</li>')
        elif k: o.append('<h%d>%s</h%d>'%(len(k)-1,t[len(k):],len(k)-1))
        elif l: o.append('<p>'+t+'</p>')
    if end: o.append('</%s>'%end)
    open(path,'w',encoding='utf8').write('<!doctype html><html lang="en"><meta charset="utf-8"><title>PoE2 Respec plan</title><style>body{background:#12141a;color:#e8e6e0;font:17px/1.5 system-ui,sans-serif;max-width:1100px;margin:auto;padding:16px}svg{width:100%;height:auto;max-height:85vh}td{padding:4px 24px 4px 0}h1,h2{color:#d8b45a}li{margin:6px 0}</style>'+(open(svg,encoding='utf8').read() if svg else '')+'\n'.join(o)+'<p><small>Scores come from Path of Building Community. This product isn\'t affiliated with or endorsed by Grinding Gear Games in any way.</small></p></html>')
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('build')
    for f,t,d in(('points',int,0),('refund',int,10),('weight',float,.5),('skill',str,None),('combo',str,None),('clear',str,None),('want',str,None),('gem',int,None),('quest',int,None),('secs',int,15),('seeds',int,max(2,min(6,(os.cpu_count() or 4)//2))),('last',str,None),('out',str,'out')): a.add_argument('--'+f,type=t,default=d)
    a.add_argument('--auto',action='store_true',help='also work out what to press, on a boss and on packs, and plan the tree for that')
    a.add_argument('--fresh',action='store_true',help='get the character from pathofexile.com first'); a.add_argument('--free',action='store_true',help='also allow refunding nodes the calculator sees no value in'); a=a.parse_args()
    if not os.path.isfile(H+'/pob/runtime/lua51.dll'): raise SystemExit('Path of Building is missing. Run the setup commands in README.md first.')
    os.makedirs(a.out,exist_ok=True); O=os.path.abspath(a.out); note=''
    sys.path.insert(0,H); import connect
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
        aim=goal(R['want'],R); soon=os.path.isfile(keep(O,'late',aim)) # once the late goal is known the tree comes first, and shopping goes with your next levels
        put(press=dict(boss=a.combo,pack=a.clear),worth=R['score'],mana=R['mana'],coach=C,busy='Next: your passive tree' if soon else 'Next: items')
        def goods():
            with ThreadPoolExecutor(3) as ex: shop,up,asc=ex.submit(shopping,IN,a.combo,a.clear,a.weight),ex.submit(upgrade,src,a,R,league),ex.submit(ascend,IN,COMBO=a.combo,CLEAR=a.clear,W=a.weight); return dict(gear=gearlist(shop.result(),R['level'],league),buy=up.result(),asc=[dict(d,gain=gains(d)) for d in asc.result()])
        with ThreadPoolExecutor(1) as ex:
            q=ex.submit(kept,O,'late',aim,lambda:late(src,O,R['want'],a.weight,aim[1]))
            if not soon: C.update(goods()); put(busy='Next: your passive tree (the first time is slow)')
            q=q.result(); R['goal']=q['goal']
        C['later']=[[n,('From level %d. '%v if v>R['level'] else '')+d+' It is not in the math yet, so the combos below are without it.'] for n,(v,d) in R['wait'].items()]+[['Boss at level %d, about %d seconds'%(q['level'],BURST),q['boss']],['Packs at level %d'%q['level'],q['pack']]]+[[n,'From level %d'%v] for n,(_,v) in q['new'].items() if v>R['level'] and n not in R['wait']]+([['Ascendancy by then',', then '.join(d['name'].replace('Target: ','') for d in q['asc'])]] if q.get('asc') else [])+([['Big passives on the way',', '.join(q['big'])]] if q['big'] else []); put()
    a.seeds=min(a.seeds,3) if R else a.seeds; pre=[O+'/seed%d'%i for i in range(1,a.seeds+1)]
    vals=rated(IN,O,W=a.weight,SKILL=a.skill,COMBO=a.combo,CLEAR=a.clear,GOAL=R and R['goal'],FREE=1 if a.free else None)
    with ThreadPoolExecutor(max(2,min(6,(os.cpu_count() or 4)//2))+3) as ex:
        far=ex.submit(ahead,IN,R,O,a.weight,a.points+10,vals,a.last) if R else None # while the others look for refunds
        find=ex.submit(better,IN,a.combo) if not R and (a.combo or not (a.skill or a.clear)) else None; walk=ex.submit(better,IN,a.clear,'pack') if not R and (a.clear or not a.skill) else None; gaps=ex.submit(missing,IN,a.combo,a.clear); gifts=ex.submit(rewards,IN,a.combo,a.clear)
        list(ex.map(lambda i:lua('opt.lua',VALS=vals,IN=IN,OUT=pre[i],SEED=i+1,SECS=a.secs,POINTS=a.points,R=a.refund,W=a.weight,SKILL=a.skill,COMBO=a.combo,CLEAR=a.clear,GOAL=R and R['goal'],FREE=1 if a.free else None),range(a.seeds)))
        find=find and find.result(); walk=walk and walk.result(); gaps=gaps.result(); shown['quests']=gifts.result(); far=far and far.result()
    ps=[json.load(open(x+'.json',encoding='utf8')) for x in pre]; good=[i for i,p in enumerate(ps) if p['legal'] and not p['lost'] and abs(p['score']-p['search'])<.02+.02*sum(n['name'] in('Strength','Dexterity','Intelligence') for n in p['take'])]
    assert good,'no plan survived being applied'
    i=max(good,key=lambda i:ps[i]['score']); p=ps[i]; T=tree(p['class'],p['ascendancy']); steps,clicks=placed(p,T); won=pre[i]
    if far and not p['refund']: # nothing to refund: spend the free points on the way to what the next levels bring
        s,every=placed(far,T); now=min(a.points,len(s))
        if now:
            lua('opt.lua',IN=IN,OUT=O+'/now',TAKE=','.join(str(n['id']) for _,n in s[:now]),POINTS=a.points,R=0,W=a.weight,COMBO=a.combo,CLEAR=a.clear,GOAL=R['goal']); q=json.load(open(O+'/now.json',encoding='utf8'))
            if q['legal'] and not q['lost']: p,steps,clicks,won=q,s[:now],every[:now],O+'/now'
        if len(p['take'])==now: nxt=[(n,x) for (_,n),x in zip(s[now:],every[now:])]
    os.replace(won+'.xml',O+'/plan.xml')
    for x in pre+[O+'/now']:
        for e in('.xml','.json'):
            if os.path.exists(x+e): os.remove(x+e)
    if R:
        put(**p,steps=clicks,busy='Next: your next levels'+(' and items' if soon else ''))
        with ThreadPoolExecutor(1) as ex:
            g=ex.submit(goods if soon else dict); far=None if nxt else ahead(O+'/plan.xml',R,O,a.weight,10,None,a.last)
            if far: s,every=placed(far,T); nxt=[(n,x) for (_,n),x in zip(s,every)]
            C.update(g.result())
    to=[n.get('to') or '' for _,n in steps]+[n.get('to') or '' for n,_ in nxt]; nxt=[x+['Point %d from your next levels'%k if k>1 else 'Next level'] for k,(_,x) in enumerate(nxt,1)]; every=clicks+nxt
    each=[dict(d,to=t) for d,t in zip(worth(IN,every,a.combo,a.clear),to)] if a.combo or a.clear else []
    put(**{**p,'coach':C,'each':each,'press':dict(boss=a.combo or '',pack=a.clear or ''),'better':find,'better_clear':walk,'missing':gaps,'steps':every,'busy':''}); buildfile(p,steps,T,O+'/plan.build'); pic=picture(p,steps,T,O+'/plan.svg')
    sk=p['skills'][0]['name'] if IN.endswith('.xml') or a.skill or a.combo or a.clear else None
    sc=lambda f,r=None,clear=not a.combo:[float(v) for v in re.search(r'SCORE [^|]*\|(.*)',lua('rescore.lua',IN=f,SKILL=None if a.combo or a.clear else sk,COMBO=None if clear else a.combo,CLEAR=a.clear if clear else None,RES=r))[1].split('|')]
    w=[]
    if sk:
        with ThreadPoolExecutor(4) as ex: b0,n0,n1,*n2=ex.map(lambda t:sc(*t),((IN,0),(O+'/plan.xml',0),(O+'/plan.xml',None))+((O+'/plan.xml',None,True),)*bool(a.combo and a.clear))
        got=p['skills'][0]['after']; assert abs(n1[0]/got-1)<.02,('saved file scores differently',n1[0],got); assert not n2 or abs(n2[0][0]/p['skills'][1]['after']-1)<.02,('saved file clears differently',n2,p['skills'][1]); p['dmg0']=n0[0]/max(b0[0],1)-1
        if not a.clear and p['dmg']>.05 and p['dmg0']<p['dmg']*.6: w.append('Most of the damage gain is resistance penetration. If curses or exposure already lower enemy resistance, expect about %+.0f%%, not %+.0f%%.'%(p['dmg0']*100,p['dmg']*100))
    if p.get('impale'): w.append('This build uses Impale. Path of Building does not count Impale damage yet, so the real damage is higher, and Impale passives and items look worse here than they are. Fill in the combo you use, and Impale gets counted.')
    pc=lambda k:(p['after'][k]/p['before'][k]-1)*100 if p['before'][k] else 0
    for s in p['skills']: s['name']=s['name'].strip() or 'main skill in the build'
    L=['# %s, level %d'%(p['ascendancy'] or p['class'],p['level']),'',*(['## What to press','','- On a boss: **%s**'%a.combo,'- On packs, while you walk: **%s**'%a.clear+(', then keep using %s'%p['clear']['fill'] if p.get('clear') and p['clear'].get('fill') else ''),''] if a.auto and a.combo and a.clear else []),'Scored skill: '+', '.join('%s (%d%%)'%(s['name'],s['weight']*100) for s in p['skills']),'','| | Change |','|---|---|',*(['| %s | %+.1f%% |'%('Packs per minute' if s['kind']=='pack' else 'Damage on a boss',(s['after']/max(s['before'],1e-9)-1)*100) for s in p['skills']] if a.clear else ['| Damage | %+.1f%% |'%(p['dmg']*100)]),'| Effective life | %+.1f%% |'%pc('ehp'),'| Biggest hit survived | %+.1f%% |'%pc('hit'),'','## Steps','']
    q=p.get('loop')
    if q:
        i=L.index('## Steps'); per=p['skills'][0]
        T=['## Your combo','','%s: %s to %s damage per second.'%(per['name'],format(round(per['before']),','),format(round(per['after']),',')),'']+['- %s: %.0f%% of the damage, %.1f seconds'%(x['name']+(' x%d'%x['n'] if x['n']>1 else ''),x['share']*100,x['time']) for x in q['parts']]
        T+=['- %s pops a burn %d of %d times'%(x['name'],x['pops'],x['n']) for x in q['parts'] if x.get('pops')]+(['- %s pops a freeze, about one freeze every %.0f seconds'%(x['name'],p['thaw']) for x in q['parts'] if x.get('shatters',0)>=.05])
        T+=['- %s out of Stealth: %d per loop, worth %.1f normal ones each'%(x['name'],x['amb'],x['boost']) for x in q['parts'] if x.get('amb')]+['- %s makes %.1f Ice Fragments that hit'%(x['name'],x['frags']) for x in q['parts'] if x.get('frags',0)>=.05]
        if q['after']>.005: T.append('- Buffs that start with a freeze: %.0f%% more hit damage on average'%(q['after']*100))
        if q['sick']>.005: T.append('- The enemy is poisoned %.0f%% of the time, so that share of the Impales also explodes'%(q['sick']*100))
        if q['dot']>.005: T.append('- Burn, poison and other damage over time: %.0f%% of the damage'%(q['dot']*100))
        if q['imp']>0: T.append('- Impales taken out: %.0f%% of the damage. You put in %.1f and can take out %.1f per loop'%(q['imp']*100,q['put'],q['want']))
        T.append('- One loop takes %.1f seconds'%q['time']+(', and you dodge for %.1f of that'%q['gap'] if q['gap'] else '')+(', and %.1f of that is waiting for a cooldown. Add something to press'%(q['time']-q['busy']) if q['time']-q['busy']>.05 else ''))
        L[i:i]=T+['']; w.append('The combo score is an estimate: every hit lands'+(' outside your dodge time' if q['gap'] else '')+', buffs, curses and exposure only count from skills you typed or that are always on, one of the three fire projectiles of Concussive Trap is assumed to hit, and Impale and Stealth follow the published rules, not a game test.'+('' if q['gap'] else ' If you have to move away, add that time, like Dodge 2s.'))
        if abs(q['check']-1)>.1: w.append('Played press by press with real dice, this combo does %.0f%% of what the formula says. Trust the number less than usual.'%(q['check']*100))
    k=p.get('clear')
    if k:
        i=L.index('## Steps'); L[i:i]=['## Clearing while you walk','','%s: %.1f to %.1f packs a minute, walking included. A pack takes %.1f seconds.'%(k['name'],k['before'],k['after'],k['kill']),'','One pack, press by press:','']+['- '+x for x in k['log']]+['']
        w.append('Packs per minute is for comparing, not a promise. It assumes packs of 6 to 16 normal monsters of your level, 15 metres apart, some tight and some spread out, that stand still, and that you keep walking while you attack. Curses and exposure you press are left out there.')
    if walk:
        i=L.index('## Steps'); f=walk
        L[i:i]=['## A faster way to clear while you walk','','**%s**'%f['text']+(', then keep using %s until they are dead'%f['fill'] if f['fill'] else ''),'','%.1f packs a minute on your current tree%s. A pack takes %.1f seconds. Every skill in it lets you keep moving.'%(f['best'],', yours does %.1f (%+.0f%%)'%(f['now'],(f['best']/f['now']-1)*100) if f['now'] else '',f['time']),'']+['- Without %s you lose %.0f%%, even with the rest rearranged'%(n,v*100) for n,v in f['adds'] if v<1]+['']
    if find:
        i=L.index('## Steps'); f=find
        L[i:i]=['## A stronger combo from skills you have','','**%s**'%f['text'],'','%s damage per second on your current tree%s. One loop takes %.1f seconds and you stand still for %.0f%% of it%s.'%(format(round(f['best']),','),', yours does %s (%+.0f%%)'%(format(round(f['now']),','),(f['best']/f['now']-1)*100) if f['now'] else '',f['time'],f['still']*100,' (yours: %.0f%%)'%(f['mine']*100) if f['now'] else '. Type what you press, with your dodge time, to get one that fits how you play'),'']+['- Without %s you lose %.0f%%, even with the rest rearranged'%(n,v*100) for n,v in f['adds'] if v<1]+['','The steps below are for '+('the combo you typed' if a.combo else 'one skill')+'. Make a new plan with this combo if you want to play it.','']
    you=lambda d:'' if not d else '. For you: '+'; '.join(['%s %s (%+.1f%%)'%tuple(x) for x in changes(d)] or ['nothing by itself'+(', it is on the way to '+d['to'] if d['to'] else '')])
    L+=['%d. **%s %s**: %s%s%s'%(k,s.title(),n['name'],n['text'],' (%s)'%n['where'] if n['where'] else '',you(each[k-1] if each else None)) for k,(s,n) in enumerate(steps,1)] or ['No change found that beats the current tree.']
    if C:
        for t,x in told(C).items(): L+=['','## '+t,'']+['- '+y for y in x]
        if nxt: L+=['','## Your next levels','']+['- **%s**: %s%s%s'%(x[1],x[2],' (%s)'%x[4] if x[4] else '',you(each[len(steps)+k] if each else None)) for k,x in enumerate(nxt)]
    if gaps is None: w.append('The check for things the score leaves out did not run.')
    if w: L+=['','## Watch out','']+['- '+x for x in w]
    # ponytail: keyword list, not a real model of what the score misses; extend when a plan drops something useful
    gone=[t for _,n in steps if _=='refund' and '(borrowed' not in n['name'] for t in n['text'].split(' / ') if re.search(r'on you|Threshold|Area of Effect|Duration|Flask|Curse|Regeneration|Charge|Buildup|Magnitude|past \d+ seconds|Speed of|Cooldown',t)]
    if gone: L+=['','## You give up (little or none of this is in the score)','']+['- '+t for t in gone]
    if gaps: L+=['','## Not in the math','','Every line of your passives and gear, and every support gem, was taken off once. These moved nothing in the score, so judge them yourself.','']+[x for why in dict.fromkeys(g[2] for g in gaps) for x in ['### '+why,'']+list(dict.fromkeys('- %s: %s'%(g[0],g[1]) for g in gaps if g[2]==why))+['']]
    if p['locked']: L+=['','## Kept, because the calculator cannot value it','']+['- %s: %s'%(l['name'],l['text']) for l in sorted(p['locked'],key=lambda l:l['name'])]
    open(O+'/plan.md','w',encoding='utf8').write('\n'.join(L)+'\n'); page(L,O+'/plan.svg' if pic else None,O+'/plan.html')
    print('OK %s | %s | dmg %+.1f%% (vs 0 res %s) | ehp %+.1f%% | hit %+.1f%% | %d take %d refund | kept %d | %s'%(p['ascendancy'],p['skills'][0]['name'],p['dmg']*100,'%+.1f%%'%(p['dmg0']*100) if 'dmg0' in p else 'not run',pc('ehp'),pc('hit'),len(p['take']),len(p['refund']),len(p['locked']),'picture' if pic else 'no picture'))
if __name__=='__main__': main()
