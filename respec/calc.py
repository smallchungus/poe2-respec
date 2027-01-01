"""Reads a build, and runs the scripts in lua/ inside Path of Building, several at a time."""
import atexit,base64,ctypes,glob,hashlib,json,os,re,subprocess,sys,threading,urllib.error,urllib.request,zlib
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H)
MATH=hashlib.sha1(b''.join(open(f,'rb').read() for f in sorted(glob.glob(H+'/lua/*.lua'))+[H+'/ask.py',H+'/optimize.py'] if not f.endswith('item.lua'))).hexdigest() # an answer from other math, or to another question, is worth nothing, so an update forgets them all. No plan uses the item check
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
def free():
    """Memory that no program is using, in GB."""
    m=(ctypes.c_uint64*8)(); m[0]=64; ctypes.windll.kernel32.GlobalMemoryStatusEx(m); return m[2]/2**30
def playing(): return bool(ctypes.windll.user32.FindWindowW(None,'Path of Exile 2'))
CORES=min(32,max(1,(os.cpu_count() or 4)//2)); CALCS=max(2,min(8,max(3,CORES-2*playing()),int(free()/.7))) # how many calculators work together, each on a core of its own. Each takes up to 0.7 GB, and the game needs its memory and two cores too
WEIGHT=.8 # how much damage counts when nobody says otherwise. The rest is life, so 1% more damage is worth 4% less life. A tree never costs more than 3% of either
IDLE=[]; ALL=set(); ON={}; LOW=[0x4000]; TURN=threading.Lock(); ROOM=threading.Condition(); SEATS=[max(4,min(CALCS+2,CORES))]*2; RUSH=[0] # SEATS: how many more may work now, and at most
def sit(n=1,front=False):
    """Waits until n more calculators may work, and takes all of those places at once, so nobody holds some while waiting for the rest. While the list is still being made, RUSH places are kept for what it waits for, which says front. That may also squeeze in with two more than there is room for, since it is short."""
    with ROOM:
        ROOM.wait_for(lambda:SEATS[0]>=n+(-2 if front else RUSH[0])); SEATS[0]-=n
def leave(n=1):
    with ROOM: SEATS[0]+=n; ROOM.notify_all()
def rush(n):
    with ROOM: RUSH[0]=n; ROOM.notify_all()
def quiet(n):
    """For what comes after a finished plan: only n calculators, and every other program goes first. Nothing may be running when this is called."""
    LOW[0]=0x40; RUSH[0]=0; SEATS[:]=[n,n]
    while IDLE: drop(IDLE.pop())
def pin(p):
    """Gives a calculator the core with the fewest others. Windows likes to put two on one core while others do nothing, and then each works at 60% of its speed."""
    with TURN: ON.pop(p,None); used=[*ON.values()]; c=ON[p]=min(range(CORES-1,-1,-1),key=used.count)
    ctypes.windll.kernel32.SetProcessAffinityMask(ctypes.c_void_p(int(p._handle)),ctypes.c_uint64(3<<2*c)); return p # ponytail: takes two threads for one core. Where a core has only one, this is two cores, which is fine too
def start(): p=subprocess.Popen([sys.executable,'-I',H+'/pob.py',ROOT+'/pob','-'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,creationflags=LOW[0]); ALL.add(p); return pin(p)
def warm(n):
    """Starts calculators ahead of time. Loading Path of Building takes one about two seconds, and it can do that while others work."""
    while len(ALL)<min(n,SEATS[1]): IDLE.append(start())
def take():
    """A calculator, one that already did some work if there is one: those are faster."""
    try: return pin(IDLE.pop(0))
    except IndexError: return start()
def back(p): ON.pop(p,None); IDLE.insert(0,p)
def drop(p): p.kill(); ALL.discard(p); ON.pop(p,None)
def tell(p,script,env): p.stdin.write(json.dumps([os.path.join(H,'lua',script),{k:str(v) for k,v in env.items() if v is not None}]).encode()+b'\n'); p.stdin.flush()
def hear(p,end):
    """What a calculator says up to a line that starts with end, and that line. None instead of the line if it stopped."""
    t=[]
    for l in p.stdout:
        l=l.decode('utf8','replace').rstrip('\r\n')
        if l.startswith(end): return '\n'.join(t),l
        t.append(l)
    return '\n'.join(t),None
def wrong(t): m=re.search(r'USERMSG (.*)',t); raise SystemExit(m[1].strip() if m else 'calculator failed: '+t[-600:])
atexit.register(lambda:[p.kill() for p in ALL])
def meet(n,front=False):
    """n scripts that share one job wait here for each other. Each says ASK|k|score=what|score=what, and hears the k-th best score of all of them, and its share of the k best. With 0 for k it hears everything. They all get their places first, so none waits for one that cannot start."""
    sit(n,front)
    said=[]; best=[]; K=[0]
    def count(): k=K[0]=int(said[0].split('|')[0]); best[:]=sorted({w:(v,w) for v,w in sorted((float(v),w) for s in said for v,_,w in (x.partition('=') for x in s.split('|')[1:] if x))}.values(),reverse=True)[:k or None]; said.clear()
    B=threading.Barrier(n,count)
    def turn(x): said.append(x); i=B.wait(300); return '%r|%s'%(best[-1][0] if best else -1e99,'|'.join(w for _,w in (best[i::n] if K[0] else best)))
    turn.stop=B.abort; return turn
def lua(script,turn=None,front=False,**env):
    """The answer of a script. turn: for scripts that talk with each other while they work, see meet(). front: the list waits for it, see sit()."""
    if not turn: sit(1,front) # those that talk got their places together
    try: return ask(script,env,turn)
    finally: leave()
def ask(script,env,turn=None):
    p=take(); late=threading.Timer(600,p.kill); late.start(); t=''
    try:
        tell(p,script,env)
        while 1:
            x,end=hear(p,('END','ASK|')); t+=x+'\n'
            if not end or end[0]=='E': break
            p.stdin.write(b'%s\n'%turn(end[4:]).encode()); p.stdin.flush()
    except BaseException: drop(p); raise
    finally: late.cancel()
    if not end: drop(p); wrong(t)
    back(p); return t
