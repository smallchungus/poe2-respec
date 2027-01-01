"""Reads the damage number that the game shows above a boss's life bar out of a recording: every hit, critical or not. And the numbers on the icons below the bar: how many Poisons and Impales the boss has.

  python tools/damage.py recording.mp4 [--from 1:43:20 --to 1:46:20] [--out hits.json] [--pressed "Viper Strike, Viper's Bite" --pressed ...]

Without times it looks for the boss fights itself. With --pressed, once for each fight and in the same order, it says what the math gives for those presses, with the character from the last plan before the recording. Needs ffmpeg. This is the only check of the combo math that does not come from the same reading of the game's texts."""
import argparse,ctypes,glob,json,os,re,subprocess,sys
from datetime import datetime
from multiprocessing import Pool
from operator import mul
W,H,FPS=760,140,30 # the cut out of a picture 1080 high: the life bar, with the number above its right end and the icons below
X,Y0,Y1,N=646,2,16,100 # where the number stands in it
# one letter per pixel, from a (dark) to z, 14 rows each. Learned from numbers read by eye
DIGITS={
  ',':'efeedbdefchcdefhcddehcddadcddeedddfgdddffbcbcbarabckzocbaykbctrabjaafi',
  '0':'edeeddeeedddcaaaaadeccamvwvmaddamyomxykbfaxqaakzsafkzkacawwcgozabeaswdgnzmadaswdfbzqacawrcbawxaamyacfbaxxtxmaeecbammaaccbbcbaabccfhiiiiiiiih',
  '1':'eeeeeeecaaaceanvoaftvzsafaaztafeazsaeeazsafdazsaedazsadeazsaedazsafeaaacccccccjjjjjj',
  '2':'edeffeefdbaaaacddaswwsaccoxamzsacakaawwabcbaaxracedaoyabcdbaxpaedcauqacecauqaaaagrzzzzykdaaaaaaaccccccccijjjjjjj',
  '3':'cccdecccbbaaaabcdatwwsacaqxamzqabakaazsacbaarxabfdcqzrabeccamzuacccdawwaaccbaxwacaaaqzoabpswwoaccankaabbjgaahjjj',
  '4':'ddccccccccdccaaabcacdbauuabfbcaszuafkbakxxtablaawoxtaelaovaxtaflaxnaxtaeoozttyxtnfotttyxsdeaaaaxtafecccaxxacbbcbammabhiijgaagi',
  '5':'ddeedddbaaaaabaswwwtaawssrkaazaaaacaztpaadanqxxkacaakzuaddcawwadecaxuaaaaqzmaksuxoabanmaabcgaahjjj',
  '6':'ccaaaaabccaauzxvabbaxuaammbaqyaaaaadavwankabcaywuuzuadazsaaszmcazuaakzocawwaaazmaaqzkaqxabbauxtxmaecbakmaabdbcbaabcbgjjjjjjjjg',
  '7':'eddeeeedcaaaaaabcqvtttsacauwwxuddbaaayoadddarxabddcawqacddamyabcceausadbabazabdbfatvaddhfaymadccbamabbbjhgbgjjje',
  '8':'daaaaabdbauxxuabauuaawraawvaawqaaszumwabbatzyaacaawryymaawpamywaazaaaszaayqaavwaaqxuwwabbaankaadbbbaabccjjjjjjjj',
  '9':'dddddcdddccaaaabdcbapwwsabbapwamzrafaxqaauxabazoaaszacaztaaoznaawypntzkaaarsqszaccbaaauvadaaaamzoabavtuyracgaaorkabbbjgaaahjjh'}
# the icons below the life bar, as 6 by 4 spots of red, green and blue. Learned from a recording, and named after the game's own pictures. Withered is in percent
ICONS={
  'Poison':'ceaprdoselrdfgbbcaehbxygvyijodrsdikbioctxjhkcmpexzhgjaimcosgehbfibkocgkb',
  'Necrotic Poison':'noeklbhiaghaopfrrgsthvwhssetufstgtufjkayzgkkfggetujpqepqestfccbbaapqjmne',
  'Impale':'baaebbiddjcblbbeaajddpjimhhvjjseelbbiddmihlggvposkjmddkgfznmwpphdclcckbb',
  'Withered':'baceajganhanfalcagfajkatiarkburczjaqgamkauhanlbtsbzravhamkascahlcopbwmbq',
  'Festering Wound':'aaadaagbbgebeaacaadcbtgcvidsnfpebnecgcbvicwqfomhvkdspfhcbufczrhfhesqhtgc'}
