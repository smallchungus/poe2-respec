"""Small always-on-top panel for playing: the next respec step, and an item check after your own Ctrl+C in the game.
It sends nothing to the game, and reads the clipboard once per copy, only while the game is the front window."""
import ctypes,os,queue,subprocess,sys,threading,tkinter as tk
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from optimize import layout,tree
PY=os.path.join(os.path.dirname(sys.executable),'python.exe'); U=ctypes.windll.user32
BG,FG,DIM,GOOD,BAD,MIX='#12141a','#e8e6e0','#9a988f','#3ddc84','#ff6b6b','#e8c15a'; MW,MH,ZOOM=340,250,.16 # map size, and pixels per tree unit
def verdict(d,life,hit,warn):
    """Percent changes -> (headline, colour). Defence is the mean of effective life and biggest hit survived."""
    s=(life+hit)/2
    if 'needs level' in warn or 'short ' in warn: return "Can't wear it yet",MIX
    if abs(d)<.5 and abs(s)<.5: return 'No real change',DIM
    if d>-.5 and s>-.5: return 'Better',GOOD
    if d<.5 and s<.5: return 'Worse',BAD
    return ('More damage, less defence' if d>0 else 'More defence, less damage'),MIX
def front():
    b=ctypes.create_unicode_buffer(200); U.GetWindowTextW(ctypes.c_void_p(U.GetForegroundWindow()),b,200); return b.value
