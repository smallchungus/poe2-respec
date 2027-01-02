"""Small always-on-top panel for playing: what to press, the next respec step, gems, gear, and an item check after your own Ctrl+C in the game.
It sends nothing to the game. It reads the area, your level and your quest points from the game's log file (see quests.py), and reads the clipboard once per copy, only while the game is the front window."""
import ctypes,json,os,pathlib,queue,re,shutil,subprocess,sys,threading,time,tkinter as tk,urllib.parse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from advice import CALLED,beside,changes,known,fits,lines,rises,wished
from ask import names
from calc import H,MATH,ROOT,WEIGHT
from trees import landmark
from treemap import Map
import connect,quests as Q
from look import BAD,BG,CARD,DIM,FG,GOLD,GOOD,INK,LEAST,LINE,WIDE,doing
from paint import Paint
PY=os.path.join(os.path.dirname(sys.executable),'python.exe'); U=ctypes.windll.user32
MIX=GOLD
WORN={'Main hand':'Weapon','Off hand':'Offhand','Second weapon set':'Weapon2','Ring 1':'Ring','Ring 2':'Ring2','Body Armour':'BodyArmour','Helmet':'Helm'} # what the game calls these places
KEYS={'Left mouse':'LMB','Right mouse':'RMB','Middle mouse':'MMB'}
WIKI,TRADE='https://www.poe2wiki.net/index.php?search=','https://www.pathofexile.com/'
def wiki(n): return WIKI+urllib.parse.quote_plus(n.split(' (')[0]) # the wiki's search goes straight to a page with that name, and lists others if there is none
def browse(u): u.startswith((WIKI,TRADE)) and os.startfile(u) # a plan is a file, so never open just anything it names
def page(f):
    """Opens a page in the web browser. Windows may have another program for .html files, like a video player."""
    b=ctypes.create_unicode_buffer(999); bad=ctypes.windll.shlwapi.AssocQueryStringW(0,2,'https',None,b,ctypes.byref(ctypes.c_ulong(999)))
    os.startfile(f) if bad or not os.path.isfile(b.value) else subprocess.Popen([b.value,pathlib.Path(f).absolute().as_uri()])
def verdict(d,life,hit,warn,lean=WEIGHT,rare=0):
    """Percent changes -> (what to do and why, colour). Life is the mean of effective life and biggest hit survived. When both sides weigh the same, clearly more life decides, since you feel that and not 1% of damage. Between two that are as strong, the one with more Rarity wins."""
    s=(life+hit)/2; v=lean*d+(1-lean)*s; less=re.search(r'\d charm slots? less',warn)
    if 'needs level' in warn or 'short ' in warn: return "Can't wear it yet",MIX
    if less and max(d,s)<5: return 'Keep yours: the new one has '+less[0],BAD # ponytail: nothing counts what your charms do, so a slot is taken as worth 5%
    more,worse=(' and '.join('%s%s %s'%('a bit '*(abs(x)<3),w,n) for x,n in((d,'damage'),(s,'life')) if x*k>.5) for w,k in(('more',1),('less',-1)))
    if v>.5 or v>-.5 and s>3: return 'Put it on: '+', but '.join(filter(None,(more,worse))),GOOD
    return ('Keep yours: the new one has '+', but '.join(filter(None,(worse,more))),BAD) if v<-.5 else ('Put it on: as strong, and more rarity',GOOD) if rare>0 else ('Keep yours: as strong, and more rarity',BAD) if rare<0 else ('About the same',DIM)
def front():
    b=ctypes.create_unicode_buffer(200); U.GetWindowTextW(ctypes.c_void_p(U.GetForegroundWindow()),b,200); return b.value
