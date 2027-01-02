"""python tests/test_app.py PLANFOLDER : opens the window off screen on a finished plan and clicks everything in it. With --press it also makes two real plans."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/respec',ROOT+'/tools']
import json,shutil,tempfile,time,tkinter as tk
import app
src=os.path.abspath(sys.argv[1]); D=app.DATA=tempfile.mkdtemp(); O=D+'/20260101-000000'; shutil.copytree(src,O); [shutil.copy(os.path.join(os.path.dirname(src),f),D) for f in os.listdir(os.path.dirname(src)) if f.endswith('.json')]
p=json.load(open(O+'/plan.json',encoding='utf8')); first=dict(out=O,want=['Shroud'],**{k:p['press'][n] for k,n in(('combo','boss'),('clear','pack'))}); json.dump(first,open(D+'/state.json','w'))
r=tk.Tk(); OFF=app.ctypes.windll.user32.GetSystemMetrics(76)+app.ctypes.windll.user32.GetSystemMetrics(78)+200; r.geometry('+%d+40'%OFF); broken=[]; r.report_callback_exception=lambda t,e,b:broken.append(e); a=app.App(r); time.sleep(.1); r.update()
def every(w): return [y for x in w.winfo_children() for y in [x]+every(x)]
def words(): return [x.cget('text') for x in every(r) if isinstance(x,tk.Label) and x.winfo_ismapped()]
def click(t): r.update(); next(x for x in every(r) if isinstance(x,tk.Label) and x.cget('text')==t and str(x.cget('cursor'))=='hand2').event_generate('<Button-1>'); r.update(); assert not broken,(t,broken)
def run(n):
    t=time.time()
    while a.proc: assert time.time()-t<n,'nothing happened for %d seconds'%n; r.update(); time.sleep(.02)
    assert not broken,broken
assert 'level %d'%p['level'] in words()[0] and 'Open the overlay' in words() and 'Update my plan' in words() and 'Paste a build link or code' in words(),words()
# nothing here touches the real browser, clipboard, Documents folder or overlay, and no calculator runs
pages,opened,over,ran=[],[],[],[]; page,app.page=app.page,pages.append; Overlay=app.Overlay; app.os.startfile=opened.append; r.clipboard_get=lambda **k:'https://pobb.in/abc'; app.documents=lambda:D+'/docs'; app.Overlay=lambda *k:over.append(k); real=app.subprocess.Popen; connect=app.connect.client,app.connect.saved; app.connect.client=app.connect.saved=lambda:'x'
class Fake:
    pid,code,why,part=0,0,b'',False
    def __init__(s,k,stderr=None,**x): ran.append(k); s.t=time.time(); s.out=next(x[6:] for x in k if x.startswith('--out=')); s.err=stderr; Fake.code or shutil.copytree(src,s.out,dirs_exist_ok=True); f=s.out+'/plan.json'; Fake.code or json.dump(dict(p,done=False),open(f,'w',encoding='utf8')) # one that is done would count as finished before the program ends
    def poll(s):
        if Fake.part or time.time()-s.t<.3: return None
        s.err.write(Fake.why); s.err.close(); s.returncode=Fake.code; return Fake.code
app.subprocess.Popen=Fake
start=dict(w=.5,refund=10,points=None,auto=True,free=False,note=('','#000000'),proc=None); n=0
for k in(dict(open=False),dict(open=True),dict(open=True,auto=False),dict(open=True,points=0)):
    i=0
    while True:
        vars(a).update(start,out=O,**{x:v for x,v in k.items()}); a.ready(); a.src.set(''); a.show(); r.deiconify(); r.update(); b=[x for x in every(r) if str(x.cget('cursor'))=='hand2']
        if i>=len(b): break
        look=lambda:(a.w,a.refund,a.points,a.auto,a.free,a.open,a.src.get(),a.note,len(pages),len(opened),len(over),len(ran)); was=look(); t=b[i].cget('text'); b[i].event_generate('<Enter>'); b[i].event_generate('<Button-1>'); r.update(); run(20)
        assert not broken,(k,t,broken); assert look()!=was or t in('Both','Find it for me','I type it','Keep') or t=='\u2212' and a.points is None,(k,t,'does nothing'); i+=1; n+=1
assert pages==[O+'/plan.html']*4 and set(opened)=={O} and len(over)==4,(pages,opened,len(over)); print('%d buttons work'%n)
# what a click starts: the same character again, a new build, and a combo you typed
def begin(**k): vars(a).update(start,out=O,**k); a.ready(); a.src.set(k.pop('text','')); a.show(); a.start(); run(20); return ran[-1]
k=begin(); assert {'--auto','--fresh','--last='+O,'--quest=%d'%p['ask']['quest'],'--want=Shroud','--points=0'}<=set(k) and k[3].endswith('/input.json') and a.note[0]=='Your new plan is ready.' and a.out!=O and json.load(open(D+'/state.json'))['out']==a.out,k
a.src.set('pobb.in/abc'); vars(a).update(start,points=3); a.start(); run(20); k=ran[-1]; assert '--points=3' in k and not any(x.startswith(('--last','--quest','--fresh')) for x in k) and open(k[3]).read()=='https://pobb.in/abc' and a.src.get()=='',k
vars(a).update(start,auto=False,free=True); a.combo.set('Stab x4, Dodge 2s'); a.src.set(ROOT+'/tests/build.xml'); a.start(); run(20); k=ran[-1]; assert {'--free','--combo=Stab x4, Dodge 2s'}<=set(k) and '--auto' not in k and k[3].endswith('/input.xml'),k
Fake.code,Fake.why=1,b'Traceback\nCould not read that build.'; was=a.out; a.src.set('nonsense'); a.start(); run(20); assert a.note[0]=='That did not work. Could not read that build.' and a.out==was and a.src.get()=='nonsense',a.note
a.out=O; a.ready(); a.src.set(''); a.show(); click('Add to Build Planner'); assert 'not found' in a.note[0],a.note; os.makedirs(D+'/docs/My Games/Path of Exile 2'); click('Add to Build Planner'); click('Add to Build Planner'); assert sorted(os.listdir(D+'/docs/My Games/Path of Exile 2/BuildPlanner'))==['Respec 1.build','Respec 2.build'] and a.note[0].startswith('Added as'),(os.listdir(D+'/docs/My Games/Path of Exile 2/BuildPlanner'),a.note)
# while a plan is still growing, its numbers are there already, and the overlay takes it over
Fake.code,Fake.why,Fake.part,over[:]=0,b'',True,[]; app.Overlay=lambda *k:over.append(k) or type('O',(),{})(); a.out=O; a.ready(); a.plan['level']=1; a.src.set('pobb.in/abc'); a.start(); t=time.time()
while time.time()-t<1: r.update(); time.sleep(.02)
assert 'level %d'%p['level'] in words()[0] and any(x.endswith(' s') and '...' in x for x in words()),words(); job=a.proc; click('Open the overlay'); assert a.proc is None and len(over)==1 and over[0][1]!=O and not broken; Fake.part=False; a.back(); r.update()
# any size: the buttons go along, what does not fit scrolls, and it is that size again the next time
def wide(): r.update(); return next(x for x in every(r) if isinstance(x,tk.Label) and x.cget('text')=='Open the overlay').winfo_width()
a.open=True; a.show(); [r.update() for _ in range(3)]; assert a.port.yview()==(0,1) or r.winfo_height()>=r.winfo_screenheight()-121,(a.port.yview(),r.winfo_height())
for w,h,b in((800,400,744),(420,300,372),(1500,900,744),(480,640,432)): r.geometry('%dx%d'%(w,h)); [r.update() for _ in range(4)]; assert wide()==b and (r.winfo_width(),r.winfo_height())==(w,h) and (h>600 or a.port.yview()[1]<1),(w,h,wide(),a.port.yview())
a.shape(); assert json.load(open(D+'/state.json'))['win']=='480x640'; assert not broken,broken
# it goes back to the overlay by itself if that is what was open the last time
for st,n in((dict(over=True),1),(dict(x=9),1),(dict(over=False,x=9),0),({},0)): over[:]=[]; a.state=dict(first,**st); a.last(); a.again(); assert len(over)==n,(st,over); n and (a.back(),) and json.load(open(D+'/state.json'))['over'] is False or n==0 or sys.exit('it would open again')
# a first start, without any plan
a.plan=None; a.open=False; a.note=('',''); a.src.set(''); a.show(); r.update(); assert words()==['Your build','From pobb.in, poe.ninja, or Path of Building.','','Paste a build link or code','Paste','Make a plan','Options'],words(); click('Make a plan'); assert a.note[0]=='Paste a build first.'; click('Paste'); assert a.src.get()=='https://pobb.in/abc'
app.subprocess.Popen=real; app.connect.client,app.connect.saved=connect
if '--press' in sys.argv: # a build with a typed combo, and your own once more, where the real overlay takes over as soon as there is something to see
    app.connect.client=lambda:None; app.Overlay=Overlay; vars(a).update(start,out=O,auto=False); a.ready(); a.combo.set('Fire Trap, Dagger Stab x4'); a.clear.set(''); a.src.set(ROOT+'/tests/build.xml'); t=time.time(); a.start(); run(200); assert a.note[0]=='Your new plan is ready.',a.note; print('new build: %.0f s, %s'%(time.time()-t,words()[1:4]))
    json.dump(dict(first,x=OFF,y=40,want=json.load(open(O+'/road.json',encoding='utf8'))['want']),open(D+'/state.json','w')); a.state=json.load(open(D+'/state.json')); a.last(); vars(a).update(start); a.src.set(''); a.show(); t=time.time(); a.start(); old=a.old
    while not a.seen or a.plan is None or not os.path.isfile(a.out+'/plan.json') or not json.load(open(a.out+'/plan.json',encoding='utf8')).get('steps'): assert time.time()-t<150 and a.proc,a.note; r.update(); time.sleep(.05)
    [(r.update(),time.sleep(.05)) for _ in range(12)]; print('my build again: %.0f s, %s'%(time.time()-t,words()[1:5])); real=app.Overlay; got=[]; app.Overlay=lambda *k:got.append(real(*k)) or got[0]; new=a.out; a.play(); o=got[0]; assert o.job and o.steps and a.proc is None
    while o.job: assert time.time()-t<300; r.update(); time.sleep(.05)
    assert not o.note and o.coach.get('gear') and json.load(open(D+'/state.json'))['out']==new!=old and not broken,(o.note,broken); print('all of it in the overlay: %.0f s'%(time.time()-t)); o.close(); r.update(); assert a.out==new and a.plan['level']==p['level']
r.destroy(); shutil.rmtree(D,ignore_errors=True); print('ok')