class Overlay:
    def __init__(s,root,build,steps,state,save,done,weight=.5,combo='',clear='',plan=None,game='Path of Exile 2'):
        s.root,s.steps,s.state,s.save,s.done,s.game=root,steps,state,save,done,game; s.q=queue.Queue(); s.seq=U.GetClipboardSequenceNumber(); s.live=True; s.miss=0
        w=s.w=tk.Toplevel(root,bg=BG); w.overrideredirect(True); w.attributes('-topmost',True,'-alpha',.96); w.geometry('+%d+%d'%(state.get('x',20),state.get('y',160)))
        L=lambda p,**k:tk.Label(p,bg=BG,fg=k.pop('fg',FG),justify='left',anchor='w',wraplength=330,**k)
        B=lambda p,t,c:tk.Button(p,text=t,command=c,bg='#262a35',fg=FG,activebackground='#39404f',activeforeground=FG,relief='flat',bd=0,padx=8,pady=2,takefocus=0)
        f=tk.Frame(w,bg=BG,padx=10,pady=8); f.pack(); bar=tk.Frame(f,bg=BG); bar.pack(fill='x'); t=L(bar,text='PoE2 Respec  (drag here)',fg=DIM,font=('Segoe UI',8)); t.pack(side='left',fill='x',expand=True); B(bar,'X',s.close).pack(side='right')
        t.bind('<Button-1>',lambda e:setattr(s,'grab',(e.x_root-w.winfo_x(),e.y_root-w.winfo_y()))); t.bind('<B1-Motion>',lambda e:w.geometry('+%d+%d'%(e.x_root-s.grab[0],e.y_root-s.grab[1]))); t.bind('<ButtonRelease-1>',lambda e:s.keep())
        s.head=L(f,font=('Segoe UI',12,'bold')); s.text=L(f,font=('Segoe UI',9))
        press=s.press='\n'.join(t+x for t,x in(('Boss: ',combo),('Packs: ',clear)) if x)
        if press: L(f,text=press,font=('Segoe UI',9),fg=MIX).pack(fill='x',pady=(0,4))
        if steps:
            s.head.pack(fill='x'); s.text.pack(fill='x'); r=tk.Frame(f,bg=BG); r.pack(fill='x',pady=(4,6)); s.nav=[B(r,'Back',lambda:s.go(-1)),B(r,'Copy name',s.copy),B(r,'Map',s.fold),B(r,'Done, next',lambda:s.go(1))]
            for b in s.nav: b.pack(side='left',padx=(0,6))
            s.plan=plan if plan and len(steps[0])>3 else None; s.map=tk.Canvas(f,width=MW,height=MH,bg='#0b0c10',highlightthickness=0); s.under=r
            if s.plan: s.T=tree(); s.P,s.E=layout(s.T)
        s.item=L(f,font=('Segoe UI',12,'bold'),fg=DIM,text='Loading your build...'); s.item.pack(fill='x'); s.more=L(f,font=('Segoe UI',9)); s.more.pack(fill='x'); s.wear=B(f,'I put it on',lambda:s.ask('WEAR'))
        s.show(); w.update_idletasks(); h=ctypes.c_void_p(int(w.frame(),16)); U.SetWindowLongW(h,-20,U.GetWindowLongW(h,-20)|0x08000080) # never takes focus from the game
        s.p=subprocess.Popen([PY,'-I',H+'/pob.py',H+'/pob',H+'/item.lua'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env={**os.environ,'IN':build,'W':str(weight),'COMBO':combo,'CLEAR':clear},creationflags=subprocess.CREATE_NO_WINDOW)
        threading.Thread(target=s.listen,daemon=True).start(); s.tick()
    def listen(s):
        for l in s.p.stdout:
            l=l.decode('utf8','replace').strip()
            if l.startswith('ITEM '): s.q.put(l[5:].split('|'))
        s.q.put(['none','The item check stopped. Close this and start it again.'])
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
            if t and t.startswith('Item Class:') and len(t)<20000: s.ask(t)
        elif n!=s.seq: s.seq=n # copied somewhere else: not ours to read
        while not s.q.empty(): s.result(s.q.get())
        s.w.after(150,s.tick)
    def result(s,r):
        s.wear.pack_forget()
        if r[0]=='ready': h,c,m='Hover an item, press Ctrl+C',FG,'Compared for %s. Uses the gear from when you made the plan.'%('the combos above' if s.press else r[1])
        elif r[0]=='worn': h,c,m='Saved',GOOD,'New items are now compared with this one, until you close the overlay.'
        elif r[0]=='ok':
            d,l,b=map(float,r[3:6]); h,c=verdict(d,l,b,r[6]); m='%s, now %s\nDamage %+.1f%%   Life %+.1f%%   Biggest hit %+.1f%%'%(r[1],r[2],d,l,b)+('\nWatch out: '+r[6] if r[6] else ''); s.wear.pack(anchor='w',pady=(4,0))
        else: h,c,m=r[1],DIM,''
        s.item.config(text=h,fg=c); s.more.config(text=m)
    def fold(s): s.state['map']=not s.state.get('map',True); s.show(); s.save()
    def draw(s,i):
        """The tree around this step, turned the same way as in the game, and the whole tree small in the corner."""
        c=s.map; c.delete('all')
        if not s.plan or i>=len(s.steps) or s.steps[i][3] not in s.P or not s.state.get('map',True): return c.pack_forget()
        c.pack(fill='x',pady=(0,6),after=s.under); P,N=s.P,s.T['nodes']; t=s.steps[i][3]; ring=GOOD if s.steps[i][0]=='take' else BAD
        own={n['id'] for n in s.plan['orig']}|set(s.plan['starts'])
        for a,_,_,n,*_ in s.steps[:i]: own.add(n) if a=='take' else own.discard(n)
        k=ZOOM; X=lambda n:(MW/2+(P[n][0]-P[t][0])*k,MH/2+(P[n][1]-P[t][1])*k); see={n for n in P if abs(P[n][0]-P[t][0])*k<MW and abs(P[n][1]-P[t][1])*k<MH}
        for a,b in sorted(s.E,key=lambda e:e[0] in own and e[1] in own):
            if a in see and b in see: on=a in own and b in own; c.create_line(*X(a),*X(b),fill='#d8b45a' if on else '#39404f',width=3 if on else 1)
        for n in sorted(see,key=lambda n:n==t):
            x,y=X(n); q=N[str(n)]; r=9 if q.get('isNotable') else 5; c.create_oval(x-r,y-r,x+r,y+r,fill='#d8b45a' if n in own else '#2b303b',outline=BG)
            if q.get('isNotable') and n!=t: c.create_text(x,y+16,text=q['name'],fill=FG if n in own else DIM,font=('Segoe UI',8))
        c.create_oval(MW/2-15,MH/2-15,MW/2+15,MH/2+15,outline=ring,width=4); c.create_line(MW/2,MH/2-46,MW/2,MH/2-18,fill=ring,width=4,arrow='last')
        # the corner: your whole tree, and a dot for where this is
        m=[P[n] for n in own if n in P]+[P[t]]; x0,y0=min(x for x,_ in m),min(y for _,y in m); z=(MW*.26)/max(max(x for x,_ in m)-x0,max(y for _,y in m)-y0,1); w=MW*.26+12; o=MW-w
        c.create_rectangle(o,0,MW,w,fill=BG,outline='#39404f'); S=lambda n:(o+6+(P[n][0]-x0)*z,6+(P[n][1]-y0)*z)
        for a,b in s.E:
            if a in own and b in own: c.create_line(*S(a),*S(b),fill='#d8b45a')
        for n in s.plan['starts'][:1]:
            if n in P: x,y=S(n); c.create_oval(x-3,y-3,x+3,y+3,fill=FG); c.create_text(x,y+9,text='start',fill=FG,font=('Segoe UI',7))
        x,y=S(t); c.create_oval(x-5,y-5,x+5,y+5,fill=ring,outline=FG)
    def show(s):
        if not s.steps: return
        i=s.state['step']=max(0,min(s.state.get('step',0),len(s.steps)))
        s.draw(i)
        if i==len(s.steps): s.head.config(text='Respec done',fg=GOOD); s.text.config(text=''); return
        a,n,t,*w=s.steps[i]; t+='\nWhere: '+w[1] if w[1:] and w[1] else ''; s.head.config(text='%d/%d  %s %s'%(i+1,len(s.steps),a.title(),n),fg=GOOD if a=='take' else BAD); s.text.config(text=t)
    def go(s,d): s.state['step']=s.state.get('step',0)+d; s.show(); s.save()
    def copy(s):
        i=s.state['step']
        if i<len(s.steps): s.root.clipboard_clear(); s.root.clipboard_append(s.steps[i][1].split(' (borrowed')[0]); s.root.update(); s.seq=U.GetClipboardSequenceNumber()
    def keep(s): s.state.update(x=s.w.winfo_x(),y=s.w.winfo_y()); s.save()
    def close(s): s.live=False; s.p.kill(); s.w.destroy(); s.done()
