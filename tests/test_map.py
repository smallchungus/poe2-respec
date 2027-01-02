"""python tests/test_map.py PLANFOLDER : drags, zooms and clicks the passive tree in the overlay, off screen, and checks that nothing moves from step to step."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/respec']
import ctypes,json,shutil,tempfile,time,tkinter as tk
import connect,overlay
connect.client=lambda:None # no login and no download in a test
O=tempfile.mkdtemp()+'/20260101-000000'; shutil.copytree(os.path.abspath(sys.argv[1]),O); overlay.MATH=json.load(open(O+'/road.json',encoding='utf8')).get('math') # a copy, and no new plan because the math changed
p=json.load(open(O+'/plan.json',encoding='utf8')); n=len(p['steps']); r=tk.Tk(); r.withdraw(); broken=[]; r.report_callback_exception=lambda t,e,b:broken.append(e); G=ctypes.windll.user32.GetSystemMetrics; st=dict(x=G(76)+G(78)+200,y=40,out=O,step=0); o=overlay.Overlay(r,O,st,lambda:None,lambda:None,'no game'); o.open('Tree'); assert n,'this plan has no steps'
def run(n,done):
    t=time.time()
    while not done(): assert time.time()-t<n and not broken,('nothing happened for %d seconds'%n,broken); r.update(); time.sleep(.02)
# the map. Nothing moves from step to step: not the buttons, not the picture, not the window
def places(): r.update(); return [(x.winfo_rootx(),x.winfo_rooty()) for x in o.view.winfo_children()[0].winfo_children()[:3]+[o.map]]+[o.w.winfo_width(),o.w.winfo_height()]
was=places(); [(o.go(1),r.update()) for _ in range(n)]; assert o.at==n and places()==was,(places(),was); every=[]
for _ in range(n): o.go(-1); every.append(places()); assert every[-1]==was,(o.at,every[-1],was)
def mouse(t,x,y,**k): o.map.event_generate(t,x=int(x),y=int(y),**k); r.update()
def click(x,y): mouse('<ButtonPress-1>',x,y); mouse('<ButtonRelease-1>',x,y)
for big in(False,True):
    o.resize(744 if big else 372,None); o.go(0); r.update(); a=list(o.mid); k=o.scale(); mouse('<ButtonPress-1>',150,200); mouse('<B1-Motion>',190,180); mouse('<ButtonRelease-1>',190,180); assert o.pick is None and [round((x-y)*k) for x,y in zip(a,o.mid)]==[40,-20],(a,o.mid)
    spot=lambda x,y:((x-o.width/2)/o.scale()+o.mid[0],(y-o.high/2)/o.scale()+o.mid[1]); a=spot(120,200); mouse('<MouseWheel>',120,200,delta=120); assert o.level==1 and max(abs(x-y) for x,y in zip(a,spot(120,200)))<1e-6; [mouse('<MouseWheel>',120,200,delta=-120) for _ in range(12)]; assert o.level==-6 and len(o.spots)>(1.2*few if big else 800),(len(o.spots),big and few); few=len(o.spots); o.level=0; o.go(0)
# a click says what a passive does, with the same numbers as the plan
k=next((k for k,(x,d) in enumerate(zip(p['steps'],p.get('each') or [])) if x[0]=='take' and x[3] in o.P and not o.T['nodes'][str(x[3])].get('isAttribute') and overlay.changes(d)),None)
if k is not None:
    o.go(k); r.update(); t=p['steps'][k][3]; x,y=next((x,y) for x,y,_,m in o.spots if m==t); mouse('<Motion>',x,y); assert o.over==t and o.map.find_withtag('card'); click(x,y); assert o.pick==t and o.gone==[t],(o.pick,o.gone); run(30,lambda:o.known); got={w.split()[0]:float(w.split()[1][:-1]) for w in next(iter(o.known.values()))}; say={w.split()[0].replace('Effective','Life'):v for w,_,v in overlay.changes(p['each'][k])}; assert say and all(abs(got[w]-v)<.15 for w,v in say.items()),(p['steps'][k],got,say); print('a click on %s: %s'%(p['steps'][k][1],got))
assert not broken,broken; o.close(); r.destroy(); print('ok')
