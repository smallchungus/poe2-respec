"""The colours and small pieces that the window and the overlay are both made of."""
import time,tkinter as tk
from tkinter import font as fonts
from paint import pill
BG,CARD,LINE,FG,DIM,GOLD,GOOD,BAD='#14161c','#242936','#343b4b','#f4f2ed','#8f95a5','#ecc56c','#5fdc92','#ff8080'; INK=dict(take=GOOD,refund=BAD,change=GOLD) # the colour of each kind of step
WIDE,LEAST=372,324; VERSION='0.7.1'
def doing(q,say,since):
    """What to show while a plan is being made, and its color. Nobody has to wait for what comes after the final list, so that is without the seconds."""
    return ('Your list is final. Adding %s'%q['busy'],GOOD) if q.get('sure') and q.get('busy') else ('%s... %d s'%(q.get('busy') or say,time.time()-since),GOLD)
class Look:
    width=WIDE # of the column that everything stands in. It goes in steps of 12, so that a drag does not make a button for every pixel
    def fonts(s,root): s.font=fonts.Font(root,font=('Segoe UI',10)); s.bold=fonts.Font(root,font=('Segoe UI Semibold',9)); s.tiny=fonts.Font(root,font=('Segoe UI',9))
    def say(s,at,text,size=10,fg=FG,bold=False,pady=0,wrap=None,**k):
        l=tk.Label(at,text=text,bg=at['bg'],fg=fg,font=('Segoe UI Semibold' if bold else 'Segoe UI',size),justify='left',anchor='w',wraplength=s.width if wrap is None else wrap,bd=0,padx=0,pady=0); l.pack(fill='x',pady=pady,**k); return l
    def scroll(s,at,x):
        """A place that may be lower than what is in it. Then the wheel moves it, and a thin bar shows where you are."""
        top=at.winfo_toplevel(); c=tk.Canvas(at,bg=BG,highlightthickness=0,bd=0,yscrollincrement=36,width=1,height=1); f=tk.Frame(c,bg=BG); i=c.create_window(0,0,window=f,anchor='nw'); bar=tk.Frame(top,bg='#4a5266')
        def fit(e): c.coords(i,max(0,(c.winfo_width()-f.winfo_width())//2),0); c.config(scrollregion=(0,0,1,max(f.winfo_reqheight(),c.winfo_height())))
        def seen(a,b): a,b=float(a),float(b); bar.place(in_=c,relx=1,x=x,rely=a,relheight=b-a,width=3) if b-a<.999 and c.winfo_height()>1 else bar.place_forget()
        c.config(yscrollcommand=seen); c.bind('<Configure>',fit); f.bind('<Configure>',fit); top.bind('<MouseWheel>',lambda e:c.yview_scroll(-1 if e.delta>0 else 1,'units')); return c,f
    def chip(s,at,text,fg,bg,cmd=None,key=None,wide=None,high=28):
        """A round button. key: what to press for it, on a darker spot in front."""
        t,w,cap=s.size(text,key); face=lambda c:pill(wide or w,high,c,at['bg'],cap)
        l=tk.Label(at,text=t,image=face(bg),compound='center',bg=at['bg'],fg=fg,font=s.font,bd=0,padx=0,pady=0,cursor='hand2' if cmd else '')
        if cmd: l.bind('<Button-1>',lambda e:cmd()); l.bind('<Enter>',lambda e:l.config(image=face({BG:CARD,CARD:LINE}.get(bg,bg)))); l.bind('<Leave>',lambda e:l.config(image=face(bg)))
        return l
    def size(s,text,key=None): n=s.font.measure; t=key+' '*(-(-18//n(' ')))+text if key else text; return t,n(t)+22,n(key)+14 if key else None
    def link(s,at,text,cmd,fg=GOLD,**k): l=s.say(at,text,9,fg,**k); l.config(cursor='hand2'); l.bind('<Button-1>',lambda e:cmd()); return l
