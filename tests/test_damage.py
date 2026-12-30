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
b=bytearray(W*H*3)
for y in range(26,30):
    for i in range(16,16+365): b[(y*W+i)*3:(y*W+i)*3+3]=bytes((136,30,39))
assert abs(life(bytes(b))-.5)<.01 and life(bytes(W*H*3)) is None
print("damage ok")
