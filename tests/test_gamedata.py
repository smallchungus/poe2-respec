"""The words and numbers in gamedata/ against Path of Building, which reads the same game in its own way. python tests/test_gamedata.py"""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/respec',ROOT+'/tools']
import glob,os,re
import gamedata
from gamedata import D,H,easy
def blocks(f): return open(D+'/'+f+'.txt',encoding='utf8').read().split('\n\n')
flat=lambda t:re.sub(r'[^a-z0-9%.]+',' ',easy(t.replace('\\n',' ')).lower()).strip()
# passives: the lines a player reads
tree=open(sorted(glob.glob(H+'/pob/src/TreeData/[0-9]*_[0-9]/tree.lua'))[-1],encoding='utf8').read(); mine,near={},{}
for b in blocks('passives')+blocks('ascendancies'): i=re.search(r'\[(-?\d+)\] (?:small|notable|keystone|jewel|asc|choice)',b)[1]; mine[i]={flat(x) for x in re.findall(r'^  "(.*)"$',b,re.M)}; near[i]=set(re.findall(r'\[(\d+)\]',(re.search(r'^  next to: .*',b,re.M) or [''])[0]))
same,off,links,gone=0,[],0,[]
for n in re.finditer(r'\n\t\t\[(\d+)\]=\{(.*?)\n\t\t\}',tree,re.S):
    for z in re.findall(r'\n\t\t\t\t\tid=(\d+)',n[2].split('connections={')[1].split('\n\t\t\t}')[0]) if 'connections={' in n[2] else (): z in near.get(n[1],()) and n[1] in near.get(z,()) and (links:=links+1) or gone.append((n[1],z))
    s=re.search(r'\n\t\t\tstats=\{(.*?)\n\t\t\t\}',n[2],re.S); L=[flat(x) for x in re.findall(r'=\"(.*?)\"',s[1])] if s else []; L=[l for l in L if not l.startswith('grants skill')]
    if not L or n[1] not in mine: continue
    if all(any(l in m or m in l for m in mine[n[1]]) for l in L): same+=1
    else: off.append((n[1],L,mine[n[1]]))
print('passives that read the same: %d, other: %d. Links between them: %d, missing: %d %s'%(same,len(off),links,len(gone),gone[:8]))
for o in off[:12]: print('  ',o)
# gems: every number of every level
num={}
for b in blocks('skills')+blocks('supports'):
    d=num.setdefault(re.search(r'\[(\w+)\]',b.split('\n')[0])[1],{})
    for k,v in re.findall(r'^    (\S+) = ([-\d. ]+)$',b,re.M): d.setdefault(k,[]).append([float(x) for x in v.split()])
good,bad=0,[]
for f in glob.glob(H+'/pob/src/Data/Skills/*.lua'):
    for m in re.finditer(r'\nskills\["(\w+)"\] = \{(.*?)\n\}',open(f,encoding='utf8').read(),re.S):
        if m[1] not in num: continue
        for k,v in re.findall(r'\{ "([^"]+)", ([-\d.]+) \}',m[2]): # what does not change with the level
            got=num[m[1]].get(k)
            if got is None: continue
            if any(abs(x-float(v))<1e-3 for l in got for x in l): good+=1
            else: bad.append((m[1],k,v,got[:2]))
print('gem numbers that are the same: %d, other: %d'%(good,len(bad)))
for o in bad[:12]: print('  ',o)
# what bosses throw at you, as the math has it
import bosses; n,types,red,size=bosses.count(); rule=open(H+'/respec/lua/rules.lua',encoding='utf8').read(); got={k:float(v) for k,v in re.findall(r'\{"(\w+)",([.\d]+)\}',re.search(r'throws=\{(.*?)\}\}',rule)[0])}; one=lambda k:float(re.search(r'\b%s=([.\d]+)'%k,rule)[1])
print('%d bosses: %s'%(n,got)); assert n>200 and abs(sum(got.values())-1)<1e-9 and all(abs(got[k]-v)<.001 for k,v in types.items()) and abs(one('flash')-red)<.001 and abs(one('throw')-size)<.01,(types,red,size,'python tools/bosses.py shows what rules.lua should say')
said=[]; hits=gamedata.search(['neurotoxin'],out=said.append); assert {'rules','numbers','ascendancies'}<={h[3] for h in hits} and any('takes 20% increased chaos damage' in x.lower() for x in said)
assert not gamedata.search(['no such word at all'],out=said.append)
assert links>4000 and len(gone)<links*.02
assert same>4000 and len(off)<same*.02 and good>3000 and len(bad)<good*.01