def end(j):
    """Stops a run of Optimize, with all its calculators."""
    if j and j['p'].poll() is None: subprocess.run(['taskkill','/T','/F','/PID',str(j['p'].pid)],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
def why(log): e=open(log,encoding='utf8',errors='replace').read().strip().splitlines(); return e[-1][:200] if e else ''
class Overlay(Map):
    def __init__(s,root,out,state,save,done,game='Path of Exile 2'):
        s.root,s.state,s.save,s.done,s.game=root,state,save,done,game; s.q=queue.Queue(); s.seq=U.GetClipboardSequenceNumber(); s.live=True; s.miss=0; s.p=s.job=s.tail=None; s.note=''; s.tab='Combo'; s.all=s.small=s.list=False; s.map=s.gifts=s.log=s.got=s.found=s.place=s.new=s.worn=s.last=None; s.ticks=s.asked=0; s.due=s.held=None; s.cut=0; s.fixed=state.get('tall')
        w=s.w=tk.Toplevel(root,bg=BG); w.overrideredirect(True); w.attributes('-topmost',True); w.geometry('+%d+%d'%(state.get('x',20),state.get('y',160))); s.fonts(root)
        f=tk.Frame(w,bg=BG,padx=16,pady=12); f.pack(); s.base=tk.Frame(f,bg=BG); s.base.pack(); bar=tk.Frame(f,bg=BG); bar.pack(fill='x')
        s.chip(bar,'\u2715',DIM,BG,s.close).pack(side='right'); s.min=s.chip(bar,'Hide',DIM,BG,s.hide); s.min.pack(side='right'); s.go_=s.chip(bar,'Optimize',BG,GOLD,s.optimize); s.go_.pack(side='right',padx=(0,6)); s.self_=s.chip(bar,'Auto',DIM,BG,s.auto); connect.client() and (s.self_.pack(side='right'),s.auto(0)); t=s.title=s.say(bar,'PoE2 Respec',9,DIM); t.config(cursor='fleur'); t.pack_configure(side='left',expand=True)
        t.bind('<Button-1>',lambda e:setattr(s,'grab',(e.x_root-w.winfo_x(),e.y_root-w.winfo_y()))); t.bind('<B1-Motion>',lambda e:w.geometry('+%d+%d'%(e.x_root-s.grab[0],e.y_root-s.grab[1]))); t.bind('<ButtonRelease-1>',lambda e:s.keep())
        w.update_idletasks(); s.least=max(LEAST,-(-bar.winfo_reqwidth()//12)*12); s.width=s.fits(state.get('wide') or WIDE); s.body=tk.Frame(f,bg=BG); s.body.pack(fill='x'); s.tabs,foot=(tk.Frame(s.body,bg=BG) for _ in range(2)); s.port,s.view=s.scroll(s.body,6); s.tabs.pack(fill='x',pady=(10,0)); s.port.pack(pady=(12,0)); foot.pack(fill='x',pady=(14,0))
        tk.Frame(foot,bg=CARD,height=1).pack(fill='x',pady=(0,8)); s.item=s.say(foot,'',10,DIM); s.more=s.say(foot,'',9,DIM); s.wear=s.chip(foot,'I put it on',FG,CARD,lambda:s.ask('WEAR'))
        p=Paint(14,14,BG); [p.disc(x,y,1.3,'#5b6478') for x,y in((11,3),(7,7),(11,7),(3,11),(7,11),(11,11))]; s.dots=p.photo(); g=s.grip=tk.Label(w,image=s.dots,bg=BG,bd=0,cursor='size_nw_se'); [x.bind('<Configure>',s.later,add='+') for x in(s.view,foot,bar)]
        for x in(f,g): x.bind('<Button-1>',s.press_); x.bind('<B1-Motion>',s.pull); x.bind('<ButtonRelease-1>',s.let); x.bind('<Double-Button-1>',lambda e:any(s.edge(e)) and s.resize(WIDE,None))
        f.bind('<Motion>',lambda e:f.config(cursor={(0,0):'',(0,1):'size_ns',(1,1):'size_nw_se',(-1,1):'size_ne_sw'}.get(s.edge(e),'size_we')))
        s.load(out); s.check(); w.title('PoE2 Respec overlay'); w.update_idletasks(); h=ctypes.c_void_p(int(w.frame(),16)); U.SetWindowLongW(h,-20,U.GetWindowLongW(h,-20)&~0x80|0x08000000); [ctypes.windll.dwmapi.DwmSetWindowAttribute(h,k,ctypes.byref(ctypes.c_int(v)),4) for k,v in((33,2),(34,int(LINE[5:7]+LINE[3:5]+LINE[1:3],16)))]; s.tick() # never takes focus from the game, and is not a tool window: OBS does not list those. 33 and 34: round corners and a thin edge, on Windows 11
        s.renew()
    def flow(s,chips):
        """Chips next to each other, on as many lines as they need."""
        left=0
        for k in chips:
            n=s.size(k[0],k[4] if len(k)>4 else None)[1]+6
            if n>left: row=tk.Frame(s.view,bg=BG); row.pack(fill='x',pady=(0,6)); left=s.width
            s.chip(row,*k).pack(side='left',padx=(0,6)); left-=n
    def line(s,left,right='',fg=FG,rfg=DIM,bold=False,url=None,link=None,pady=(0,3),size=10,cmd=None,at=None):
        """Something on the left, a short word on the right, and maybe a place to buy it."""
        r=tk.Frame(at or s.view,bg=BG); r.pack(fill='x',pady=pady)
        if url: s.link(r,'Buy',lambda:browse(url),side='right',padx=(10,0))
        if right: s.link(r,right,cmd,rfg,side='right',padx=(10,0)) if cmd else s.say(r,right,9,rfg,side='right',padx=(10,0))
        l=s.say(r,left,size,fg,bold,wrap=s.width-(s.font.measure(right)+14 if right else 0)-(40 if url else 0),side='left')
        if link: l.config(cursor='hand2'); l.bind('<Button-1>',lambda e:browse(wiki(link)))
    def head(s,t,right='',cmd=None): s.line(t,right,DIM,GOLD,True,pady=(14 if s.view.winfo_children() else 0,5),size=9,cmd=cmd)
    # what is on screen
    def load(s,out):
        p=s.plan=connect.load(out+'/plan.json'); s.out=out; s.at=s.state.get('step',0) if out==s.state.get('out') else 0; s.steps=p.get('steps') or []; c=p.get('coach'); s.coach=c if isinstance(c,dict) and 'gems' in c else {}
        q=p.get('press') or {}; s.press=dict(boss=q.get('boss') or s.state.get('combo',''),pack=q.get('pack') or s.state.get('clear','')); s.state.setdefault('want',p.get('want') or []); s.note=p.get('note') or s.note; s.gifts=p.get('quests') or s.gifts
        f=out+'/input.json'; name=json.load(open(f,encoding='utf8')).get('name') if os.path.isfile(f) else None
        if s.log is None or s.log.name!=name: s.log=Q.Log(name); s.log.read()
        s.spare=s.free()
        if s.steps: s.grow(p); s.room()
        s.show()
    def room(s):
        """How high the text of each step is. The map is higher over a short one, so that nothing else moves from one to the next."""
        every=[tk.Frame(s.root,bg=BG) for _ in range(len(s.steps)+1)]; [s.about(f,i,len(s.steps)) for i,f in enumerate(every[:-1])]; s.say(every[-1],'All done.',13,GOOD,True); s.root.update_idletasks(); s.tall=[f.winfo_reqheight() for f in every]; [f.destroy() for f in every]
    def show(s):
        have=['Combo','Tree']+[t for t,k in(('Gems','gems'),('Gear','gear')) if s.coach.get(k)]+['Quests']*bool(s.gifts); s.tab=s.tab if s.tab in have else 'Combo'
        for x in s.tabs.winfo_children()+s.view.winfo_children(): x.destroy()
        for t in have: s.chip(s.tabs,t,FG if t==s.tab else DIM,CARD if t==s.tab else BG,lambda t=t:s.open(t)).pack(side='left',padx=(0,4))
        here=s.here() if s.tab!='Quests' else []
        if here: s.link(s.view,'Here: '+s.prize(here[0]),lambda:s.open('Quests'),pady=(0,10))
        getattr(s,s.tab.lower())()
        if s.job: s.go_.pack_forget()
        else: s.go_.pack(side='right',padx=(0,6))
        if not s.small and not s.job: s.title.config(text='PoE2 Respec',fg=DIM)
        if s.note and not s.job: s.say(s.view,s.note,9,BAD,pady=(10,0))
        if s.plan.get('more') and not s.job: s.say(s.view,s.plan['more'],9,GOOD,pady=(10,0))
        s.later()
    def open(s,t): s.tab=t; s.port.yview_moveto(0); s.show()
    # its size
    def fits(s,wide): return max(s.least,min(s.root.winfo_screenwidth()-60,wide//12*12))
    def later(s,*_): s.due=s.due or s.root.after_idle(s.fit)
    def fit(s):
        """As high as what is in it, or as you dragged it. What does not fit scrolls, but first the map gives way, or takes what is left."""
        if not s.live: return
        s.base.config(width=min(s.width,WIDE)); s.port.itemconfig('all',width=s.width); s.w.update_idletasks(); s.due=None
        if s.small: return s.grip.place_forget()
        c,m=s.port,s.map; need=s.view.winfo_reqheight(); room=(s.fixed or max(300,s.root.winfo_screenheight()-s.w.winfo_y()-48))-s.w.winfo_reqheight()+c.winfo_reqheight(); s.grip.place(relx=1,rely=1,x=-4,y=-4,anchor='se')
        if m and m.winfo_exists():
            high=max(160,s.high+room-need); high=high if s.fixed else min(high,s.most)
            if high!=s.high: need+=high-s.high; s.high=high; s.cut=s.most-high; m.config(height=high); s.draw()
        c.config(width=s.width,height=max(60,room if s.fixed else min(room,need)))
    def resize(s,wide,tall,done=True):
        """Everything again at another size. tall: None for as high as it needs. While you still drag, what is slow waits."""
        wide=s.fits(wide); new=wide!=s.width; s.width,s.fixed=wide,tall and max(260,tall); [l.config(wraplength=wide) for l in(s.title,s.item,s.more)]
        if not tall: s.cut=0
        s.due=s.due or 'now'
        if done and s.steps: s.room()
        if new or done: s.show()
        s.fit(); done and s.keep()
    def edge(s,e):
        """The side of the window under the mouse: -1 for left and 1 for right, and 1 for the bottom."""
        x,y,w,h=e.x_root-s.w.winfo_rootx(),e.y_root-s.w.winfo_rooty(),s.w.winfo_width(),s.w.winfo_height(); n=28 if y>h-12 else 14; a=0 if s.small else -1 if x<n else x>w-n; return int(a),int(not s.small and y>h-(28 if a else 12))
    def press_(s,e): s.held=(*s.edge(e),e.x_root,e.y_root,s.width,s.w.winfo_height(),s.w.winfo_x()+s.w.winfo_width()); s.moved=False
    def pull(s,e):
        a,d,x,y,w,h,right=s.held
        if not(a or d): return
        s.moved=True; s.resize(w+a*(e.x_root-x),h+e.y_root-y if d else s.fixed,False)
        if a<0: s.w.geometry('+%d+%d'%(right-s.width-32,s.w.winfo_y()))
        s.w.update_idletasks()
    def let(s,e): s.moved and s.resize(s.width,s.fixed)
    def combo(s):
        p=s.plan; g=s.coach.get('gems') or {}; need={d['skill'] for d in g.get('list') or [] if d['new']}; keys={n:KEYS.get(k,k) for k,n in p.get('keys') or []}; done=[x.get('after') for x in p.get('skills') or [] if isinstance(x,dict)]; worth=done if len(done)==2 else p.get('worth') or [0,0]
        dry,wait=(p.get('mana') or [None,None])[:2]; low=any(d['gain']=='mana' or 'not mana' in d['note'] for d in g.get('todo') or [])
        mana=dict(boss='Low on mana. See Gems.' if low else 'Mana lasts about %d seconds.'%dry if dry and dry<60 else '',pack='' if low or not wait or wait<.5 else 'Short on mana. Drink your flask as you go.')
        for k,t,n,u in(('boss','Boss',worth[0],'%s damage a second'),('pack','Packs',worth[1],'%s a minute')):
            x=s.press[k]
            if not x: continue
            s.head(t,u%(format(round(n),',') if k=='boss' else '%.1f'%n) if n else ''); c=[]
            for q in x.split(','): q=q.strip(); n=(names(q) or [None])[0]; c.append((q.replace(' x',' \u00d7') if q.rsplit(' x',1)[-1].isdigit() else q,GOOD if n in need else FG,CARD,n and (lambda n=n:browse(wiki(n))),keys.get(n)))
            s.flow(c); tip=mana[k] or ("Each Viper's Bite needs a Viper Strike before it." if "Viper's Bite" in x and 'Viper Strike' in x else 'Poison one, then Cobra Lash spreads it. If that one dies first, Viper Strike another.' if 'Viper Strike' in x and 'Cobra Lash' in x else 'Traps you throw in Shroud wait for your next hit.' if 'Shroud' in x and 'Trap' in x else ''); tip and s.say(s.view,tip,9,DIM)
            if 'Blade Vortex' in x: s.say(s.view,'Blades break after 4 to 8 seconds on a boss. Then press Blade Vortex again.' if k=='boss' else 'Blades last much longer on packs, and come along when you walk.',9,DIM)
            on=[d['skill'] for d in g.get('buffs') or []] if k=='boss' else []; alone=[n for n in on if n in('Jagged Edge','Ravenous Swarm','Attrition') or n.startswith('Herald of ')]
            if 'War Banner' in on: s.say(s.view,'Plant War Banner as soon as it is full. Your hits fill it.',9,DIM)
            if alone: s.say(s.view,' and '.join(alone)+(' work' if alone[1:] else ' works')+' without a button.',9,DIM)
        if need&set(names(*s.press.values())): s.say(s.view,'Green: get this gem first.',9,GOOD)
        # which skills to build around
        want=s.state['want']; wait=p.get('wait') or {}; rest=[n for n in p.get('could') or [] if n not in want]; flip=lambda n:(want.remove(n) if n in want else want.append(n),s.save(),s.show())
        if want or rest: s.head('Built around','Done' if s.all else 'Change',lambda:(setattr(s,'all',not s.all),s.show())); s.flow([(n+(', level %d'%wait[n] if n in wait else ''),GOLD,CARD,(lambda n=n:flip(n)) if s.all else lambda n=n:browse(wiki(n))) for n in want]+[(n,DIM,CARD,lambda n=n:flip(n)) for n in rest if s.all])
        for d in s.coach.get('wish') or []: s.say(s.view,wished(d),9,DIM)
        def spare(d): s.spare=max(0,s.spare+d); s.show()
        if s.all:
            t,v,f='Free passive points',s.spare,spare; r=tk.Frame(s.view,bg=BG); r.pack(fill='x',pady=(4,0)); s.chip(r,'+',FG,CARD,lambda f=f:f(1)).pack(side='right'); s.chip(r,str(v),FG,BG).pack(side='right'); s.chip(r,'\u2212',FG,CARD,lambda f=f:f(-1)).pack(side='right'); s.say(r,t,10,side='left')
        if os.path.isfile(s.out+'/plan.html'): s.link(s.view,'Open the full plan in your browser',lambda:page(s.out+'/plan.html'),DIM,pady=(8,0))
    def tree(s):
        s.steptree(); asc=[] if s.list else [x for x in rises(s.coach.get('asc')) if not x[0].startswith('All')][:3] # what is far away is in the full plan
        if asc: s.head('Ascendancy')
        for t,take,g in asc: s.line('%s: %s'%(t,take),max(g.split(', '),key=lambda t:float((re.findall(r'[\d.]+',t) or [0])[-1])),rfg=GOOD,size=9)
    def steptree(s):
        """Back and Next first, then the map, then the text: what changes its length comes last, so the buttons stay under your mouse."""
        n=len(s.steps)
        if not n: return s.say(s.view,s.plan.get('busy') and 'Still working on your tree.' or 'Your tree is already good. Nothing to change.',10,DIM)
        i=s.at=max(0,min(s.at,n)); now=sum(len(x)<6 for x in s.steps); now=min(n,now+max(0,s.spare-(s.plan.get('ask') or {}).get('points',s.spare)))
        r=tk.Frame(s.view,bg=BG); r.pack(fill='x'); wide=max(s.size(t)[1] for t in('%d of %d'%(n,n),'Next levels')); s.chip(r,'Back',FG if i else DIM,CARD,lambda:s.go(-1)).pack(side='left'); s.chip(r,'%d of %d'%(i+1,now) if i<now else 'Next levels' if i<n else 'List',DIM,BG,lambda:(setattr(s,'list',not s.list),s.show()),wide=wide).pack(side='left'); s.chip(r,'Next',BG if i<n else DIM,GOLD if i<n else CARD,lambda:s.go(1)).pack(side='left')
        if i<n: s.chip(r,'Copy name',FG,CARD,s.copy).pack(side='right')
        if s.list: return s.listed(now)
        s.chart(i,now); f=tk.Frame(s.view,bg=BG); f.pack(fill='x',pady=(10,0)); s.about(f,i,now) if i<n else s.say(f,'All done.',13,GOOD,True)
    def about(s,f,i,now):
        """What a step is, and what it does for you."""
        a,name,text,t,*w=s.steps[i]; c=INK[a]; d=(s.plan.get('each') or [None]*(i+1))[i]; r=tk.Frame(f,bg=BG); r.pack(fill='x',pady=(0,6)); p=Paint(46,46,BG); p.pic(23,23,20,s.T['nodes'].get(str(t),{}).get('icon')); p.ring(23,23,21,c,2.5); l=tk.Label(r,bg=BG,bd=0); l.image=p.photo(); l.config(image=l.image); l.pack(side='left',padx=(0,12)); r=tk.Frame(r,bg=BG); r.pack(side='left',fill='x'); s.say(r,a.title()+(' %d of %d'%tuple(sum(x[0]==a for x in s.steps[:k]) for k in(i+1,now)) if i<now else ''),9,c,True,wrap=s.width-60); s.say(r,name,13,FG,True,wrap=s.width-60)
        for l,v in lines(text,d): s.line(l,v,DIM,DIM if v=='not counted' else FG,size=9,pady=(0,1),at=f)
        if d and a!='refund': r=tk.Frame(f,bg=BG); r.pack(fill='x',pady=(3,0)); [s.say(r,'%s %+.1f%%'%(t.split()[0].replace('Effective','Life'),k),10,GOOD if k>0 else BAD,True,side='left',padx=(0,16)) for t,_,k in changes(d)] or d.get('to') or s.say(r,'No change by itself',9,DIM); d.get('to') and s.say(f,'On the way to '+d['to'],9,DIM)
        if a=='change': s.say(f,'Change it in the refund window. Everything behind it stays.',9,DIM,pady=(6,0))
        if w and w[0]: s.say(f,w[0][:1].upper()+w[0][1:],9,DIM,pady=(6,0))
    def listed(s,now):
        """Every step on one page. A click opens it on the map."""
        for k,(a,name,*_) in enumerate(s.steps):
            if k==now: s.head('Next levels')
            elif k<now and (not k or a!=s.steps[k-1][0]): s.head(a.title())
            r=tk.Frame(s.view,bg=CARD if k==s.at else BG); r.pack(fill='x'); [(l.config(cursor='hand2'),l.bind('<Button-1>',lambda e,k=k:(setattr(s,'list',False),s.go(k-s.at)))) for l in(s.say(r,a.title(),9,INK[a],side='left',padx=(6,0)),s.say(r,name,9,FG if k>=s.at else DIM,side='left',padx=(10,0)))]; r.winfo_children()[0].config(width=7)
    def gems(s):
        g=s.coach['gems']; todo=[d for d in g.get('todo') or [] if d['gain']!='small']; s.head('Do next' if todo else 'All good. Nothing to change.')
        for k,d in enumerate(todo[:5],1): s.line('%d.  %s'%(k,d['text']),d['gain'],bold=k==1,rfg=GOOD,url=d['url'],pady=(0,0 if d['note'] else 4)); d['note'] and s.say(s.view,'      '+d['note'],9,DIM,pady=(0,4))
        if len(todo)>5: s.say(s.view,'%d more after these.'%(len(todo)-5),9,DIM)
        if g.get('buffs'):
            s.head('Keep on')
            for d in g['buffs']: s.line(d['skill'],d['gain'],rfg=GOOD,link=d['skill'],pady=0); s.say(s.view,'%d Spirit. %s'%(d['spirit'],'Plant it at a boss when it is full, and stay next to it.' if 'Banner' in d['skill'] else 'The Curse goes in the gem. Everything near you is cursed.' if '(' in d['skill'] else 'Leave its support socket empty.'),9,DIM)
            m=g.get('more'); r=m and next((r for r in s.rows() if 'Spirit' in s.prize(r)),None)
            if m: s.line('Next: '+m['skill'],m['gain'],rfg=GOOD,link=m['skill'],pady=(5,0)); s.say(s.view,'Uncut spirit gem, level %d or higher, and 30 more Spirit%s.'%(m['level'],' from %s, Act %d'%(r.where,r.act) if r else ''),9,DIM)
        s.head('Supports to end up with')
        for d in g['list']: s.line(d['skill'],', '.join(n for n,why in d['sup'] if why!='idle') or 'any',link=d['skill'],pady=(0,2),size=9)
        if g['unused']: s.say(s.view,'Not needed: '+', '.join(g['unused']),9,DIM,pady=(6,0))
    def swap(s,d):
        """What to buy, and which of the things you wear it is for."""
        on={i.get('inventoryId'):i for i in s.worn or []}; old=on.pop(WORN.get(d['slot'],d['slot']),None); two=any(i.get('name')==d['name'] for i in on.values())
        return 'Second '*two+d['name'],'Instead of your %s.'%(old['name'] if old.get('rarity')=='Unique' else old.get('baseType') or old['typeLine']) if old else d['slot']+'.'
    rates=False # whether the Gear tab shows what each stat is worth
    def gear(s):
        g=s.coach['gear']; J=g.get('jewel'); B=g.get('bases') or []; V=g.get('search') or []
        b=[(w+(': copied' if s.got==w else ''),BG if s.got==w else FG,GOOD if s.got==w else CARD,lambda w=w,t=t:(setattr(s,'got',w),s.copy(t),s.show())) for w,t in V]; worth=g.get('worth') and [('Stat values',BG if s.rates else FG,GOOD if s.rates else CARD,lambda:(setattr(s,'rates',not s.rates),s.show()))]
        if V: s.head('Vendor search: click, then Ctrl+V in the shop')
        if b or worth: s.flow(b+(worth or []))
        for w in g.get('worth') or [] if s.rates else []: s.say(s.view,w+'.',9,pady=(0,4))
        if g.get('cheap'): s.head('Upgrade what you have')
        for d in (g.get('cheap') or [])[:3-bool(J)]: s.line('%s: %s'%(d['on'],d['name']),d['gain'],rfg=GOOD,link=d['name'],size=9,pady=0); s.say(s.view,d['why'],9,DIM,pady=(0,4))
        if B or g['uniques']: s.head('Buy')
        for d in B[:2]:
            n,old=s.swap(d); s.line(n,d['gain'].split(', ')[0],rfg=GOOD,url=d['url'],link=d['name'],pady=0); s.say(s.view,' '.join([old,*filter(None,[d.get('beat')])]+['Then on %s: %s.'%(t,x) for t,x in d.get('play') or []]),9,DIM,pady=(0,5))
        for d in list({d['slot']:d for d in g['uniques'][::-1]}.values())[::-1][:3-len(B[:2])]: n,old=s.swap(d); s.line(n,d['gain'],'#e89a63',rfg=GOOD if d['gain'] else DIM,url=d['url'],link=d['name'],pady=0); s.say(s.view,old,9,DIM,pady=(0,5))
        A=[d for d in g.get('armour') or [] if d['gain']][:2]
        if g['lines'] or A or J: s.head('Look for')
        for d in A: s.line('%s: %s'%(d['slot'],d['kind'].lower()),d['gain'],rfg=GOOD,link=d['name'],size=9,pady=(0,3))
        L=g['lines'][:4-bool(A)]
        for d in L:
            if len(L)>2: s.line('%s: %s'%(d['slot'],d['want'][0][0]),d['want'][0][1],rfg=GOOD,size=9,pady=(0,3)); continue # short here, the whole list is on the page of the plan
            s.say(s.view,d['slot'],10,pady=(0,1))
            for t,v in d['want']: s.line(t,v,DIM,GOOD,size=9,pady=(0,1))
            tk.Frame(s.view,bg=BG,height=5).pack()
        if J: s.line('Jewel: '+J['name'],J['gain'],rfg=GOOD,url=J['url'],link=J['name'],size=9,pady=0); s.say(s.view,'%s. %s'%(', '.join(t for t,_ in J['want']),J['why']),9,DIM,pady=(0,4))
        X=(g.get('special') or [])[:2]; R=X+(g.get('runes') or [])[:3-bool(J)-len(X)] # the special ones are for sale on the Currency Exchange
        if R: s.head('Runes'+', some from the Currency Exchange'*bool(X))
        for d in R: s.line(d['name'],d['gain'],rfg=GOOD,link=d['name'],pady=0); s.say(s.view,fits(d),9,DIM,pady=(0,4))
    # what the campaign gives for good
    def free(s):
        """Passive points you have not used in this plan's tree. The game's log knows the levels and quests since then."""
        q=s.plan.get('ask') or {}; n=q.get('points',s.plan.get('points',0)); L=s.log
        return n if None in(L.name,L.level,L.points,q.get('quest'),s.plan.get('level')) else max(0,n+L.points-q['quest']+max(0,L.level-s.plan['level']))
    def rows(s): return Q.left({d['id'] for d in s.gifts['list'] if d['have']},s.gifts['asc'],s.log,s.state.get('did',{}).get(s.log.name or '',())) if s.gifts else []
    def here(s): return [r for r in s.rows() if s.log.area in r.at.split()]
    def prize(s,r):
        if r.gives=='book': return '2 passive points'
        if r.gives<9: return '2 ascendancy points'
        o=[d['text'] for d in s.gifts['list'] if d['id']==r.gives]; return re.sub(r'^\+(\S+) to ',r'+\1 ',o[0]) if len(o)==1 else '+1 Charm Slot' if o and 'Charm Slot' in o[0] else 'your pick'
    def quests(s):
        A=s.log.act or max(r.act for r in Q.ROWS if r.level<=max(2,s.plan.get('level',1))); rows=s.rows(); here=s.here(); now=[r for r in rows if r.act==A and r not in here]; old=[r for r in rows if r.act<A and r not in here]; first=True
        todo=(s.coach.get('gems') or {}).get('todo') or []; dry,wait=(s.plan.get('mana') or [None,None])[:2]; dry=bool(dry and dry<60 or wait and wait>=.5 or any(d['gain']=='mana' or 'mana' in d['note'].lower() for d in todo))
        def tick(r): s.state.setdefault('did',{}).setdefault(s.log.name or '',[]).append(Q.key(r)); s.save(); s.show()
        for t,R in(('You are here',here),('Missed',old),('Act %d'%A if A<7 else 'Endgame',now)):
            if R: s.head(t); first=False
            for r in R[:5]:
                o=[d for d in s.gifts['list'] if d['id']==r.gives]; g=changes(o[0]) if len(o)==1 else []
                s.line('%s (%d)'%(r.where,r.level),s.prize(r),bold=True,rfg=GOOD,pady=0); w=s.say(s.view,r.what+''.join(' %s %+.1f%%.'%(t,v) for t,_,v in g),9,DIM,pady=(0,1 if len(o)>1 else 5)); w.config(cursor='hand2'); w.bind('<Button-1>',lambda e,r=r:tick(r))
                if len(o)>1:
                    o,why=Q.pick(o,dry)
                    for k,d in enumerate(o): v=', '.join('%s %+.1f%%'%(t.lower(),v) for t,_,v in changes(d)) or next((v for _,v in lines(d['text'],d) if v),''); s.line(('Take ' if not k and why is not None else 'Or ' if k else '')+d['name'],v,GOOD if not k and why is not None else DIM,GOOD if not k and why is not None else DIM,size=9,pady=0); s.say(s.view,d['text'].replace(' / ',', ')+('. '+why if not k and why else ''),8,DIM,pady=(0,3))
        if first: s.say(s.view,'Nothing left to get here.',10,GOOD)
        if s.log.points is not None: s.head('Quest passive points','%d of %d'%(s.log.points,Q.BOOKS))
        s.say(s.view,'Got one already? Click its text.',9,DIM,pady=(4,0))
    # a new plan, while this one stays on screen
    def auto(s,flip=1):
        """Looks at your character by itself in every new area, so that the item check knows what you wear. In a town it also plans again if something has changed."""
        s.state['auto']=bool(s.state.get('auto',True))^bool(flip); s.self_.config(fg=GOLD if s.state['auto'] else DIM); flip and s.save()
    def fetch(s,name):
        try: s.found=connect.character(name,False)
        except (SystemExit,Exception): pass # no net, a busy site or an old login: the next area is another chance
    def alone(s): return bool(s.state.get('auto') and s.log.name and connect.client() and connect.saved()) # it can look by itself
    def visit(s):
        if s.log.area!=s.place: s.place,s.new=s.log.area,True
        if s.new and time.time()-s.asked>60 and s.alone(): s.new=False; s.asked=time.time(); threading.Thread(target=s.fetch,args=(s.log.name,),daemon=True).start()
        c,s.found=s.found,None
        if not c: return
        s.dress(c)
        if not s.job and re.search('town|hideout',s.place or '',re.I) and connect.gist(c)!=connect.gist(json.load(open(s.out+'/input.json',encoding='utf8'))): s.optimize(c)
    def dress(s,c):
        """Tells the item check what you wear now, and asks it about your last item again if that changed."""
        if connect.gist(c)['equipment']==s.worn: return
        f=s.out+'/worn.json'; json.dump(c,open(f,'w',encoding='utf8')); t=s.last; s.check(f)
        if t: s.last=t; s.ask(t)
    def renew(s):
        """After an update nothing that was worked out before counts, and the first plan takes the longest. So that one is made right away, while you play."""
        try: old=json.load(open(s.out+'/road.json',encoding='utf8')).get('math'); c=json.load(open(s.out+'/input.json',encoding='utf8'))
        except (OSError,ValueError): return
        if old!=MATH: s.optimize(c)
    def optimize(s,c=None):
        """With c, a character that was just imported, it works in the background: at low priority, so that the game goes first, and your plan stays on screen until the new one is done."""
        if s.job: return
        end(s.tail); s.tail=None
        src=next((f for f in(s.out+'/'+n for n in('input.json','input.xml','build.txt')) if os.path.isfile(f)),None); q=s.plan.get('ask') or {}; new=os.path.join(os.path.dirname(s.out),time.strftime('%Y%m%d-%H%M%S'))
        if not src: s.note='The character file of this plan is gone. Make a new plan in the app.'; return s.show()
        os.makedirs(new,exist_ok=True); f=new+'/'+os.path.basename(src); json.dump(c,open(f,'w',encoding='utf8')) if c else shutil.copy2(src,f); s.note=''; fresh=not c and f.endswith('.json') and connect.client(); quest=q.get('quest')
        k=dict(out=new,weight=s.state.get('lean',WEIGHT),points=s.spare,quest=s.log.points if (fresh or c) and s.log.points is not None else None if quest is None else quest+s.spare-q.get('points',0),refund=q.get('limit'),want=', '.join(s.state['want']))
        s.job=dict(out=new,old=s.out,auto=c,seen=0,t=time.time(),say='Updating your plan' if c else 'Allow it in your browser' if fresh and not connect.saved() else 'Trying every set of skills',log=new+'/log.txt',p=subprocess.Popen([PY,'-I',H+'/optimize.py',f,'--auto','--last='+s.out]+['--fresh']*bool(fresh)+['--%s=%s'%x for x in k.items() if x[1] not in(None,'')],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=open(new+'/log.txt','wb'),creationflags=subprocess.CREATE_NO_WINDOW|(subprocess.BELOW_NORMAL_PRIORITY_CLASS if c else 0))); s.show()
    def watch(s):
        j=s.job; over=j['p'].poll() is not None; f=j['out']+'/plan.json'; t=os.stat(f).st_mtime_ns if os.path.isfile(f) else 0; fresh=t!=j.get('at',0); j['at']=t; done=fresh and connect.load(f).get('done')
        if t!=j['seen'] and (over or done or not j['auto']): j['seen']=t; s.load(j['out'])
        if over or done:
            s.job=None; s.tail=None if over else j # it goes on with what is for later, see trail()
            if over and (j['p'].returncode or not t):
                q=connect.load(f) if t else {}
                if not(q.get('sure') and q.get('steps')): s.note='That did not work. '+why(j['log']); return s.load(j['old'])
                s.note='Your plan is ready. Something after it did not work: '+why(j['log']) # it was on the screen already, so it stays
            s.state.update(out=j['out'],step=s.at,combo=s.press['boss'],clear=s.press['pack']); s.save(); s.check(); s.show()
        else: t,c=doing(s.plan if j['seen'] else {},j['say'],j['t']); s.title.config(text=t,fg=c)
    def trail(s):
        """The rest of a run whose plan is finished: the look at a later level comes in when it is there."""
        j=s.tail; over=j['p'].poll() is not None; t=os.stat(j['out']+'/plan.json').st_mtime_ns
        if t!=j['seen'] and s.out==j['out']: j['seen']=t; s.load(s.out)
        if over:
            s.tail=None
            if j['p'].returncode: s.note='Your plan is ready. The look at a later level did not work: '+why(j['log']); s.show()
    # the item check
    def check(s,gear=''): # gear: a newer import than the plan, for what you wear
        b=next((f for f in(s.out+'/'+n for n in('next.xml','input.xml','input.json')) if os.path.isfile(f)),''); s.item.config(text='Loading the item check...',fg=DIM); s.more.config(text=''); s.wear.pack_forget(); s.last=None; s.new=s.new or not gear # next.xml has the gems the plan told you to get
        f=gear or s.out+'/input.json'; s.worn=connect.gist(json.load(open(f,encoding='utf8')))['equipment'] if os.path.isfile(f) else None
        if s.p: s.p.kill()
        s.known={}; s.p=subprocess.Popen([PY,'-I',H+'/pob.py',ROOT+'/pob',H+'/lua/item.lua'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env={**os.environ,'IN':b,'W':str(s.state.get('lean',WEIGHT)),'COMBO':s.press['boss'],'CLEAR':s.press['pack'],'GEAR':gear},creationflags=subprocess.CREATE_NO_WINDOW)
        threading.Thread(target=s.listen,args=(s.p,),daemon=True).start()
    def listen(s,p):
        for l in p.stdout:
            l=l.decode('utf8','replace').strip()
            if l.startswith('ITEM '): s.q.put((p,l[5:].split('|')))
        s.q.put((p,['none','The item check stopped. It starts again when your gear changes, or when you open this again.']))
    def ask(s,t):
        try: s.p.stdin.write((t.replace('\r','').replace('\n','\1')+'\n').encode()); s.p.stdin.flush()
        except OSError: pass
    def tick(s):
        if not s.live: return
        n=U.GetClipboardSequenceNumber()
        if n!=s.seq and (s.game is None or front()==s.game):
            try: t=s.root.clipboard_get()
            except tk.TclError: t=None; s.miss+=1 # the game still holds it, or it is not text
            if t is not None or s.miss>3: s.seq=n; s.miss=0
            if t and t.startswith('Item Class:') and len(t)<20000: s.last=t; s.new=True; s.ask(t) # and look at what you wear, if that was a while ago
        elif n!=s.seq: s.seq=n # copied somewhere else: not ours to read
        while not s.q.empty():
            p,r=s.q.get()
            if p is s.p: s.result(r)
        if s.job: s.watch()
        elif s.tail: s.trail()
        s.ticks+=1
        if s.ticks%10==0:
            was=s.free()
            if s.log.read():
                if s.free()!=was: s.spare=s.free()
                s.show()
            s.visit()
        s.w.after(150,s.tick)
    def result(s,r):
        if r[0]=='tree': s.known[r[1]]=r[2:]; return s.card()
        s.wear.pack_forget()
        if r[0]=='ready': h,c,m='Hover an item, press Ctrl+C',DIM,''
        elif r[0]=='worn': h,c,m='Hover an item, press Ctrl+C',DIM,'Compared with what you wear now.'
        elif r[0]=='ok':
            d,l,b=map(float,r[3:6]); own,odd=beside(r[8].split('\2'),known(r[9])); rare=next((-1 if x[0]=='-' else 1 for x in own if '% rarity' in x),0); h,c=verdict(d,l,b,r[6],s.state.get('lean',WEIGHT),rare); m='Damage %+.0f%%    Life: small hits %+.0f%%, big hits %+.0f%%\n%s, instead of %s'%(d,l,b,CALLED.get(r[1],r[1]),r[2])+('\n'+r[7] if r[7:] and r[7] else '')+('\nNot in the score: '+'. '.join(own[:4])+(', and %d more'%(len(own)-4) if own[4:] else '') if own else '')+('\nNot in the math: '+'. '.join(odd[:2]) if odd else '')+('\nWatch out: '+r[6] if r[6] else ''); s.alone() or s.wear.pack(anchor='w',pady=(6,0))
        else: h,c,m=r[1],DIM,''
        s.item.config(text=h,fg=c,font=('Segoe UI Semibold',12) if r[0]=='ok' else ('Segoe UI',10)); s.more.config(text=m)
        if s.small and r[0]=='ok': s.title.config(text='%s: damage %+.0f%%, life %+.0f%%'%(h.split(':')[0],d,(l+b)/2),fg=c)
    def hide(s):
        """Down to the title bar and back. An item you check still shows up there."""
        s.small=not s.small; s.body.pack_forget() if s.small else s.body.pack(fill='x'); s.min.config(text='Show' if s.small else 'Hide'); s.title.config(text='PoE2 Respec',fg=DIM); s.later()
    def word(s,i):
        """What to search for in the game's tree. Small passives share their names, so then it is the big one next to it."""
        n=s.steps[i][3]; return s.steps[i][1].split(' (borrowed')[0] if n not in s.P or s.T['nodes'][str(n)].get('isNotable') else s.T['nodes'][str(landmark(n,s.own(i),s.T,s.P))]['name']
    def go(s,d):
        s.at=max(0,min(s.at+d,len(s.steps))); s.mid=s.pick=s.over=None; s.show()
        if s.out==s.state.get('out'): s.state['step']=s.at; s.save()
    def copy(s,t=None): s.root.clipboard_clear(); s.root.clipboard_append(t or s.word(s.at)); s.root.update(); s.seq=U.GetClipboardSequenceNumber()
    def keep(s): s.state.update(x=s.w.winfo_x(),y=s.w.winfo_y(),wide=s.width,tall=s.fixed); s.save(); s.later()
    def close(s):
        s.live=False; s.p.kill()
        end(s.job); end(s.tail)
        s.w.destroy(); s.done()
