"""The passive tree: where every passive sits, the order of the steps, the picture, and the file for the game's Build Planner."""
import html,json,math
from calc import ROOT
def order(p):
    """Click order where the tree stays connected and points never run out: first everything to refund, then everything to take. Only a passive that others still hang on has to wait for their new way."""
    if p['take'] and not p['refund'] and all(n.get('turn') for n in p['take']): return [('take',n) for n in sorted(p['take'],key=lambda n:n['turn'])] # already worked out with real scores
    L={n['id']:n['links'] for k in('orig','take') for n in p[k]}; mode={n['id']:n['mode'] for n in p['final']}; S=set(p['starts'])
    cur={n['id'] for n in p['orig']}
    need={n['id']:n.get('needs') or [] for k in('orig','take') for n in p[k]}; adj={}
    for a,l in L.items():
        for b in l: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    def seen(s):
        v=set(S);q=list(S);wait=set()
        while q:
            a=q.pop()
            for b in adj.get(a,()):
                if b in s and b not in v and (not mode.get(a) or mode.get(a)==mode.get(b)): wait.add(b)
            for b in [b for b in wait if all(x in v for x in need.get(b,()))]: wait.discard(b); v.add(b); q.append(b)
        return v-S
    assert seen(cur)==cur,'start tree not connected'
    # some refunds hold up a branch that stays. These are the few passives to take before all refunds can go
    gone={n['id'] for n in p['refund']}; first={n['id'] for n in p['take']}; whole=lambda t:seen((cur|t)-gone)==(cur|t)-gone and seen(cur|t)==cur|t
    for n in sorted(p['take'],key=lambda n:n['val']): first-={n['id']} if whole(first-{n['id']}) else set()
    def way(early,first=()):
        """early: refunds first. Without it a refund only comes when a point is needed, which sometimes gets by with fewer borrowed points. first: take these before the others, and then the rest of the refunds."""
        cur={n['id'] for n in p['orig']}; take={n['id']:n for n in p['take']}; ref={n['id']:n for n in p['refund']}; pts,steps,lent,last=p['points'],[],{},None
        kept={n['id']:n for n in p['orig'] if n['id'] not in ref and not mode.get(n['id'])}
        while take or ref or lent:
            if not take and not ref: take,lent=lent,{}
            can=[i for i in take if i in seen(cur|{i})] if pts>0 else []; off=[i for i in ref if seen(cur-{i})==cur-{i}]; near=lambda i:i in adj.get(last,()) # the neighbour of the last one next, so nobody has to jump around the tree
            if off and (not can or early and (first or not steps or steps[-1][0]=='refund')): last=min(off,key=lambda i:(not near(i),ref[i]['val'])); steps.append(('refund',ref.pop(last)))
            elif can: last=max(can,key=lambda i:(i in first,near(i),take[i]['val'])); steps.append(('take',take.pop(last))); cur.add(last); pts-=1; continue
            else: # swaps that depend on each other: borrow a point from a kept branch tip, retake it at the end
                c=[i for i in kept if i in cur and seen(cur-{i})==cur-{i} and not any(i in L[t] or t in L[i] for t in take)]
                assert c,'no legal click order'
                last=min(c,key=lambda i:kept[i]['val']); lent[last]=kept[last]; steps.append(('refund',{**kept[last],'name':kept[last]['name']+' (borrowed, you retake it at the end)'}))
            cur.discard(last); pts+=1
        want={f['id'] for f in p['final']}; assert seen(cur)==cur and cur<=want and all(n['id'] in cur for n in p['take']) and not any(n['id'] in cur for n in p['refund']),'plan does not reach its target'; return steps
    return min(way(True,first or {0}),way(True),way(False),key=len)
def tree(*who):
    """The passive tree as one character sees it. Classes that share a start have other passives in the same spots, so name the class and ascendancy."""
    T=json.load(open(ROOT+'/pob/src/TreeData/1_0/tree.json',encoding='utf8'))
    for n in T['nodes'].values():
        for w in who if n.get('isSwitchable') else (): n.update({k:v for k,v in n['options'].get(w,{}).items() if k!='id'})
    return T
def buildfile(p,steps,T,path):
    N=T['nodes']; note={n['id']:'<green>{Step %d of %d}'%(k,len(steps))+('\nPick '+n['name'].split()[-1] if n['name'].split()[-1] in('Strength','Dexterity','Intelligence') else '') for k,(a,n) in enumerate(steps,1) if a!='refund'}
    asc=next((a.get('internalId') or a['id'] for c in T['classes'] for a in c['ascendancies'] if a['name']==p['ascendancy']),None)
    ps=[]
    for f in p['final']:
        sid=N.get(str(f['id']),{}).get('stringId')
        if not sid: continue
        o={'id':sid}
        if f['mode']: o['weapon_set']=f['mode']
        if f['id'] in note: o['additional_text']=note[f['id']]
        ps.append(o if len(o)>1 else sid)
    b={'name':'Optimized '+(p['ascendancy'] or p['class']),'description':'Refund in order: '+', '.join(n['name'] for a,n in steps if a=='refund'),'passives':ps}
    if asc: b['ascendancy']=asc
    json.dump(b,open(path,'w',encoding='utf8'),indent=1)
