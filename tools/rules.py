"""Writes docs/rules/: what this tool does with every skill, support gem and passive, so that anybody can check it line by line.
python tools/rules.py          writes the files again. Run it after a game patch or a change to the math
python tools/rules.py --check  only looks: fails when a gem or a line has no answer, or when docs/rules/ is old
tools/rules.lua asks the calculator, tools/verdicts.txt has the answers for what nothing reads."""
import collections,os,re,subprocess,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); D=H+'/docs/rules/'
def ask():
    r=subprocess.run([sys.executable,'-I',H+'/respec/pob.py',H+'/pob',H+'/tools/rules.lua'],env=dict(os.environ,IN=H+'/tests/build.xml',NEW='any',LEVEL='100',GEM='20'),capture_output=True,text=True,encoding='utf8')
    if 'RES ok' not in r.stdout: raise SystemExit(r.stdout[-2000:]+r.stderr[-2000:])
    return [l.split('|') for l in r.stdout.splitlines()]
def answers():
    A=dict(gem={},type={},line=[])
    for l in open(H+'/tools/verdicts.txt',encoding='utf8'):
        m=re.match(r'(gem|type|line) (.+?) \| (missing|counted|out) \| (.+)$',l.strip())
        if m: A['line'].append((re.compile(m[2]),m[3],m[4])) if m[1]=='line' else A[m[1]].__setitem__(m[2],(m[3],m[4]))
        elif l.strip() and l[0]!='#': raise SystemExit('tools/verdicts.txt: cannot read this line: '+l)
    return A
