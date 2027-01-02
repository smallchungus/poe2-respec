"""Writes docs/rules/: what this tool does with every skill, support gem and passive, so that anybody can check it line by line.
python tools/rules.py          writes the files again. Run it after a game patch or a change to the math
python tools/rules.py --check  only looks: fails when a gem or a line has no answer, or when docs/rules/ is old
tools/rules.lua and tools/gear.lua ask the calculator, tools/verdicts.txt has the answers for what nothing reads."""
import collections,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); D=H+'/docs/rules/'; sys.path.insert(0,H+'/respec'); from advice import beside
def ask(script='rules.lua',**k):
    r=subprocess.run([sys.executable,'-I',H+'/respec/pob.py',H+'/pob',H+'/tools/'+script],env=dict(os.environ,**dict(dict(IN=H+'/tests/build.xml',NEW='any',LEVEL='100',GEM='20'),**k)),capture_output=True,text=True,encoding='utf8')
    if 'RES ok' not in r.stdout: raise SystemExit(r.stdout[-2000:]+r.stderr[-2000:])
    return [l.split('|') for l in r.stdout.splitlines()]
# A line on gear counts when it changes the score of one of these, which between them use what the plans use
PLAY=[dict(COMBO="Shroud, Fire Trap, Viper Strike, Viper's Bite, Dagger Stab x2",CLEAR='Shroud, Fire Trap, Dagger Stab x4'),dict(COMBO="Shrapnel Trap x2, Viper Strike, Viper's Bite, Viper Strike, Viper's Bite",CLEAR='Shroud, Viper Strike, Cobra Lash x3'),
  dict(COMBO="Sniper's Mark, Despair, Infernal Cry, Freezing Trap, Electrocution Trap, Viper Strike, Viper's Bite",CLEAR="Assassin's Mark, Fire Trap x3, Whirling Blades, Viper Strike, Viper's Bite",ADD='Grim Bargain')]
NEW="Shroud|Viper Strike|Viper's Bite|Shrapnel Trap|Cobra Lash|Assassin's Mark|Freezing Trap|Electrocution Trap|Whirling Blades|Sniper's Mark|Despair|Infernal Cry"
def wear():
    """Every line on gear, and every one of a passive that Path of Building reads: {line: [whether it counts, what has it]}"""
    n=max(2,min(6,(os.cpu_count() or 2)-1)); D={}
    with ThreadPoolExecutor(n) as ex:
        for rows in ex.map(lambda x:ask('gear.lua',NEW=NEW,SHARD=str(x[0]),OF=str(n),**x[1]),[(i,p) for p in PLAY for i in range(n)]):
            for r in rows:
                if r[0]=='GEAR': x=D.setdefault(r[3],[False,r[2]]); x[0]|=r[1]=='yes'
    return D
def answers():
    A=dict(gem={},type={},line=[],gear=[])
    for l in open(H+'/tools/verdicts.txt',encoding='utf8'):
        m=re.match(r'(gem|type|line|gear) (.+?) \| (missing|counted|out) \| (.+)$',l.strip())
        if m: A[m[1]].append((re.compile(m[2]),m[3],m[4])) if m[1] in('line','gear') else A[m[1]].__setitem__(m[2],(m[3],m[4]))
        elif l.strip() and l[0]!='#': raise SystemExit('tools/verdicts.txt: cannot read this line: '+l)
    return A
