"""Optimize the passive tree of any PoE2 build.
python optimize.py BUILD [--points N] [--refund N] [--weight 0..1] [--skill "Name"] [--combo "Skill A, Skill B x4"] [--clear "Skill A, Skill B"] [--auto] [--secs N] [--seeds N] [--free] [--out DIR]
BUILD: pobb.in or poe.ninja/poe2/pob link, a PoB code, or a PoB .xml. weight 1 = all damage, 0 = all defence.
--combo is what you press on a boss, --clear what you press on packs while you walk."""
import argparse,base64,html,json,math,os,re,subprocess,sys,urllib.error,urllib.request,zlib
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
def load(src,out):
    if os.path.isfile(src):
        if src.endswith('.json'): return os.path.abspath(src)
        x=open(src,encoding='utf8').read()
        if x.lstrip().startswith('<'): return os.path.abspath(src)
        src=x.strip()
    m=re.fullmatch(r'https://(pobb\.in|poe\.ninja/poe2/pob)/([\w-]+)',src)
    if m:
        u='https://pobb.in/pob/'+m[2] if m[1]=='pobb.in' else 'https://poe.ninja/poe2/pob/raw/'+m[2]
        src=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read(2_000_000).decode().strip()
    d=zlib.decompressobj(); x=d.decompress(base64.urlsafe_b64decode(src+'='*(-len(src)%4)),20_000_000).decode('utf8')
    assert '<PathOfBuilding2' in x[:300],'not a PoE2 Path of Building code'
    p=os.path.join(out,'input.xml'); open(p,'w',encoding='utf8').write(x); return p
def read(src,out):
    try: p=load(src,out)
    except urllib.error.URLError as e: raise SystemExit('Could not download that build (%s). Check the link and your internet.'%getattr(e,'reason',e))
    except Exception: raise SystemExit('Could not read that build. Use a pobb.in or poe.ninja/poe2/pob link, or a Path of Building code for PoE 2.')
    if p.endswith('.xml'):
        x=open(p,encoding='utf8').read(); v=re.findall(r'<Spec\b[^>]*?treeVersion="(\w+)"',x); a=re.search(r'<Tree\b[^>]*?activeSpec="(\d+)"',x)
        if v and v[min(int(a[1]) if a else 1,len(v))-1]!='1_0': raise SystemExit('That build uses an old passive tree. Open it in Path of Building, convert it to the current tree, and use the new code.')
    return p
def lua(script,**env):
    r=subprocess.run([sys.executable,'-I',H+'/pob.py',H+'/pob',H+'/'+script],stdin=subprocess.DEVNULL,capture_output=True,env={**{k:v for k,v in os.environ.items() if k not in env},**{k:str(v) for k,v in env.items() if v is not None}},timeout=600)
    t=r.stdout.decode('utf8','replace')
    m=re.search(r'USERMSG (.*)',t)
    if m: raise SystemExit(m[1].strip())
    if r.returncode or 'LUA ERROR' in t: raise SystemExit('calculator failed: '+(t+r.stderr.decode('utf8','replace'))[-600:])
    return t
def better(IN,text,kind='boss'):
    """A stronger combo from skills the build already has, or None. Both ways of playing it must agree that it is stronger. The plan does not depend on it."""
    try: t=lua('combos.lua',IN=IN,KIND=kind,**{'CLEAR' if kind=='pack' else 'COMBO':text})
    except (SystemExit,subprocess.TimeoutExpired): return None
    m=re.search(r'^COMBO\|(.*)',t,re.M)
    if not m: return None
    c,now,best,time,still,mine,two,twonow=m[1].split('|'); now,best=float(now),float(best)
    if best<now*1.02 or now and float(two)<float(twonow)*1.02 or not now and ',' not in c: return None
    return dict(text=c,now=now,best=best,time=float(time),still=float(still),mine=float(mine),fill=(re.search(r'^FILL\|(.*?)\s*$',t,re.M) or ['',''])[1],adds=sorted(((n,float(v)) for n,v in re.findall(r'^ADDS\|(.*)\|(.*?)\s*$',t,re.M)),key=lambda x:-x[1]))
def pick(IN,combo,clear):
    """The combo for a boss and the one for packs that this build should press. A typed one is only replaced by a stronger one."""
    def one(text,kind):
        t=lua('combos.lua',IN=IN,KIND=kind,**{'CLEAR' if kind=='pack' else 'COMBO':text}); m=re.search(r'^COMBO\|(.*?)\|(.*?)\|(.*?)\|',t,re.M); return text if not m or text and float(m[3])<float(m[2])*1.02 else m[1]
    with ThreadPoolExecutor(2) as ex: return tuple(ex.map(one,(combo,clear),('boss','pack')))