WORD=dict(missing='MISSING',out='left out',open='NOBODY LOOKED')
def build(rows,A):
    tried={r[1] for r in rows if r[0]=='TRIED'}; gems={(r[1],r[2]):r for r in rows if r[0]=='GEM'}; lines=collections.defaultdict(list); open_=[]; F={}
    for r in rows:
        if r[0]=='LINE': lines[r[1],r[2]].append((r[3],'|'.join(r[4:]).replace(' ; ',' / ')))
    def answer(l,who):
        for p,v,why in A['line']:
            if p.search(l): return v,why
        open_.append('%s: %s'%(who,l)); return 'open','nobody has looked at this yet'
    mine=lambda r:float(r[3])>=1 and (not r[5] or {'Dagger','None'}&set(r[5].split(',')))
    skills=sorted(k for k,r in gems.items() if k[1]=='skill' and mine(r)); spirit=[k for k in skills if {'HasReservation','Persistent'}&set(gems[k][6].split(','))]
    def verdict(k): # of a whole gem
        n,r=k[0],gems[k]; t=r[6].split(',')
        if n in A['gem']: return A['gem'][n]
        if n in tried: return 'counted','The plan tries it'
        for x,v in A['type'].items():
            if x in t: return v
        if k in spirit: return 'counted','The plan tries it with your Spirit'
        open_.append(n); return 'open','nobody has looked at this yet'
    def text(k,plain=False):
        out=['- '+gems[k][8]]
        for how,l in lines[k]:
            if how!='open': out.append('- [x] '+l); continue
            if plain: out.append('- '+l); continue
            v,why=answer(l,k[0]); out.append('- [x] %s (%s)'%(l,why) if v=='counted' else '- [ ] %s (%s: %s)'%(l,WORD[v],why))
        return out
    def page(title,intro,ks):
        P=['# '+title,'',intro,'']
        for v,head in(('open','Nobody has looked'),('missing','Missing'),('counted','Counted'),('out','Left out')):
            L=[k for k in ks if verdict(k)[0]==v]; P+=['## %s (%d)'%(head,len(L)),'']
            for k in L: P+=['### '+k[0],'','%s Gem level %d%s.'%(verdict(k)[1].rstrip('.')+'.',float(gems[k][3]),', %d Spirit'%float(gems[k][4]) if float(gems[k][4]) else ''),'',*text(k,v!='counted' and k[0] not in tried),'']
        return '\n'.join(P)
    marks='A ticked line is in the math. A line without a tick is not, and says why. Made by `python tools/rules.py`, so do not change it by hand.'
    F['spirit.md']=page('Every Spirit gem a dagger Shadow can use','What each one says in the game, and what the plan does with it. '+marks,spirit)
    F['skills.md']=page('Every skill a dagger Shadow can press','All that come out of an uncut gem and work with a dagger, a Trap or no weapon. '+marks,[k for k in skills if k not in spirit])
    fit=sorted(k for k,r in gems.items() if k[1]=='support' and r[7]=='yes' and float(r[3])>=1); P=['# Every support gem that fits one of those skills','',marks,'']; miss=[]; rest=[]
    for k in fit:
        t=text(k); (miss if any('(MISSING: ' in x for x in t) else rest).append(['### '+k[0],'','Uncut support gem level %d.'%float(gems[k][3]),'',*t,''])
    P+=['## Something is missing (%d)'%len(miss),'',*[y for x in miss for y in x],'## Nothing is missing (%d)'%len(rest),'',*[y for x in rest for y in x]]; F['supports.md']='\n'.join(P)
    G=collections.defaultdict(list); n=collections.Counter()
    for r in rows:
        if r[0]=='PASSIVE':
            l=r[2].replace(' ; ',' / '); n[r[1]]+=1
            if r[1]=='open' and not r[3]: open_.append('passive: '+l)
            G['Left out: '+r[3] if r[1]=='open' else 'Counted by this tool' if r[1]=='tool' else 'Counted by Path of Building'].append('- [%s] %s (%s)'%(' ' if r[1]=='open' else 'x',l,r[4]))
    P=['# Every line on the passive tree','','The whole tree and both ascendancies of the Shadow: %d different lines. Path of Building reads %d, this tool %d more, and %d are left out. '%(sum(n.values()),n['pob'],n['tool'],n['open'])+marks,'']
    for h in sorted(G,key=lambda h:(not h.startswith('Left'),h.startswith('Counted by P'),h)): P+=['## %s (%d)'%(h,len(G[h])),'',*G[h],'']
    F['passives.md']='\n'.join(P)
    c=collections.Counter(verdict(k)[0] for k in spirit),collections.Counter(verdict(k)[0] for k in skills if k not in spirit)
    row=lambda k:'- [ ] **%s**%s: %s'%(k[0],' (%d Spirit)'%float(gems[k][4]) if float(gems[k][4]) else '',verdict(k)[1])
    N=['| | In the math | Missing | Left out |','| --- | --- | --- | --- |']
    N+=['| [Spirit gems](rules/spirit.md) | %d | %d | %d |'%tuple(c[0][x] for x in('counted','missing','out')),'| [Skills you press](rules/skills.md) | %d | %d | %d |'%tuple(c[1][x] for x in('counted','missing','out')),'| [Support gems](rules/supports.md) | %d | %d | |'%(len(rest),len(miss)),'| [Lines on passives](rules/passives.md) | %d | | %d |'%(n['pob']+n['tool'],n['open'])]
    F['numbers']='\n'.join(N); F['missing']='\n'.join(['Spirit gems:','',*[row(k) for k in spirit if verdict(k)[0]=='missing'],'','Skills:','',*[row(k) for k in skills if k not in spirit and verdict(k)[0]=='missing'],'','Support gems:','',*sorted({'- [ ] '+w for _,v,w in A['line'] if v=='missing' and any('(MISSING: %s)'%w in y for x in miss for y in x)})])
    return F,list(dict.fromkeys(open_))
def main():
    F,left=build(ask(),answers()); main_=open(H+'/docs/rules.md',encoding='utf8').read(); new=main_
    for k in('numbers','missing'):
        new,n=re.subn(r'(<!-- %s -->\n).*?(<!-- end -->)'%k,lambda m:m[1]+F.pop(k)+'\n'+m[2],new,flags=re.S); assert n==1,'docs/rules.md has no place for '+k
    old=[]
    for f,t,at in[(f,t.rstrip()+'\n',D+f) for f,t in F.items()]+[('rules.md',new,H+'/docs/rules.md')]:
        if not os.path.exists(at) or open(at,encoding='utf8').read()!=t:
            old.append(f)
            if '--check' not in sys.argv: os.makedirs(D,exist_ok=True); open(at,'w',encoding='utf8').write(t)
    for x in left: print('no answer: '+x)
    if '--check' in sys.argv and old: print('old: '+', '.join(old)+'. Run python tools/rules.py')
    if left or '--check' in sys.argv and old: raise SystemExit(1)
    print('ok: every gem and every line has an answer')
if __name__=='__main__': main()
