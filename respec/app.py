"""PoE2 Respec window: your last plan, and a box for a new build. All the work happens in optimize.py."""
import ctypes,json,os,re,shutil,subprocess,sys,time,tkinter as tk
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import connect; from calc import WEIGHT; from look import BAD,BG,CARD,DIM,FG,GOLD,GOOD,WIDE,Look,doing; from overlay import Overlay,end,page; from paint import icon,pill; from trees import placed,tree
DATA=os.path.join(os.environ['LOCALAPPDATA'],'PoE2Respec'); PY=os.path.join(os.path.dirname(sys.executable),'python.exe'); HINT='Paste a build link or code'
def documents(): b=ctypes.create_unicode_buffer(260); ctypes.windll.shell32.SHGetFolderPathW(None,5,None,0,b); return b.value
class App(Look):
    def __init__(s,r):
        s.r,s.proc,s.tail,s.out,s.plan=r,None,None,None,None; r.title('PoE2 Respec'); r.config(bg=BG); r.minsize(WIDE+48,260); r.protocol('WM_DELETE_WINDOW',s.close); s.fonts(r); s.note=('',DIM); s.open=False
        s.icon=[tk.PhotoImage(data=icon(n).png()) for n in(64,32,16)]; r.iconphoto(True,*s.icon)
        s.w,s.points,s.refund,s.auto,s.free=WEIGHT,None,None,True,False; s.src,s.want,s.combo,s.clear=(tk.StringVar() for _ in range(4)); s.port,s.f=s.scroll(r,-8); s.f.config(padx=24,pady=20); s.port.config(width=WIDE+48); s.port.pack(fill='both',expand=True)
        s.least=WIDE; s.f.bind('<Configure>',lambda e:r.after_idle(s.grown),add='+'); s.port.bind('<Configure>',s.sized,add='+') # as big as what is in it, until you drag it to another size
        try: s.state=json.load(open(DATA+'/state.json',encoding='utf8')); s.last()
        except (OSError,ValueError,KeyError): s.state={}
        s.show(); s.state.get('win') and r.geometry(s.state['win']); s.src.trace_add('write',lambda *_:s.buttons()); r.bind('<Return>',lambda e:s.start()); r.update_idletasks(); ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(int(r.frame(),16)),20,ctypes.byref(ctypes.c_int(1)),4) # a dark title bar
        r.after(50,s.again)
    def again(s):
        """Back to the overlay if that is what you had open the last time, also after an update. Only the overlay saves x."""
        if s.plan and s.state.get('over','x' in s.state): s.play()
    def grown(s):
        s.r.update_idletasks(); w=s.f.winfo_reqwidth()-48
        if w>s.width: s.least=s.width=-(-w//12)*12; s.r.minsize(s.least+48,260); return s.show() # big letters need more room
        s.port.config(width=s.width+48,height=min(s.f.winfo_reqheight(),s.r.winfo_screenheight()-120))
    def sized(s,e):
        w=max(s.least,min(2*WIDE,(e.width-48)//12*12))
        if w!=s.width: s.width=w; s.show()
    def shape(s):
        """Remembers the size you gave the window."""
        r=s.r; mine=r.winfo_width(),r.winfo_height()
        if s.state.get('out') and r.state()=='normal' and mine!=(r.winfo_reqwidth(),r.winfo_reqheight()): s.state['win']='%dx%d'%mine; s.save()
    # what is on screen
    def show(s):
        for x in s.f.winfo_children(): x.destroy()
        tk.Frame(s.f,bg=BG,width=s.width).pack(); p=s.plan
        if p:
            n,b,a=len(p['take']),p['before']['ehp'],p['after']['ehp']; s.say(s.f,'%s, level %d'%(p['ascendancy'] or p['class'],p['level']),17,bold=True)
            if n:
                row=tk.Frame(s.f,bg=BG); row.pack(fill='x',pady=(8,0))
                for t,v in(('damage',p['dmg']*100),('life',(a/b-1)*100 if b else 0)): s.say(row,'%+.0f%%'%v,13,GOOD if v>=0 else BAD,True,side='left'); s.say(row,t,10,DIM,side='left',padx=(6,18))
            s.say(s.f,'%d passives to take, %d to refund'%(n,len(p['refund']))+(', %d to change'%len(p['change']) if p.get('change') else '') if n or p.get('change') else 'Nothing beats the tree you have.',10,DIM,pady=(4,14)); s.main=tk.Frame(s.f,bg=BG); s.main.pack(fill='x')
            row=tk.Frame(s.f,bg=BG); row.pack(fill='x',pady=(12,0))
            for t,c in os.path.isfile(s.out+'/plan.html') and(('Full plan',lambda:page(s.out+'/plan.html')),('Add to Build Planner',s.planner),('Folder',lambda:os.startfile(s.out))) or(): s.link(row,t,c,DIM,side='left',padx=(0,18))
            for v,f,t in s.better: s.say(s.f,'%s%s, from skills you have:'%(t,' (%+.0f%%)'%((f['best']/f['now']-1)*100) if f['now'] else ''),9,DIM,pady=(14,2)); s.say(s.f,f['text'])
            if s.better: s.chip(s.f,'Make a plan with this',FG,CARD,s.switch).pack(anchor='w',pady=(8,0))
            tk.Frame(s.f,bg=CARD,height=1).pack(fill='x',pady=18)
        else: s.say(s.f,'Your build',17,bold=True); s.say(s.f,'From pobb.in, poe.ninja, or Path of Building.',10,DIM,pady=(4,14)); s.main=None
        row=tk.Frame(s.f,bg=BG); row.pack(fill='x'); s.box=s.field(row,s.src,s.width-70,HINT); s.chip(row,'Paste',FG,CARD,s.paste,wide=62,high=36).pack(side='right')
        s.go=tk.Frame(s.f,bg=BG); s.go.pack(fill='x',pady=(10,0)); s.link(s.f,'Fewer options' if s.open else 'Options',s.flip,DIM,pady=(12,0))
        if s.open: s.options()
        s.msg=s.say(s.f,s.note[0],9,s.note[1],pady=(8,0)) if s.note[0] else None; s.buttons()
    def field(s,at,var,wide=None,hint=''):
        """A line to type in. The hint stands in it for as long as it is empty."""
        full=not wide; wide=wide or s.width; b=tk.Frame(at,bg=BG,width=wide,height=36); tk.Label(b,image=pill(wide,36,CARD,BG),bg=BG,bd=0).place(x=0,y=0); b.pack(side='top' if full else 'left',pady=(4 if full else 0,0)); e=tk.Entry(b,textvariable=var,bg=CARD,fg=FG,insertbackground=FG,relief='flat',bd=0,font=s.font,highlightthickness=0); e.place(x=12,y=7,width=wide-24,height=22)
        h=tk.Label(b,text=hint,bg=CARD,fg=DIM,font=s.font,bd=0,cursor='xterm'); h.bind('<Button-1>',lambda _:e.focus()); look=lambda *_:e.winfo_exists() and (h.place_forget() if var.get() else h.place(x=12,y=7)); var.trace_add('write',look); look(); return e
    def buttons(s):
        """One gold button: play, or make a plan as soon as there is a new build in the box."""
        new=bool(s.src.get().strip()) and not s.proc; say='Make a plan' if new or not s.plan else 'Update my plan'
        for at,t,gold,c in((s.main,'Open the overlay',not new,s.play),(s.go,say,new or not s.plan,s.start)):
            if at is None or not at.winfo_exists(): continue
            for x in at.winfo_children(): x.destroy()
            if s.proc and at is s.go: s.busy=s.say(at,'',10,GOLD)
            else: s.chip(at,t,BG if gold else FG,GOLD if gold else CARD,c,wide=s.width,high=38).pack()
    def options(s):
        def row(t): r=tk.Frame(s.f,bg=BG); r.pack(fill='x',pady=(10,0)); s.say(r,t,10,DIM,side='left'); return r
        def pick(t,k,all):
            r=row(t); now=getattr(s,k); near=min(all,key=lambda x:abs(x[1]-now))[1]
            for n,v in reversed(all): s.chip(r,n,FG if v==near else DIM,CARD if v==near else BG,lambda v=v:s.set(k,v)).pack(side='right',padx=(4,0))
        def count(t,k,low,high,none=None):
            r=row(t); v=getattr(s,k); up=lambda d:s.set(k,low if v is None and d>0 else None if none and v is not None and v+d<low else v if v is None else max(low,min(high,v+d)))
            s.chip(r,'+',FG,CARD,lambda:up(1),wide=30).pack(side='right'); s.say(r,none if v is None else str(v),10,wrap=0,side='right',padx=10); s.chip(r,'\u2212',FG,CARD,lambda:up(-1),wide=30).pack(side='right')
        pick('What matters more','w',(('Life',.2),('Both',.5),('Damage',WEIGHT))); count('Refund at most','refund',0,60,'No limit'); count('Free passive points','points',0,130,'Auto' if s.plan and not s.src.get().strip() else 'None'); pick('Your combo','auto',(('Find it for me',True),('I type it',False)))
        if s.auto: s.say(s.f,'Skills you want to play with',10,DIM,pady=(12,0)); s.field(s.f,s.want,hint='Like: Shroud, Blade Vortex')
        else:
            for t,v,h in(('On a boss',s.combo,'Like: Shroud, Dagger Stab x4, Dodge 2s'),('On packs',s.clear,'Like: Fire Trap x2, Cobra Lash')): s.say(s.f,t,10,DIM,pady=(12,0)); s.field(s.f,v,hint=h)
            pick('Passives with no known value','free',(('Keep',False),('May go',True)))
    def set(s,k,v): setattr(s,k,v); s.show()
    def flip(s): s.open=not s.open; s.show()
    def tell(s,t,c=DIM): s.note=(t,c); s.show()
    # what the buttons do
    def wishes(s): return dict(lean=s.w,want=[x.strip() for x in s.want.get().split(',') if x.strip()])
    def save(s): json.dump(s.state,open(DATA+'/state.json','w',encoding='utf8'))
    def play(s):
        f=s.out+'/plan.json'; p=connect.load(f)
        if p['steps'] and len(p['steps'][0])<4: p['steps']=placed(p,tree(p['class'],p['ascendancy']))[1]; json.dump(p,open(f,'w',encoding='utf8')) # a plan from before the map
        s.shape(); s.state['over']=True; s.save(); s.r.withdraw(); s.proc and s.state.update(s.wishes()); o=Overlay(s.r,s.out,s.state,s.save,s.back)
        if s.proc: o.job=dict(out=s.out,old=s.old,auto=None,seen=0,t=s.t,say='Working on it',log=s.out+'/log.txt',p=s.proc); s.proc=None # still working on the rest: the overlay shows it as it comes in
        elif s.tail: o.tail=dict(s.tail,seen=0); s.tail=None
    def last(s):
        s.out=s.state['out']; s.w=s.state.get('lean',WEIGHT); s.combo.set(s.state.get('combo','')); s.clear.set(s.state.get('clear','')); s.want.set(', '.join(s.state.get('want') or [])); s.ready()
    def back(s): s.state['over']=False; s.save(); s.last(); s.show(); s.r.deiconify()
    def paste(s):
        try: s.src.set(s.r.clipboard_get().strip())
        except tk.TclError: pass
    def start(s):
        t=s.src.get().strip().strip('"'); q=(s.plan or {}).get('ask') or {}; old=s.out
        if s.proc: return
        if not t: t=next((f for f in(s.out+'/'+n for n in('input.json','input.xml','build.txt')) if os.path.isfile(f)),'') if s.plan else ''; mine=bool(t)
        else: mine=False
        end(s.tail); s.tail=None
        if not t: return s.tell('Paste a build first.' if not s.plan else 'The character of this plan is gone. Paste your build again.',BAD)
        if re.match(r'(www\.)?(pobb\.in|poe\.ninja)/',t): t='https://'+t
        s.out=os.path.join(DATA,time.strftime('%Y%m%d-%H%M%S')); os.makedirs(s.out,exist_ok=True); f=s.out+'/build.txt'
        if os.path.isfile(t): f=s.out+('/input'+t[t.rindex('.'):].lower() if t.lower().endswith(('.xml','.json')) else '/build.txt'); shutil.copyfile(t,f) # a saved Path of Building build or character file
        else: open(f,'w',encoding='utf8').write(t)
        k=dict(out=s.out,weight=s.w,refund=s.refund,points=s.points or 0,**(dict(want=s.want.get().strip()) if s.auto else dict(combo=s.combo.get().strip(),clear=s.clear.get().strip())))
        if mine: k.update(last=old,quest=q.get('quest') if s.points is None else None) # the same character: free points follow from the level, and the last plan is where the search starts
        s.old=old; s.t=time.time(); s.proc=subprocess.Popen([PY,'-I',H+'/optimize.py',f]+['--auto']*s.auto+['--free']*(s.free and not s.auto)+['--fresh']*bool(mine and f.endswith('.json') and connect.client() and connect.saved())+['--%s=%s'%x for x in k.items() if x[1] not in(None,'')],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=open(s.out+'/log.txt','wb'),creationflags=subprocess.CREATE_NO_WINDOW)
        s.note=('',DIM); s.seen=0; s.show(); s.wait()
    def wait(s):
        if not s.proc: return
        f=s.out+'/plan.json'; t=os.stat(f).st_mtime_ns if os.path.isfile(f) else 0
        q=connect.load(f) if t!=s.seen else {}
        if s.proc.poll() is None and not q.get('done'):
            if t!=s.seen: # the plan grows while the rest is still being worked out
                s.seen=t; s.doing=q
                if q.get('steps') and 'after' in q: s.ready(); s.show()
            t,c=doing(s.doing if s.seen else {},'Trying every set of skills' if s.auto else 'Trying thousands of trees',s.t); s.busy.config(text=t,fg=c); return s.r.after(200,s.wait)
        code=s.proc.returncode; s.tail=None if s.proc.returncode is not None else dict(p=s.proc,out=s.out,log=s.out+'/log.txt'); s.proc=None # what is left is for later, see quiet() in calc.py
        if code or not os.path.isfile(s.out+'/plan.html'):
            e=open(s.out+'/log.txt',encoding='utf8',errors='replace').read().strip().splitlines(); s.out=s.old; s.plan and s.ready(); return s.tell('That did not work. '+(e[-1][:400] if e else 'No reason was given.'),BAD)
        q=connect.load(s.out+'/plan.json')['press']; s.combo.set(q['boss']); s.clear.set(q['pack'])
        s.state.update(out=s.out,step=0,combo=q['boss'],clear=q['pack'],**s.wishes()); s.save(); s.src.set(''); s.ready(); s.tell('Your new plan is ready.',GOOD)
    def ready(s):
        p=s.plan=connect.load(s.out+'/plan.json'); s.better=[(v,f,t) for v,f,t in((s.combo,p.get('better'),'Stronger on a boss'),(s.clear,p.get('better_clear'),'Clears faster while you walk')) if f]
    def switch(s):
        [v.set(f['text']) for v,f,t in s.better]; s.auto=False; s.src.set(''); s.start()
    def planner(s):
        g=documents()+'/My Games/Path of Exile 2'
        if not os.path.isdir(g): return s.tell('Path of Exile 2 was not found in your Documents. The file is plan.build in the folder.',BAD)
        d=g+'/BuildPlanner'; os.makedirs(d,exist_ok=True); n=next(n for n in('Respec %d.build'%i for i in range(1,10**6)) if not os.path.exists(d+'/'+n))
        q=json.load(open(s.out+'/plan.build',encoding='utf8')); q['name']='%s (%s)'%(q['name'],n[:-6]); json.dump(q,open(d+'/'+n,'w',encoding='utf8'),indent=1)
        s.tell('Added as "%s". Open the Build Planner in the game to use it.'%q['name'],GOOD)
    def close(s):
        s.shape()
        s.proc and end(dict(p=s.proc)); end(s.tail)
        s.r.destroy()
if __name__=='__main__':
    ctypes.windll.shcore.SetProcessDpiAwareness(1); r=tk.Tk(); App(r); r.mainloop()