def norm(v):
    m=sum(v)/len(v); v=[x-m for x in v]; s=sum(map(mul,v,v))**.5 or 1; return [x/s for x in v]
SHAPES={c:(len(v)//(Y1-Y0),norm([ord(x) for x in v])) for c,v in DIGITS.items()}
LOOKS={n:norm([ord(x) for x in v]) for n,v in ICONS.items()}
def icons(f):
    """What the boss has on it, like {'Poison': 2, 'Impale': 20}. The icons stand 47 pixels apart around the middle, so an even and an odd number of them stand in different places."""
    out={}
    for k in range(-14,16):
        x0=int(W/2+23.5*k)
        if not 0<=x0<=W-47: continue
        v=norm([sum(f[(y*W+x)*3+c] for y in range(91+5*j,96+5*j) for x in range(x0+8+5*i,x0+13+5*i)) for j in range(4) for i in range(6) for c in range(3)])
        for n,look in LOOKS.items():
            if sum(map(mul,v,look))>.93: # the wrong one never gets more than .84
                c=count([f[(y*W+x0)*3+1:(y*W+x0+47)*3+1:3] for y in range(120,120+Y1-Y0)])
                if c is not None: out[n]=c
    return out
def count(rows):
    """The number below an icon. It has the same letters as the big one, but stands in the middle."""
    seen=[]
    for c,(w,v) in SHAPES.items():
        if c!=",": seen+=[(sum(map(mul,v,norm([x for y in rows for x in y[a:a+w]]))),a,w,c) for a in range(5,42-w)]
    t=[]
    for q,a,w,c in sorted(seen,reverse=True):
        if q<.75: break
        if all(a+w-2<=b or b+u-2<=a for b,u,_ in t): t.append((a,w,c))
    t.sort(); n=""
    for i,(a,w,c) in enumerate(t):
        if i and a>t[i-1][0]+t[i-1][1]+1: break # the percent sign
        n+=c
    return int(n) if n else None
def number(rows):
    """The number at the right end of these rows of brightness, and how sure it is from 0 to 1. (None,0) without one."""
    seen={}
    def like(c,a):
        if (c,a) not in seen: w,v=SHAPES[c]; seen[c,a]=sum(map(mul,v,norm([x for y in rows for x in y[a:a+w]])))
        return seen[c,a]
    beam=[(0,0,N-3,"")]; best=None
    for k in range(9):
        new=[]
        for s,n,x,t in beam:
            for c,(w,_) in SHAPES.items():
                if (c==",")!=(k%4==3): continue
                for a in range(max(0,x-w-(4 if k else 3)),x-w+2):
                    q=like(c,a)
                    if q>.4: new.append((s+q,n+1,a+1,c+t))
        beam=sorted(new,key=lambda z:-z[0])[:8]
        for z in beam:
            # a number cut short looks as good as the whole one, so every character more counts
            if z[3][0]!="," and (z[3][0]!="0" or z[3]=="0") and (not best or z[0]-.6*z[1]>best[0]-.6*best[1]): best=z
        if not beam: break
    return (int(best[3].replace(",","")),best[0]/best[1]) if best and best[0]/best[1]>.75 else (None,0)
def life(f):
    """How full the life bar is, from 0 to 1. None without a boss."""
    def red(x):
        r,g,b=(sum(f[(y*W+x)*3+c] for y in range(26,30)) for c in range(3)); return r>220 and r>2.5*g and r>2*b
    row=[red(x) for x in range(18,745)]
    if sum(row[:20])<18: return None
    e=max(i for i,v in enumerate(row) if v)+1; return (e+3)/730 if sum(row[:e])>.95*e else None
def look(f):
    # yellow means that the last hit was critical
    rows=[f[(y*W+X)*3:(y*W+X+N)*3] for y in range(Y0,Y1)]; v,sure=number([r[1::3] for r in rows]); yellow=False
    if v is not None: top=sorted(((r[i+1],r[i],r[i+2]) for r in rows for i in range(180,291,3)),reverse=True)[:25]; yellow=sum(b for _,_,b in top)<.8*sum(r for _,r,_ in top)
    return v,sure,yellow
def both(x): return look(x[1]),icons(x[1]) if x[0]%6==0 else None
def frames(video,start,length,fps=FPS,extra=()):
    cmd=["ffmpeg","-v","error","-threads","4","-ss","%.3f"%start,*extra,"-i",video]+(["-t","%.3f"%length] if length else [])+["-an","-vf",("fps=%s,"%fps if fps else "")+"scale=-2:1080,crop=%d:%d:iw/2-380:0"%(W,H),"-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-"]
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE)
    while True:
        d=p.stdout.read(W*H*3)
        if len(d)<W*H*3: break
        yield d
    if p.wait(): raise SystemExit("ffmpeg could not read "+video)
def read(video,start,end,pool):
    """[time, number, how sure, yellow] for every picture that shows a number, the life bar once a second, and [time, icons] five times a second."""
    out,bar,on=[],[],[]
    def feed():
        for i,f in enumerate(frames(video,start,end-start)):
            if i%FPS==0: bar.append((round(start+i/FPS,2),life(f)))
            yield i,f
    for i,((v,sure,y),c) in enumerate(pool.imap(both,feed(),30)):
        if v is not None: out.append((round(start+i/FPS,3),v,round(sure,3),y))
        if c is not None: on.append((round(start+i/FPS,3),c))
    return out,bar,on
def clean(r):
    """Drops misreadings. The number only grows until it fades away, so one that falls while it is on screen was read wrong, like 896 for 7,896 on a bright background. So was one that most of the next ones are below, like 162,573 for 62,573."""
    out=[]
    for i,x in enumerate(r):
        last=out[-1][1] if out else 0; later=sorted(y[1] for y in r[i+1:i+6]); usual=later[len(later)//2] if later else x[1]
        if x[1]>usual>=last or x[1]<last and (usual>=last or x[0]-r[i-1][0]<.5 and x[0]-out[-1][0]<5): continue
        out.append(x)
    return out
def steps(r):
    """[time, damage, critical, what of it is burn or poison]. Burns and poison come in every picture, so the usual step around a hit is theirs."""
    r=clean(r); s=[]
    for a,b in zip([(r[0][0]-1/FPS,0,1,False)]+r,r): on=b[1]>=a[1] and b[0]-a[0]<8; s.append([b[0],b[1]-a[1] if on else b[1],b[3],round((b[0]-a[0])*FPS) if on else 1])
    d=[x[1]/max(1,x[3]) for x in s]
    for i,x in enumerate(s): near=sorted(d[max(0,i-7):i+8]); dot=near[len(near)//2]*max(1,x[3]); x[3]=x[1] if x[1]-dot<max(20,dot) else min(dot,x[1])
    return [x for x in s if x[1]>0]
def each(s,on):
    """What one Poison does in a second: the usual step between two pictures, for as many Poisons as the icons show. A burn is in it too, if there is one. None with less than 10 readings."""
    out=[]
    for t,c in on:
        n=c.get("Poison",0)+c.get("Necrotic Poison",0); near=sorted(x[1] for x in s if abs(x[0]-t)<.2)
        if n and len(near)>7: out.append(near[len(near)//2]*FPS/n)
    return round(sorted(out)[len(out)//2]) if len(out)>9 else None
def report(r,bar,on=()):
    s=steps(r); a,b=s[0][0],s[-1][0]; total=sum(x[1] for x in s); quiet=sum(max(0,y[0]-x[0]-3) for x,y in zip(s,s[1:])); hits=[x for x in s if x[1]>x[3]]
    best=max(sum(x[1] for x in s if t<=x[0]<t+10) for t in {int(x[0]) for x in s})/min(10,max(b-a,1)); seen=[v for _,v in bar if v]
    return dict(start=a,end=b,damage=total,persec=round(total/max(b-a,1)),hitting=round(total/max(b-a-quiet,1)),best10=round(best),dots=round(sum(x[3] for x in s)/total,2),life=round(total/(seen[0]-seen[-1])) if seen and seen[0]-seen[-1]>.2 else None,
        most={n:max(c.get(n,0) for _,c in on) for n in ICONS if any(n in c for _,c in on)},poison=each(s,on),icons=on,
        hits=[dict(at=round(x[0],2),damage=round(x[1]-x[3]),crit=x[2]) for x in hits])
def fights(video):
    """[start, end] of every stretch with a boss's life bar. Only looks at whole pictures, every few seconds, so hours take seconds."""
    out=[]
    for i,f in enumerate(frames(video,0,None,.5,("-discard","nokey","-skip_frame","nokey"))):
        v=life(f)
        if v is not None:
            # a bar that fills up again is the next try
            if out and 2*i-out[-1][1]<=20 and v<out[-1][2]+.3: out[-1][1:]=2*i,v
            else: out.append([2*i,2*i,v])
    return [(max(0,a-6),min(b+6,(out[i+1:] or [[9e9]])[0][0]-2)) for i,(a,b,_) in enumerate(out) if b-a>=8]
def plan(video):
    """The newest plan made before this recording: its folder, and what it says you deal to a boss. None, None without one."""
    t=subprocess.run(["ffprobe","-v","error","-show_entries","format_tags=creation_time","-of","csv=p=0",video],capture_output=True,text=True).stdout.strip()
    try: day=datetime.fromisoformat(t[:19]+"+00:00").astimezone().strftime("%Y%m%d-%H%M%S")
    except ValueError: return None,None
    for f in sorted((f for f in glob.glob(os.environ.get("LOCALAPPDATA","")+"/PoE2Respec/2*/plan.json") if os.path.basename(os.path.dirname(f))<day),reverse=True):
        w=json.load(open(f,encoding="utf8")).get("worth"); return os.path.dirname(f),w and w[0]
    return None,None
def expected(folder,combo):
    """Damage a second on a boss by the math, for the character as it was: these presses, over and over, for a fight of 10 seconds."""
    sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/respec"); from calc import lua
    f=next(f for f in(folder+"/"+n for n in("input.json","input.xml")) if os.path.isfile(f)); return float(re.search(r"SCORE [^|]*\|([^|]*)",lua("rescore.lua",IN=f,COMBO=combo))[1])
def clock(t): return "%d:%02d:%02d"%(t//3600,t//60%60,t%60)
def seconds(t):
    n=0
    for x in t.split(":"): n=n*60+float(x)
    return n
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("video"); p.add_argument("--from",dest="start",type=seconds); p.add_argument("--to",dest="end",type=seconds); p.add_argument("--out"); p.add_argument("--pressed",action="append",default=[]); q=p.parse_args()
    if (q.start is None)!=(q.end is None): p.error("give both --from and --to, or neither")
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x40) # you may be playing meanwhile, so every other program goes first
    todo=[(q.start,q.end)] if q.end else fights(q.video); print("%d boss fights"%len(todo)); folder,say=plan(q.video); done=[]
    with Pool(max(1,min(6,(os.cpu_count() or 2)//2))) as pool:
        for i,(a,b) in enumerate(todo):
            r,bar,on=read(q.video,a,b,pool)
            if len(r)<FPS: print("\n%s: no damage number to read"%clock(a)); continue
            x=report(r,bar,on); done.append(x); top=sorted(x["hits"],key=lambda h:-h["damage"])[:5]
            print("\n%s to %s: %s damage"%(clock(x["start"]),clock(x["end"]),format(x["damage"],",")))
            print("  %s a second, %s while you were hitting, %s in your best 10 seconds"%tuple(format(x[k],",") for k in ("persec","hitting","best10"))+(". The plan from that day says %s"%format(round(say),",") if say else ""))
            if folder and i<len(q.pressed): m=expected(folder,q.pressed[i]); print("  the math says %s a second for %s. Your best 10 seconds were %d%% of that"%(format(round(m),","),q.pressed[i],100*x["best10"]/m))
            print("  burns and poison: %d%%"%(100*x["dots"])+(", about %s a second for each Poison"%format(x["poison"],",") if x["poison"] else ""))
            if x["most"]: print("  most at once: "+", ".join("%s %d%s"%(n,v,"%" if n=="Withered" else "") for n,v in x["most"].items()))
            print("  biggest hits: "+", ".join("%s%s at %s"%(format(h["damage"],",")," critical" if h["crit"] else "",clock(h["at"])) for h in top),flush=True)
    if q.out: json.dump(done,open(q.out,"w"))
