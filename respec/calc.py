"""Reads a build, and runs the scripts in lua/ inside Path of Building, several at a time."""
import atexit,base64,ctypes,json,os,re,subprocess,sys,threading,urllib.error,urllib.request,zlib
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H)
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
CALCS=max(2,min(8,max(3,(os.cpu_count() or 4)//2),int(free()/.7))) # how many calculators work together. Each takes up to 0.7 GB, and the game needs its memory too
IDLE=[]; ALL=set(); BUSY=threading.Semaphore(CALCS+2)
def start(): p=subprocess.Popen([sys.executable,'-I',H+'/pob.py',ROOT+'/pob','-'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,creationflags=0x4000); ALL.add(p); return p
def warm(n):
    """Starts calculators ahead of time. Loading Path of Building takes one about two seconds, and it can do that while others work."""
    while len(IDLE)<min(n,CALCS+1): IDLE.append(start())
def take():
    """A calculator, one that already did some work if there is one: those are faster."""
    try: return IDLE.pop(0)
    except IndexError: return start()
def back(p): IDLE.insert(0,p) if len(IDLE)<=CALCS else drop(p)
def drop(p): p.kill(); ALL.discard(p)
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
def lua(script,**env):
    with BUSY: return ask(script,env)
def ask(script,env):
    p=take(); late=threading.Timer(600,p.kill); late.start()
    try: tell(p,script,env); t,end=hear(p,'END')
    finally: late.cancel()
    if not end: drop(p); wrong(t)
    back(p); return t
