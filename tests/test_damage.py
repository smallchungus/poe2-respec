# Checks the damage reader on sixteen pictures of the game's counter that it did not learn from, the hardest ones included. Run: python tests/test_damage.py
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/respec',ROOT+'/tools']
import subprocess
from damage import *
p=subprocess.run(["ffmpeg","-v","error","-i",os.path.join(os.path.dirname(os.path.abspath(__file__)),"damage.png"),"-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout
seen="1421 5273 7804 16614 32454 32454 32454 33167 33470 33470 34609 9023 9598 22107 31848 51273".split() # read by eye
for i,v in enumerate(seen):
    a=i%4*N; b=i//4*20; n,sure=number([p[(b+y)*4*N+a:(b+y)*4*N+a+N] for y in range(Y0,Y1)]); assert n==int(v),(v,n,sure)
assert number([bytes(N)]*(Y1-Y0))==(None,0)
# a burn of 5 in every picture, a hit of 300, one misread picture and a stretch without its first digit, a critical hit of 900, and the counter starting again at 40
r=[[i/FPS,1000+5*i+300*(i>=20)+900*(i>=40),.9,i>=40] for i in range(60)]; r[30][1]=77; r[45:58]=[[t,v%1000,q,c] for t,v,q,c in r[45:58]]; r+=[[3+i/FPS,40,.9,False] for i in range(30)]
s=steps(r); assert [(d-o,c) for _,d,c,o in s if d>o]==[(995,False),(300,False),(900,True),(35,False)],s
x=report(r,[(0,1),(3,.5)]); assert x["damage"]==1000+59*5+300+900+40 and x["life"]==round(x["damage"]/.5) and len(x["hits"])==4,x
# two misread pictures close together that are far too high, and one that is too low right after the number was gone for a while. This made hits of 99,994 and 81,609 out of nothing
r=[[i/FPS,62000+100*i,.9,False] for i in range(40)]; r[20][1]+=100000; r[24][1]+=100000; r+=[[3+i/FPS,621 if i==0 else 66000,.9,False] for i in range(20)]
assert max(d for _,d,_,_ in steps(r)[1:])<2200 and report(r,[])["damage"]==66000
# the icons below the bar, painted from what the reader knows: three of them, then two, which stand half a place further
def paint(f,at,name,text):
    look=[ord(x)*2-190 for x in ICONS[name]]
    for j in range(4):
        for i in range(6):
            for y in range(5):
                for x in range(5): o=((91+5*j+y)*W+at+8+5*i+x)*3; f[o:o+3]=bytes(look[(j*6+i)*3:(j*6+i)*3+3])
    a=at+12
    for c in text:
        w,v=len(DIGITS[c])//(Y1-Y0),DIGITS[c]
        for y in range(Y1-Y0):
            for x in range(w): f[((120+y)*W+a+x)*3+1]=(ord(v[y*w+x])-97)*10
        a+=w-1
f=bytearray(W*H*3); paint(f,309,"Poison","2"); paint(f,356,"Necrotic Poison","24"); paint(f,403,"Impale","20"); assert icons(f)=={"Poison":2,"Necrotic Poison":24,"Impale":20},icons(f)
f=bytearray(W*H*3); paint(f,333,"Withered","50"); paint(f,380,"Festering Wound","8"); assert icons(f)=={"Withered":50,"Festering Wound":8},icons(f)
assert icons(bytes(W*H*3))=={}
# 10 Poisons that do 30 in every picture do 90 a second each
s=steps([[i/FPS,1000+30*i,.9,False] for i in range(90)]); assert each(s,[(i/5,{"Poison":2,"Necrotic Poison":8}) for i in range(15)])==90
b=bytearray(W*H*3)
for y in range(26,30):
    for i in range(16,16+365): b[(y*W+i)*3:(y*W+i)*3+3]=bytes((136,30,39))
assert abs(life(bytes(b))-.5)<.01 and life(bytes(W*H*3)) is None
# the math for what was pressed: a stab alone poisons, and with Viper's Bite after it that Poison turns Necrotic
import shutil,tempfile; D=tempfile.mkdtemp(); shutil.copy(ROOT+"/tests/build.xml",D+"/input.xml"); one,two=(expected(D,c) for c in("Viper Strike","Viper Strike, Viper's Bite")); shutil.rmtree(D); assert 0<one<two,(one,two)
print("damage ok",flush=True); os._exit(0)
