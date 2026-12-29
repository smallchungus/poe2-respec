"""PoE2 Respec window: paste a build, get the picture and steps. All the work happens in optimize.py."""
import ctypes,json,os,re,shutil,subprocess,sys,threading,time,tkinter as tk
from tkinter import messagebox,ttk
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from overlay import Overlay; from optimize import placed,tree
DATA=os.path.join(os.environ['LOCALAPPDATA'],'PoE2Respec'); PY=os.path.join(os.path.dirname(sys.executable),'python.exe')
class App:
    def __init__(s,r):
        s.r,s.proc,s.out=r,None,None; r.title('PoE2 Respec'); r.resizable(False,False); r.protocol('WM_DELETE_WINDOW',s.close)
        f=ttk.Frame(r,padding=16); f.grid(); g=lambda w,row,col=0,**k:(w.grid(row=row,column=col,sticky=k.pop('sticky','w'),pady=5,**k),w)[1]
        g(ttk.Label(f,text='Paste a pobb.in or poe.ninja build link, or a Path of Building code'),0,columnspan=3)
        s.src=g(ttk.Entry(f,width=62),1,columnspan=2); s.src.focus(); g(ttk.Button(f,text='Paste',command=s.paste),1,2)
        g(ttk.Label(f,text='What matters more'),2); b=g(ttk.Frame(f),2,1,columnspan=2); s.w=tk.DoubleVar(value=50); s.combo,s.clear,s.want,s.gem=(tk.StringVar() for _ in range(4))
        ttk.Label(b,text='Defence').pack(side='left'); ttk.Scale(b,from_=0,to=100,variable=s.w,length=240).pack(side='left',padx=8); ttk.Label(b,text='Damage').pack(side='left')
        s.pts,s.ref,s.free,s.auto=tk.StringVar(value='0'),tk.StringVar(value='10'),tk.BooleanVar(),tk.BooleanVar(value=True)
        g(ttk.Label(f,text='Unspent passive points (the + number in the game)'),3); g(ttk.Spinbox(f,from_=0,to=130,textvariable=s.pts,width=6),3,1)
        g(ttk.Label(f,text='Most points to refund'),4); g(ttk.Spinbox(f,from_=0,to=60,textvariable=s.ref,width=6),4,1)
        g(ttk.Label(f,text='What you press on a boss (with the box below unticked)'),6); g(ttk.Entry(f,width=44,textvariable=s.combo),6,1,columnspan=2); g(ttk.Label(f,text='Like: Shroud, Dagger Stab x4, Dodge 2s. Count the hits you really land before you have to move.',foreground='#666'),7,1,columnspan=2)
        g(ttk.Label(f,text='What you press on packs (with the box below unticked)'),8); g(ttk.Entry(f,width=44,textvariable=s.clear),8,1,columnspan=2); g(ttk.Label(f,text='Like: Fire Trap x2, Cobra Lash. The last one without a cooldown is repeated until they are dead.',foreground='#666'),9,1,columnspan=2)
        g(ttk.Checkbutton(f,text='May also refund passives the calculator sees no value in (check these yourself)',variable=s.free),5,columnspan=3)
        g(ttk.Label(f,text='Skills you want to play with (optional)'),11); g(ttk.Entry(f,width=44,textvariable=s.want),11,1,columnspan=2); g(ttk.Label(f,text='Like: Shroud, Blade Vortex. One you are too low for becomes a goal for later.',foreground='#666'),12,1,columnspan=2)
        g(ttk.Label(f,text='Level of your best uncut skill gem (optional)'),13); g(ttk.Spinbox(f,from_=1,to=20,textvariable=s.gem,width=6),13,1)
        g(ttk.Checkbutton(f,text='Work out the best combos for me, and plan the tree for those',variable=s.auto),10,columnspan=3)
        s.go=g(ttk.Button(f,text='Find a better tree',command=s.start),15); s.bar=g(ttk.Progressbar(f,mode='indeterminate',length=330),15,1,columnspan=2)
        s.msg=g(ttk.Label(f,wraplength=560,justify='left'),16,columnspan=3); b=g(ttk.Frame(f),17,columnspan=3)
        s.after=[ttk.Button(b,text=t,command=c,state='disabled') for t,c in(('Play with overlay',s.play),('Show picture and steps',lambda:os.startfile(s.out+'/plan.html')),('Add to Build Planner',s.planner),('Open folder',lambda:os.startfile(s.out)))]
        for x in s.after: x.pack(side='left',padx=(0,8))
        s.tip=g(ttk.Label(f,wraplength=560,justify='left'),18,columnspan=3); s.use=g(ttk.Button(f,text='Make a plan with this',command=s.switch),19,columnspan=3); s.use.grid_remove()
        r.bind('<Return>',lambda e:s.start())
        try: s.state=json.load(open(DATA+'/state.json',encoding='utf8')); s.last()
        except (OSError,ValueError,KeyError): s.state={}
    def save(s): json.dump(s.state,open(DATA+'/state.json','w',encoding='utf8'))
    def play(s):
        f=s.out+'/plan.json'; p=json.load(open(f,encoding='utf8'))
        if p['steps'] and len(p['steps'][0])<4: p['steps']=placed(p,tree(p['class'],p['ascendancy']))[1]; json.dump(p,open(f,'w',encoding='utf8')) # a plan from before the map
        s.r.withdraw(); Overlay(s.r,s.out,s.state,s.save,s.back)
    def last(s):
        s.out=s.state['out']; s.combo.set(s.state.get('combo','')); s.clear.set(s.state.get('clear','')); s.want.set(', '.join(s.state.get('want') or [])); s.gem.set(s.state.get('gem') or ''); s.ready('Your last plan. ')
    def back(s): s.last(); s.r.deiconify()
    def paste(s):
        try: t=s.r.clipboard_get().strip()
        except tk.TclError: return
        s.src.delete(0,'end'); s.src.insert(0,t)
    def start(s):
        t=s.src.get().strip()
        if s.proc or not t: return
        if not(s.pts.get().isdigit() and s.ref.get().isdigit()): return messagebox.showerror('PoE2 Respec','Points must be whole numbers.')
        if s.gem.get().strip() and not s.gem.get().strip().isdigit(): return messagebox.showerror('PoE2 Respec','The gem level must be a whole number.')
        if re.match(r'(www\.)?(pobb\.in|poe\.ninja)/',t): t='https://'+t
        s.out=os.path.join(DATA,time.strftime('%Y%m%d-%H%M%S')); os.makedirs(s.out,exist_ok=True); f=s.out+'/build.txt'; t=t.strip('"')
        if os.path.isfile(t) and t.lower().endswith(('.xml','.json')): f=s.out+'/input'+t[t.rindex('.'):].lower(); shutil.copyfile(t,f) # a saved Path of Building build or character file
        else: open(f,'w',encoding='utf8').write(t)
        s.proc=subprocess.Popen([PY,'-I',H+'/optimize.py',f,'--out',s.out,'--weight','%.2f'%(s.w.get()/100),'--points',s.pts.get(),'--refund',s.ref.get()]+['--free']*s.free.get()+['--auto']*s.auto.get()+['--%s=%s'%(k,v.get().strip()) for k,v in((('want',s.want),('gem',s.gem)) if s.auto.get() else (('combo',s.combo),('clear',s.clear))) if v.get().strip()],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
        s.used=dict(combo=s.combo.get().strip(),clear=s.clear.get().strip()); s.go['state']='disabled'; s.bar.start(12); s.msg['text']='Testing combos and thousands of trees. This takes '+('about four minutes the first time, and less after that.' if s.auto.get() else 'about a minute.')
        for x in s.after+[s.use]: x['state']='disabled'
        res=[]; th=threading.Thread(target=lambda:res.append(s.proc.communicate()),daemon=True); th.start(); s.wait(th,res)
    def wait(s,th,res):
        if th.is_alive(): return s.r.after(200,s.wait,th,res)
        code,s.proc=s.proc.returncode,None; s.go['state']=s.use['state']='normal'; s.bar.stop()
        if code or not os.path.isfile(s.out+'/plan.html'):
            e=res[0][1].decode('utf8','replace').strip().splitlines() if res else []; s.msg['text']='That did not work. '+(e[-1][:400] if e else 'No reason was given.'); return
        q=json.load(open(s.out+'/plan.json',encoding='utf8'))['press']; s.used=dict(combo=q['boss'],clear=q['pack']); s.combo.set(q['boss']); s.clear.set(q['pack'])
        s.state.update(out=s.out,step=0,**s.used,w=s.w.get()/100,want=[x.strip() for x in s.want.get().split(',') if x.strip()],gem=int(s.gem.get() or 0) or None); s.save(); s.ready(''); os.startfile(s.out+'/plan.html')
    def ready(s,pre):
        p=json.load(open(s.out+'/plan.json',encoding='utf8')); b,a=p['before']['ehp'],p['after']['ehp']; n=len(p['take'])
        s.msg['text']=pre+'%s: damage %+.1f%%, effective life %+.1f%%. %d to take, %d to refund.'%(p['ascendancy'] or p['class'],p['dmg']*100,(a/b-1)*100 if b else 0,n,len(p['refund'])) if n else 'No change found that beats this tree.'
        for x in s.after: x['state']='normal'
        s.better=[(v,f,t) for v,f,t in((s.combo,p.get('better'),'Stronger on a boss'),(s.clear,p.get('better_clear'),'Clears faster while you walk')) if f]
        s.tip['text']='\n'.join('%s, from skills you have%s:\n%s'%(t,' (%+.0f%%)'%((f['best']/f['now']-1)*100) if f['now'] else '',f['text']) for v,f,t in s.better); s.use.grid() if s.better else s.use.grid_remove()
    def switch(s):
        [v.set(f['text']) for v,f,t in s.better]; s.src.delete(0,'end'); s.src.insert(0,next(f for f in(s.out+'/input'+e for e in('.xml','.json')) if os.path.isfile(f))); s.start()
    def planner(s):
        b=ctypes.create_unicode_buffer(260); ctypes.windll.shell32.SHGetFolderPathW(None,5,None,0,b); g=b.value+'/My Games/Path of Exile 2'
        if not os.path.isdir(g): return messagebox.showinfo('PoE2 Respec','Path of Exile 2 was not found in your Documents. The file is plan.build in the folder that opens with "Open folder".')
        d=g+'/BuildPlanner'; os.makedirs(d,exist_ok=True); n=next(n for n in('Respec %d.build'%i for i in range(1,10**6)) if not os.path.exists(d+'/'+n))
        q=json.load(open(s.out+'/plan.build',encoding='utf8')); q['name']='%s (%s)'%(q['name'],n[:-6]); json.dump(q,open(d+'/'+n,'w',encoding='utf8'),indent=1)
        messagebox.showinfo('PoE2 Respec','Added as "%s". Open the Build Planner in the game to use it.'%q['name'])
    def close(s):
        if s.proc: subprocess.run(['taskkill','/T','/F','/PID',str(s.proc.pid)],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
        s.r.destroy()
if __name__=='__main__':
    ctypes.windll.shcore.SetProcessDpiAwareness(1); r=tk.Tk(); App(r); r.mainloop()
