"""python tests/test_overlay.py PLANFOLDER : opens the overlay off screen on a finished plan, tries every tab and button, checks an item, and with --press presses Optimize too."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/respec',ROOT+'/tools']
import copy as cp,ctypes,json,os,shutil,sys,tempfile,time,tkinter as tk
import connect,overlay
connect.client=lambda:None # no login and no download in a test
src=os.path.abspath(sys.argv[1]); D=tempfile.mkdtemp(); O=D+'/20260101-000000'; shutil.copytree(src,O); [shutil.copy(os.path.join(os.path.dirname(src),f),D) for f in os.listdir(os.path.dirname(src)) if f.endswith('.json')]
r=tk.Tk(); r.withdraw(); broken=[]; r.report_callback_exception=lambda t,e,b:broken.append(e); back=[]; G=ctypes.windll.user32.GetSystemMetrics; st=dict(x=G(76)+G(78)+200,y=40,out=O,step=0); road=O+'/road.json'; overlay.MATH=json.load(open(road,encoding='utf8')).get('math') if os.path.isfile(road) else ''; o=overlay.Overlay(r,O,st,lambda:None,lambda:back.append(1),'no game'); seen=[]; browse=overlay.browse; overlay.browse=seen.append
def words(w): return [x.cget('text') for x in w.winfo_children() if isinstance(x,tk.Label)]+[t for x in w.winfo_children() for t in words(x)]
def run(n,done):
    t=time.time()
    while not done(): assert time.time()-t<n,'nothing happened for %d seconds'%n; r.update(); time.sleep(.02)
p=json.load(open(O+'/plan.json',encoding='utf8')); size=[]; run(60,lambda:o.item.cget('text').startswith('Hover')) # the item check is ready, so nothing below gets overwritten
for t in('Combo','Tree','Gems','Gear','Quests'): o.open(t); r.update(); size.append((o.w.winfo_width(),o.w.winfo_height())); assert o.tab==t and size[-1][1]<840,(t,size) # a quest reward where you stand is one more line
assert len({w for w,_ in size})==1,size # it does not change width when you switch
V=p['coach'].get('gear',{}).get('search') or []; got=[]; copy,o.copy=o.copy,got.append; o.open('Gear'); r.update() # not the real clipboard, somebody may be using it
for w,t in V: next(x for f in o.view.winfo_children() for x in f.winfo_children() if x.cget('text')==w).event_generate('<Button-1>'); r.update(); assert got[-1]==t and w+': copied' in words(o.view),(w,got)
o.copy=copy; was,o.worn=o.worn,[dict(inventoryId='Ring',name='Icefang Orbit',baseType='Iron Ring',rarity='Unique'),dict(inventoryId='Ring2',name='',baseType='Sapphire Ring',rarity='Magic')]; q=dict(name='Icefang Orbit',slot='Ring 2')
assert o.swap(q)==('Second Icefang Orbit','Instead of your Sapphire Ring.') and o.swap(dict(q,slot='Ring 1'))==('Icefang Orbit','Instead of your Icefang Orbit.') and o.swap(dict(q,name='Beetlebite',slot='Boots'))==('Beetlebite','Boots.'); o.worn=was
# every button and link there is, one at a time
def every(w): return [y for x in w.winfo_children() for y in [x]+every(x)]
def buttons(): return [x for x in every(o.body) if str(x.cget('cursor'))=='hand2' and x.winfo_manager()]
pages=[]; page,overlay.page=overlay.page,pages.append; o.copy=lambda t=None:got.append(t or o.word(o.at)); was=cp.deepcopy(st); n=0; late=next((k for k,x in enumerate(p['steps']) if len(x)>5),0)
for tab,at,k in[(t,0,{}) for t in('Combo','Tree','Gems','Gear','Quests')]+[('Combo',0,dict(all=True)),('Tree',2,dict(list=True)),('Tree',late,{}),('Tree',len(p['steps']),{})]+[('Tree',1,dict(big=True))]:
    o.resize(744 if 'big' in k else 372,None); was.update(wide=o.width)
    i=0
    while True:
        st.clear(); st.update(cp.deepcopy(was)); o.width==was['wide'] or o.resize(was['wide'],None); o.all,o.list,o.at,o.got=k.get('all',False),k.get('list',False),min(at,len(p['steps'])),None; o.open(tab); o.level=0; o.mid=[0,0]; r.update(); b=buttons(); assert not o.rates or tab!='Gear' or any(t.startswith('1 physical damage on attacks = ') for t in words(o.view))
        if i>=len(b): break
        name=b[i].cget('text'); look=lambda:(o.tab,o.at,o.level,str(o.mid),o.all,o.list,o.spare,o.rates,len(seen),len(pages),len(got),json.dumps(st)); a=look(); b[i].event_generate('<Enter>'); b[i].event_generate('<Button-1>'); r.update(); assert not broken,(tab,name,broken); assert look()!=a or name==tab or name=='Back' and not o.at or name=='Next' and o.at==len(p['steps']),(tab,at,name,'does nothing'); i+=1; n+=1
assert pages and set(pages)=={o.out+'/plan.html'} and all(u.startswith((overlay.WIKI,overlay.TRADE)) for u in seen),(pages,seen); print('%d buttons work, %d different links'%(n,len(set(seen)))); '--links' in sys.argv and print('\n'.join(sorted(set(seen))))
st.clear(); st.update(was); o.all=o.list=False; o.spare=o.free(); o.copy=copy; overlay.page=page; ran=[]; real=overlay.subprocess.Popen; overlay.subprocess.Popen=ran.append; page(O+'/plan.html'); overlay.subprocess.Popen=real; assert ran and ran[0][0].lower().endswith('.exe') and 'vlc' not in ran[0][0].lower() and ran[0][1].startswith('file:///') and ran[0][1].endswith('/plan.html'),ran # the web browser, whatever Windows opens .html files with
o.open('Tree'); n=len(p['steps']); [o.go(1) for _ in range(n+3)]; assert o.at==n and 'All done.' in words(o.view); [o.go(-1) for _ in range(n+3)]; assert o.at==0==st['step']
if n>2: o.list=True; o.show(); r.update(); names=[x[1] for x in p['steps']]; k=next(k for k in range(1,n) if names[k] in words(o.view) and names.count(names[k])==1); next(x for f in o.view.winfo_children() if isinstance(f,tk.Frame) for x in f.winfo_children() if x.cget('text')==names[k]).event_generate('<Button-1>'); r.update(); assert o.at==k and not o.list; o.go(-k) # the list opens a step on the map
look=ctypes.windll.user32.GetWindowLongW(ctypes.c_void_p(int(o.w.frame(),16)),-20); assert look&0x08000000 and not look&0x80 and o.w.title()!=r.title(),hex(look) # OBS can record it, and it still never takes focus
o.result(['ok','Weapon 1 Swap','Old Trap','5','2','2','','','','']); assert 'Second weapon set, instead of Old Trap' in o.more.cget('text'); o.open('Combo'); r.update(); tall=o.w.winfo_height(); o.hide(); r.update(); assert o.w.winfo_height()<60; o.result(['ok','Ring 2','Old Ring','5','2','2','','','','']); assert 'Put it on' in o.title.cget('text'); o.hide(); r.update(); assert o.w.winfo_height()>=tall
# any size you drag it to: nothing sticks out, what does not fit scrolls, the map takes the rest, and it is still that size the next time
def pull(x,y,dx,dy):
    a,b=o.w.winfo_rootx()+x,o.w.winfo_rooty()+y; [o.grip.event_generate(t,rootx=a+i*dx//4,rooty=b+i*dy//4) for t,i in(('<Button-1>',0),*(('<B1-Motion>',i) for i in(1,2,3,4)),('<ButtonRelease-1>',4))]; [r.update() for _ in range(3)]; assert not broken,broken
def inside():
    out=[(x.cget('text'),x.winfo_rootx()+x.winfo_reqwidth()-o.port.winfo_rootx()-o.width) for x in every(o.view) if isinstance(x,tk.Label) and x.winfo_ismapped() and x.winfo_rootx()+x.winfo_reqwidth()>o.port.winfo_rootx()+o.width+2 and x.master is not o.map]; assert not out,(o.tab,o.width,out)
def dims(): return o.w.winfo_width(),o.w.winfo_height()
o.resize(372,None); o.open('Combo'); r.update(); w,h=dims()
for wide in(324,372,540,744):
    o.resize(wide,None); wide=max(wide,o.least)
    for t in('Combo','Tree','Gems','Gear','Quests'): o.open(t); [r.update() for _ in range(3)]; inside(); assert o.w.winfo_width()==wide+32 and o.w.winfo_rooty()+o.w.winfo_height()<=r.winfo_screenheight(),(t,wide,dims())
o.resize(372,None); o.open('Tree'); [r.update() for _ in range(3)]; w,h=dims(); m=o.high; pull(w-5,h-5,120,90); assert dims()==(w+120,h+90) and o.high>m+60 and (st['wide'],st['tall'])==(492,h+90),(dims(),w,h,o.high,m,st)
right=o.w.winfo_x()+dims()[0]; pull(4,200,-48,0); assert dims()[0]==w+168 and o.w.winfo_x()+dims()[0]==right,(dims(),right)
o.open('Gems'); r.update(); pull(200,dims()[1]-4,0,-900); assert dims()[1]<300 and o.port.yview()[1]<1,(dims(),o.port.yview()); o.view.event_generate('<MouseWheel>',delta=-120); r.update(); assert o.port.yview()[0]>0; o.open('Combo'); r.update(); assert o.port.yview()[0]==0
x=dict(st); two=overlay.Overlay(r,O,x,lambda:None,lambda:None,'no game'); [r.update() for _ in range(3)]; assert two.w.winfo_width()==dims()[0] and two.w.winfo_height()<300,'it forgot its size'; two.live=False; two.p.kill(); two.w.destroy()
o.hide(); [r.update() for _ in range(2)]; assert dims()[1]<60; o.hide(); [r.update() for _ in range(2)]; assert 100<dims()[1]<300; o.resize(372,None); [r.update() for _ in range(3)]; assert dims()[0]==w and st['tall'] is None
# the log: a new area, a level and a quest book show up while you play
import quests
f=D+'/Client.txt'; o.log=quests.Log(o.log.name or 'Someone',f); say=lambda k,t:open(f,'a',encoding='utf8').write('2026/12/25 15:37:32 1 a [%s Client 1] %s\n'%(k,t)); say('INFO',': %s (Shadow) is now level 2'%o.log.name); o.log.read(); q=p['ask']; n=o.free()
say('INFO',': %s (Shadow) is now level %d'%(o.log.name,p['level']+1)); [say('INFO',': You have received 2 Passive Skill Points.') for _ in range(q['quest']//2+1)]; say('DEBUG','Generating level 38 area "G3_10_Airlock" with seed 1'); run(5,lambda:o.log.area=='G3_10_Airlock'); assert o.spare==q['points']+1+q['quest']//2*2+2-q['quest'],(o.spare,q)
o.open('Combo'); r.update(); assert (o.gifts['asc']>=4)==(not any(x.startswith('Here: ') for x in words(o.view))),words(o.view); o.open('Quests'); r.update(); assert 'You are here' in words(o.view) or o.gifts['asc']>=4; k=len(o.rows()); w=next(x for x in o.view.winfo_children() if isinstance(x,tk.Label) and x.cget('cursor')=='hand2'); w.event_generate('<Button-1>'); r.update(); assert len(o.rows())==k-1
o.open('Combo'); n=o.plan['could'][0]; before=list(st['want']); o.all=True; o.show(); r.update(); chip=next(x for f in o.view.winfo_children() for x in f.winfo_children() if x.cget('text')==n) if n not in before else None
if chip: chip.event_generate('<Button-1>'); r.update(); assert n in st['want']; st['want'].remove(n); o.show()
overlay.browse=browse; opened=[]; os.startfile=opened.append; browse('file:///C:/Windows/notepad.exe'); browse(overlay.wiki('Shroud')); assert opened==['https://www.poe2wiki.net/index.php?search=Shroud'] and overlay.wiki("Viper's Bite").endswith('=Viper%27s+Bite')
o.ask('Item Class: Rings\nRarity: Rare\nTest Loop\nIron Ring\n--------\nItem Level: 30\n--------\n+60 to maximum Life\n+30% to Fire Resistance\n15% increased Rarity of Items found'); run(30,lambda:'% rarity: up to ' in o.more.cget('text')); assert 'Life' in o.more.cget('text') and '% rarity: up to ' in o.more.cget('text') and bool(o.wear.winfo_manager())!=o.alone(); print('item check:',o.item.cget('text'),'|',o.more.cget('text').replace('\n',' | '))
# auto import: in a town it looks at your character, and only plans again if something counts. Nothing is downloaded or started here
if o.log.name:
    c=json.load(open(O+'/input.json',encoding='utf8')); same=dict(c,experience=1); more=dict(c,level=c['level']+1); assert connect.gist(same)==connect.gist(c)!=connect.gist(more); asked,ran=[],[]; real=overlay.subprocess.Popen,connect.client,connect.saved,connect.character
    class Fake: returncode=1; pid=0; poll=lambda s:None
    connect.client=connect.saved=lambda:'x'; st['auto']=True; reply=same; connect.character=lambda n,a=True:asked.append((n,a)) or reply; overlay.subprocess.Popen=lambda k,**x:real[0](k,**x) if k[-1].endswith('item.lua') else ran.append((k,x)) or Fake(); town=lambda a:say('DEBUG','Generating level 30 area "%s" with seed 1'%a)
    town('G3_town'); run(9,lambda:asked and o.found is None); o.visit(); assert asked==[(o.log.name,False)] and not ran,(asked,ran)
    # new gear, seen in any area: the item check knows it without a button, and nothing is planned again before the next town
    ring='Item Class: Rings\nRarity: Rare\nTest Loop\nIron Ring\n--------\nItem Level: 30\n--------\n+60 to maximum Life'; o.last=ring; reply=dict(c,equipment=[x for x in c['equipment'] if not x['inventoryId'].startswith('Ring')]); o.asked=0; town('G3_3'); run(30,lambda:'instead of empty slot' in o.more.cget('text')); assert len(asked)==2 and not ran and 'instead of empty slot' in o.more.cget('text'),(asked,ran,o.more.cget('text'))
    reply=more; o.asked=0; town('HideoutX'); run(9,lambda:ran); k,x=ran[0]; assert json.load(open(k[3],encoding='utf8'))['level']==more['level'] and '--fresh' not in k and x['creationflags']&overlay.subprocess.BELOW_NORMAL_PRIORITY_CLASS and o.out==O,k
    # after an update the plan is made again by itself, once
    o.job=None; ran.clear(); o.renew(); assert not ran; now,overlay.MATH=overlay.MATH,'other'; o.renew(); o.renew(); overlay.MATH=now; assert len(ran)==1 and '--fresh' not in ran[0][0] and '--last='+O in ran[0][0] and json.load(open(ran[0][0][3],encoding='utf8'))==c,ran
    o.job=None; overlay.subprocess.Popen,connect.client,connect.saved,connect.character=real
# a plan that is finished stays when something after it fails. One that is not makes room for the last plan
for sure in(1,0):
    N=D+'/late%d'%sure; shutil.copytree(O,N); q=json.load(open(N+'/plan.json',encoding='utf8')); q['sure']=bool(sure); json.dump(q,open(N+'/plan.json','w',encoding='utf8')); open(N+'/log.txt','w').write('Traceback\nAssertionError: late'); Dead=type('Dead',(),dict(returncode=1,poll=lambda s:1))
    o.job=dict(out=N,old=O,auto=False,seen=0,t=time.time(),say='',log=N+'/log.txt',p=Dead()); o.watch(); assert not o.job and o.out==st['out']==(N if sure else O) and 'late' in o.note and ('ready' in o.note)==bool(sure),(sure,o.out,o.note); o.load(O); st['out']=O; o.note=''
# a finished plan is yours at once, while the same run goes on in the background with what is for later. Closing stops that
N=D+'/quiet'; shutil.copytree(O,N); L=N+'/plan.json'; q=json.load(open(L,encoding='utf8')); q.update(done=True,busy=''); q.pop('more',None); json.dump(q,open(L,'w',encoding='utf8')); open(N+'/log.txt','w').close(); Busy=type('Busy',(),dict(returncode=None,pid=0,poll=lambda s:s.returncode)); b=Busy()
o.job=dict(out=N,old=O,auto=True,seen=0,t=time.time(),say='',log=N+'/log.txt',p=b); o.watch(); assert not o.job and o.tail and o.out==st['out']==N,(o.job,o.out); o.trail(); assert o.tail; q['more']='A deeper look found something.'; json.dump(q,open(L,'w',encoding='utf8')); o.trail(); assert o.tail and q['more'] in words(o.view),words(o.view)
b.returncode=0; o.trail(); assert not o.tail and not o.note; o.load(O); st['out']=O
if '--press' in sys.argv:
    t=time.time(); o.optimize(); assert o.job; run(60,lambda:o.out!=O); print('combos after %.0f s: %s | %s'%(time.time()-t,o.press['boss'],o.press['pack'])); run(400,lambda:not o.job); assert not o.note and st['out']==o.out!=O and o.steps and o.coach.get('gear'),o.note; print('all after %.0f s'%(time.time()-t))
assert not broken,broken; o.close(); assert back; r.destroy(); shutil.rmtree(D,ignore_errors=True); print('ok')
