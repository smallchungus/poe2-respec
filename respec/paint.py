"""Smooth lines, round pictures and round buttons for the overlay. Windows draws them (GDI+), because Tk only draws hard edges."""
import ctypes as C,json,math,os,struct,tkinter as tk,zlib
from calc import ROOT
G=C.windll.gdiplus; f=C.c_float; V=C.c_void_p; ARGB=0x26200A; SIZE,ROW=64,32
class Start(C.Structure): _fields_=[('v',C.c_uint32),('cb',V),('a',C.c_int),('b',C.c_int)]
G.GdiplusStartup(C.byref(V()),C.byref(Start(1)),None)
def make(name,*a):
    p=V(); r=getattr(G,name)(*a,C.byref(p)); assert r==0,(name,r); return p
def rgba(c,a=255): return C.c_uint32(a<<24|int(c[1:],16))
def sheet():
    """The pictures of the tree's nodes, made by icons.mjs. Without them the map shows plain dots."""
    p=ROOT+'/out/icons'
    return (make('GdipLoadImageFromFile',C.c_wchar_p(p+'.png')),json.load(open(p+'.json',encoding='utf8'))) if os.path.isfile(p+'.png') else (None,{})
SHEET,PLACE=sheet(); BRUSH={}
class Paint:
    def __init__(s,w,h,bg=None):
        s.w,s.h=w,h; s.raw=C.create_string_buffer(w*h*4); s.bmp=make('GdipCreateBitmapFromScan0',w,h,w*4,ARGB,s.raw); s.g=make('GdipGetImageGraphicsContext',s.bmp); G.GdipSetSmoothingMode(s.g,4); G.GdipSetInterpolationMode(s.g,7); G.GdipSetPixelOffsetMode(s.g,4)
        if bg: G.GdipGraphicsClear(s.g,rgba(bg))
    def __del__(s): G.GdipDeleteGraphics(s.g); G.GdipDisposeImage(s.bmp)
    def pen(s,c,w,a,use): p=make('GdipCreatePen1',rgba(c,a),f(w),2); use(p); G.GdipDeletePen(p)
    def fill(s,c,a,use): b=make('GdipCreateSolidFill',rgba(c,a)); use(b); G.GdipDeleteBrush(b)
    def line(s,a,b,c,w=1,al=255): s.pen(c,w,al,lambda p:G.GdipDrawLine(s.g,p,f(a[0]),f(a[1]),f(b[0]),f(b[1])))
    def arc(s,m,r,a,sweep,c,w=1): s.pen(c,w,255,lambda p:G.GdipDrawArc(s.g,p,f(m[0]-r),f(m[1]-r),f(2*r),f(2*r),f(a),f(sweep)))
    def ring(s,x,y,r,c,w=2,al=255): s.pen(c,w,al,lambda p:G.GdipDrawEllipse(s.g,p,f(x-r),f(y-r),f(2*r),f(2*r)))
    def disc(s,x,y,r,c,al=255): s.fill(c,al,lambda b:G.GdipFillEllipse(s.g,b,f(x-r),f(y-r),f(2*r),f(2*r)))
    def pic(s,x,y,r,name):
        """A round picture of a node. False if there is none."""
        if name not in PLACE: return False
        d=max(2,round(2*r)); k=name,d
        if k not in BRUSH: t=Paint(d,d); n=PLACE[name]; G.GdipDrawImageRectRectI(t.g,SHEET,0,0,d,d,n%ROW*SIZE,n//ROW*SIZE,SIZE,SIZE,2,None,None,None); BRUSH[k]=make('GdipCreateTexture',t.bmp,3),t
        b=BRUSH[k][0]; G.GdipResetTextureTransform(b); G.GdipTranslateTextureTransform(b,f(x-r),f(y-r),0); G.GdipFillEllipse(s.g,b,f(x-r),f(y-r),f(2*r),f(2*r)); return True
    def pill(s,x,y,w,h,r,c):
        p=make('GdipCreatePath',0)
        for a,(i,j) in enumerate(((x,y),(x+w-2*r,y),(x+w-2*r,y+h-2*r),(x,y+h-2*r))): G.GdipAddPathArc(p,f(i),f(j),f(2*r),f(2*r),f(180+90*a),f(90))
        G.GdipClosePathFigure(p); s.fill(c,255,lambda b:G.GdipFillPath(s.g,b,p)); G.GdipDeletePath(p)
    def poly(s,c,*at): s.fill(c,255,lambda b:G.GdipFillPolygon(s.g,b,(f*(2*len(at)))(*(v for p in at for v in p)),len(at),0))
    def png(s):
        """The picture as a file, with what is see-through."""
        G.GdipFlush(s.g,1); b=s.raw.raw; o=bytearray(b); o[0::4],o[2::4]=b[2::4],b[0::4]; part=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
        return b'\x89PNG\r\n\x1a\n'+part(b'IHDR',struct.pack('>IIBBBBB',s.w,s.h,8,6,0,0,0))+part(b'IDAT',zlib.compress(b''.join(b'\0'+o[y*s.w*4:(y+1)*s.w*4] for y in range(s.h)),9))+part(b'IEND',b'')
    def flat(s): G.GdipFlush(s.g,1); b=s.raw.raw; return b''.join(b[y*s.w*4:(y+1)*s.w*4] for y in reversed(range(s.h))) # rows from the bottom up, as an icon file wants them
    def photo(s):
        G.GdipFlush(s.g,1); b=s.raw.raw; o=bytearray(s.w*s.h*3); o[0::3],o[1::3],o[2::3]=b[2::4],b[1::4],b[0::4]; return tk.PhotoImage(data=b'P6 %d %d 255 '%(s.w,s.h)+bytes(o))
def icon(n):
    """The app's icon, n pixels wide: a dagger made of a passive tree."""
    p=Paint(n,n); k=n/64; e=max(1,1.6*k); p.pill(0,0,n,n,14*k,'#4a5266'); p.pill(e,e,n-2*e,n-2*e,14*k-e,'#1b1f2a'); at=lambda *q:[(x*k,y*k) for x,y in q]
    for i in range(24): p.disc(32*k,28*k,(27-i)*k,'#ecc56c',4)
    p.poly('#c3ccdf',*at((32,4),(41,16),(39,42),(32,42))); p.poly('#f7f9ff',*at((32,4),(23,16),(25,42),(32,42))); l,m,r,low=at((12,43),(32,43),(52,43),(32,57))
    for a,b in((l,r),(m,low)): p.line(a,b,'#ecc56c',max(2,5*k))
    for q,s in((l,6.5),(r,6.5),(low,5),(m,7)): p.disc(*q,s*k,'#ecc56c')
    p.disc(*m,3.2*k,'#1b1f2a'); return p
PILL={}
def pill(w,h,c,under,cap=None):
    """A button's background. cap: how wide the darker part on the left is, where the key goes."""
    k=w,h,c,under,cap
    if k not in PILL:
        p=Paint(w,h,under); p.pill(0,0,w-1,h-1,7,c)
        if cap: p.pill(3,3,cap,h-7,5,under)
        PILL[k]=p.photo()
    return PILL[k]
def bend(a,b,turn,radius):
    """The curve between two nodes as (middle, start, sweep) in degrees, or None if they are too far apart for it. Same sums as in Path of Building."""
    dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy)
    if not 0<d<2*radius: return None
    q=math.sqrt(radius*radius-d*d/4)*(1 if turn>0 else -1); m=a[0]+dx/2+q*dy/d,a[1]+dy/2-q*dx/d; i,j=(math.degrees(math.atan2(p[1]-m[1],p[0]-m[0])) for p in(a,b)); return m,i,(j-i+180)%360-180
