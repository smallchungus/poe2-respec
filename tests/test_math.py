"""python tests/test_math.py [BUILD.xml] : every check of the combo math, side by side. About two minutes. Run it after any change to rules.lua, core.lua or packs.lua, and after a new Path of Building.
PART=2/6 in the environment runs the second of six parts, one for each computer on GitHub."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/respec',ROOT+'/tools']
import argparse,json,os,re,subprocess,sys,tempfile,time
from concurrent.futures import ThreadPoolExecutor
from ask import ascend,buffs,grow,names,pick,priority,rewards,shopping,supports,wearable,worth
import calc,optimize
from calc import CALCS,lua
from quests import ROWS
from search import Search,ids
from trees import order,placed,tree as map_
IN=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else ROOT+'/tests/build.xml'
def rules(combo): lua(ROOT+'/tests/rules.lua',IN=ROOT+'/tests/build.xml',COMBO=combo); return 'rules hold for '+combo
def agree(seed): # the formula against the same fight played with dice, once more with Jagged Edge on
    w=float(re.search(r'WORST ([\d.]+)%',lua(ROOT+'/tests/combos.lua',IN=IN,SEED=seed,N=12,NEW='Jagged Edge' if seed==5 else None))[1]); assert w<12,'formula and replay differ by %.1f%% (seed %d)'%(w,seed); return '12 random combos, formula and replay within %.1f%%'%w
def audit(_):
    t=lua('audit.lua',IN=IN,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap'); n,m=re.search(r'AUDIT\|(\d+)\|(\d+)',t).groups(); return '%s lines taken off, %s not in the math'%(n,m)
def tree(part): # every line of every passive, one at a time
    t=lua(ROOT+'/tests/tree.lua',IN=IN,COMBO=best.result()[0][0],CLEAR=best.result()[1][0],PART=part,OF=6); n,m,o,bad=map(int,re.search(r'TREE\|(\d+)\|(\d+)\|(\d+)\|(\d+)',t).groups()); assert n>300 and not bad,t[-600:]; return '%d passive lines, %d move the score, %d are not in the math'%(n,m,o)
def rulebook(_): r=subprocess.run([sys.executable,ROOT+'/tools/rules.py','--check'],capture_output=True,text=True,encoding='utf8'); assert not r.returncode,(r.stdout+r.stderr)[-600:]; return 'every gem, passive and stat on gear has an answer in docs/rules.md'
def lines(_): t=lua(ROOT+'/tests/lines.lua',IN=ROOT+'/tests/build.xml'); return re.search(r'RES ok (.*)',t)[1]
# ascendancy points that change a fight, both ways of counting on each set. node:choice for a passive with a choice
SETS=[(1,'49159,12799,36460,29307,25344,11312:7897,43404,1053'),(1,'42596,22050,10414,19530,30998,63282,33215,20159'),(2,'36668,58418,4991,29322,37563,42151:15108,13317,15622:53928'),(2,'1894,27091,60377,1226,56451,38263,43555,42151:42117'),(2,'13317,15622:9043,30803,52001')]
def points(i):
    k,n=SETS[i]; L=n.split(','); x=open(ROOT+'/tests/build.xml',encoding='utf8').read(); f=tempfile.mkdtemp()+'/x.xml'
    y=x.replace('<Skills ','<Tree activeSpec="1"><Spec ascendClassId="%d" ascendancyInternalId="Shadow%d" classId="4" classInternalId="4" nodes="%s" treeVersion="1_0"><Overrides>%s</Overrides></Spec></Tree>\n<Skills '%(k,k,','.join([['5162','45406'][k-1]]+[a.split(':')[0] for a in L]),''.join('<VariantOverride effectId="%s" nodeId="%s"/>'%tuple(a.split(':')[::-1]) for a in L if ':' in a)),1); assert x!=y; open(f,'w',encoding='utf8').write(y)
    w=float(re.search(r'WORST ([\d.]+)%',lua(ROOT+'/tests/combos.lua',IN=f,SEED=i+1,N=14))[1]); assert w<12,'formula and replay differ by %.1f%% (ascendancy set %d)'%(w,i); return '14 random combos with ascendancy set %d, within %.1f%%'%(i+1,w)
def gas(_): lua(ROOT+'/tests/rules.lua',IN=fit('Grants Skill: Level 9 Release Toxins',tempfile.mkdtemp()+'/x.xml'),COMBO='Fire Trap, Dagger Stab x4',GAS=1); return 'gas from a trap weapon holds'
def beam(_): lua(ROOT+'/tests/rules.lua',IN=fit('Grants Skill: Level 9 Conduit',tempfile.mkdtemp()+'/x.xml'),COMBO='Fire Trap, Dagger Stab x4',BEAM=1); return 'beam from a trap weapon holds'
def leech(_): lua(ROOT+'/tests/rules.lua',IN=fit('Leeches 20% of Physical Damage as Life\n+200 to all Attributes',tempfile.mkdtemp()+'/x.xml'),COMBO='Fire Trap, Dagger Stab x4',NEW="Viper's Bite|Viper Strike",LEECH=1); return 'what each attack leeches counts'
def steady(_): lua(ROOT+'/tests/rules.lua',IN=ROOT+'/tests/build.xml',COMBO='Fire Trap, Dagger Stab x4',STEADY=1); return 'packs that are a bit tougher take a bit longer'
def hexes(_): return 'a curse counts while it lasts '+re.search(r'^HEX.*',lua(ROOT+'/tests/rules.lua',IN=fit('+200 to all Attributes',tempfile.mkdtemp()+'/x.xml'),COMBO='Fire Trap, Dagger Stab x4',NEW="Despair|Viper Strike|Viper's Bite",HEX=1),re.M)[0]
def late(_): return 'short fights hold, Detonate out of Stealth too: '+re.findall(r'^LATE.*',lua(ROOT+'/tests/rules.lua',IN=fit('+200 to all Attributes\nTraps have 50% Surpassing Chance to Rearm',tempfile.mkdtemp()+'/x.xml'),COMBO='Fire Trap, Dagger Stab x4',NEW="Detonate|Viper Strike|Viper's Bite|Shroud|Blade Vortex",LATE=1),re.M)[-1]
def dusk(_): return 'Dark Torture and Cadence hold: '+re.search(r'^DUSK.*',lua(ROOT+'/tests/rules.lua',IN=fit('+200 to all Attributes',tempfile.mkdtemp()+'/x.xml'),COMBO='Fire Trap, Dagger Stab x4',NEW="Blade of Night|Viper Strike|Viper's Bite",SUP="Viper Strike=Dark Torture|Viper's Bite=Cadence",DUSK=1),re.M)[0]
def shades(seed): # Shadow Assault, Shadow Extraction and Blade Vortex, counted by hand and then in random combos
    f=fit('+200 to all Attributes',tempfile.mkdtemp()+'/x.xml'); k=dict(IN=f,LEVEL=60,NEW="Shadow Assault|Shadow Extraction|Blade of Night|Blade Vortex|Shroud|Viper Strike|Viper's Bite|Nightmare")
    if not seed: return 'Shades that act by themselves, and blades: '+re.search(r'^SHADES.*',lua(ROOT+'/tests/shades.lua',**k),re.M)[0]
    if seed==4: return 'supports that do something of their own: '+re.search(r'^SHADES (.*)',lua(ROOT+'/tests/shades.lua',GEMS=1,**dict(k,NEW=k['NEW']+'|Electrocution Trap')),re.M)[1]
    w=float(re.search(r'WORST ([\d.]+)%',lua(ROOT+'/tests/combos.lua',SEED=seed,N=12,**k))[1]); assert w<12,'formula and replay differ by %.1f%% with Shades and blades (seed %d)'%(w,seed); return '12 random combos with Shades and blades, within %.1f%%'%w
def once(_):
    x=fit('',tempfile.mkdtemp()+'/x.xml'); t=open(x,encoding='utf8').read().replace('<Skills ','<Tree activeSpec="1"><Spec ascendClassId="1" ascendancyInternalId="Shadow1" classId="4" classInternalId="4" nodes="5162,49159,12799,36460,29307" treeVersion="1_0"/></Tree>\n<Skills ',1); open(x,'w',encoding='utf8').write(t); return 'an opened build counts its ascendancy once: '+re.search(r'^ONCE.*',lua(ROOT+'/tests/once.lua',IN=x),re.M)[0]
def weapons(_): # every weapon you can use, really put on and taken off again. So one after the other in one part has to say the same as three parts side by side
    x=open(ROOT+'/tests/build.xml',encoding='utf8').read().replace('<Input name="enemyIsBoss"','<Input name="customMods" string="+200 to all Attributes"/><Input name="enemyIsBoss"'); IN=tempfile.mkdtemp()+'/x.xml'; open(IN,'w',encoding='utf8').write(x)
    with ThreadPoolExecutor(2) as ex: a,b=ex.map(lambda n:wearable(IN,'Fire Trap x2, Dagger Stab x4','Fire Trap',.5,n,EVERY=1),(1,3))
    by={d['name']:d for d in a['bases']}; c,u=by['Conduit Trap'],by['Urn Trap']; assert a==b and any(c['press']+u['press']) and c['boss']>.5>u['boss']+.15 and 'Conduit' in c['why'] and 'Release Toxins' in u['why'] and abs(c['life'])<.05,(c,u,a==b); return '%d weapons, each with its own combo'%len(a['bases'])
def spirit(_): lua(ROOT+'/tests/spirit.lua',IN=ROOT+'/tests/build.xml',NEW="Infernal Cry|Intimidate|Sniper's Mark|Blade Vortex"); return 'spirit gems that need more than a number hold'
def cursed(_): # Blasphemy turns a Curse into an aura. It is tried with each Curse, holds one at a time, and keeps its name when the build is saved. The Curse can still be a skill to press as well
    D=tempfile.mkdtemp(); a=grow(fit('+200 to all Attributes\n+60 to Spirit',D+'/s.xml'),D+'/a.xml',LEVEL=60,NEW='Blasphemy (Despair)'); b=grow(D+'/a.xml',D+'/b.xml',NEW='Despair'); k=dict(COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap',W=.8,AMONG='|'.join('Blasphemy (%s)'%x for x in('Despair','Vulnerability','Elemental Weakness')))
    assert 'Blasphemy (Despair)' in a['new'] and b['have']['Blasphemy (Despair)']==(['Despair'],True) and 'Despair' in b['new'],(a['new'],b['new'],b['have']); on,off,_=buffs(D+'/a.xml',**k); assert len(on)==1 and on[0]['skill'].startswith('Blasphemy (') and on[0]['spirit']==60 and on[0]['boss']>.02,(on,off)
    return '%s gives %+.0f%% on a boss for 60 Spirit'%(on[0]['skill'],on[0]['boss']*100)
def hurt(_): lua(ROOT+'/tests/hurt.lua',IN=ROOT+'/tests/build.xml'); return 'bonuses for after a hit count for defences only'
def worn(_): # the item check: it knows what you wear from an import, and says what changes
    ring=dict(id='a',inventoryId='Ring',frameType=2,name='Test Loop',typeLine='Iron Ring',baseType='Iron Ring',ilvl=30,explicitMods=['+40 to maximum Life']); f=tempfile.mkdtemp()+'/worn.json'; text='Item Class: Rings\1Rarity: Rare\1Other Loop\1Iron Ring\1--------\1Item Level: 30\1--------\1+%d to maximum Life'
    vest='Item Class: Body Armours\1Rarity: Normal\1Leather Vest\1--------\1Evasion Rating: 30\1--------\1Item Level: 1'
    with open(f,'w',encoding='utf8') as h: json.dump(dict(equipment=[ring,dict(ring,id='b',inventoryId='Ring2'),dict(ring,id='c',inventoryId='Belt',name='Test Cord',typeLine='Rawhide Belt',baseType='Rawhide Belt',implicitMods=['Has 2 Charm Slots'])]),h)
    def ask(gear,*items,combo='Fire Trap x2',clear='Fire Trap'): t=subprocess.run([sys.executable,'-I',ROOT+'/respec/pob.py',ROOT+'/pob',ROOT+'/respec/lua/item.lua'],input='\n'.join(items)+'\n',capture_output=True,text=True,encoding='utf8',env={**os.environ,'IN':ROOT+'/tests/build.xml','COMBO':combo,'CLEAR':clear,'GEAR':gear}).stdout; r=[x[5:].split('|') for x in t.splitlines() if x.startswith('ITEM ')]; assert [x[0] for x in r]==['ready']+['ok']*len(items),t[-600:]; return r[1:]
    belt='Item Class: Belts\1Rarity: Rare\1Other Cord\1Rawhide Belt\1--------\1Item Level: 30\1--------\1Has %s\1--------\1+60 to maximum Life'; (empty,body),(more,less,one,two)=ask('',text%60,vest),ask(f,text%60,text%20,belt%'1 Charm Slot',belt%'2 Charm Slots'); assert '1 charm slot less' in one[6] and 'charm' not in two[6],(one,two)
    assert empty[2]=='empty slot' and 'Test Loop' in more[2] and more[2]==less[2] and float(empty[4])>float(more[4])>0>float(less[4]),(empty,more,less); assert body[7].startswith('Dodge '),body; (odd,)=ask('',vest.replace('Rating: 30','Rating: 90')); assert 'evasion rating is read wrong' in odd[6] and 'read wrong' not in body[6],(odd,body)
    ring=text.replace('+%d to maximum Life','+500 to maximum Mana'); one,plain,two=ask('',ring,text%60,ring,combo='Viper Strike x2, Fire Trap') # with more mana another order is the best one, and what you wear gets its own best order too. Looking for those leaves nothing behind
    assert one[3:]==two[3:] and 0<float(one[3])<12 and float(plain[3])==0 and one[6].startswith('the best presses change'),(one,plain,two)
    (trap,)=ask('','Item Class: Traps\1Rarity: Rare\1Other Trap\1Bladed Trap\1--------\1Item Level: 30\1--------\1Adds 20 to 30 Physical Damage',combo='Fire Trap, Dagger Stab x2',clear='Dagger Stab x2'); assert trap[1]=='Weapon 1 Swap' and 'Test Trap' in trap[2],trap # a trap goes in the place of the one in your second set, not of your dagger
    return 'the item check knows what you wear, and works out what to press with the new item'
def quests(_): # every reward in the table is in the game's data, and gives what it says
    r=rewards(IN,'Fire Trap, Dagger Stab x4','Fire Trap'); ids={x['id'] for x in r['list']}; want={x.gives for x in ROWS if x.gives not in('book',2,4)}; assert ids==want,ids^want; t={x['name']:x for x in r['list']}; assert t['Mysterious Vial']['have'] or t['Mysterious Vial']['life'][1]>t['Mysterious Vial']['life'][0]; assert t['Venom Draught of Clarity']['have'] or t['Venom Draught of Clarity']['stats'][0][0]=='Mana back a second',t['Venom Draught of Clarity']; return '%d quest rewards'%len(ids)
def finder(_): b,p=pick(ROOT+'/tests/build.xml',None,None); assert b and p; return 'best combos: %s / %s'%(b,p)
def suited(_): # each skill gets supports for a boss and for packs, and the best combos get the ones that are best inside them. Shroud, Viper Strike and Cobra Lash once looked worse than traps, and were better
    IN=fit('+100 to all Attributes',tempfile.mkdtemp()+'/x.xml'); a=argparse.Namespace(weight=.8,gem=None); new=dict.fromkeys(('Cobra Lash','Shrapnel Trap'),(13,1)); K=dict(NEW='|'.join(new),RAISE=1); suit={}; alone,close,_=supports(IN,.8,suited=suit,**K); was={**alone}; sets={}; near={}; assert any(suit['boss'][n]!=x for n,x in suit['pack'].items() if n in suit['boss']) and 'Viper Strike' in suit['pack'],suit
    with ThreadPoolExecutor(2) as ex: (old,first)=ex.map(lambda x:pick(IN,None,None,parts=2,sets=x[1],SUP=x[0],**K),((optimize.packed(alone),None),(optimize.each(alone,suit),sets)))
    two=optimize.fitted(IN,a,dict(new=new),[],alone,suit,close,near,{s:v for q in('boss','pack') for s,v in sorted((x for x in sets.items() if x[0][0]==q),key=lambda x:-x[1])[:4]},*first)
    assert all(z[1]>=y[1]*.999 for y,z in zip(first,two)) and any(y[1]>x[1]*1.02 for x,y in zip(old,two)),(old,first,two); assert {k for k,_ in near}=={'boss','pack'} and alone!=was and all(x in close[n].split(',') for n,y in alone.items() for x in y[0].split(',') if n in names(two[0][0],two[1][0])),(near,alone,close)
    return 'supports for each fight: boss %.0f to %.0f, packs %.1f to %.1f'%(old[0][1],two[0][1],old[1][1],two[1][1])
def fit(more,out): # the made-up build with something extra on its weapon
    x=open(ROOT+'/tests/build.xml',encoding='utf8').read(); y=x.replace('80% increased Physical Damage</Item>','80% increased Physical Damage\n'+more+'</Item>',1); assert x!=y; open(out,'w',encoding='utf8').write(y); return out
def gems(_): # nothing you cannot get yet, and supports that really help
    t=tempfile.mkdtemp(); assert set(grow(ROOT+'/tests/build.xml',t+'/weak.xml',NEW='any')['new'])<set(grow(fit('+200 to all Attributes',t+'/in.xml'),t+'/fit.xml',NEW='any')['new']),'a gem you lack the attributes for is not one you can get'
    IN=t+'/in.xml'; a,b=(grow(IN,t+'/%s.xml'%g,NEW='any',GEM=g) for g in(None,5)); assert a['new'] and all(v<=a['level'] for _,v in a['new'].values()) and all(n<=5 for n,_ in b['new'].values()) and set(b['new'])<set(a['new']),(a['new'],b['new'])
    x=open(ROOT+'/tests/build.xml',encoding='utf8').read().replace('itemId="3"','itemId="0"'); y=x.replace('Engraved Knife\nImplicits: 1\nDamage of Ambushing Hits with this weapon is Lucky','Rider Bow\nImplicits: 0'); assert x!=y; open(t+'/bow.xml','w',encoding='utf8').write(y); have=grow(t+'/bow.xml',t+'/bow2.xml',NEW='any')['have']; assert 'Fire Trap' in have and not {'Shroud','Viper Strike'}&{*have},have # with a bow in your hands the gems for daggers do nothing
    s,*_=supports(IN,.5,1,GEMS='Pestilent Volley',NEW='Pestilent Volley'); assert max(s['Pestilent Volley'][2:])>.05 and len(s['Pestilent Volley'][0].split(','))==2,s; return '%d new skills at level %d, %d with a level 5 gem'%(len(a['new']),a['level'],len(b['new']))
def ready(_): # the look at level 80 is at a character with capped resistances, and says how much of that is still missing
    t=tempfile.mkdtemp(); a=grow(ROOT+'/tests/build.xml',t+'/a.xml',LEVEL=80)['need']; b=grow(t+'/a.xml',t+'/b.xml',LEVEL=85)['need']; assert a=={'fire':135,'cold':135,'lightning':135,'chaos':40} and not any(b.values()) and not grow(ROOT+'/tests/build.xml',t+'/c.xml')['need'],(a,b); return 'level 80 has 75%% of each resistance: the practice build lacks %d%% fire'%a['fire']
def shadow(): # the practice build as an Infiltrator who has not spent a point there
    T=fit('+200 to all Attributes',tempfile.mkdtemp()+'/x.xml'); x=open(T,encoding='utf8').read().replace('<Skills ','<Tree activeSpec="1"><Spec ascendClassId="2" ascendancyInternalId="Shadow2" classId="4" classInternalId="4" nodes="45406" treeVersion="1_0"/></Tree>\n<Skills ',1); open(T,'w',encoding='utf8').write(x); return T
def switch(_): # Blade Vortex asks for 41 Intelligence at level 11. An attribute passive you have can change, so with three of those 34 is enough to get it, and the plan changes two of them. With 24 it is not
    t=tempfile.mkdtemp(); x=open(shadow(),encoding='utf8').read(); r=[]
    for n in(34,24):
        f=t+'/%d.xml'%n; y=x.replace('+200 to all Attributes','+200 to Strength\n+200 to Dexterity\n+%d to Intelligence'%(n-11)).replace('level="40" target','level="44" target').replace('nodes="45406" treeVersion="1_0"/>','nodes="45406,10364,55342,17248,53960" treeVersion="1_0"><Overrides><AttributeOverride strNodes="" dexNodes="55342,17248,53960" intNodes=""/></Overrides></Spec>'); assert y.count('AttributeOverride')==1; open(f,'w',encoding='utf8').write(y)
        r.append('Blade Vortex' in grow(f,t+'/any.xml',GEM=11,NEW='any')['new'])
    grow(t+'/34.xml',t+'/with.xml',GEM=11,NEW='Blade Vortex'); lua('opt.lua',IN=t+'/with.xml',OUT=t+'/p',TAKE='',POINTS=0,W=.8,COMBO='Viper Strike, Blade Vortex',CLEAR='Blade Vortex'); p=json.load(open(t+'/p.json')); c=[x['name'].split(' to ') for x in p['change']]; assert r==[True,False] and c==[['Dexterity','Intelligence']]*2 and not p['take'] and p['legal'],(r,c,p['legal'])
    s=placed(p,map_('Shadow','Infiltrator'))[1]; w=worth(t+'/with.xml',s,'Viper Strike, Blade Vortex','Blade Vortex'); assert [x[0] for x in s]==['change']*len(c) and ['Intelligence','34','39'] in w[0]['stats'],(s,w); return '34 Intelligence and three attribute passives: %s for Blade Vortex'%', '.join(' to '.join(x) for x in c)
def road(_): # three attribute passives on the way, 5 Intelligence short for Blade Vortex: one of them makes up for that, and the other two are whatever does the most damage. No more Intelligence for its mana, also when that takes half of each hit
    t=tempfile.mkdtemp(); x=open(shadow(),encoding='utf8').read().replace('+200 to all Attributes','+200 to Strength\n+200 to Dexterity\n+30 to Intelligence\n50% of Damage is taken from Mana before Life').replace('level="40" target','level="44" target'); open(t+'/in.xml','w',encoding='utf8').write(x); assert 'Blade Vortex' in grow(t+'/in.xml',t+'/with.xml',GEM=11,NEW='Blade Vortex')['new']
    x=open(t+'/with.xml',encoding='utf8').read(); assert '+30 to Intelligence' in x; open(t+'/short.xml','w',encoding='utf8').write(x.replace('+30 to Intelligence','+25 to Intelligence')); lua('opt.lua',IN=t+'/short.xml',OUT=t+'/p',TAKE='10364,55342,17248,53960',POINTS=4,W=.8,COMBO='Viper Strike, Blade Vortex',CLEAR='Blade Vortex')
    p=json.load(open(t+'/p.json')); n=sorted((n['name'],'ask for' in n['text']) for n in p['take'] if '+5 to' in n['text']); assert len(n)==3 and [x for x in n if x[0]=='Intelligence']==[('Intelligence',True)] and not any(x[1] for x in n if x[0]!='Intelligence') and p['legal'],n
    s=placed(p,map_('Shadow','Infiltrator'))[1]; w=worth(t+'/short.xml',s,'Viper Strike, Blade Vortex','Blade Vortex'); got=[(x[1],y['stats']) for x,y in zip(s,w) if '+5 to' in x[2]]; assert len(got)==3 and all(n in [z[0] for z in y] for n,y in got),got # the list says what each of them gives
    return '5 Intelligence short, and of three attribute passives one is Intelligence, the others %s'%n[-1][0]
def modest(_): # attribute passives change to get a gem, but not to push it to a higher level: that takes one at most
    t=tempfile.mkdtemp(); r=[]
    for i in(21,30): # the swarm asks for 21 Intelligence at level 4, 35 at 6, 41 at 7 and 48 at 8. Three attribute passives can change
        x=open(shadow(),encoding='utf8').read().replace('+200 to all Attributes','+200 to Strength\n+200 to Dexterity\n+%d to Intelligence'%(i-11)).replace('nodes="45406" treeVersion="1_0"/>','nodes="45406,10364,55342,17248,53960" treeVersion="1_0"><Overrides><AttributeOverride strNodes="" dexNodes="55342,17248,53960" intNodes=""/></Overrides></Spec>'); open(t+'/x.xml','w',encoding='utf8').write(x); assert x.count('AttributeOverride')==1; r.append(int(re.search(r'^NEW\|Ravenous Swarm\|(\d+)',lua('grow.lua',IN=t+'/x.xml',OUT=t+'/y.xml',GEM=11,RAISE=1,NEW='Ravenous Swarm'),re.M)[1]))
    assert r==[4,6],r; return '21 Intelligence gives a level 4 swarm, 30 a level 6 one with one passive changed'
def third(_): # a gem with a third socket gets a third support, one without keeps to two
    import ask; two,three=(supports(IN,.8,only=['Fire Trap'],COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap',**k)[0]['Fire Trap'][0].split(',') for k in({},dict(ROOM='Fire Trap=3')))
    f=tempfile.mkdtemp()+'/c.json'; json.dump(dict(skills=[dict(typeLine='No such gem',gemSockets=['W']*3),dict(typeLine='No such gem')]),open(f,'w')); ask.sockets(f); assert ask.ROOM.get('No such gem')==3 # other checks run at the same time, so the name is one that nobody has
    d=ask.deeper(IN,'Fire Trap, Dagger Stab x4','Fire Trap',.8,40,{'Fire Trap':','.join(three)}); assert [(x['on'],x['orb'],x['sup'][-1]) for x in d if x['on']=='Fire Trap']==[('Fire Trap',"Lesser Jeweller's Orb",three[-1])] and not ask.deeper(IN,'Fire Trap','Fire Trap',.8,24,{}),d
    assert len(two)==2 and len(three)==3 and set(two)<set(three),(two,three); return 'a third socket: %s and then %s'%(', '.join(two),[x for x in three if x not in two][0])
def stays(_): # supports that are no better than the ones a skill has stay out
    import ask; r=[ask.settle(IN,W=.8,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap',FINAL='Fire Trap='+s) for s in('Lifetap','Elemental Armament II,Fire Attunement')]; assert r==[['Fire Trap'],[]],r; return 'a support that does nothing is not worth a change, two good ones are'
def extras(_): # a buff that fits, ascendancy points in order, and runes, each with what it adds
    k=dict(COMBO="Whirling Blades, Viper Strike, Viper's Bite, Dagger Stab x2",CLEAR='Fire Trap, Dagger Stab x4',W=.5); T=fit('+500 to Spirit\n+200 to all Attributes',tempfile.mkdtemp()+'/x.xml'); x=open(T,encoding='utf8').read()
    x=x.replace('<Skills ','<Tree activeSpec="1"><Spec ascendClassId="2" ascendancyInternalId="Shadow2" classId="4" classInternalId="4" nodes="" treeVersion="1_0"/></Tree>\n<Skills ',1).replace('<ItemSet ','<Item id="4">Rarity: RARE\nTest Gloves\nGauze Wraps\nImplicits: 0\n+10 to maximum Life</Item>\n<ItemSet ',1).replace('</ItemSet>','<Slot name="Gloves" itemId="4"/></ItemSet>',1); open(T,'w',encoding='utf8').write(x); b,_,more=buffs(T,2,GEM=8,**k); n=[y['skill'] for y in b]; assert 'Jagged Edge' in n and 'Withering Presence' in n,n # one before and one after the buffs that bring a second skill along
    e=priority(T,GEM=8,NEW='Jagged Edge',ADD='Jagged Edge',FINAL='Fire Trap=Magnified Area I',**k); assert sorted(y['kind'] for y in e)==['on','sup'] and max(y['boss'] for y in e)>.01,e
    e=priority(T,GEM=8,FINAL='Fire Trap=Magnified Area I,Brutality II',**k); assert [y['what'] for y in e]==['Magnified Area I'],('a support that takes all damage away is no advice',e)
    a=ascend(T,**k); q=shopping(T,k['COMBO'],k['CLEAR'],.5,2); r=q['runes']; w={x['what']:x for x in q['worth']}; assert len(w)==26 and w['Life a second']['life']>0 and q['jewels'] and {x['slot'] for x in q['jewels']}<={'Ruby','Emerald','Sapphire'} and q['socket'],(w,q['jewels'][:3],q['socket']); assert w['Movement speed']['v']>0==w['Movement speed']['life'] and w['Physical']['dmg']>w['Chaos']['dmg']>=0 and w['Physical']['dmg']>w['Cold']['dmg']>0 and min(w[y]['life'] for y in('Life','Energy shield','Evasion','Armour','Fire resistance'))>0,w; assert {x['kind'] for x in q['finer']}=={'weapon','gem'},q['finer']; u=sorted(x['name'] for x in shopping(T,k['COMBO'],k['CLEAR'],.5,3)['uniques']); assert u and u==sorted(x['name'] for x in q['uniques']),'the shares do not see the same uniques'
    assert b and all(max(x['boss'],x['pack'],x['life'])>0 for x in b) and a['plan'] and all(x['points']<=8 and x['v']>0 for x in a['plan']) and r and all(max(x['dmg'],x['life'])>0 for x in r),(b,a,r)
    assert not [x for x in r if ' of ' in x['name'] or x['name'].startswith('Greater')],r # the practice build is too low for those to drop
    assert more is None or more['skill'] not in n,more
    d=a['plan'][-1]; p=[u or v for u,v in zip(d['press'],(k['COMBO'],k['CLEAR']))]; g=pick(T,*p,parts=2,SAME=1,ASCEND=d['set']); assert [x[0] for x in g]==p,('a set was judged with a combo that is not its best',d,g)
    return 'buffs %s, then %s, ascendancy %s, %d runes'%([x['skill'] for x in b],more and more['skill'],['%d: %s'%(x['for'],x['take']) for x in a['plan']],len(r))
def orders(_): # the best ascendancy does not depend on the order in which you press the same skills now, since each set gets the order that is best for it
    T=shadow(); L=[{(d['for'],d['name']):d['v'] for d in a['plan']+a['others']} for a in (ascend(T,4,W=.8,COMBO=c,CLEAR='Fire Trap, Dagger Stab x4') for c in("Viper Strike, Viper's Bite, Shrapnel Trap, Shroud","Shrapnel Trap x3, Shroud, Viper Strike, Viper's Bite x3, Viper Strike, Viper's Bite"))]
    far=max(abs(L[0][k]-L[1][k]) for k in L[0]); assert L[0].keys()==L[1].keys() and far<.03,L; return 'two orders of the same skills give the same %d ascendancy sets, within %.1f%%'%(len(L[0]),far*100)
def darts(_): # Target: The Lord's Labyrinth: a Dart Trap goes off with every Trap, wherever a combo is played, and you never have to press it
    T=shadow(); a,b=(re.search(r'^SCORE ([^|]*)\|([\d.]+)\|',lua('rescore.lua',IN=T,COMBO='Fire Trap x2',ASCEND='Infiltrator '+s),re.M).groups() for s in('56451:1','38263:1')); more=float(b[1])/float(a[1])-1
    assert b[0]=='Fire Trap x2' and .05<more<.3,(a,b); return 'a dart with every Fire Trap adds %.0f%%'%(100*more)
def lashes(_): # Cobra Lash copies regular Poison to the pack and takes none away, so Viper's Bite still has it (patch 1.0.1)
    T=fit('+200 to all Attributes\n400% increased Magnitude of Poison you inflict',tempfile.mkdtemp()+'/x.xml'); k=dict(IN=T,LEVEL=45,NEW="Viper Strike|Viper's Bite|Cobra Lash"); r=lambda **c:float(re.search(r'^SCORE [^|]*\|([\d.]+)\|',lua('rescore.lua',**k,**c),re.M)[1])
    a,b=r(COMBO="Viper Strike, Cobra Lash, Viper's Bite"),r(COMBO="Viper Strike, Viper's Bite, Cobra Lash"); c,d=r(CLEAR='Viper Strike, Cobra Lash'),r(CLEAR='Cobra Lash x2'); assert abs(a/b-1)<.1 and c>d*1.15,(a,b,c,d)
    e,g=(float(re.search(r'^SCORE [^|]*\|([\d.]+)\|',lua('rescore.lua',**dict(k,IN=fit('+200 to all Attributes\n400%% increased Magnitude of Poison you inflict\n%d%% more Damage'%m,tempfile.mkdtemp()+'/x.xml'),CLEAR='Viper Strike, Cobra Lash')),re.M)[1]) for m in(400,800)); assert g>e*.9,('more damage kills the one with the Poison, and then you Poison the next one',e,g)
    return 'Cobra Lash before or after the bite: %.0f and %.0f. With Poison to copy, packs go %.1f times as fast'%(a,b,c/d)
def marks(_): # a Mark does nothing for a pack but take time. It was once taken for a punch that costs nothing and is always ready
    r=lambda c:float(re.search(r'^SCORE [^|]*\|([\d.]+)\|',lua('rescore.lua',IN=ROOT+'/tests/build.xml',CLEAR=c),re.M)[1])
    a,b,c=r('Viper Strike, Fire Trap'),r('Viper Strike, Fire Trap, Freezing Mark x3'),r('Shroud'); assert b<=a*1.001 and c<a/10,(a,b,c); return 'packs with and without a Mark: %.2f and %.2f. Hiding alone: %.2f'%(b,a,c)
def swarms(_): # with Ravenous Swarm a combo can win that is weak without it, so the first look plays both. And on a pack Pestilent Volley works on an enemy that only the swarm Poisons
    T=tempfile.mkdtemp(); I=[fit('+100 to all Attributes'+x,T+'/%d.xml'%i) for i,x in enumerate(('','\n+60 to Spirit'))]; a,b=(float(re.search(r'^RANK\|(.*)',lua('combos.lua',IN=f,KIND='boss',PART=0,OF=1,NEW='Shrapnel Trap'),re.M)[1]) for f in I)
    t=lua('combos.lua',IN=I[1],KIND='pack',CLEAR='Pestilent Volley, Fire Trap',CAP=1,NEW='Ravenous Swarm'); assert b>a*1.05 and 'COMBO|' in t,(a,b,t[-300:]); return 'the first look with Ravenous Swarm finds %.0f%% more'%(b/a*100-100)
def applied(_): # a tree is worth the same when it is only looked at and when it is really taken. The Leylines, one of several choices of a passive, give Runic Ward for your body armour
    T=shadow(); x=open(T,encoding='utf8').read(); y=x.replace('<ItemSet ','<Item id="4">Rarity: RARE\nTest Vest\nLeather Vest\nImplicits: 0\n100% increased Evasion Rating</Item>\n<ItemSet ',1).replace('<Slot name="Weapon 1" ','<Slot name="Body Armour" itemId="4"/><Slot name="Weapon 1" ',1); assert y.count('itemId="4"')==1; open(T,'w',encoding='utf8').write(y); o=tempfile.mkdtemp()+'/o'
    t=lua('opt.lua',IN=T,OUT=o,ASCEND='Infiltrator 15622:1',TAKE='10364',POINTS=1,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap x2'); a,b=map(float,re.search(r'search=(\S+) real=(\S+)',t).groups()); w=lua('rescore.lua',IN=o+'.xml',COMBO='Fire Trap'); assert abs(a-b)<.001 and b>.001,(a,b); return 'a tree that is taken is worth what the search said: %.4f and %.4f'%(a,b)
def recalls(_): # with the key presses of the last time, half the work finds the same ascendancy sets. What you have now may get a slightly better order in the second look, which makes all gains a bit smaller
    T=shadow(); k=dict(W=.8,COMBO="Viper Strike, Viper's Bite, Shrapnel Trap, Shroud",CLEAR='Fire Trap, Dagger Stab x4'); a=ascend(T,4,**k); b=ascend(T,4,a['prior'],a['orders'],ROUND=2,**k); A,B=({(d['for'],d['name']):d['v'] for d in x['plan']+x['others']} for x in(a,b)); assert A.keys()==B.keys() and min(B[i]-A[i] for i in A)>-.03,(A,B); return 'the same %d ascendancy sets, at worst %.1f%% lower'%(len(A),-100*min(B[i]-A[i] for i in A))
def wish(_): # skills you ask for are in the answer, and one only stays new if it earns its place
    b,p=pick(ROOT+'/tests/build.xml',None,None,None,['Shroud'],1); assert 'Shroud' in names(b[0]) and 'Shroud' in names(p[0]),(b,p)
    # they take no room away from the others: next to two of them three more still get a look on a boss, and two on packs
    n={k:max(len(names(x.split('=')[1])) for x in re.search(r'^SETS\|(.*)',lua('combos.lua',IN=ROOT+'/tests/build.xml',KIND=k,PART=0,OF=1,CAP=20,LOOSE=1,WITH="Shroud|Viper's Bite" if k=='boss' else 'Shroud'),re.M)[1].strip().split('|')) for k in('boss','pack')}; assert n==dict(boss=5,pack=3),n; return 'with Shroud: %s / %s'%(b,p)
def finds(_): # the search for a tree: what it says a plan is worth is what it is worth once applied, it keeps to the limits, and one that must be kept is kept
    O=tempfile.mkdtemp(); S=Search(2,IN=ROOT+'/tests/build.xml',POINTS=6,FREE=1,W=.5,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap'); v,plan=S.best(6,2,3); more,far=S.best(9,2,2,start=plan,hold=True); assert v>.02 and more>v and ids(plan)<ids(far) and len(ids(far))==len(ids(plan))+3,(v,plan,more,far)
    p=S.done(plan,O+'/p').result(); S.close(); assert p['legal'] and not p['lost'] and len(p['take'])-len(p['refund'])<=6 and len(p['refund'])<=2 and abs(p['search']-.004*len(p['refund'])-v)<1e-3 and p['score']>=p['search']-.02,(v,p['search'],p['score']); return 'a tree with %d to take scores %.3f, as the search said'%(len(p['take']),p['score'])
def settled(_): # a plan refunds nothing that its next levels would take right back, and all of its refunds come before the first new passive. It once refunded 8 passives and then asked for 7 of them again
    O=tempfile.mkdtemp(); k=dict(COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap',FREE=1); lua('opt.lua',IN=ROOT+'/tests/build.xml',OUT=O+'/a',TAKE='6772,16460,18818,21314,28992,29517,31855,37408,38143,43746,45712,56651,60505,65009',POINTS=14,W=.3,**k); a=argparse.Namespace(points=2,refund=99,weight=.9,skill=None,combo=k['COMBO'],clear=k['CLEAR'],auto=True,last=None,secs=3)
    real=optimize.further; asked=[]
    def once(a,plan,S): # the first time, the next levels want one of the refunded passives back, one that the plan's tree still reaches, since the next levels take no other
        start,new=real(a,plan,S); asked or asked.append(next(-i for i in sorted(ids(plan)) if S.real([','.join(str(j) for j in ids(plan) if j!=i)],99,99))); return start,new|({asked[0]} if len(asked)==1 and not S.kept else set())
    optimize.further=once; p,plan,S=optimize.seek(O+'/a.xml',a,O,1); optimize.further=real; new=S.next[1].result()[1]; S.close(); gone={n['id'] for n in p['refund']}; L=[k for k,_ in order(p)]
    assert asked[0]>0 and gone and asked[0] not in gone and not new&gone and L==sorted(L),(asked,gone,new,L)
    json.dump(dict(level=30,take=[dict(id=60505)],refund=[dict(id=1)],told={'7':25,'-60505':29}),open(O+'/plan.json','w')); said=optimize.recent(O); assert said=={60505:30,-1:30} and optimize.recent(None)=={},said # the newest word counts, and an old one is forgotten
    def cost(plans,told=None):
        S=Search(1,IN=O+'/a.xml',POINTS=0,W=.9,TOLD=told,**k)
        try: [x.result() for x in S.up]; return S.real(plans,0,99)
        finally: S.close()
    v,x=cost(['-%d'%n['id'] for n in p['orig']+p['refund']]); w,_=cost([x],x[1:]); assert .007<v-w<.009,(x,v,w) # you took it because the last plan said so, so it takes more to refund it again
    return '%d refunds first, then %d to take, and none of them comes back'%(len(gone),len(p['take']))
def guess(_): # the search guesses what a skill does behind a War Banner from what it did before. A passive that does nothing changes nothing there. It once looked like every one of them cost damage, since the guess forgot the speed
    o=tempfile.mkdtemp()+'/b.xml'; grow(ROOT+'/tests/build.xml',o,NEW='War Banner',GEM=11); S=Search(1,IN=o,POINTS=5,FREE=1,W=.5,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap'); [x.result() for x in S.up]; S.values(''); rows=re.findall(r'[+-](\d+):([^;]+)',Search.rows); S.close(); Search.rows=Search.known=''
    N=map_('Ranger')['nodes']; idle=[N[i]['name'] for i,_ in rows if all(re.search('Flask|Blind|Cost Efficiency',l) for l in N[i].get('stats') or [''])]; assert rows and not idle,(len(rows),idle[:9]); return '%d passives do something next to a War Banner, and none of those are for flasks, blinding or costs'%len(rows)
def choice(_): # a buff is worth what it adds to the best combo, not to the one that needs it. And the other weapons, which that combo may use, do not decide which buffs you can use
    f=fit('+200 to all Attributes\n+60 to Spirit',tempfile.mkdtemp()+'/s.xml'); a,b=({d['skill']:d for d in g[0]+[g[2] or g[0][0]]} for g in(buffs(f,ALSO=x,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Viper Strike x2',W=.8,GEM=11,NEW='Viper Strike') for x in(None,'pack:Fire Trap')))
    assert a['Ravenous Swarm']['pack']>.5 and b['Ravenous Swarm']['pack']<.01 and a['War Banner']['boss']==b['War Banner']['boss']>.1,(a,b); return 'Ravenous Swarm adds nothing on packs next to a Fire Trap, and War Banner stays worth %.0f%% on a boss'%(100*b['War Banner']['boss'])
def selected(_): # which skill a build has selected when it is opened says nothing about the build. "No Critical Hit Recently" once depended on it, and a finished plan was thrown away because its own copy scored 2% less
    D=tempfile.mkdtemp(); x=open(fit("100% increased Critical Damage Bonus if you haven't dealt a Critical Hit Recently",D+'/a.xml'),encoding='utf8').read(); n=x.count('<Skill '); L=set()
    for i in range(1,n+1): y=re.sub('mainSocketGroup="[0-9]+"','mainSocketGroup="%d"'%i,x); open(D+'/b.xml','w',encoding='utf8').write(y); L.add(re.search(r'SCORE.*?\|([^|]+)',lua('rescore.lua',IN=D+'/b.xml',COMBO='Fire Trap, Dagger Stab x4'))[1])
    assert n>2 and len(L)==1,L; return '%d skills selected in turns, and the combo stays at %s'%(n,*L)
def used(_): # calculators answer one question after another. The answers have to be those of a new one, also when the last question was about another build
    D=tempfile.mkdtemp(); A,B=ROOT+'/tests/build.xml',fit('Grants Skill: Level 9 Release Toxins',D+'/b.xml'); both=dict(COMBO='Shroud, Fire Trap, Dagger Stab x4',CLEAR='Fire Trap, Shroud',W=.5)
    Q=[(s,dict(k,**both,IN=b)) for b in(A,B) for s,k in(('opt.lua',dict(TAKE='',POINTS=0,OUT=D+'/plan')),('gems.lua',dict(PART=1,OF=6,GEMS='all')),('buffs.lua',dict(PART=0,OF=3)),('grow.lua',dict(OUT=D+'/plan.xml',NEW='any',GEM=9,RAISE=1)))]
    def one(p,q): calc.tell(p,*q); t,end=calc.hear(p,'END'); assert end,(q[0],t[-300:]); return re.sub(r'evals\S*','',t.split('READY')[-1]).strip(),open(D+'/plan.xml',encoding='utf8').read() if 'OUT' in q[1] else ''
    new=[]
    for q in Q: p=calc.start(); new.append(one(p,q)); calc.drop(p)
    p=calc.start(); old={i:one(p,Q[i]) for i in(5,0,4,1,6,3,7,2)}; calc.drop(p); assert all(any(x) for x in new); bad=[Q[i][0] for i in old if old[i]!=new[i]]; assert not bad,bad; return 'a calculator that is used %d times still gives the answers of a new one'%len(Q)
def few(_): # a computer with few cores has few calculators, and the search still answers after they all had something to work out
    O=tempfile.mkdtemp(); S=Search(1,IN=ROOT+'/tests/build.xml',POINTS=2,FREE=1,W=.5,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap'); v,plan=S.best(2,0,1); a,b=S.done(plan,O+'/a').result(),S.done(plan,O+'/b').result(); w,_=S.best(2,0,1,start=plan); S.close(); assert v>0 and w>=v-1e-9 and a['score']==b['score'],(v,w,a['score'],b['score']); return 'one calculator is enough'
def every(_): # nothing beats what the search finds: every single tree of up to 7 passives gets a real score
    N={int(k):n for k,n in map_('Ranger')['nodes'].items()}; L={} # a file without a tree starts there
    for k,n in N.items():
        for c in n.get('connections',[]): L.setdefault(k,set()).add(c['id']); L.setdefault(c['id'],set()).add(k)
    fits={k for k,n in N.items() if n.get('stats') and not any(n.get(x) for x in('isKeystone','isJewelSocket','ascendancyName','classesStart','isMultipleChoiceOption','isOnlyWeaponSet','isFreeAllocate'))}
    root=next(k for k,n in N.items() if 'Ranger' in n.get('classesStart',())); all=now={frozenset()}
    for _ in range(7): now={t|{b} for t in now for a in t|{root} for b in L[a]&fits-t}; all=all|now
    S=Search(min(3,CALCS),IN=ROOT+'/tests/build.xml',POINTS=7,FREE=1,W=.5,COMBO='Fire Trap, Dagger Stab x4',CLEAR='Fire Trap'); v,mine=S.best(7,0,5); w,top=S.real([','.join(map(str,sorted(t))) for t in all],7,0); S.close()
    assert len(all)>200 and v>=w-1e-6,(len(all),v,mine,w,top); return '%d trees one by one, and none beats the %.4f of the search'%(len(all),v)
C=['Fire Trap, Concussive Trap x2, Dagger Stab x4','Freezing Mark, Freezing Trap x2, Concussive Trap x2, Dagger Stab x4','Fire Trap, Dodge 1.5, Dagger Stab x4, dodge 1 sec','Dagger Stab x4, Dodge 2s','Fire Trap, Dagger Stab x20, Dodge 3s','Shroud, Fire Trap, Dagger Stab x4','Dagger Stab x4, Shroud','Shroud, Fire Trap x2, Dagger Stab x4','Pestilent Volley, Fire Trap, Dagger Stab x4',"Viper Strike, Viper's Bite, Dagger Stab"]
if __name__=='__main__':
    bad=0; os.chdir(tempfile.gettempdir()) # it has to work from any folder
    with ThreadPoolExecutor(max(2,min(8,(os.cpu_count() or 4)//2))) as ex:
        n,of=map(int,os.environ.get('PART','1/1').split('/')); JOBS=[(f,0) for f in(suited,steady,ready,switch,road,modest,third,stays,extras,guess,choice,selected,cursed,used,recalls,orders,finder,wish,audit,gems)]+[(tree,i) for i in range(6)]+[(rules,c) for c in C[::-1]]+[(f,0) for f in(weapons,worn,late,hexes,beam,gas,leech,dusk,every,few,finds,settled)]+[(shades,i) for i in(0,1,2,4)]+[(f,0) for f in(darts,lashes,marks,swarms,applied,once,spirit,hurt,lines,rulebook,quests)]+[(points,i) for i in range(len(SETS))]+[(agree,i) for i in(1,2,3,4,5)]; JOBS=JOBS[n-1::of] # the slowest ones first, so that parts take the same time
        if any(f is tree for f,_ in JOBS): best=ex.submit(pick,IN,None,None)
        def timed(f,x): t=time.time(); r=f(x); return '%s  (%s, %.0f s)'%(r,f.__name__,time.time()-t)
        for f,j in [(f,ex.submit(timed,f,x)) for f,x in JOBS]:
            try: print('ok  ',j.result(),flush=True)
            except (Exception,SystemExit) as e: bad+=1; print('FAIL',f.__name__,str(e)[-300:],flush=True)
    raise SystemExit(bad and '%d checks failed'%bad)
