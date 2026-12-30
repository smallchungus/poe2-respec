"""Small always-on-top panel for playing: what to press, the next respec step, gems, gear, and an item check after your own Ctrl+C in the game.
It sends nothing to the game. It reads the area, your level and your quest points from the game's log file (see quests.py), and reads the clipboard once per copy, only while the game is the front window."""
import ctypes,json,os,queue,re,shutil,subprocess,sys,threading,time,tkinter as tk,urllib.parse
from tkinter import font as fonts
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from optimize import changes,fits,landmark,layout,lines,names,tree
import connect,quests as Q
PY=os.path.join(os.path.dirname(sys.executable),'python.exe'); U=ctypes.windll.user32
BG,CARD,LINE,FG,DIM,GOLD,GOOD,BAD='#101217','#1d212b','#2e3440','#f2f0ea','#9196a4','#e6bd62','#4ade80','#ff7b7b'; MIX=GOLD
WIDE=372; MW,MH,ZOOM=WIDE,250,.16 # map size, and pixels per tree unit. A click on the map doubles it
WIKI,TRADE='https://www.poe2wiki.net/wiki/','https://www.pathofexile.com/'
def wiki(n): return WIKI+urllib.parse.quote(n.replace(' ','_'))
def browse(u): u.startswith((WIKI,TRADE)) and os.startfile(u) # a plan is a file, so never open just anything it names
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
    def __init__(s,root,out,state,save,done,game='Path of Exile 2'):
        s.root,s.state,s.save,s.done,s.game=root,state,save,done,game; s.q=queue.Queue(); s.seq=U.GetClipboardSequenceNumber(); s.live=True; s.miss=0; s.p=s.job=None; s.note=''; s.tab='Combo'; s.all=s.small=False; s.gifts=s.log=s.got=s.found=s.place=s.new=None; s.ticks=s.asked=0
        w=s.w=tk.Toplevel(root,bg=LINE); w.overrideredirect(True); w.attributes('-topmost',True,'-alpha',.97); w.geometry('+%d+%d'%(state.get('x',20),state.get('y',160))); s.font=fonts.Font(root,font=('Segoe UI',10))
        f=tk.Frame(w,bg=BG,padx=14,pady=10); f.pack(padx=1,pady=1); tk.Frame(f,bg=BG,width=WIDE).pack(); bar=tk.Frame(f,bg=BG); bar.pack(fill='x')
        s.chip(bar,'\u2715',DIM,BG,s.close).pack(side='right'); s.min=s.chip(bar,'Hide',DIM,BG,s.hide); s.min.pack(side='right'); s.go_=s.chip(bar,'Optimize now',BG,GOLD,s.optimize); s.go_.pack(side='right',padx=(0,6)); s.self_=s.chip(bar,'Auto',DIM,BG,s.auto); connect.client() and (s.self_.pack(side='right'),s.auto(0)); t=s.title=s.say(bar,'',9,DIM); t.config(cursor='fleur'); t.pack_configure(side='left',expand=True)
        t.bind('<Button-1>',lambda e:setattr(s,'grab',(e.x_root-w.winfo_x(),e.y_root-w.winfo_y()))); t.bind('<B1-Motion>',lambda e:w.geometry('+%d+%d'%(e.x_root-s.grab[0],e.y_root-s.grab[1]))); t.bind('<ButtonRelease-1>',lambda e:s.keep())
        s.body=tk.Frame(f,bg=BG); s.body.pack(fill='x'); s.tabs,s.view,foot=(tk.Frame(s.body,bg=BG) for _ in range(3)); s.tabs.pack(fill='x',pady=(8,0)); tk.Frame(s.body,bg=LINE,height=1).pack(fill='x'); s.view.pack(fill='x',pady=(12,0)); foot.pack(fill='x',pady=(12,0))
        tk.Frame(foot,bg=LINE,height=1).pack(fill='x',pady=(0,8)); s.item=s.say(foot,'',10,DIM); s.more=s.say(foot,'',9,DIM); s.wear=s.chip(foot,'I put it on',FG,CARD,lambda:s.ask('WEAR'))
        s.load(out); s.check(); w.title('PoE2 Respec overlay'); w.update_idletasks(); h=ctypes.c_void_p(int(w.frame(),16)); U.SetWindowLongW(h,-20,U.GetWindowLongW(h,-20)&~0x80|0x08000000); s.tick() # never takes focus from the game, and is not a tool window: OBS does not list those
    # small pieces everything is made of
    def say(s,at,text,size=10,fg=FG,bold=False,pady=0,wrap=WIDE,**k):
        l=tk.Label(at,text=text,bg=at['bg'],fg=fg,font=('Segoe UI Semibold' if bold else 'Segoe UI',size),justify='left',anchor='w',wraplength=wrap,bd=0,padx=0,pady=0); l.pack(fill='x',pady=pady,**k); return l
    def chip(s,at,text,fg,bg,cmd=None):
        l=tk.Label(at,text=text,bg=bg,fg=fg,font=s.font,padx=10,pady=4,cursor='hand2' if cmd else '')
        if cmd: l.bind('<Button-1>',lambda e:cmd()); l.bind('<Enter>',lambda e:l.config(bg=LINE if bg in(BG,CARD) else bg)); l.bind('<Leave>',lambda e:l.config(bg=bg))
        return l
    def flow(s,chips):
        """Chips next to each other, on as many lines as they need."""
        left=0
        for t,*k in chips:
            n=s.font.measure(t)+30
            if n>left: row=tk.Frame(s.view,bg=BG); row.pack(fill='x',pady=(0,6)); left=WIDE+6
            s.chip(row,t,*k).pack(side='left',padx=(0,6)); left-=n
    def line(s,left,right='',fg=FG,rfg=DIM,bold=False,url=None,link=None,pady=(0,3),size=10):
        """Something on the left, a short word on the right, and maybe a place to buy it."""
        r=tk.Frame(s.view,bg=BG); r.pack(fill='x',pady=pady)
        if url: b=s.say(r,'Buy',9,GOLD,side='right',padx=(10,0)); b.config(cursor='hand2'); b.bind('<Button-1>',lambda e:browse(url))
        if right: s.say(r,right,9,rfg,side='right',padx=(10,0))
        l=s.say(r,left,size,fg,bold,wrap=WIDE-(s.font.measure(right)+14 if right else 0)-(40 if url else 0),side='left')
        if link: l.config(cursor='hand2'); l.bind('<Button-1>',lambda e:browse(wiki(link)))
    def head(s,t,right='',first=False): s.line(t,right,DIM,GOLD,True,pady=(0 if first else 12,6),size=9)
    # what is on screen
    def load(s,out):
        p=s.plan=json.load(open(out+'/plan.json',encoding='utf8')); s.out=out; s.at=s.state.get('step',0) if out==s.state.get('out') else 0; s.steps=p.get('steps') or []; c=p.get('coach'); s.coach=c if isinstance(c,dict) and 'gems' in c else {}
        q=p.get('press') or {}; s.press=dict(boss=q.get('boss') or s.state.get('combo',''),pack=q.get('pack') or s.state.get('clear','')); s.state.setdefault('want',p.get('want') or []); g=(p.get('ask') or {}).get('gem'); s.state['gem']=max(g,s.state['gem']) if g and s.state.get('gem') else s.state.get('gem',g); s.note=p.get('note') or s.note; s.gifts=p.get('quests') or s.gifts
        f=out+'/input.json'; name=json.load(open(f,encoding='utf8')).get('name') if os.path.isfile(f) else None
        if s.log is None or s.log.name!=name: s.log=Q.Log(name); s.log.read()
        s.spare=s.free()
        if s.steps: s.T=tree(p['class'],p.get('ascendancy')); s.P,s.E=layout(s.T)
        s.show()
    def show(s):
        have=['Combo','Tree']+[t for t,k in(('Gems','gems'),('Gear','gear')) if s.coach.get(k)]+['Quests']*bool(s.gifts)+['Later']*bool(s.coach.get('later')); s.tab=s.tab if s.tab in have else 'Combo'
        for x in s.tabs.winfo_children()+s.view.winfo_children(): x.destroy()
        for t in have:
            f=tk.Frame(s.tabs,bg=BG); f.pack(side='left',padx=(0,18)); l=s.say(f,t,10,FG if t==s.tab else DIM,t==s.tab,(0,5)); l.config(cursor='hand2'); l.bind('<Button-1>',lambda e,t=t:s.open(t)); tk.Frame(f,bg=GOLD if t==s.tab else BG,height=2).pack(fill='x')
        here=s.here() if s.tab!='Quests' else []
        if here: b=s.say(s.view,'Here: '+s.prize(here[0])+'. How: Quests tab.',9,GOLD,pady=(0,10)); b.config(cursor='hand2'); b.bind('<Button-1>',lambda e:s.open('Quests'))
        getattr(s,s.tab.lower())()
        if s.job: s.go_.pack_forget()
        else: s.go_.pack(side='right',padx=(0,6))
        if not s.small and not s.job: s.title.config(text='PoE2 Respec',fg=DIM)
        if s.note and not s.job: s.say(s.view,s.note,9,BAD,pady=(10,0))
    def open(s,t): s.tab=t; s.show()
    def combo(s):
        p=s.plan; g=(s.coach.get('gems') or {}).get('list') or []; need={d['skill'] for d in g if d['new']}; keys=p.get('keys') or []; done=[x.get('after') for x in p.get('skills') or [] if isinstance(x,dict)]; worth=done if len(done)==2 else p.get('worth') or [0,0]
        for k,t,n,u in(('boss','BOSS',worth[0],'%s damage a second'),('pack','PACKS',worth[1],'%s packs a minute')):
            if not s.press[k]: continue
            s.head(t,u%(format(round(n),',') if k=='boss' else '%.1f'%n) if n else '',k=='boss'); L=[x.strip() for x in s.press[k].split(',')]
            s.flow([(x.replace(' x',' \u00d7') if x.rsplit(' x',1)[-1].isdigit() else x,GOOD if names(x)[:1] and names(x)[0] in need else FG,CARD,(lambda u=wiki(names(x)[0]):browse(u)) if names(x) else None) for x in L])
        if need: s.say(s.view,'Green: a gem you still need.',9,DIM)
        dry,wait=(p.get('mana') or [None,None])[:2]; todo=(s.coach.get('gems') or {}).get('todo') or []
        if any(d['gain']=='mana' or 'not mana' in d['note'] for d in todo): s.say(s.view,'Your mana runs out like this. The first steps in Gems fix that.',9,MIX)
        if dry and dry<60: s.say(s.view,'Boss: your mana lasts about %d seconds. Then drink your mana flask.'%dry,9,MIX)
        if wait and wait>=.5: s.say(s.view,'Packs: short on mana by about %.0f second%s a pack. Drink your flask as you go.'%(wait,'' if round(wait)==1 else 's'),9,MIX)
        if any('Shroud' in x and 'Trap' in x for x in s.press.values()): s.say(s.view,'Shroud hides you. Your traps wait until your next hit.',9,DIM)
        if any("Viper's Bite" in x for x in s.press.values()): s.say(s.view,"A bite only calls the serpent on fresh Poison: one Viper Strike, one Viper's Bite."+(' Out of Shroud, one Strike feeds the next few bites.' if any('Shroud' in x and 'Viper Strike' in x for x in s.press.values()) else ''),9,DIM)
        if keys: s.head('KEYS'); s.flow([(k.replace(' mouse',' click')+'   '+n,FG,CARD) for k,n in keys])
        # which skills to build around
        want=s.state['want']; wait=p.get('wait') or {}; rest=[n for n in p.get('could') or [] if n not in want]; used=[n for n in names(*s.press.values()) if n in rest]
        if want or rest:
            s.head('BUILD AROUND'); flip=lambda n:(want.remove(n) if n in want else want.append(n),s.save(),s.show())
            s.flow([(n+(' (level %d)'%wait[n] if n in wait else ''),BG,GOLD,lambda n=n:flip(n)) for n in want]+[(n,FG,CARD,lambda n=n:flip(n)) for n in (used+[n for n in rest if n not in used] if s.all else used)]+[('Fewer' if s.all else 'More',DIM,BG,lambda:(setattr(s,'all',not s.all),s.show()))]*(len(rest)>len(used)))
        def gem(d): s.state['gem']=max(1,min(20,(s.state['gem'] or 20)+d)); s.save(); s.show()
        def spare(d): s.spare=max(0,s.spare+d); s.show()
        s.head('YOU HAVE')
        for t,v,f in(('Best uncut skill gem',s.state['gem'] or 'any',gem),('Free passive points',s.spare,spare)):
            r=tk.Frame(s.view,bg=BG); r.pack(fill='x',pady=(0,4)); s.chip(r,'+',FG,CARD,lambda f=f:f(1)).pack(side='right'); s.chip(r,str(v),FG,BG).pack(side='right'); s.chip(r,'\u2212',FG,CARD,lambda f=f:f(-1)).pack(side='right'); s.say(r,t,10,side='left')
    def tree(s):
        s.steptree(); asc=s.coach.get('asc') or []
        if asc: s.head('ASCENDANCY, IN THIS ORDER')
        for k,d in enumerate(asc): s.line('%d. %s'%(k+1,d['name'].replace('Target: ','')),d['gain'],rfg=GOOD,link=None,pady=(0,1)); s.say(s.view,d['take'].replace('Target: ',''),9,DIM,pady=(0,4))
    def steptree(s):
        n=len(s.steps)
        if not n: return s.say(s.view,s.plan.get('busy') and 'Still working on your tree.' or 'Your tree is already good. Nothing to change.',10,DIM)
        i=s.at=max(0,min(s.at,n)); r=tk.Frame(s.view,bg=BG); r.pack(fill='x',pady=(0,10)); now=sum(len(x)<6 for x in s.steps); now=min(n,now+max(0,s.spare-(s.plan.get('ask') or {}).get('points',s.spare)))
        s.chip(r,'Back',FG if i else DIM,CARD,lambda:s.go(-1)).pack(side='left'); s.chip(r,'%d of %d'%(i+1,now) if i<now else 'Next levels' if i<n else 'Done',DIM,BG).pack(side='left')
        if i==n: return s.say(s.view,'All done.',13,GOOD,True)
        s.chip(r,'Next',BG,GOLD,lambda:s.go(1)).pack(side='left'); s.chip(r,'Copy name',FG,CARD,s.copy).pack(side='right')
        a,name,text,_,*w=s.steps[i]; q=s.word(i); s.say(s.view,'%s %s'%(a.title(),name),13,GOOD if a=='take' else BAD,True); d=(s.plan.get('each') or [None]*(i+1))[i]
        for l,v in lines(text,d): s.line(l,v,DIM,DIM if v=='not counted' else FG,size=9,pady=(0,2))
        for t,v,k in changes(d) if d else (): s.line('%s  %s'%(t,v),'%+.1f%%'%k,rfg=GOOD if k>0 else BAD,pady=(3,0))
        if d and not changes(d): s.say(s.view,'On the way to %s.'%d['to'] if d.get('to') else 'No change in the score by itself.',9,MIX,pady=(3,0))
        s.say(s.view,'Search "%s"%s'%(q,', then look %sit'%w[0].split(q)[0] if w and w[0] and q!=name else ''),10,pady=(8,8))
        s.map=tk.Canvas(s.view,bg='#0b0c10',highlightthickness=0,cursor='hand2'); s.map.pack(); s.map.bind('<Button-1>',lambda e:(s.state.update(big=not s.state.get('big')),s.save(),s.show())); s.draw(i)
    def gems(s):
        g=s.coach['gems']; every=g.get('todo') or []; todo=[d for d in every if d['gain']!='small']; small=[d['text'] for d in every if d['gain']=='small']; s.head('DO THESE IN ORDER' if todo else 'SUPPORTS: ALL GOOD',first=True)
        for k,d in enumerate(todo[:7],1): s.line('%d.  %s'%(k,d['text']),d['gain'],bold=k==1,rfg=GOOD,url=d['url'],pady=(0,1 if d['note'] else 5)); d['note'] and s.say(s.view,'      '+d['note'],9,DIM,pady=(0,5))
        if len(todo)>7: s.say(s.view,'%d more after these.'%(len(todo)-7),9,DIM)
        if small: s.say(s.view,'Hardly matters: '+'. '.join(small)+'.',9,DIM)
        if g.get('buffs'):
            s.head('KEEP THIS BUFF ON')
            for d in g['buffs']: s.line(d['skill'],d['gain'],bold=True,rfg=GOOD,link=d['skill'],pady=0); s.say(s.view,'Uses %d of your %d Spirit. If the game shows free Spirit, it is off: turn it on in the Skills Panel. Leave its support socket empty: supports for buffs cost more Spirit.'%(d['spirit'],d.get('free',d['spirit'])),9,DIM)
            m=g.get('more'); r=m and next((r for r in s.rows() if 'Spirit' in s.prize(r)),None)
            if m: s.line('Next: '+m['skill'],m['gain'],rfg=GOOD,link=m['skill'],pady=(5,0)); s.say(s.view,'Uncut spirit gem, level %d or higher, once you have 30 more Spirit.'%m['level']+(' %s in Act %d gives that.'%(r.where,r.act) if r else ''),9,DIM)
        s.head('SUPPORTS WHEN DONE')
        for d in g['list']: s.line(d['skill'],', '.join(n for n,why in d['sup'] if why!='idle') or 'any',link=d['skill'],pady=(0,2),size=9)
        if g['unused']: s.head('NOT NEEDED NOW'); s.say(s.view,', '.join(g['unused']),9,DIM)
        if s.coach.get('buy'):
            s.head('WORTH GETTING')
            for d in s.coach['buy']: s.line(d['skill'],bold=True,url=d['url'],link=d['skill'],pady=0); s.say(s.view,d['why'],9,DIM)
    def gear(s):
        g=s.coach['gear']; B=g.get('bases') or []; V=g.get('search') or []
        if V: s.head('AT A VENDOR',first=True); s.flow([(w+(': copied' if s.got==w else ''),BG if s.got==w else FG,GOOD if s.got==w else CARD,lambda w=w,t=t:(setattr(s,'got',w),s.copy(t),s.show())) for w,t in V]); s.say(s.view,"Click one, then press Ctrl+V in the vendor's search box. What lights up is worth a look.",9,DIM)
        if B: s.head('BETTER WEAPON, SAME LINES AS YOURS',first=not V)
        for d in B[:2]: s.line('%s, %s'%(d['name'],d['slot'].lower()),d['gain'],bold=True,rfg=GOOD,url=d['url'],link=d['name'],pady=0); d['why'] and s.say(s.view,d['why'],9,DIM,pady=(0,4))
        for k,d in enumerate(g['lines'][:3 if B else 4],bool(B)):
            s.head(d['slot'].upper(),first=not k and not V)
            for t,v in d['want']: s.line(t,v,rfg=GOOD,size=9,pady=(0,1))
        if g.get('runes'): s.head('RUNES THAT DROP AT YOUR LEVEL')
        for d in (g.get('runes') or [])[:4 if B else 5]: s.line(d['name'],d['gain'],rfg=GOOD,link=d['name'],pady=0); s.say(s.view,fits(d),9,DIM,pady=(0,4))
        if g['uniques']: s.head('UNIQUES YOU CAN WEAR')
        for d in g['uniques'][:3 if B else 4]: s.line('%s, %s'%(d['name'],d['slot'].lower()),d['gain'],'#e0915a',rfg=GOOD if d['gain'] else DIM,url=d['url'],link=d['name'],pady=(0,4))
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
        for t,R in(('YOU ARE HERE',here),('YOU MISSED THESE',old),('DO NOT SKIP IN ACT %d'%A if A<7 else 'ENDGAME',now)):
            if R: s.head(t,first=first); first=False
            for r in R[:7]:
                o=[d for d in s.gifts['list'] if d['id']==r.gives]; g=changes(o[0]) if len(o)==1 else []
                s.line('%s (%d)'%(r.where,r.level),s.prize(r),bold=True,rfg=GOOD,pady=0); w=s.say(s.view,r.what+''.join(' %s %+.1f%%.'%(t,v) for t,_,v in g),9,DIM,pady=(0,1 if len(o)>1 else 5)); w.config(cursor='hand2'); w.bind('<Button-1>',lambda e,r=r:tick(r))
                if len(o)>1:
                    o,why=Q.pick(o,dry)
                    for k,d in enumerate(o): v=', '.join('%s %+.1f%%'%(t.lower(),v) for t,_,v in changes(d)) or next((v for _,v in lines(d['text'],d) if v),''); s.line(('Take ' if not k and why is not None else 'Or ' if k else '')+d['name'],v,GOOD if not k and why is not None else DIM,GOOD if not k and why is not None else DIM,size=9,pady=0); s.say(s.view,d['text'].replace(' / ',', ')+('. '+why if not k and why else ''),8,DIM,pady=(0,3))
        if first: s.say(s.view,'Nothing left to get here.',10,GOOD)
        if s.log.points is not None: s.head('PASSIVE POINTS FROM QUESTS','%d of %d'%(s.log.points,Q.BOOKS))
        s.say(s.view,'Have one already? Click its text and it goes away.'+(' Area, level and points come from the log file of the game and stay on this PC.' if s.log.path else ''),8,DIM,pady=(6,0))
    def later(s):
        for k,(n,t) in enumerate(s.coach['later']): s.line(n,bold=True,link=n if n in (s.plan.get('wait') or {}) else None,pady=(10 if k else 0,2)); s.say(s.view,t,9,DIM)
        if os.path.isfile(s.out+'/plan.html'): b=s.say(s.view,'Open the full plan',9,GOLD,pady=(12,0)); b.config(cursor='hand2'); b.bind('<Button-1>',lambda e:os.startfile(s.out+'/plan.html'))
    # a new plan, while this one stays on screen
    def auto(s,flip=1):
        """Imports your character by itself when you come to a town, and plans again if it has changed."""
        s.state['auto']=bool(s.state.get('auto',True))^bool(flip); s.self_.config(fg=GOLD if s.state['auto'] else DIM); flip and s.save()
    def fetch(s,name):
        try: s.found=connect.character(name,False)
        except (SystemExit,Exception): pass # no net, a busy site or an old login: the next town is another chance
    def visit(s):
        if s.log.area!=s.place: s.place,s.new=s.log.area,True
        if s.new and re.search('town|hideout',s.place or '',re.I) and s.state.get('auto') and s.log.name and not s.job and time.time()-s.asked>300 and connect.client() and connect.saved(): s.new=False; s.asked=time.time(); threading.Thread(target=s.fetch,args=(s.log.name,),daemon=True).start()
        c,s.found=s.found,None
        if c and not s.job and connect.gist(c)!=connect.gist(json.load(open(s.out+'/input.json',encoding='utf8'))): s.optimize(c)
    def optimize(s,c=None):
        """With c, a character that was just imported, it works in the background: at low priority, so that the game goes first, and your plan stays on screen until the new one is done."""
        if s.job: return
        src=next((f for f in(s.out+'/'+n for n in('input.json','input.xml','build.txt')) if os.path.isfile(f)),None); q=s.plan.get('ask') or {}; new=os.path.join(os.path.dirname(s.out),time.strftime('%Y%m%d-%H%M%S'))
        if not src: s.note='The character file of this plan is gone. Make a new plan in the app.'; return s.show()
        os.makedirs(new,exist_ok=True); f=new+'/'+os.path.basename(src); json.dump(c,open(f,'w',encoding='utf8')) if c else shutil.copy2(src,f); s.note=''; fresh=not c and f.endswith('.json') and connect.client(); quest=q.get('quest')
        k=dict(out=new,weight=s.state.get('w',.5),points=s.spare,quest=s.log.points if (fresh or c) and s.log.points is not None else None if quest is None else quest+s.spare-q.get('points',0),refund=q.get('refund',10),want=', '.join(s.state['want']),gem=s.state['gem'])
        s.job=dict(out=new,old=s.out,auto=c,seen=0,t=time.time(),say='Updating your plan' if c else 'Allow it in your browser' if fresh and not connect.saved() else 'Trying every set of skills',log=new+'/log.txt',p=subprocess.Popen([PY,'-I',H+'/optimize.py',f,'--auto','--last='+s.out]+['--fresh']*bool(fresh)+['--%s=%s'%x for x in k.items() if x[1] not in(None,'')],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=open(new+'/log.txt','wb'),creationflags=subprocess.CREATE_NO_WINDOW|(subprocess.BELOW_NORMAL_PRIORITY_CLASS if c else 0))); s.show()
    def watch(s):
        j=s.job; end=j['p'].poll() is not None; f=j['out']+'/plan.json'; t=os.stat(f).st_mtime_ns if os.path.isfile(f) else 0
        if t!=j['seen'] and (end or not j['auto']): j['seen']=t; s.load(j['out'])
        if end:
            s.job=None
            if j['p'].returncode or not t:
                e=open(j['log'],encoding='utf8',errors='replace').read().strip().splitlines(); s.note='That did not work. '+(e[-1][:200] if e else ''); return s.load(j['old'])
            s.state.update(out=j['out'],step=s.at,combo=s.press['boss'],clear=s.press['pack']); s.save(); s.check(); s.show()
        else: s.title.config(text='%s... %d s'%(s.plan.get('busy') or j['say'] if j['seen'] else j['say'],time.time()-j['t']),fg=GOLD)
    # the item check
    def check(s):
        b=next((f for f in(s.out+'/'+n for n in('next.xml','input.xml','input.json')) if os.path.isfile(f)),''); s.item.config(text='Loading the item check...',fg=DIM); s.more.config(text=''); s.wear.pack_forget() # next.xml has the gems the plan told you to get
        if s.p: s.p.kill()
        s.p=subprocess.Popen([PY,'-I',H+'/pob.py',H+'/pob',H+'/item.lua'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env={**os.environ,'IN':b,'W':str(s.state.get('w',.5)),'COMBO':s.press['boss'],'CLEAR':s.press['pack']},creationflags=subprocess.CREATE_NO_WINDOW)
        threading.Thread(target=s.listen,args=(s.p,),daemon=True).start()
    def listen(s,p):
        for l in p.stdout:
            l=l.decode('utf8','replace').strip()
            if l.startswith('ITEM '): s.q.put((p,l[5:].split('|')))
        s.q.put((p,['none','The item check stopped. Close this and start it again.']))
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
        while not s.q.empty():
            p,r=s.q.get()
            if p is s.p: s.result(r)
        if s.job: s.watch()
        s.ticks+=1
        if s.ticks%10==0:
            was=s.free()
            if s.log.read():
                if s.free()!=was: s.spare=s.free()
                s.show()
            s.visit()
        s.w.after(150,s.tick)
    def result(s,r):
        s.wear.pack_forget()
        if r[0]=='ready': h,c,m='Hover an item, press Ctrl+C',DIM,''
        elif r[0]=='worn': h,c,m='Saved',GOOD,'New items are compared with this one now.'
        elif r[0]=='ok':
            d,l,b=map(float,r[3:6]); h,c=verdict(d,l,b,r[6]); m='Damage %+.0f%%    Life %+.0f%%    Biggest hit %+.0f%%\n%s, instead of %s'%(d,l,b,r[1],r[2])+('\nWatch out: '+r[6] if r[6] else ''); s.wear.pack(anchor='w',pady=(6,0))
        else: h,c,m=r[1],DIM,''
        s.item.config(text=h,fg=c,font=('Segoe UI Semibold',12) if r[0]=='ok' else ('Segoe UI',10)); s.more.config(text=m)
        if s.small and r[0]=='ok': s.title.config(text='%s: damage %+.0f%%, life %+.0f%%'%(h,d,l),fg=c)
    def hide(s):
        """Down to the title bar and back. An item you check still shows up there."""
        s.small=not s.small; s.body.pack_forget() if s.small else s.body.pack(fill='x'); s.min.config(text='Show' if s.small else 'Hide'); s.title.config(text='PoE2 Respec',fg=DIM)
    def draw(s,i):
        """The tree around this step, turned the same way as in the game, and the whole tree small in the corner."""
        c=s.map; c.delete('all'); MW,MH=(2*x if s.state.get('big') else x for x in(globals()['MW'],globals()['MH'])); c.config(width=MW,height=MH)
        if s.steps[i][3] not in s.P: return c.pack_forget()
        P,N=s.P,s.T['nodes']; t=s.steps[i][3]; ring=GOOD if s.steps[i][0]=='take' else BAD
        own=s.own(i); mark=landmark(t,own,s.T,P)
        k=ZOOM; X=lambda n:(MW/2+(P[n][0]-P[t][0])*k,MH/2+(P[n][1]-P[t][1])*k); see={n for n in P if abs(P[n][0]-P[t][0])*k<MW and abs(P[n][1]-P[t][1])*k<MH}
        for a,b in sorted(s.E,key=lambda e:e[0] in own and e[1] in own):
            if a in see and b in see: on=a in own and b in own; c.create_line(*X(a),*X(b),fill='#d8b45a' if on else '#39404f',width=3 if on else 1)
        named=[(MW/2,MH/2+26)] # a name that would cover another one is left out
        for n in sorted(see,key=lambda n:(n!=t,n!=mark,n not in own)):
            x,y=X(n); q=N[str(n)]; r=9 if q.get('isNotable') else 5; c.create_oval(x-r,y-r,x+r,y+r,fill='#d8b45a' if n in own else '#2b303b',outline=BG)
            if n==mark: c.create_oval(x-12,y-12,x+12,y+12,outline=FG,width=2)
            at=(x,y+(-21 if n==mark else 16))
            if q.get('isNotable') and n!=t and (n==mark or all(abs(x-a)>95 or abs(at[1]-b)>15 for a,b in named)): named.append(at); c.create_text(*at,tags='name',text=q['name'],fill=FG if n in own or n==mark else DIM,font=('Segoe UI',10,'bold') if n==mark else ('Segoe UI',8))
        c.tag_raise('name')
        c.create_oval(MW/2-15,MH/2-15,MW/2+15,MH/2+15,outline=ring,width=4); c.create_line(MW/2,MH/2-46,MW/2,MH/2-18,fill=ring,width=4,arrow='last'); c.create_text(MW/2,MH/2+26,text=s.steps[i][1],fill=ring,font=('Segoe UI',10,'bold')); c.create_text(6,MH-8,anchor='w',text='Click for a smaller map' if s.state.get('big') else 'Click for a bigger map',fill=DIM,font=('Segoe UI',8))
        # the corner: your whole tree, and a dot for where this is
        m=[P[n] for n in own if n in P]+[P[t]]; x0,y0=min(x for x,_ in m),min(y for _,y in m); z=88/max(max(x for x,_ in m)-x0,max(y for _,y in m)-y0,1); w=100; o=MW-w
        c.create_rectangle(o,0,MW,w,fill=BG,outline='#39404f'); S=lambda n:(o+6+(P[n][0]-x0)*z,6+(P[n][1]-y0)*z)
        for a,b in s.E:
            if a in own and b in own: c.create_line(*S(a),*S(b),fill='#d8b45a')
        for n in s.plan['starts'][:1]:
            if n in P: x,y=S(n); c.create_oval(x-3,y-3,x+3,y+3,fill=FG); c.create_text(x,y+9,text='start',fill=FG,font=('Segoe UI',7))
        x,y=S(t); c.create_oval(x-5,y-5,x+5,y+5,fill=ring,outline=FG)
    def own(s,i):
        own={n['id'] for n in s.plan['orig']}|set(s.plan['starts'])
        for a,_,_,n,*_ in s.steps[:i]: own.add(n) if a=='take' else own.discard(n)
        return own
    def word(s,i):
        """What to search for in the game's tree. Small passives share their names, so then it is the big one next to it."""
        n=s.steps[i][3]; return s.steps[i][1].split(' (borrowed')[0] if n not in s.P or s.T['nodes'][str(n)].get('isNotable') else s.T['nodes'][str(landmark(n,s.own(i),s.T,s.P))]['name']
    def go(s,d):
        s.at=max(0,min(s.at+d,len(s.steps))); s.show()
        if s.out==s.state.get('out'): s.state['step']=s.at; s.save()
    def copy(s,t=None): s.root.clipboard_clear(); s.root.clipboard_append(t or s.word(s.at)); s.root.update(); s.seq=U.GetClipboardSequenceNumber()
    def keep(s): s.state.update(x=s.w.winfo_x(),y=s.w.winfo_y()); s.save()
    def close(s):
        s.live=False; s.p.kill()
        if s.job and s.job['p'].poll() is None: subprocess.run(['taskkill','/T','/F','/PID',str(s.job['p'].pid)],capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
        s.w.destroy(); s.done()
