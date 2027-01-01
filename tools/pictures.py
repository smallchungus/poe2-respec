"""python tools/pictures.py PLANFOLDER [ITEM.txt] : makes every picture in docs/pictures again from a finished plan, so they never show an old version.
ITEM.txt is an item copied in the game, for the item check. Needs Edge and ffmpeg. The windows are open for a few seconds, but you cannot see or click them."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/respec')
import ctypes as C,glob,json,pathlib,re,shutil,subprocess,tempfile,time,tkinter as tk
import paint; paint.PLACE={} # plain dots, like in the download: the pictures of the tree belong to Grinding Gear Games
import app,connect,overlay
connect.client=lambda:None; V=C.c_void_p; U,G=C.windll.user32,C.windll.gdi32; EDGE=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
U.GetAncestor.restype=U.GetWindowDC.restype=V; U.GetAncestor.argtypes=[V,C.c_uint]; U.GetWindowDC.argtypes=[V]; U.PrintWindow.argtypes=[V,V,C.c_uint]; U.ReleaseDC.argtypes=[V,V]; G.BitBlt.argtypes=[V]+[C.c_int]*4+[V,C.c_int,C.c_int,C.c_uint]
for n,a in(('CreateCompatibleDC',[V]),('CreateCompatibleBitmap',[V,C.c_int,C.c_int]),('SelectObject',[V,V])): f=getattr(G,n); f.restype,f.argtypes=V,a
G.GetDIBits.argtypes=[V,V,C.c_uint,C.c_uint,V,V,C.c_uint]; G.DeleteDC.argtypes=G.DeleteObject.argtypes=[V]
T=tempfile.mkdtemp(); OUT=ROOT+'/docs/pictures/'
def ghost(w): w.attributes('-alpha',0); w.update(); h=V(int(w.frame(),16)); U.SetWindowLongW(h,-20,U.GetWindowLongW(h,-20)|0x20) # Windows only draws all of a window that is on a screen
src=os.path.abspath(sys.argv[1]); O=T+'/20260101-000000'; shutil.copytree(src,O); p=json.load(open(O+'/plan.json',encoding='utf8')); item=open(sys.argv[2],encoding='utf8').read() if sys.argv[2:] else ''
for f in glob.glob(O+'/*.json'): # no name of a character gets into a picture, and the log of the game is not read
    if os.path.basename(f) in('input.json','worn.json'): c=json.load(open(f,encoding='utf8')); c.pop('name',None); json.dump(c,open(f,'w',encoding='utf8'))
def shot(w,name):
    """What is in a window, as a picture, without its title bar."""
    w.update_idletasks(); w.update(); h,n,m=w.winfo_id(),w.winfo_width(),w.winfo_height(); top=U.GetAncestor(h,2); pic=paint.Paint(n,m); dc=U.GetWindowDC(top); mem=G.CreateCompatibleDC(dc); r=(C.c_long*4)(); U.GetWindowRect(V(top),r)
    W,M=r[2]-r[0],r[3]-r[1]; b=G.CreateCompatibleBitmap(dc,W,M); G.SelectObject(mem,b); U.PrintWindow(top,mem,2); x,y=w.winfo_rootx()-r[0],w.winfo_rooty()-r[1]; cut=G.CreateCompatibleDC(dc); k=G.CreateCompatibleBitmap(dc,n,m); G.SelectObject(cut,k); G.BitBlt(cut,0,0,n,m,mem,x,y,0xCC0020)
    head=(C.c_int32*10)(40,n,-m,1|32<<16); G.GetDIBits(cut,k,0,m,pic.raw,head,0); raw=bytearray(pic.raw.raw[:n*m*4]); raw[3::4]=b'\xff'*(n*m); pic.raw[:len(raw)]=bytes(raw); open(name,'wb').write(pic.png()); [G.DeleteDC(d) for d in(mem,cut)]; [G.DeleteObject(d) for d in(b,k)]; U.ReleaseDC(top,dc); return n,m
def wait(n,done):
    t=time.time()
    while not done(): assert time.time()-t<n,'nothing happened for %d seconds'%n; r.update(); time.sleep(.02)
def every(w): return [y for x in w.winfo_children() for y in [x]+every(x)]
def press(w,text): w.update(); next(x for x in every(w) if isinstance(x,tk.Label) and x.cget('text')==text).event_generate('<Button-1>'); w.update()
# the window, before and after
app.DATA=T; r=tk.Tk(); r.attributes('-alpha',0); r.geometry('+40+40'); a=app.App(r); ghost(r); a.src.set('https://pobb.in/your-build'); r.update(); shot(r,T+'/start.png')
json.dump(dict(out=O,over=False,step=0),open(T+'/state.json','w')); [x.destroy() for x in r.winfo_children()]; a=app.App(r); wait(1,lambda:True); r.update(); shot(r,T+'/app.png'); r.withdraw()
# the overlay
overlay.MATH=json.load(open(O+'/road.json',encoding='utf8')).get('math'); o=overlay.Overlay(r,O,dict(x=40,y=40,out=O,step=0),lambda:None,lambda:None,'no game'); ghost(o.w); wait(60,lambda:o.item.cget('text').startswith('Hover')); S={}
def keep(n): r.update(); wait(1,lambda:not o.due); S[n]=shot(o.w,T+'/'+n+'.png')
for t in('Combo','Gems','Gear','Quests'): o.open(t); keep(t.lower())
o.open('Gear'); press(o.view,'Stat values') if p['coach']['gear'].get('worth') else 0; keep('worth'); o.rates=False; o.open('Tree'); now=sum(len(x)<6 for x in p['steps']); first=next(i for i,x in enumerate(p['steps']) if x[0]=='take')
best=max(range(first,now),key=lambda i:p['each'][i]['boss'][1]/p['each'][i]['boss'][0]) # the step that brings the most
steps=sorted({0,*range(min(2,first)),*range(first,min(now,first+6)),best})
for i in steps: o.go(i-o.at); keep('tree%d'%i)
o.open('Combo')
if item: o.ask(item); wait(60,lambda:not o.item.cget('text').startswith('Hover')); print('item:',o.item.cget('text'),'|',o.more.cget('text')); keep('item')
for t,n in(('quests','quests'),('worth','worth'),('tree%d'%best,'tree'),('item','item')): t in S and shutil.copy(T+'/'+t+'.png',OUT+n+'.png')
[open(f+'/icon.png','wb').write(paint.icon(256).png()) for f in(T,OUT)]; o.p.kill()
# the moving picture and the one for links, put together by a browser
STYLE='<!doctype html><meta charset="utf-8"><style>*{margin:0;box-sizing:border-box}body{background:radial-gradient(circle at 75% 40%,#2c2a2a,#14161c 60%,#0e1015);color:#f4f2ed;font-family:"Segoe UI",sans-serif;overflow:hidden;position:relative;width:100vw;height:100vh}img.w{position:absolute;border-radius:12px;box-shadow:0 0 0 1px #343b4b,0 24px 60px #000a}h1{font-weight:600;letter-spacing:-.02em;line-height:1.12}p{color:#a9afbd}b{color:#ecc56c;font-weight:600}</style>'
def draw(name,wide,high,body): open(T+'/p.html','w',encoding='utf8').write(STYLE+body); subprocess.run([EDGE,'--headless=new','--disable-gpu','--hide-scrollbars','--user-data-dir='+T+'/edge','--window-size=%d,%d'%(wide,high),'--screenshot='+name,pathlib.Path(T+'/p.html').as_uri()],check=True,capture_output=True,timeout=60)
dmg='%+.0f%%'%(p['dmg']*100); n=len(p['refund']),len(p['take']); W,H=830,600
scene=[('start',2,'Paste your build','A link from pobb.in or poe.ninja, or a Path of Building code.'),('app',2.5,'See what is possible','This one: refund %d passives, take %d, and get <b>%s damage</b>.'%(*n,dmg)),('combo',3,'Know what to press','The best combo for bosses and for packs, from skills you can have now.')]
scene+=[('tree%d'%i,1.1 if k else 1.8,'Follow the map','Refunds first, then what to take. One click at a time.') for k,i in enumerate(steps)]+[('gems',2.5,'Fix your gems','What to raise and what to move, the best one first.'),('gear',2.5,'Buy what helps','Upgrades for <b>your</b> build, each with its gain and a trade link.')]+[('item',3,'Check every drop','Hover it, press Ctrl+C, and see if it beats what you wear.')]*('item' in S)
def frame(k):
    f,_,h,t=scene[k]; x,y=(S.get(f) or (420,300)); part=k if k<3 else 3+(k>=3+len(steps))+max(0,k-3-len(steps)); all_=len(scene)-len(steps)+1
    return '<div style="position:absolute;left:44px;top:170px;width:320px"><div style="display:flex;gap:6px;margin-bottom:26px">%s</div><h1 style="font-size:38px">%s</h1><p style="font-size:17px;line-height:1.5;margin-top:14px">%s</p></div><div style="position:absolute;left:44px;top:36px;display:flex;align-items:center;gap:10px;font-weight:600;font-size:15px"><img src="icon.png" width="28">PoE2 Respec</div><img class="w" src="%s.png" style="right:%dpx;top:%dpx">'%(''.join('<i style="width:22px;height:4px;border-radius:2px;background:%s"></i>'%('#ecc56c' if i==part else '#343b4b') for i in range(all_)),h,t,f,28 if x<410 else 20,max(28,(H-y)//2))
for k in range(len(scene)): draw(T+'/f%02d.png'%k,W,H,frame(k))
open(T+'/list.txt','w').write(''.join("file 'f%02d.png'\nduration %s\n"%(k,x[1]) for k,x in enumerate(scene))+"file 'f%02d.png'\n"%(len(scene)-1))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',T+'/list.txt','-vf','split[a][b];[a]palettegen=max_colors=200:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle','-fps_mode','vfr',OUT+'demo.gif'],check=True)
draw(OUT+'social.png',1280,640,'<div style="position:absolute;left:72px;top:96px;width:600px"><div style="display:flex;align-items:center;gap:16px;font-weight:600;font-size:28px"><img src="icon.png" width="56">PoE2 Respec</div><h1 style="font-size:68px;margin-top:44px">Stop guessing<br>what to respec.</h1><p style="font-size:27px;line-height:1.45;margin-top:28px">Paste your Path of Exile 2 build. See what to <b>refund</b>, <b>take</b>, <b>press</b> and <b>buy</b>.</p><p style="font-size:21px;margin-top:34px">Free and open source, for Windows</p></div><img class="w" src="combo.png" style="left:706px;top:120px;opacity:.55"><img class="w" src="tree%d.png" style="left:830px;top:56px">'%best)
# the map of the full plan, close enough to read
m=open(O+'/plan.svg',encoding='utf8').read(); at=[(int(x),int(y)) for x,y,c in re.findall(r'<circle cx="(-?\d+)" cy="(-?\d+)" r="\d+" fill="(#3ddc84|#ff5c5c)"',m)]; (x0,x1),(y0,y1)=((min(v)-450,max(v)+450) for v in zip(*at)); wide=max(x1-x0,(y1-y0)*1.4); x0-=(wide-x1+x0)/2
m=re.sub(r'viewBox="[^"]*"( width="\d+")','viewBox="%d %d %d %d" width="1100"'%(x0,y0,wide,y1-y0),m,1); m=re.sub(r'<rect x="-?\d+" y="-?\d+"','<rect x="%d" y="%d"'%(x0,y0),m,1); draw(OUT+'plan.png',1100,round(1100*(y1-y0)/wide),m)
print('%d pictures of the overlay, and the demo has %d scenes'%(len(S),len(scene))); sys.stdout.flush(); r.destroy(); time.sleep(1); shutil.rmtree(T,ignore_errors=True); os._exit(0)