def roads(T,P):
    """Every line of the tree as (from, to, curve or None). Pictures without a passive behind them have no line."""
    N,R=T['nodes'],T['constants']['orbitRadii']; o=[]
    for i in P:
        n=N[str(i)]
        for c in n.get('connections',[]):
            j=c['id']; m=N.get(str(j),{})
            if j not in P or j==i or n.get('isOnlyImage') or m.get('isOnlyImage'): continue
            t,same=c.get('orbit',0),n['group']==m['group'] and n['orbit']==m['orbit']; g=T['groups'][n['group']-1]; b=None
            if t and abs(t)<len(R): r=R[abs(t)]; b=bend(P[i],P[j],t,r)
            elif not t and same and n['orbit']: r=R[n['orbit']]; x,y=(math.degrees(math.atan2(P[k][1]-g['y'],P[k][0]-g['x'])) for k in(i,j)); b=((g['x'],g['y']),x,(y-x+180)%360-180)
            o.append((i,j,b and (*b,r)))
    return o
if __name__=='__main__':
    m,a,s=bend((0,10),(10,0),1,10); assert abs(abs(s)-90)<1e-6 and abs(math.dist(m,(0,10))-10)<1e-6; assert bend((0,0),(30,0),1,10) is None
    p=Paint(40,20,'#101010'); p.disc(20,10,8,'#ff0000'); at=(10*40+20)*4; assert p.raw.raw[at:at+3]==b'\0\0\xff' and p.raw.raw[:3]==b'\x10\x10\x10'; assert not PLACE or p.pic(20,10,8,next(iter(PLACE))); r=tk.Tk(); r.withdraw(); assert p.photo().width()==40 and tk.PhotoImage(data=icon(16).png()).height()==16 and pill(60,28,'#223344','#101010',18).height()==28; r.destroy(); 
    from trees import layout,tree
    T=tree('Shadow'); P,E=layout(T); L=roads(T,P); assert len(L)>3000 and sum(bool(b) for _,_,b in L)>800
    for i,j,b in L: # a curve starts and ends on its two nodes
        if b: m,a,s,q=b; assert all(math.dist((m[0]+q*math.cos(math.radians(d)),m[1]+q*math.sin(math.radians(d))),P[k])<1 for k,d in((i,a),(j,a+s))),(i,j,b)
    assert not PLACE or all(T['nodes'][str(i)].get('icon') in PLACE for e in L for i in e[:2]); print('ok, %d pictures, %d lines'%(len(PLACE),len(L)))
