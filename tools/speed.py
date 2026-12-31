# speed.py OUT INPUT [LAST]: a whole plan, and how much processor time each script took, starting up apart
import sys,time,ctypes,ctypes.wintypes as w,json,os,threading,collections; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/respec')
import calc,subprocess
K=ctypes.windll.kernel32; K.OpenProcess.restype=ctypes.c_void_p
def cpu(h):
    a=[w.FILETIME() for _ in range(4)]; K.GetProcessTimes(ctypes.c_void_p(int(h)),*map(ctypes.byref,a)); return sum((x.dwHighDateTime<<32|x.dwLowDateTime)/1e7 for x in a[2:])
T0=time.time(); rows=[]; real=calc.subprocess.Popen; all_=[]
def Popen(*a,**k): p=real(*a,**k); all_.append((p,time.time()-T0)); return p
calc.subprocess.Popen=Popen
if hasattr(calc,'tell'): # calculators that stay open: count from one question to the next
    tell,hear=calc.tell,calc.hear; at={}
    def tell2(p,script,env): at[p]=(script+' '+(env.get('KIND') or env.get('GEMS') and 'gems' or env.get('SERVE') and 'search' or ''),cpu(p._handle),time.time()); return tell(p,script,env)
    def hear2(p,end):
        r=hear(p,end)
        if r[1] and r[1].startswith('END') and p in at: s,c,t=at.pop(p); rows.append((*s.split(' ',1),t-T0,time.time()-t,cpu(p._handle)-c))
        return r
    calc.tell,calc.hear=tell2,hear2; import search
else:
    ask=calc.ask
    def ask2(script,env):
        if not calc.IDLE: calc.warm(1)
        p=calc.IDLE[0]; t=time.time(); r=ask(script,env); rows.append((script,env.get('KIND') or env.get('GEMS') and 'gems' or '',t-T0,time.time()-t,cpu(p._handle))); return r
    calc.ask=ask2
    import search
    close=search.Search.close
    def close2(s): [rows.append(('search','',0,0,cpu(p._handle))) for p in s.P]; close(s)
    search.Search.close=close2
    done=search.Search.done
    def done2(s,*a):
        p=s.P[-1]; f=done(s,*a); f.add_done_callback(lambda _:rows.append(('search+done','',0,0,cpu(p._handle)))); return f
    search.Search.done=done2
import optimize
O,src=sys.argv[1:3]; os.makedirs(O,exist_ok=True); sys.argv=['optimize.py',src,'--auto','--out='+O,'--weight=0.5','--want=Shroud, Blade Vortex','--gem=9','--quest=10']+(['--last='+sys.argv[3]] if len(sys.argv)>3 else [])
marks=[]
def watch():
    was=None
    while True:
        try: q=json.load(open(O+'/plan.json',encoding='utf8')); b='%s | %d to take, boss %s'%(q.get('busy'),len(q.get('take') or []),[round(x['after']) for x in q.get('skills') or []])
        except (OSError,ValueError): b=was
        if b!=was: marks.append((time.time()-T0,b)); was=b
        time.sleep(.2)
threading.Thread(target=watch,daemon=True).start()
try: optimize.main()
finally:
    d=collections.defaultdict(lambda:[0,0])
    for s,k,_,_,c in rows: d[s+' '+k][0]+=1; d[s+' '+k][1]+=c
    print('wall %.0f s, %d calculators started, %.0f s of processor time in all, %.0f s answering'%(time.time()-T0,len(all_),sum(cpu(p._handle) for p,_ in all_),sum(v[1] for v in d.values())))
    for k,(n,c) in sorted(d.items(),key=lambda x:-x[1][1]): print('%-24s %3d times %6.0f s, each %.1f'%(k,n,c,c/n))
    print('%d cores, %d calculators at a time, %.1f GB free'%(os.cpu_count(),calc.CALCS,calc.free())); [print('%5.0f s  %s'%m) for m in marks]; q=json.load(open(O+'/plan.json',encoding='utf8')); print([(round(x['before']),round(x['after'])) for x in q['skills']],len(q['refund']),len(q['take']),q['press'],q['score']); [print('%6.0f to %4.0f  %-24s %5.0f s of work'%(a,a+b,(x+' '+k)[:24],c)) for x,k,a,b,c in sorted(rows,key=lambda r:r[2])]
    # what was decided, to compare two versions
    try:
        R=json.load(open(O+'/road.json',encoding='utf8')); print('GEMS '+' | '.join('%s: %s'%(n,x[0]) for n,x in sorted(R['sup'].items()))); print('BUFFS '+', '.join(b['skill'] for b in R['buffs'])); print('WORTH',R['score'],R['first'])
    except Exception as e: print('no road',e)
    print('TREE '+','.join(sorted((str(n['id']) for n in q['take']),key=int))); print('SKILLS',[(x['name'],round(x['after'],1)) for x in q['skills']],{k:round(v) for k,v in q['after'].items() if isinstance(v,(int,float))})
