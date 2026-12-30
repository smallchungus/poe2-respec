"""python test_overlay.py PLANFOLDER : opens the overlay off screen on a finished plan, tries every tab and button, checks an item, and with --press presses Optimize too."""
import ctypes,json,os,shutil,sys,tempfile,time,tkinter as tk
import connect,overlay
connect.client=lambda:None # no login and no download in a test
src=os.path.abspath(sys.argv[1]); D=tempfile.mkdtemp(); O=D+'/20260101-000000'; shutil.copytree(src,O); [shutil.copy(os.path.join(os.path.dirname(src),f),D) for f in os.listdir(os.path.dirname(src)) if f.endswith('.json')]
r=tk.Tk(); r.withdraw(); back=[]; st=dict(x=5000,y=40,out=O,step=0); o=overlay.Overlay(r,O,st,lambda:None,lambda:back.append(1)); seen=[]; browse=overlay.browse; overlay.browse=seen.append
def words(w): return [x.cget('text') for x in w.winfo_children() if isinstance(x,tk.Label)]+[t for x in w.winfo_children() for t in words(x)]
def run(n,done):
    t=time.time()
    while not done(): assert time.time()-t<n,'nothing happened for %d seconds'%n; r.update(); time.sleep(.02)
p=json.load(open(O+'/plan.json',encoding='utf8')); size=[]; run(60,lambda:o.item.cget('text').startswith('Hover')) # the item check is ready, so nothing below gets overwritten
for t in('Combo','Tree','Gems','Gear','Quests'): o.open(t); r.update(); size.append((o.w.winfo_width(),o.w.winfo_height())); assert o.tab==t and size[-1][1]<760,(t,size)
assert len({w for w,_ in size})==1,size # it does not change width when you switch
V=p['coach'].get('gear',{}).get('search') or []; got=[]; copy,o.copy=o.copy,got.append; o.open('Gear'); r.update() # not the real clipboard, somebody may be using it
for w,t in V: next(x for f in o.view.winfo_children() for x in f.winfo_children() if x.cget('text')==w).event_generate('<Button-1>'); r.update(); assert got[-1]==t and w+': copied' in words(o.view),(w,got)
o.copy=copy
o.open('Tree'); n=len(p['steps']); [o.go(1) for _ in range(n+3)]; assert o.at==n and 'All done.' in words(o.view); [o.go(-1) for _ in range(n+3)]; assert o.at==0==st['step']
if n>2: o.list=True; o.show(); r.update(); assert p['steps'][2][1] in words(o.view); next(x for f in o.view.winfo_children() if isinstance(f,tk.Frame) for x in f.winfo_children() if x.cget('text')==p['steps'][2][1]).event_generate('<Button-1>'); r.update(); assert o.at==2 and not o.list; o.go(-2) # the list opens a step on the map
look=ctypes.windll.user32.GetWindowLongW(ctypes.c_void_p(int(o.w.frame(),16)),-20); assert look&0x08000000 and not look&0x80 and o.w.title()!=r.title(),hex(look) # OBS can record it, and it still never takes focus
o.open('Combo'); r.update(); tall=o.w.winfo_height(); o.hide(); r.update(); assert o.w.winfo_height()<60; o.result(['ok','Ring 2','Old Ring','5','2','2','']); assert 'Better' in o.title.cget('text'); o.hide(); r.update(); assert o.w.winfo_height()>=tall
# the log: a new area, a level and a quest book show up while you play
import quests
f=D+'/Client.txt'; o.log=quests.Log(o.log.name,f); say=lambda k,t:open(f,'a',encoding='utf8').write('2026/12/25 15:37:32 1 a [%s Client 1] %s\n'%(k,t)); say('INFO',': %s (Shadow) is now level 2'%o.log.name); o.log.read(); q=p['ask']; n=o.free()
say('INFO',': %s (Shadow) is now level %d'%(o.log.name,p['level']+1)); [say('INFO',': You have received 2 Passive Skill Points.') for _ in range(q['quest']//2+1)]; say('DEBUG','Generating level 38 area "G3_10_Airlock" with seed 1'); run(5,lambda:o.log.area=='G3_10_Airlock'); assert o.spare==q['points']+1+q['quest']//2*2+2-q['quest'],(o.spare,q)
o.open('Combo'); r.update(); assert (o.gifts['asc']>=4)==(not any(x.startswith('Here: ') for x in words(o.view))),words(o.view); o.open('Quests'); r.update(); assert 'You are here' in words(o.view) or o.gifts['asc']>=4; k=len(o.rows()); w=next(x for x in o.view.winfo_children() if isinstance(x,tk.Label) and x.cget('cursor')=='hand2'); w.event_generate('<Button-1>'); r.update(); assert len(o.rows())==k-1
o.open('Combo'); n=o.plan['could'][0]; before=list(st['want']); o.all=True; o.show(); r.update(); chip=next(x for f in o.view.winfo_children() for x in f.winfo_children() if x.cget('text')==n) if n not in before else None
if chip: chip.event_generate('<Button-1>'); r.update(); assert n in st['want']; st['want'].remove(n); o.show()
overlay.browse=browse; opened=[]; os.startfile=opened.append; browse('file:///C:/Windows/notepad.exe'); browse('https://www.poe2wiki.net/wiki/Shroud'); assert opened==['https://www.poe2wiki.net/wiki/Shroud'] and overlay.wiki("Viper's Bite").endswith('/Viper%27s_Bite')
o.ask('Item Class: Rings\nRarity: Rare\nTest Loop\nIron Ring\n--------\nItem Level: 30\n--------\n+60 to maximum Life\n+30% to Fire Resistance'); run(30,lambda:o.wear.winfo_manager()); print('item check:',o.item.cget('text'),'|',o.more.cget('text').replace('\n',' | '))
# auto import: in a town it looks at your character, and only plans again if something counts. Nothing is downloaded or started here
if o.log.name:
    c=json.load(open(O+'/input.json',encoding='utf8')); same=dict(c,experience=1); more=dict(c,level=c['level']+1); assert connect.gist(same)==connect.gist(c)!=connect.gist(more); asked,ran=[],[]; real=overlay.subprocess.Popen,connect.client,connect.saved,connect.character
    class Fake: returncode=1; pid=0; poll=lambda s:None
    connect.client=connect.saved=lambda:'x'; st['auto']=True; reply=same; connect.character=lambda n,a=True:asked.append((n,a)) or reply; overlay.subprocess.Popen=lambda k,**x:ran.append((k,x)) or Fake(); town=lambda a:say('DEBUG','Generating level 30 area "%s" with seed 1'%a)
    town('G3_town'); run(9,lambda:asked and o.found is None); o.visit(); assert asked==[(o.log.name,False)] and not ran,(asked,ran)
    reply=more; o.asked=0; town('G3_3'); run(5,lambda:o.log.area=='G3_3'); run(3,lambda:o.ticks%10==5); assert len(asked)==1; town('HideoutX'); run(9,lambda:ran); k,x=ran[0]; assert json.load(open(k[3],encoding='utf8'))['level']==more['level'] and '--fresh' not in k and x['creationflags']&overlay.subprocess.BELOW_NORMAL_PRIORITY_CLASS and o.out==O,k
    o.job=None; overlay.subprocess.Popen,connect.client,connect.saved,connect.character=real
if '--press' in sys.argv:
    t=time.time(); o.optimize(); assert o.job; run(60,lambda:o.out!=O); print('combos after %.0f s: %s | %s'%(time.time()-t,o.press['boss'],o.press['pack'])); run(400,lambda:not o.job); assert not o.note and st['out']==o.out!=O and o.steps and o.coach.get('gear'),o.note; print('all after %.0f s'%(time.time()-t))
o.close(); assert back; r.destroy(); shutil.rmtree(D,ignore_errors=True); print('ok')
