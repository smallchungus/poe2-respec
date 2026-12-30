"""Reads a build, and runs the scripts in lua/ inside Path of Building, several at a time."""
import argparse,atexit,base64,json,os,re,subprocess,sys,urllib.error,urllib.request,zlib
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
IDLE=[]
def warm(n):
    """Starts calculators ahead of time. Loading Path of Building takes one about two seconds, and it can do that while others work."""
    while len(IDLE)<n: IDLE.append(subprocess.Popen([sys.executable,'-I',H+'/pob.py',ROOT+'/pob','-'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=0x4000))
atexit.register(lambda:[p.kill() for p in IDLE])
def lua(script,**env):
    if not IDLE: warm(1)
    p=IDLE.pop(0)
    try: out,err=p.communicate(json.dumps([os.path.join(H,'lua',script),{k:str(v) for k,v in env.items() if v is not None}]).encode()+b'\n',timeout=600)
    except subprocess.TimeoutExpired: p.kill(); raise
    r=argparse.Namespace(stdout=out,stderr=err,returncode=p.returncode)
    t=r.stdout.decode('utf8','replace')
    m=re.search(r'USERMSG (.*)',t)
    if m: raise SystemExit(m[1].strip())
    if r.returncode or 'LUA ERROR' in t: raise SystemExit('calculator failed: '+(t+r.stderr.decode('utf8','replace'))[-600:])
    return t
