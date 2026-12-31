"""The passive tree in the overlay: drag it, zoom it, point at a passive to read it, click it to see what it would do for you."""
import math,tkinter as tk
from look import BAD,BG,CARD,DIM,FG,GOLD,GOOD,LINE,WIDE,Look
from paint import Paint,roads
from trees import landmark,layout,tree
ZOOM,STEP,DARK=.21,1.4,'#0c0e13' # pixels per tree unit, what one turn of the wheel does
def way(t,own,near):
    """The passives to take for this one, nearest to the tree first, or None if there is no way."""
    back={t:None}; q=[t]
    for a in q:
        for b in near.get(a,()):
            if b in own:
                o=[a]
                while back[o[-1]] is not None: o.append(back[o[-1]])
                return o
            if b not in back: back[b]=a; q.append(b)
def lost(t,own,starts,near):
    """What you would give back with this one: itself, and all that only hangs on it."""
    left=own-{t}; q=[a for a in starts if a in left]; seen=set(q)
    for a in q:
        for b in near.get(a,()):
            if b in left and b not in seen: seen.add(b); q.append(b)
    return [t]+sorted(left-seen)
class Map(Look):
    def grow(s,p):
        """Everything about the tree that stays the same for a whole plan."""
        s.T=tree(p['class'],p.get('ascendancy')); s.P,s.E=layout(s.T); s.roads=roads(s.T,s.P); N=s.T['nodes']; s.near={}; s.mid=s.pick=s.over=None; s.level=0; have={n['id'] for n in p['orig']}|set(p['starts']); can=lambda i:i in have or not any(k in N[str(i)] for k in('isOnlyImage','classesStart','isQuestReward','unlockConstraint'))
        for a,b in s.E:
            if can(a) and can(b): s.near.setdefault(a,[]).append(b); s.near.setdefault(b,[]).append(a)
    def chart(s,i,now):
        """The map at this step, with the ones up to now marked."""
        s.on,s.now=i,now; big=s.width>1.5*WIDE; s.most=min(round(s.width*.726),s.root.winfo_screenheight()//2)+max(s.tall)-s.tall[i]; s.high=max(160,s.most-s.cut); c=s.map=tk.Canvas(s.view,bg=DARK,highlightthickness=0,width=s.width,height=s.high); c.pack(pady=(10,0)); x=8
        for t,f in(('Smaller' if big else 'Bigger',lambda:s.resize(WIDE if big else 2*WIDE,s.fixed)),('\u2212',lambda:s.zoom(-1)),('+',lambda:s.zoom(1)),('Center',lambda:s.aim(None))): b=s.chip(c,t,FG,CARD,f); b.place(x=x,y=8); x+=s.size(t)[1]+4
        c.bind('<ButtonPress-1>',s.hold); c.bind('<B1-Motion>',s.drag); c.bind('<ButtonRelease-1>',s.drop); c.bind('<Motion>',lambda e:s.point(s.under(e.x,e.y))); c.bind('<Leave>',lambda e:s.point(None)); c.bind('<MouseWheel>',lambda e:s.zoom(1 if e.delta>0 else -1,e.x,e.y) or 'break'); s.draw()
    def scale(s): return ZOOM*STEP**s.level
    # the mouse
    def aim(s,mid): s.mid=mid; s.draw()
    def zoom(s,d,x=None,y=None):
        """In or out. What is under the mouse stays there."""
        k=s.scale(); s.level=max(-6,min(2,s.level+d)); z=s.scale(); x,y=((v if v is not None else w/2)-w/2 for v,w in((x,s.width),(y,s.high))); s.aim([s.mid[0]+x/k-x/z,s.mid[1]+y/k-y/z])
    def hold(s,e): s.down=e.x,e.y,*s.mid; s.moved=False
    def drag(s,e):
        x,y,a,b=s.down
        if not s.moved and math.hypot(e.x-x,e.y-y)<4: return
        k=s.scale(); s.moved=True; s.over=None; s.aim([max(-13500,min(13500,v)) for v in(a-(e.x-x)/k,b-(e.y-y)/k)]); s.map.update_idletasks() # or a fast mouse leaves no time to show it
    def drop(s,e):
        if s.moved: return
        n=s.pick=s.under(e.x,e.y); s.draw()
        if n is not None and s.key(n) not in s.known: own=s.own(s.on); was=s.own(0); t=own-set(s.gone) if n in own else own|set(s.gone); s.ask('TREE %s|%s|%s'%(s.key(n),*(','.join(['+%d'%i for i in sorted(o-was)]+['-%d'%i for i in sorted(was-o)]) for o in(own,t))))
    def key(s,n): return '%d:%d'%(s.on,n)
    def under(s,x,y): return next((n for a,b,r,n in s.spots if math.hypot(a-x,b-y)<=max(r,8)),None)
    def point(s,n):
        if n!=s.over: s.over=n; s.card()
    # what you see
    def draw(s):
        """The tree with the game's own pictures and turned the same way, and your whole tree small in the corner."""
        i,c,W,H=s.on,s.map,s.width,s.high; P,N=s.P,s.T['nodes']; own=s.own(i); done=i>=len(s.steps); t=None if done or s.steps[i][3] not in P else s.steps[i][3]; ring=GOOD if t is None or s.steps[i][0]=='take' else BAD; mark=t is not None and landmark(t,own,s.T,P) or None; k=s.scale(); f=max(.22,min(2,k/ZOOM)); at=t if t is not None else next((x[3] for x in reversed(s.steps) if x[3] in P),None) or next(n for n in own if n in P)
        far=[P[mark][j]-P[at][j] if mark else 0 for j in(0,1)]; s.mid=s.mid or [P[at][j]+max(-m,min(m,far[j]/2)) for j,m in((0,(W/2-70)/k),(1,(H/2-60)/k))]; x0,y0=W/2-s.mid[0]*k,H/2-s.mid[1]*k; X=lambda q:(q[0]*k+x0,q[1]*k+y0); at={n:X(q) for n,q in P.items()}; near=lambda n,m=40:-m<at[n][0]<W+m and -m<at[n][1]<H+m; R=[e for e in s.roads if near(e[0],200) and near(e[1],200)]; see={n for a,b,_ in R for n in(a,b) if near(n)}|({t}-{None}); soon={x[3]:GOOD if x[0]=='take' else BAD for x in s.steps[i+1:s.now]}
        p=Paint(W,H,BG); p.pill(0,0,W-1,H-1,10,DARK); s.gone=[] if s.pick is None else lost(s.pick,own,s.plan['starts'],s.near) if s.pick in own else way(s.pick,own,s.near) or []; lit=set(s.gone)
        def road(e,c,w): a,b,q=e; p.arc(X(q[0]),q[3]*k,q[1],q[2],c,w) if q else p.line(at[a],at[b],c,w)
        for on in(0,1):
            for e in R:
                if (e[0] in own and e[1] in own)==on: road(e,'#caa557' if on else '#3a4152',max(1,(3 if on else 1.5)*min(1,f)))
        s.spots=[]
        for n in sorted(see,key=lambda n:(n==t,n in own)):
            x,y=at[n]; q=N[str(n)]; r=(18 if q.get('isKeystone') else 15 if q.get('isNotable') else 10)*f+4*(n==t); have=n in own; edge=ring if n==t else soon.get(n) or (GOLD if have else '#4a5266'); s.spots.append((x,y,r,n))
            if r<5: p.disc(x,y,r,edge)
            else: p.disc(x,y,r,CARD); p.pic(x,y,r,q.get('icon')); have or n==t or p.disc(x,y,r,DARK,140); p.ring(x,y,r,edge,3 if n==t else 2 if have or n in soon else 1.5)
            if n==mark or n in lit: p.ring(x,y,r+4,FG if n==mark else BAD if s.pick in own else GOOD,1.5)
        if t is not None: p.ring(*at[t],19*f+5*bool(N[str(t)].get('isNotable')),ring,2,110)
        # the corner: your whole tree, and a dot for where this is
        m=[P[n] for n in own if n in P]+([P[t]] if t is not None else []); a,b=min(x for x,_ in m),min(y for _,y in m); w=84; z=(w-16)/max(max(x for x,_ in m)-a,max(y for _,y in m)-b,1); o=W-w-6; p.pill(o,6,w,w,8,BG); S=lambda n:(o+8+(P[n][0]-a)*z,14+(P[n][1]-b)*z)
        for e in s.roads:
            if e[0] in own and e[1] in own: p.line(S(e[0]),S(e[1]),'#caa557',1.2)
        t is None or p.disc(*S(t),4,ring); tag=[]
        for n,q,col in((t,t is not None and s.steps[i][1],ring),(mark,mark and N[str(mark)]['name'],FG)):
            if n is None or not near(n,0): continue
            w=s.bold.measure(q)+14; x,y=at[n]; up=(n==mark)==(far[1]<0) and y>90 or y>H-50; x=max(4+w/2,min(W-4-w/2,x)); y+=(-1 if up else 1)*(20*f+16); p.pill(x-w/2,y-10,w,20,6,DARK); tag.append((x,y,q,col))
        s.pic=p.photo(); c.delete('all'); c.create_image(0,0,image=s.pic,anchor='nw')
        for x,y,q,col in tag: c.create_text(x,y,text=q,fill=col,font=s.bold)
        s.card()
    def card(s):
        """What the passive under the mouse does, or the one you clicked, and then also what it would change."""
        if not(s.map and s.map.winfo_exists()): return
        c=s.map; c.delete('card'); n=s.over if s.over is not None else s.pick; at=next(((x,y,r) for x,y,r,m in s.spots if m==n),None)
        if n is None or not at: return
        q=s.T['nodes'][str(n)]; own=n in s.own(s.on); k=next((k for k,x in enumerate(s.steps) if x[3]==n and k>=s.on),None); m=len(s.gone); say=[(q['name'],s.bold,GOLD),('\n'.join(q.get('stats') or []),s.tiny,FG),('Step %d: %s it'%(k+1,s.steps[k][0]) if k is not None and k<s.now else 'You have it' if own else '',s.tiny,DIM)]
        if n==s.pick: got=s.known.get(s.key(n)); say[2:]=[(('Refund: %d point%s back' if own else 'Take: %d point%s')%(m,'s'*(m!=1)) if m else 'No way to it from your tree',s.tiny,DIM)]+([('   '.join(got) if got else 'Working it out...',s.bold,FG if got else DIM)] if m else [])
        y=0; o=[]
        for t,f,col in say:
            if t: o.append(c.create_text(0,y,text=t,font=f,fill=col,width=250,anchor='nw',tags='card')); y=c.bbox(o[-1])[3]+3
        w=max(c.bbox(i)[2] for i in o); x,z,r=at; x=x+r+18 if x+r+w+30<s.width else x-r-18-w; x=max(10,min(s.width-w-10,x)); z=max(10,min(s.high-y-8,z-10)); c.move('card',x,z); c.tag_lower(c.create_rectangle(x-10,z-7,x+w+10,z+y+4,fill=CARD,outline=LINE,tags='card'),o[0])
    def own(s,i):
        own={n['id'] for n in s.plan['orig']}|set(s.plan['starts'])
        for a,_,_,n,*_ in s.steps[:i]: own.add(n) if a=='take' else own.discard(n)
        return own
if __name__=='__main__':
    near={0:[1],1:[0,2,4],2:[1,3],3:[2],4:[1]}; assert way(3,{0,1},near)==[2,3] and way(9,{0},near) is None and lost(1,{0,1,2,3},[0],near)==[1,2,3] and lost(3,{0,1,2,3},[0],near)==[3]; print('ok')