def missing(IN,combo,clear):
    """What this character has that the score leaves out: [where, line, why]."""
    try: return [m.split('|') for m in re.findall(r'^MISS\|(.*?)\s*$',lua('audit.lua',IN=IN,COMBO=combo,CLEAR=clear),re.M)]
    except (SystemExit,subprocess.TimeoutExpired): return None
def order(p):
    """Click order where the tree stays connected and points never run out."""
    L={n['id']:n['links'] for k in('orig','take') for n in p[k]}; mode={n['id']:n['mode'] for n in p['final']}; S=set(p['starts'])
    cur={n['id'] for n in p['orig']}; take={n['id']:n for n in p['take']}; ref={n['id']:n for n in p['refund']}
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
    pts,steps,lent,kept=p['points'],[],{},{n['id']:n for n in p['orig'] if n['id'] not in ref and not mode.get(n['id'])}
    while take or ref or lent:
        if not take and not ref: take,lent=lent,{}
        c=[i for i in take if i in seen(cur|{i})] if pts>0 else []
        if c: i=max(c,key=lambda i:take[i]['val']); steps.append(('take',take.pop(i))); cur.add(i); pts-=1; continue
        c=[i for i in ref if seen(cur-{i})==cur-{i}]
        if not c: # swaps that depend on each other: borrow a point from a kept branch tip, retake it at the end
            c=[i for i in kept if i in cur and seen(cur-{i})==cur-{i} and not any(i in L[t] or t in L[i] for t in take)]
            assert c,'no legal click order'
            i=min(c,key=lambda i:kept[i]['val']); lent[i]=kept[i]; steps.append(('refund',{**kept[i],'name':kept[i]['name']+' (borrowed, you retake it at the end)'})); cur.discard(i); pts+=1; continue
        i=min(c,key=lambda i:ref[i]['val']); steps.append(('refund',ref.pop(i))); cur.discard(i); pts+=1
    want={f['id'] for f in p['final']}; assert seen(cur)==cur and cur<=want and all(n['id'] in cur for n in p['take']) and not any(n['id'] in cur for n in p['refund']),'plan does not reach its target'; return steps
def tree(): return json.load(open(H+'/pob/src/TreeData/1_0/tree.json',encoding='utf8'))
def buildfile(p,steps,T,path):
    N=T['nodes']; note={n['id']:'<green>{Step %d of %d}'%(k,len(steps))+('\nPick '+n['name'] if n['name'] in('Strength','Dexterity','Intelligence') else '') for k,(a,n) in enumerate(steps,1) if a=='take'}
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
def where(i,own,T,P):
    """Many passives share a name, so say which big one it is next to. One you already have is easier to spot."""
    if i not in P: return ''
    x,y=P[i]; far=lambda k:math.dist(P[k],(x,y))*(1 if k in own else 1.5); near=min((int(k) for k,n in T['nodes'].items() if n.get('isNotable') and int(k) in P and int(k)!=i),key=far,default=None)
    if near is None: return ''
    dx,dy=x-P[near][0],y-P[near][1]; a=(['','right','left'][(dx>0)-(dx<0)] if abs(dx)>abs(dy)*.4 else ''); b=(['','below','above'][(dy>0)-(dy<0)] if abs(dy)>abs(dx)*.4 else '')
    return '%s %s%s'%(' and '.join(filter(None,(b,a)))+(' of' if a else ''),T['nodes'][str(near)]['name'],', which you have' if near in own else '')