WORD=dict(missing='MISSING',out='left out',open='NOBODY LOOKED')
def build(rows,A,wear):
    tried={r[1] for r in rows if r[0]=='TRIED'}; gems={(r[1],r[2]):r for r in rows if r[0]=='GEM'}; lines=collections.defaultdict(list); open_=[]; F={}
    for r in rows:
        if r[0]=='LINE': lines[r[1],r[2]].append((r[3],'|'.join(r[4:]).replace(' ; ',' / ')))
    def answer(l,who):
        for p,v,why in A['line']:
            if p.search(l): return v,why
        if (who,'skill') in arms: return 'missing','not read, since this tool was made for daggers'
        open_.append('%s: %s'%(who,l)); return 'open','nobody has looked at this yet'
    mine=lambda r:float(r[3])>=1 and (not r[5] or {'Dagger','None'}&set(r[5].split(',')))
    skills=sorted(k for k,r in gems.items() if k[1]=='skill' and mine(r)); arms=sorted(k for k,r in gems.items() if k[1]=='skill' and float(r[3])>=1 and not mine(r)); spirit=[k for k in skills if {'HasReservation','Persistent'}&set(gems[k][6].split(','))]
    def verdict(k): # of a whole gem
        n,r=k[0],gems[k]; t=r[6].split(',')
        if n in A['gem']: return A['gem'][n]
        if n in tried: return 'counted','The plan tries it'
        for x,v in A['type'].items():
            if x in t: return v
        if k in spirit: return 'counted','The plan tries it with your Spirit'
        if k in arms: return 'counted','The plan tries it when you wear one of these'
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
            for k in L: P+=['### '+k[0],'','%s Gem level %d%s.'%(verdict(k)[1].rstrip('.')+'.'+(' '+gems[k][5].replace(',',', ')+'.' if k in arms else ''),float(gems[k][3]),', %d Spirit'%float(gems[k][4]) if float(gems[k][4]) else ''),'',*text(k,v!='counted' and k[0] not in tried),'']
        return '\n'.join(P)
    marks='A ticked line is in the math. A line without a tick is not, and says why. Made by `python tools/rules.py`, so do not change it by hand.'
    F['spirit.md']=page('Every Spirit gem a dagger Shadow can use','What each one says in the game, and what the plan does with it. '+marks,spirit)
    F['skills.md']=page('Every skill a dagger Shadow can press','All that come out of an uncut gem and work with a dagger, a Trap or no weapon. '+marks,[k for k in skills if k not in spirit])
    F['weapons.md']=page('Every skill that needs another weapon','A Shadow can hold any weapon. These are the skills that come out of an uncut gem and do not work with a dagger. Counted means that the plan tries the skill with the damage, speed, supports and ailments that Path of Building gives it. What is special about a skill, like its stages, is mostly not read: those are the lines without a tick. [What the other weapons can do](../how-it-works.md#other-weapons) has the numbers. '+marks,arms)
    fit=sorted(k for k,r in gems.items() if k[1]=='support' and r[7]=='yes' and float(r[3])>=1); P=['# Every support gem that fits one of those skills','',marks,'']; miss=[]; rest=[]
    for k in fit:
        t=text(k); (miss if any('(MISSING: ' in x for x in t) else rest).append(['### '+k[0],'','Uncut support gem level %d.'%float(gems[k][3]),'',*t,''])
    P+=['## Something is missing (%d)'%len(miss),'',*[y for x in miss for y in x],'## Nothing is missing (%d)'%len(rest),'',*[y for x in rest for y in x]]; F['supports.md']='\n'.join(P)
    def moves(l): # whether a line on gear or the tree moves the score, and if not, why
        k=re.sub(r'\d+\.?\d*','#',re.sub(r'\s+/\s+',' ',l)); yes=wear.get(k,[True])[0]
        v,why=('counted','') if yes else next(((v,w) for p,v,w in A['gear'] if p.search(k)),('open','nobody has looked at this yet'))
        if v=='open': open_.append('gear: '+k)
        return v,why
    G=collections.defaultdict(list); n=collections.Counter()
    for r in rows:
        if r[0]=='PASSIVE':
            l=r[2].replace(' ; ',' / ')
            if r[1]=='pob': v,why=moves(l); r=r[:1]+['pob' if v=='counted' else v if v=='missing' else 'open',r[2],r[3] if v=='counted' else why,*r[4:]]
            n[r[1]]+=1
            if r[1]=='open' and not r[3]: open_.append('passive: '+l)
            G['Left out: '+r[3] if r[1]=='open' else 'Missing: '+r[3] if r[1]=='missing' else 'Counted by this tool' if r[1]=='tool' else 'Counted by Path of Building'].append('- [%s] %s (%s)'%('x' if r[1] in('pob','tool') else ' ',l,r[4]))
    P=['# Every line on the passive tree','','The whole tree and both ascendancies of the Shadow: %d different lines. Path of Building counts %d, this tool %d more, %d are missing and %d are left out. A line that Path of Building reads was also put on at ten times its strength in three example combos, and only counts if that changed something, or if it is known to in other combos. '%(sum(n.values()),n['pob'],n['tool'],n['missing'],n['open'])+marks,'']
    for h in sorted(G,key=lambda h:(('M','L','C').index(h[0]),h.startswith('Counted by P'),h)): P+=['## %s (%d)'%(h,len(G[h])),'',*G[h],'']
    F['passives.md']='\n'.join(P)
    G=collections.defaultdict(list); g=collections.Counter()
    for l,(yes,where) in sorted(wear.items()):
        where=', '.join(w for w in where.split(', ') if w!='Tree')
        if not where: continue
        v,why=moves(l); why='Not in the score. The plan and the item check say what it is worth by itself' if v=='out' and beside(['+'+l.replace('#','1')],{})[0] else why; g[v]+=1; G[v,why].append('- [%s] %s (%s)'%('x' if v=='counted' else ' ',l,where))
    P=['# Every line on gear','','Every line that rings, amulets, belts, armour, bucklers, daggers, trap weapons, jewels and runes can have, also from corruption and from desecrated items: %d different lines. Each was put on at ten times its strength in three example combos. Flasks and charms are left out, since the score plays without them. A unique is tried on as a whole, and the lines only it has are not listed here. '%sum(x[1]!='Tree' for x in wear.values())+marks,'']
    for (v,why),L in sorted(G.items(),key=lambda x:(('open','missing','out','counted').index(x[0][0]),-len(x[1]),x[0][1])): P+=['## %s%s (%d)'%(dict(open='Nobody has looked',missing='Missing',out='Left out',counted='Counted')[v],': '+why if why and v!='open' else '',len(L)),'',*L,'']
    F['gear.md']='\n'.join(P)
    c=[collections.Counter(verdict(k)[0] for k in q) for q in(spirit,[k for k in skills if k not in spirit],arms)]
    row=lambda k:'- [ ] **%s**%s: %s'%(k[0],' (%d Spirit)'%float(gems[k][4]) if float(gems[k][4]) else '',verdict(k)[1])
    N=['| | In the math | Missing | Left out |','| --- | --- | --- | --- |']
    N+=['| [Spirit gems](rules/spirit.md) | %d | %d | %d |'%tuple(c[0][x] for x in('counted','missing','out')),'| [Skills you press](rules/skills.md) | %d | %d | %d |'%tuple(c[1][x] for x in('counted','missing','out')),'| [Skills for other weapons](rules/weapons.md) | %d | %d | %d |'%tuple(c[2][x] for x in('counted','missing','out')),'| [Support gems](rules/supports.md) | %d | %d | |'%(len(rest),len(miss)),'| [Lines on passives](rules/passives.md) | %d | %d | %d |'%(n['pob']+n['tool'],n['missing'],n['open']),'| [Lines on gear](rules/gear.md) | %d | %d | %d |'%tuple(g[x] for x in('counted','missing','out'))]
    F['numbers']='\n'.join(N); F['missing']='\n'.join(['Spirit gems:','',*[row(k) for k in spirit if verdict(k)[0]=='missing'],'','Skills:','',*[row(k) for k in skills if k not in spirit and verdict(k)[0]=='missing'],'','Support gems:','',*sorted({'- [ ] '+w for _,v,w in A['line'] if v=='missing' and any('(MISSING: %s)'%w in y for x in miss for y in x)}),'','Lines on gear and passives:','',*['- [ ] %s'%w for w in dict.fromkeys(w for _,v,w in A['gear'] if v=='missing')]])
    return F,list(dict.fromkeys(open_))
def main():
    F,left=build(ask(),answers(),wear()); main_=open(H+'/docs/rules.md',encoding='utf8').read(); new=main_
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
    print('ok: every gem, every passive and every line on gear has an answer')
if __name__=='__main__': main()
