"""Looks for the best passive tree with several calculators at the same time.
One real score takes about 20 milliseconds, so trying every tree for real is slow. Instead: work out what each passive changes, seen from the best plan so far,
add those changes up for many thousands of trees, and score only the best of those for real. The winner is where the next round starts."""
import json,re
from concurrent.futures import ThreadPoolExecutor
from time import time
import calc
class Search:
    def __init__(s,n,**env):
        calc.warm(n); s.P=[calc.IDLE.pop(0) for _ in range(n)]; s.ex=ThreadPoolExecutor(n); s.known=None; s.tried={}; s.rounds=0; s.seen=None
        def start(i): s.P[i].stdin.write(json.dumps([calc.H+'/lua/opt.lua',{k:str(v) for k,v in dict(env,SERVE=1).items() if v is not None}]).encode()+b'\n'); s.P[i].stdin.flush(); return s.answer(i)
        s.up=[s.ex.submit(start,i) for i in range(n)]
    def answer(s,i):
        seen=[]
        for l in s.P[i].stdout:
            l=l.decode('utf8','replace').strip('\r\n')
            if l.startswith('SRV|'): return l.split('|')[2:]
            seen.append(l)
        t='\n'.join(seen); m=re.search(r'USERMSG (.*)',t); raise SystemExit(m[1].strip() if m else 'calculator failed: '+t[-600:])
    def ask(s,i,*x): s.P[i].stdin.write('|'.join(map(str,x)).encode()+b'\n'); s.P[i].stdin.flush(); return s.answer(i)
    def all(s,f): return list(s.ex.map(lambda i:s.ask(i,*f(i)),range(len(s.P))))
    def values(s,plan):
        n=len(s.P); rows=';'.join(x[0] for x in s.all(lambda i:('VALUE',plan,i,n,s.known or '')) if x[0])
        if s.known is None: s.known=';'.join(r.split(':')[0] for r in rows.split(';')) # the others change nothing, so later rounds skip them
        s.all(lambda i:('SET',plan,rows)); s.seen=plan
    def real(s,plans,points,refunds):
        """The best of these plans that keeps the rules, as (score, plan)."""
        new=[p for p in dict.fromkeys(plans) if p not in s.tried]; n=len(s.P)
        for i,x in enumerate(s.all(lambda i:('TRY',*new[i::n])) if new else []):
            for p,r in zip(new[i::n],x[0].split(';')): s.tried[p]=[float(v) for v in r.split(',')]
        return max(((v,p) for p in plans for v,ok,size,back in [s.tried[p]] if ok and size<=points and back<=refunds),default=None)
    def best(s,points,refunds,secs,start='',hold=False,stay=None,rounds=99):
        """The best plan it can find, as (score, plan). It stops when two rounds in a row bring nothing, after that many rounds, or after that many seconds.
        hold: start itself stays as it is and only gets passives added. stay: what the last plan said, which is kept unless something is clearly better."""
        [x.result() for x in s.up]; score=(s.real([start],points,refunds) or (0,))[0]; plan=start; same=0
        if s.known is None: s.values('')
        end=time()+secs; first=s.rounds
        while same<2 and s.rounds-first<rounds and (time()<end or s.rounds==first):
            if s.seen!=plan: s.values(plan)
            s.rounds+=1; ms=int(min(700*(1+same),max(300,(end-time())*600))); got=s.all(lambda i:('SEARCH',s.rounds*100+i,ms,points,refunds,1 if hold else 0))
            new=s.real([plan]+[p for x in got for p in x[0].split(';')],points,refunds)
            if new and new[0]>score+1e-6: (score,plan),same=new,0
            else: same+=1
        old=s.real([stay],points,refunds) if stay else None
        return old if old and old[0]>score-.01 else (score,plan)
    def top(s,n,points,refunds):
        """The n best plans that keep the rules, out of all that got a real score."""
        return [p for p,(v,ok,size,back) in sorted(s.tried.items(),key=lambda x:-x[1][0]) if ok and size<=points and back<=refunds][:n]
    def done(s,plan,out):
        """Starts to work a plan out and to write it, and returns a future with it. The calculator that does this stops afterwards, the others stay free for more questions."""
        q=s.P.pop()
        def work():
            q.stdin.write(('DONE|%s|%s\n'%(plan,out)).encode()); q.stdin.close(); t=q.stdout.read().decode('utf8','replace'); q.wait()
            if 'LUA ERROR' in t: raise SystemExit('calculator failed: '+t[-600:])
            return json.load(open(out+'.json',encoding='utf8'))
        return s.ex.submit(work)
    def close(s):
        for q in s.P: q.kill()
        s.P=[]
def ids(plan): return {int(x) for x in plan.split(',') if x}
