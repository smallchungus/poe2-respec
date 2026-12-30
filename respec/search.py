"""Looks for the best passive tree with several calculators at the same time.
One real score takes about 30 milliseconds, so trying every tree for real is slow. Instead: work out what each passive changes, seen from the best plan so far,
add those changes up for many thousands of trees, and score only the best of those for real. The winner is where the next round starts, and every real score makes the next guesses better."""
import json,math
from concurrent.futures import ThreadPoolExecutor
from time import time
import calc
class Search:
    known=rows='' # the passives that did something in this run, with a minus if that was only for your defences, and what they did in the last full look, or for the last plan
    def __init__(s,n,**env):
        calc.warm(n); s.env=env; s.P=[calc.take() for _ in range(n)]; s.ex=ThreadPoolExecutor(n+4); s.tried={}; s.rough=set(); s.rounds=0; s.seen=s.part=None; s.calm=2; s.sure=False; s.strict=env.get('FREE') is None
        def start(i): calc.tell(s.P[i],'opt.lua',dict(env,SERVE=1)); return s.answer(i)
        s.up=[s.ex.submit(start,i) for i in range(n)]
    def answer(s,i):
        t,l=calc.hear(s.P[i],'SRV|')
        return l.split('|')[2:] if l else calc.wrong(t)
    def ask(s,i,*x): s.P[i].stdin.write('|'.join(map(str,x)).encode()+b'\n'); s.P[i].stdin.flush(); return s.answer(i)
    def all(s,f): return list(s.ex.map(lambda i:s.ask(i,*f(i)),range(len(s.P))))
    def values(s,plan,only=''):
        """What each passive does, seen from this plan. only: just these, the others keep what they had."""
        n=len(s.P); had=s.part if not only and s.seen==plan and s.part else ('','') # some just got their value
        rows=';'.join(filter(None,[had[1],*(x[0] for x in s.all(lambda i:('VALUE',plan,i,n,Search.known,only,had[0])))])); s.part=(only,rows) if only else None; Search.known=','.join({*Search.known.split(','),*moved(rows)}-{''})
        if not only: Search.rows=rows
        s.use(plan,rows,only)
    def use(s,plan,rows,only=''): s.all(lambda i:('SET',plan,rows,only)); s.seen=plan; s.sure=not only
    def real(s,plans,points,refunds):
        """The best of these plans that keeps the rules, as (score, plan). When there are many, all get a glance, and the best ones a proper look, until the best one is a proper one."""
        def ask(how,new):
            n=len(s.P)
            for i,x in enumerate(s.all(lambda i:(how,*new[i::n]))):
                for p,r in zip(new[i::n],x[0].split(';')): s.tried[p]=[float(v) for v in r.split(',')]
            t=';'.join(p+':'+','.join(map(str,s.tried[p][4:])) for p in new); s.all(lambda i:('LEARN',t))
        new=[p for p in dict.fromkeys(plans) if p not in s.tried]
        if len(new)>len(s.P): ask('GLANCE',new); s.rough|=set(new)
        elif new: ask('TRY',new)
        while True:
            good=sorted(((v,p) for p in dict.fromkeys(plans) for v,ok,size,back in [s.tried[p][:4]] if ok and size<=points and back<=refunds),reverse=True)
            if not good or good[0][1] not in s.rough: return good[0] if good else None
            new=[p for _,p in good[:len(s.P)] if p in s.rough]; ask('TRY',new); s.rough-=set(new)
    def best(s,points,refunds,secs,start='',hold=False,stay=None,rounds=99):
        """The best plan it can find, as (score, plan). It stops when two rounds in a row bring nothing, after that many rounds, or after that many seconds.
        hold: start itself stays as it is and only gets passives added. stay: what the last plan said, which is kept unless something is clearly better."""
        [x.result() for x in s.up]; new=s.real([start],points,refunds); score,plan=new or (0,''); same=0
        if s.seen is None and s.strict: s.values('')
        if s.seen!=start:
            if Search.rows: s.use(start,Search.rows); s.sure=False # what the passives did for another plan is good enough to begin with
            else: s.values(start)
        end=time()+secs; first=s.rounds
        while same<s.calm and s.rounds-first<rounds and (time()<end or s.rounds==first):
            s.rounds+=1; ms=250*min(4,1+same); got=s.most({p:float(v) for x in s.all(lambda i:('SEARCH',s.rounds*100+i,ms,points,refunds,1 if hold else 0)) for p,v in (y.split(':') for y in x[0].split(';'))},plan,4+4*same)
            new=s.real([plan]+got,points,refunds)
            if new and new[0]>score+1e-6: (score,plan),same=new,0; s.values(plan,','.join({i.strip('-') for p in sorted(got,key=lambda p:-s.tried[p][0])[:40]+[plan] for i in p.split(',')}-{''})) # only what the good trees do not agree on
            elif not s.sure: s.values(plan) # nothing better: look at everything once more before it counts
            else: same+=1
        old=s.real([stay],points,refunds) if stay else None
        return old if old and old[0]>score-.01 else (score,plan)
    def most(s,guess,plan,many):
        """The trees worth a real score: the ones with the best guess, and the best small and bigger changes, since a small one is guessed better."""
        L=sorted(guess,key=lambda p:-guess[p]); size={}; now=ids(plan)
        for p in L: size.setdefault(int(3*math.log(1+len(ids(p)^now))),p)
        return list(dict.fromkeys(L[:many*len(s.P)]+list(size.values())))
    def top(s,n,points,refunds):
        """The n best plans that keep the rules, out of all that got a real score."""
        return [p for p,(v,ok,size,back,*_) in sorted(s.tried.items(),key=lambda x:-x[1][0]) if ok and size<=points and back<=refunds][:n]
    def done(s,plan,out):
        """Starts to work a plan out and to write it, and returns a future with it. One calculator does this and answers no more questions here. The last one stays: somebody may still ask, so then another one has to do it."""
        q=s.P.pop() if len(s.P)>1 else None
        def work():
            if q:
                q.stdin.write(('DONE|%s|%s\n'%(plan,out)).encode()); q.stdin.flush(); t,end=calc.hear(q,'END')
                if not end: calc.drop(q); calc.wrong(t)
                calc.back(q)
            else: calc.lua('opt.lua',**{**s.env,'TAKE':plan,'OUT':out})
            return json.load(open(out+'.json',encoding='utf8'))
        return s.ex.submit(work)
    def close(s):
        for q in s.P:
            try: q.stdin.write(b'QUIT\n'); q.stdin.flush(); calc.back(q) if calc.hear(q,'END')[1] else calc.drop(q)
            except OSError: calc.drop(q) # it stopped by itself
        s.P=[]
def moved(rows):
    """The passives in what values() found. The last ten numbers of each are the defences and the like, the ones before are damage."""
    return ['-'*(not any(float(v) for v in x.split(',')[:-10]))+k[1:] for k,x in (r.split(':') for r in rows.split(';') if r)]
def ids(plan): return {int(x) for x in plan.split(',') if x}