def placed(p,T):
    """The steps in click order, each with its passive and a hint where that is."""
    steps=order(p); P=layout(T)[0]; own={n['id'] for n in p['orig']}
    for k,n in steps: n['where']=where(n['id'],own,T,P); own.add(n['id']) if k=='take' else own.discard(n['id'])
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
def page(L,svg,path):
    """The same plan as one web page: picture on top, then the text of plan.md."""
    o=[];end=''
    for l in L:
        t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',html.escape(l)); k=re.match(r'\d+\. |- |\| |#+ ',l); k=k[0] if k else ''
        want='ol' if k[:1].isdigit() else {'- ':'ul','| ':'table'}.get(k,'')
        if l.startswith('|--') or (not l and end!='table'): continue
        if want!=end: o+=['</%s>'%end]*bool(end)+['<%s>'%want]*bool(want); end=want
        if want=='table': o.append('<tr>'+''.join('<td>%s</td>'%c.strip() for c in t.strip('|').split('|'))+'</tr>')
        elif want: o.append('<li>'+t[len(k):]+'</li>')
        elif k: o.append('<h%d>%s</h%d>'%(len(k)-1,t[len(k):],len(k)-1))
        elif l: o.append('<p>'+t+'</p>')
    if end: o.append('</%s>'%end)
    open(path,'w',encoding='utf8').write('<!doctype html><html lang="en"><meta charset="utf-8"><title>PoE2 Respec plan</title><style>body{background:#12141a;color:#e8e6e0;font:17px/1.5 system-ui,sans-serif;max-width:1100px;margin:auto;padding:16px}svg{width:100%;height:auto;max-height:85vh}td{padding:4px 24px 4px 0}h1,h2{color:#d8b45a}li{margin:6px 0}</style>'+(open(svg,encoding='utf8').read() if svg else '')+'\n'.join(o)+'<p><small>Scores come from Path of Building Community. This product isn\'t affiliated with or endorsed by Grinding Gear Games in any way.</small></p></html>')
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('build')
    for f,t,d in(('points',int,0),('refund',int,10),('weight',float,.5),('skill',str,None),('combo',str,None),('clear',str,None),('secs',int,20),('seeds',int,max(2,min(6,(os.cpu_count() or 4)//2))),('out',str,'out')): a.add_argument('--'+f,type=t,default=d)
    a.add_argument('--auto',action='store_true',help='also work out what to press, on a boss and on packs, and plan the tree for that')
    a.add_argument('--free',action='store_true',help='also allow refunding nodes the calculator sees no value in'); a=a.parse_args()
    if not os.path.isfile(H+'/pob/runtime/lua51.dll'): raise SystemExit('Path of Building is missing. Run the setup commands in README.md first.')
    os.makedirs(a.out,exist_ok=True); O=os.path.abspath(a.out); IN=read(a.build,O)
    pre=[O+'/seed%d'%i for i in range(1,a.seeds+1)]
    for turn in range(3 if a.auto else 1): # with --auto: pick the combo, then the tree for it, then look if that tree wants another combo. Two trees at most
        if a.auto:
            was=(a.combo,a.clear)
            with ThreadPoolExecutor(2) as ex: new=ex.submit(pick,O+'/plan.xml' if turn else IN,*was) if turn<2 else None; gaps=ex.submit(missing,IN,*was) if turn else None
            if turn and (not new or new.result()==was): gaps=gaps.result(); break
            a.combo,a.clear=new.result()
        with ThreadPoolExecutor(max(2,min(6,(os.cpu_count() or 4)//2))+3) as ex:
            find=ex.submit(better,IN,a.combo) if not a.auto and (a.combo or not (a.skill or a.clear)) else None; walk=ex.submit(better,IN,a.clear,'pack') if not a.auto and (a.clear or not a.skill) else None; gaps=ex.submit(missing,IN,a.combo,a.clear) if not a.auto else None
            list(ex.map(lambda i:lua('opt.lua',IN=IN,OUT=pre[i],SEED=i+1,SECS=a.secs,POINTS=a.points,R=a.refund,W=a.weight,SKILL=a.skill,COMBO=a.combo,CLEAR=a.clear,FREE=1 if a.free else None),range(a.seeds)))
            find=find and find.result(); walk=walk and walk.result(); gaps=gaps and gaps.result()
        ps=[json.load(open(x+'.json',encoding='utf8')) for x in pre]; good=[i for i,p in enumerate(ps) if p['legal'] and not p['lost'] and abs(p['score']-p['search'])<.02+.02*sum(n['name'] in('Strength','Dexterity','Intelligence') for n in p['take'])]
        assert good,'no plan survived being applied'
        i=max(good,key=lambda i:ps[i]['score']); p=ps[i]; T=tree(); steps,clicks=placed(p,T)
        os.replace(pre[i]+'.xml',O+'/plan.xml')
        for x in pre:
            for e in('.xml','.json'):
                if os.path.exists(x+e): os.remove(x+e)
    json.dump({**p,'press':dict(boss=a.combo or '',pack=a.clear or ''),'better':find,'better_clear':walk,'missing':gaps,'steps':clicks},open(O+'/plan.json','w',encoding='utf8')); buildfile(p,steps,T,O+'/plan.build'); pic=picture(p,steps,T,O+'/plan.svg')
    sk=p['skills'][0]['name'] if IN.endswith('.xml') or a.skill or a.combo or a.clear else None
    sc=lambda f,r=None,clear=not a.combo:[float(v) for v in re.search(r'SCORE [^|]*\|(.*)',lua('rescore.lua',IN=f,SKILL=None if a.combo or a.clear else sk,COMBO=None if clear else a.combo,CLEAR=a.clear if clear else None,RES=r))[1].split('|')]
    w=[]
    if sk:
        with ThreadPoolExecutor(4) as ex: b0,n0,n1,*n2=ex.map(lambda t:sc(*t),((IN,0),(O+'/plan.xml',0),(O+'/plan.xml',None))+((O+'/plan.xml',None,True),)*bool(a.combo and a.clear))
        got=p['skills'][0]['after']; assert abs(n1[0]/got-1)<.02,('saved file scores differently',n1[0],got); assert not n2 or abs(n2[0][0]/p['skills'][1]['after']-1)<.02,('saved file clears differently',n2,p['skills'][1]); p['dmg0']=n0[0]/max(b0[0],1)-1
        if not a.clear and p['dmg']>.05 and p['dmg0']<p['dmg']*.6: w.append('Most of the damage gain is resistance penetration. If curses or exposure already lower enemy resistance, expect about %+.0f%%, not %+.0f%%.'%(p['dmg0']*100,p['dmg']*100))
    if p.get('impale'): w.append('This build uses Impale. Path of Building does not count Impale damage yet, so the real damage is higher, and Impale passives and items look worse here than they are. Fill in the combo you use, and Impale gets counted.')
    pc=lambda k:(p['after'][k]/p['before'][k]-1)*100 if p['before'][k] else 0
    for s in p['skills']: s['name']=s['name'].strip() or 'main skill in the build'
    L=['# %s, level %d'%(p['ascendancy'] or p['class'],p['level']),'',*(['## What to press','','- On a boss: **%s**'%a.combo,'- On packs, while you walk: **%s**'%a.clear+(', then keep using %s'%p['clear']['fill'] if p.get('clear') and p['clear'].get('fill') else ''),''] if a.auto and a.combo and a.clear else []),'Scored skill: '+', '.join('%s (%d%%)'%(s['name'],s['weight']*100) for s in p['skills']),'','| | Change |','|---|---|',*(['| %s | %+.1f%% |'%('Packs per minute' if s['kind']=='pack' else 'Damage on a boss',(s['after']/max(s['before'],1e-9)-1)*100) for s in p['skills']] if a.clear else ['| Damage | %+.1f%% |'%(p['dmg']*100)]),'| Effective life | %+.1f%% |'%pc('ehp'),'| Biggest hit survived | %+.1f%% |'%pc('hit'),'','## Steps','']
    q=p.get('loop')
    if q:
        i=L.index('## Steps'); per=p['skills'][0]
        T=['## Your combo','','%s: %s to %s damage per second.'%(per['name'],format(round(per['before']),','),format(round(per['after']),',')),'']+['- %s: %.0f%% of the damage, %.1f seconds'%(x['name']+(' x%d'%x['n'] if x['n']>1 else ''),x['share']*100,x['time']) for x in q['parts']]
        T+=['- %s pops a burn %d of %d times'%(x['name'],x['pops'],x['n']) for x in q['parts'] if x.get('pops')]+(['- %s pops a freeze, about one freeze every %.0f seconds'%(x['name'],p['thaw']) for x in q['parts'] if x.get('shatters',0)>=.05])
        T+=['- %s out of Stealth: %d per loop, worth %.1f normal ones each'%(x['name'],x['amb'],x['boost']) for x in q['parts'] if x.get('amb')]+['- %s makes %.1f Ice Fragments that hit'%(x['name'],x['frags']) for x in q['parts'] if x.get('frags',0)>=.05]
        if q['after']>.005: T.append('- Buffs that start with a freeze: %.0f%% more hit damage on average'%(q['after']*100))
        if q['sick']>.005: T.append('- The enemy is poisoned %.0f%% of the time, so that share of the Impales also explodes'%(q['sick']*100))
        if q['dot']>.005: T.append('- Burn, poison and other damage over time: %.0f%% of the damage'%(q['dot']*100))
        if q['imp']>0: T.append('- Impales taken out: %.0f%% of the damage. You put in %.1f and can take out %.1f per loop'%(q['imp']*100,q['put'],q['want']))
        T.append('- One loop takes %.1f seconds'%q['time']+(', and you dodge for %.1f of that'%q['gap'] if q['gap'] else '')+(', and %.1f of that is waiting for a cooldown. Add something to press'%(q['time']-q['busy']) if q['time']-q['busy']>.05 else ''))
        L[i:i]=T+['']; w.append('The combo score is an estimate: every hit lands'+(' outside your dodge time' if q['gap'] else '')+', buffs, curses and exposure only count from skills you typed or that are always on, one of the three fire projectiles of Concussive Trap is assumed to hit, and Impale and Stealth follow the published rules, not a game test.'+('' if q['gap'] else ' If you have to move away, add that time, like Dodge 2s.'))
        if abs(q['check']-1)>.1: w.append('Played press by press with real dice, this combo does %.0f%% of what the formula says. Trust the number less than usual.'%(q['check']*100))
    k=p.get('clear')
    if k:
        i=L.index('## Steps'); L[i:i]=['## Clearing while you walk','','%s: %.1f to %.1f packs a minute, walking included. A pack takes %.1f seconds.'%(k['name'],k['before'],k['after'],k['kill']),'','One pack, press by press:','']+['- '+x for x in k['log']]+['']
        w.append('Packs per minute is for comparing, not a promise. It assumes packs of 6 to 16 normal monsters of your level, 15 metres apart, some tight and some spread out, that stand still, and that you keep walking while you attack. Curses and exposure you press are left out there.')
    if walk:
        i=L.index('## Steps'); f=walk
        L[i:i]=['## A faster way to clear while you walk','','**%s**'%f['text']+(', then keep using %s until they are dead'%f['fill'] if f['fill'] else ''),'','%.1f packs a minute on your current tree%s. A pack takes %.1f seconds. Every skill in it lets you keep moving.'%(f['best'],', yours does %.1f (%+.0f%%)'%(f['now'],(f['best']/f['now']-1)*100) if f['now'] else '',f['time']),'']+['- Without %s you lose %.0f%%, even with the rest rearranged'%(n,v*100) for n,v in f['adds'] if v<1]+['']
    if find:
        i=L.index('## Steps'); f=find
        L[i:i]=['## A stronger combo from skills you have','','**%s**'%f['text'],'','%s damage per second on your current tree%s. One loop takes %.1f seconds and you stand still for %.0f%% of it%s.'%(format(round(f['best']),','),', yours does %s (%+.0f%%)'%(format(round(f['now']),','),(f['best']/f['now']-1)*100) if f['now'] else '',f['time'],f['still']*100,' (yours: %.0f%%)'%(f['mine']*100) if f['now'] else '. Type what you press, with your dodge time, to get one that fits how you play'),'']+['- Without %s you lose %.0f%%, even with the rest rearranged'%(n,v*100) for n,v in f['adds'] if v<1]+['','The steps below are for '+('the combo you typed' if a.combo else 'one skill')+'. Make a new plan with this combo if you want to play it.','']
    L+=['%d. **%s %s**: %s%s'%(k,s.title(),n['name'],n['text'],' (%s)'%n['where'] if n['where'] else '') for k,(s,n) in enumerate(steps,1)] or ['No change found that beats the current tree.']
    if gaps is None: w.append('The check for things the score leaves out did not run.')
    if w: L+=['','## Watch out','']+['- '+x for x in w]
    # ponytail: keyword list, not a real model of what the score misses; extend when a plan drops something useful
    gone=[t for _,n in steps if _=='refund' and '(borrowed' not in n['name'] for t in n['text'].split(' / ') if re.search(r'on you|Threshold|Area of Effect|Duration|Flask|Curse|Regeneration|Charge|Buildup|Magnitude|past \d+ seconds|Speed of|Cooldown',t)]
    if gone: L+=['','## You give up (little or none of this is in the score)','']+['- '+t for t in gone]
    if gaps: L+=['','## Not in the math','','Every line of your passives and gear, and every support gem, was taken off once. These moved nothing in the score, so judge them yourself.','']+[x for why in dict.fromkeys(g[2] for g in gaps) for x in ['### '+why,'']+list(dict.fromkeys('- %s: %s'%(g[0],g[1]) for g in gaps if g[2]==why))+['']]
    if p['locked']: L+=['','## Kept, because the calculator cannot value it','']+['- %s: %s'%(l['name'],l['text']) for l in sorted(p['locked'],key=lambda l:l['name'])]
    open(O+'/plan.md','w',encoding='utf8').write('\n'.join(L)+'\n'); page(L,O+'/plan.svg' if pic else None,O+'/plan.html')
    print('OK %s | %s | dmg %+.1f%% (vs 0 res %s) | ehp %+.1f%% | hit %+.1f%% | %d take %d refund | kept %d | %s'%(p['ascendancy'],p['skills'][0]['name'],p['dmg']*100,'%+.1f%%'%(p['dmg0']*100) if 'dmg0' in p else 'not run',pc('ehp'),pc('hit'),len(p['take']),len(p['refund']),len(p['locked']),'picture' if pic else 'no picture'))
if __name__=='__main__': main()