def layout(T):
    """Where every passive sits, and which ones are joined."""
    N,G,C=T['nodes'],T['groups'],T['constants']; P={}
    for k,n in N.items():
        if 'group' not in n or n.get('ascendancyName') or n.get('ascendancyId') or not G[n['group']-1]: continue
        g=G[n['group']-1]; a=C['orbitAnglesByOrbit'][n['orbit']][n['orbitIndex']]; r=C['orbitRadii'][n['orbit']]; P[int(k)]=(g['x']+math.sin(a)*r,g['y']-math.cos(a)*r)
    return P,{tuple(sorted((int(k),c['id']))) for k,n in N.items() for c in n.get('connections',[]) if int(k) in P and c['id'] in P}
def landmark(i,own,T,P):
    """The big passive to look for: searching the game's tree for its name lights up one spot. One you already have is easier to see."""
    x,y=P[i]; far=lambda k:math.dist(P[k],(x,y))*(1 if k in own else 1.5); return min((int(k) for k,n in T['nodes'].items() if n.get('isNotable') and int(k) in P and int(k)!=i),key=far,default=None)
def where(i,own,T,P):
    """Many passives share a name, so say which big one it is next to."""
    near=landmark(i,own,T,P) if i in P else None
    if near is None: return ''
    (x,y)=P[i]; dx,dy=x-P[near][0],y-P[near][1]; a=(['','right','left'][(dx>0)-(dx<0)] if abs(dx)>abs(dy)*.4 else ''); b=(['','below','above'][(dy>0)-(dy<0)] if abs(dy)>abs(dx)*.4 else '')
    return '%s %s%s'%(' and '.join(filter(None,(b,a)))+(' of' if a else ''),T['nodes'][str(near)]['name'],', which you have' if near in own else '')
def road(p):
    """What an attribute passive is for: the first big passive after it that you only get to through it. ponytail: weapon sets are not looked at"""
    L={n['id']:set(n['links']) for k in('orig','take') for n in p[k]}; every={f['id'] for f in p['final']}&set(L); big=[n for n in p['take'] if n.get('notable')]
    for n in p['take']:
        if n['name'] not in('Strength','Dexterity','Intelligence') or n.get('to'): continue
        got=set(p['starts']); new=got
        while new: new={i for i in every-got-{n['id']} if L[i]&got}; got|=new
        n['to']=next((b['name'] for b in big if b['id'] not in got),False)
def placed(p,T):
    """The steps in click order, each with its passive and a hint where that is. Attribute passives to change come right after what can be refunded first."""
    road(p); steps=order(p); k=next((i for i,(a,_) in enumerate(steps) if a!='refund'),len(steps)); steps[k:k]=[('change',n) for n in p.get('change',())]; P=layout(T)[0]; own={n['id'] for n in p['orig']}
    for k,n in steps: n['where']=where(n['id'],own,T,P); own.discard(n['id']) if k=='refund' else own.add(n['id'])
    return steps,[[k,n['name'],n['text'],n['id'],n['where']] for k,n in steps]
def picture(p,steps,T,path):
    N=T['nodes']; P,E=layout(T); used={i for e in E for i in e}
    own={n['id'] for n in p['orig']}|set(p['starts']); want={f['id'] for f in p['final']}|set(p['starts'])
    ch=[n['id'] for _,n in steps if n['id'] in P]
    if not ch: return False
    m=900; X=[P[i][0] for i in ch];Y=[P[i][1] for i in ch]; x0,x1,y0,y1=min(X)-m,max(X)+m,min(Y)-m,max(Y)+m
    K,A,R='#d8b45a','#3ddc84','#ff5c5c'; k=max(1,(x1-x0)/6000); num={n['id']:j for j,(_,n) in enumerate(steps,1)}
    o=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="1600" font-family="sans-serif" font-weight="bold" text-anchor="middle"><rect x="%d" y="%d" width="100%%" height="100%%" fill="#12141a"/>'%(x0,y0,x1-x0,y1-y0,x0,y0)]
    for z in(0,1):
        for a,b in E:
            i,w=a in want and b in want,a in own and b in own
            if z!=i: continue
            c,t=(K,22) if i and w else (A,22) if i else (R,14) if w else ('#2b303b',7)
            o.append('<path d="M%d %dL%d %d" stroke="%s" stroke-width="%d"%s/>'%(*P[a],*P[b],c,t*k,' stroke-dasharray="40 25"' if w and not i else ''))
    for i in sorted(used,key=lambda i:i in num):
        x,y=P[i]
        if not(x0<x<x1 and y0<y<y1): continue
        c=K if i in own and i in want else A if i in want else R if i in own else '#3a404d'
        o.append('<circle cx="%d" cy="%d" r="%d" fill="%s"/>'%(x,y,(52 if i in num else 36 if c==K else 20)*k,c))
        if i in num: o.append('<text x="%d" y="%d" font-size="%d" fill="#0b0c10">%d</text>'%(x,y+18*k,52*k,num[i]))
    far=lambda n:P[n['id']][0]>x1-(x1-x0)*.25
    for a,n in steps:
        if n['notable'] and n['id'] in P: o.append('<text x="%d" y="%d" font-size="%d" fill="%s" stroke="#12141a" stroke-width="%d" paint-order="stroke" text-anchor="%s">%s</text>'%(P[n['id']][0]+(-70 if far(n) else 70)*k,P[n['id']][1]+28*k,80*k,A if a=='take' else R,24*k,'end' if far(n) else 'start',html.escape(n['name'])))
    for j,(c,t) in enumerate(((A,'Take'),(R,'Refund'),(K,'Keep'))): o.append('<text x="%d" y="%d" font-size="%d" fill="%s" text-anchor="start">%s</text>'%(x0+60*k,y0+(j+1)*110*k,90*k,c,t))
    open(path,'w',encoding='utf8').write('\n'.join(o)+'</svg>'); return True
