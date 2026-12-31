"""Looks for the best passive tree with several calculators at the same time.
One real score takes about 30 milliseconds, so trying every tree for real is slow. Instead: work out what each passive changes, seen from the best plan so far,
add those changes up for many thousands of trees, and score only the best of those for real. The winner is where the next round starts, and every real score makes the next guesses better."""
import json,math,re
from concurrent.futures import ThreadPoolExecutor
from time import time
import calc
class Search:
    known=rows='' # the passives that did something in this run, with a minus if that was only for your defences, and what they did in the last full look, or for the last plan
    def __init__(s,n,also=(),**env):
        """also: other combos to do it for at the same time, as (kind, combo). A tree is worth what the best combo of each kind does with it."""
        s.combos=[(k,env[n]) for k,n in(('boss','COMBO'),('pack','CLEAR')) if env.get(n)]; s.main=[*range(len(s.combos))]; s.combos+=also; s.live=[*range(len(s.combos))]; env['ALSO']='|'.join('%s:%s'%x for x in also) or None
        calc.sit(n,True); calc.warm(n); s.env=env; s.P=[calc.take() for _ in range(n)]; s.ex=ThreadPoolExecutor(n+4); s.tried={}; s.rough=set(); s.rounds=0; s.seen=s.part=None; s.calm=2; s.sure=False; s.kept=set(); s.strict=env.get('FREE') is None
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
    def use(s,plan,rows,only=''):
        if s.main and rows and width(rows)<len(s.combos): rows=columns(rows,[[k for k,_ in s.combos].index(k) for k,_ in s.combos]) # values from a search for one combo of each kind
        s.all(lambda i:('SET',plan,rows,only)); s.seen=plan; s.sure=not only
    def pair(s,plan):
        """The best combo of each kind on a plan that got a real score, as numbers."""
        f=s.tried[plan][4:]; return [max((i for i in s.live if s.combos[i][0]==s.combos[m][0]),key=lambda i:(f[i],-i)) for m in s.main]
    def near(s,gap):
        """The combos that come within gap of the best plan on any tree so far."""
        k=float(s.env['W'])/len(s.main); best={}
        for v,ok,_,_,*f in s.tried.values():
            for i in s.live if ok else (): best[i]=max(best.get(i,-9e9),v-k*(max(f[j] for j in s.live if s.combos[j][0]==s.combos[i][0])-f[i]))
        return {i for i,v in best.items() if v>max(best.values())-gap}
    def play(s,live,floor):
        """From now on only these combos count, and one kind may lose this much."""
        s.live=sorted(live); s.all(lambda _:('PLAY',','.join(str(i+1) for i in s.live),floor)); at=s.seen if s.sure else None; s.forget()
        if at is not None: s.use(at,Search.rows)
    def swap(s,i,combo,like):
        """Another combo in the place of number i. It starts with what the passives do for number like."""
        if Search.rows and width(Search.rows)==len(s.combos): Search.rows=columns(Search.rows,[like if k==i else k for k in range(len(s.combos))])
        s.combos[i]=(s.combos[i][0],combo); s.all(lambda _:('SWAP',i+1,combo)); s.live=sorted({*s.live,i}); s.forget()
    def worth(s,plan):
        """What each passive is worth, seen from this plan."""
        if s.seen!=plan: s.use(plan,Search.rows)
        return {int(i):float(v) for i,v in (x.split(':') for x in s.ask(0,'WORTH')[0].split(';') if x)}
    def keep(s,passives):
        """These are not refunded from now on."""
        s.kept|=passives; s.all(lambda _:('KEEP',','.join(map(str,sorted(s.kept)))))
    def fits(s,p,points,refunds):
        """Whether a plan that got a real score keeps the rules."""
        _,ok,size,back=s.tried[p][:4]; return ok and size<=points and back<=refunds and not (s.kept and s.kept&{-i for i in ids(p)})
    def forget(s): s.tried={}; s.rough=set(); s.seen=s.part=None; s.sure=False
    def real(s,plans,points,refunds,back=0):
        """The best of these plans that keeps the rules, as (score, plan). back: what every refund counts more for. When there are many, all get a glance, and the best ones a proper look, until the best one is a proper one."""
        def ask(how,new):
            n=len(s.P)
            for i,x in enumerate(s.all(lambda i:(how,*new[i::n]))):
                for p,r in zip(new[i::n],x[0].split(';')): s.tried[p]=[float(v) for v in r.split(',')]
            t=';'.join(p+':'+','.join(map(str,s.tried[p][4:])) for p in new); s.all(lambda i:('LEARN',t))
        new=[p for p in dict.fromkeys(plans) if p not in s.tried]
        if len(new)>len(s.P): ask('GLANCE',new); s.rough|=set(new)
        elif new: ask('TRY',new)
        while True:
            good=sorted(((s.tried[p][0]+back*s.tried[p][3],p) for p in dict.fromkeys(plans) if s.fits(p,points,refunds)),reverse=True)
            if not good or good[0][1] not in s.rough: return good[0] if good else None
            new=[p for _,p in good[:len(s.P)] if p in s.rough]; ask('TRY',new); s.rough-=set(new)
    def best(s,points,refunds,secs,start='',hold=False,stay=None,rounds=99,rough=False):
        """The best plan it can find, as (score, plan). It stops when two rounds in a row bring nothing with fresh values, where the first one also tries every small change of the plan, after that many rounds, or after that many seconds.
        hold: start itself stays as it is and only gets passives added. The score of a plan has the price of its refunds in it, so one that takes a refunded passive back would look like it saved something. It does not: that costs as much as another refund. stay: what the last plan said, which is kept unless something is clearly better. rough: without fresh values and the small changes."""
        up=[x.result() for x in s.up]; back=2*float(up[0][-1])*hold; new=s.real([start],points,refunds,back); score,plan=new or (0,''); same=0
        if s.seen is None and s.strict: s.values('')
        if s.seen!=start:
            if Search.rows: s.use(start,Search.rows); s.sure=False # what the passives did for another plan is good enough to begin with
            else: s.values(start)
        end=time()+secs; first=s.rounds
        while same<s.calm and s.rounds-first<rounds and (time()<end or s.rounds==first):
            s.rounds+=1; ms=(250 if s.sure else 125)*min(4,1+same); # a rough guess does not deserve a long look
            said=s.all(lambda i:('SEARCH',s.rounds*100+i,ms,points,refunds,1 if hold else 0,s.focus(i,plan),150 if s.sure and i==0 and not hold else ''))
            got=s.most([x[0] for x in said],plan,4+4*same)+[x.split(':')[0] for x in said[0][3].split(';') if x]
            new=s.real([plan]+got,points,refunds,back)
            if new and new[0]>score+1e-6: (score,plan),same=new,0; s.values(plan,','.join({i.strip('-') for p in sorted(got,key=lambda p:-s.tried[p][0])[:40]+[plan] for i in p.split(',')}-{''})) # only what the good trees do not agree on
            elif same and not s.sure and not rough: s.values(plan) # nothing better: look at everything once more before it counts
            else: same+=1
        old=s.real([stay],points,refunds,back) if stay else None
        return old if old and old[0]>score-.01 else (score,plan)
    def focus(s,i,plan):
        """The combos that helper i looks for a tree for: half of them for the best ones, the others for the rest in turns."""
        best=s.pair(plan) if s.main else []; k=i//2+s.rounds*(len(s.P)//2)
        if i%2 and len(s.live)>len(best): best=[L[k%len(L)] for L in ([j for j in s.live if s.combos[j][0]==s.combos[m][0]] for m in s.main)]
        return ','.join(str(j+1) for j in best)
    def most(s,answers,plan,many):
        """The trees worth a real score: the ones with the best guess, and the best small and bigger changes, since a small one is guessed better."""
        guess={}; tops=[]
        for x in answers:
            for n,y in enumerate(x.split(';')): p,v=y.split(':'); guess[p]=max(float(v),guess.get(p,-9e9)); tops+=[p]*(n==0) # each says its best one first
        L=sorted(guess,key=lambda p:-guess[p]); size={}; now=ids(plan)
        for p in L: size.setdefault(int(3*math.log(1+len(ids(p)^now))),p)
        return list(dict.fromkeys(L[:many*len(s.P)]+tops+list(size.values())))
    def top(s,n,points,refunds):
        """The n best plans that keep the rules, out of all that got a real score."""
        return [p for p in sorted(s.tried,key=lambda p:-s.tried[p][0]) if s.fits(p,points,refunds)][:n]
    def done(s,plan,out):
        """Starts to work a plan out and to write it, and returns a future with it. One calculator does this and answers no more questions here. The last one stays: somebody may still ask, so then another one has to do it."""
        q=s.P.pop() if len(s.P)>1 else None
        def work():
            if q:
                q.stdin.write(('DONE|%s|%s\n'%(plan,out)).encode()); q.stdin.flush(); t,end=calc.hear(q,'END')
                if not end: calc.drop(q); calc.wrong(t)
                calc.back(q); calc.leave()
            else: calc.lua('opt.lua',**{**s.env,'TAKE':plan,'OUT':out})
            return json.load(open(out+'.json',encoding='utf8'))
        return s.ex.submit(work)
    def close(s):
        for q in s.P:
            try: q.stdin.write(b'QUIT\n'); q.stdin.flush(); calc.back(q) if calc.hear(q,'END')[1] else calc.drop(q)
            except OSError: calc.drop(q) # it stopped by itself
        calc.leave(len(s.P)); s.P=[]
def moved(rows):
    """The passives in what values() found. The last ten numbers of each are the defences and the like, the ones before are damage."""
    return ['-'*(not any(float(v) for v in x.split(',')[:-10]))+k[1:] for k,x in (r.split(':') for r in rows.split(';') if r)]
def width(rows): return rows.split(';')[0].count(',')-9
def columns(rows,pick): return re.sub(r':([^;]*)',lambda m:':'+','.join((lambda v:[v[i] for i in pick]+v[-10:])(m[1].split(','))),rows)
def ids(plan): return {int(x) for x in plan.split(',') if x}
