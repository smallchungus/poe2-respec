"""python tests/test_optimize.py : click order and overlay wording, no calculator needed."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[ROOT+'/respec',ROOT+'/tools']
from trees import order
n=lambda i,l:{'id':i,'name':str(i),'links':l,'val':i}
# start 0 - 1 - 2 - 3, new route 0 - 9 - 3 replaces 1 and 2; 4 and 5 hang off 3 and 4
o=[n(1,[0,2]),n(2,[1,3]),n(3,[2,9,4]),n(4,[3,5]),n(5,[4]),n(6,[0])]
p=lambda pts:dict(starts=[0],points=pts,orig=o,take=[n(9,[0,3])],refund=[o[1]],final=[{'id':i,'mode':0} for i in(1,3,4,5,6,9)])
s=order(p(1)); assert [(a,x['id']) for a,x in s]==[('take',9),('refund',2)],s
s=order(p(0)); assert [a for a,_ in s]==['refund','take','refund','take'] and s[0][1]['id']==s[3][1]['id']!=3,s
# 5, 4 and 6 can go right away, so they go first, neighbours together. 2 holds 3 up until 9 is there
q=dict(starts=[0],points=1,orig=o,take=[n(9,[0,3]),n(7,[3]),n(8,[7])],refund=[o[1],o[3],o[4],o[5]],final=[{'id':i,'mode':0} for i in(1,3,7,8,9)])
s=order(q); assert [('-' if a=='refund' else '+')+str(x['id']) for a,x in s]==['-5','-4','-6','+9','-2','+7','+8'],s # 9 frees 2, and then all refunds are done
from trees import placed
x=[{**x,'text':''} for x in o]; c={**x[2],'name':'Dexterity to Intelligence'}; s=placed(dict(q,orig=x,take=[{**y,'text':''} for y in q['take']],refund=[x[i] for i in(1,3,4,5)],change=[c]),dict(nodes={},groups={},constants=dict(orbitRadii=[],skillsPerOrbit=[])))[1]; assert [y[0] for y in s]==['refund']*3+['change','take','refund','take','take'] and s[3][1]==c['name'],s # what you change comes after the first refunds
# 3 needs both 1 and 2, so 1 cannot be refunded even though 3 still touches 2
o=[n(1,[0,3]),n(2,[0,3]),{**n(3,[1,2]),'needs':[1,2]}]
try: order(dict(starts=[0],points=0,orig=o,take=[],refund=[o[0]],final=[{'id':2,'mode':0},{'id':3,'mode':0}])); raise SystemExit('should have refused')
except AssertionError: pass
# the sets that get supports of their own: the best ones that differ, and skills you asked for do not count as the same
from optimize import later,marks,unlike
F=lambda *x:frozenset(x); G={F('Fire','Null'):10,F('Fire','Null','Shrapnel'):9.9,F('Fire','Poison'):9.5,F('Shroud','Viper','Cobra'):9,F('Shroud','Viper'):8,F('Viper','Bite'):7}
assert unlike(G)==[F('Fire','Null'),F('Fire','Poison'),F('Shroud','Viper','Cobra'),F('Viper','Bite')] and unlike(G,n=1)==[F('Fire','Null')] and F('Shroud','Viper') in unlike({k:v for k,v in G.items() if 'Shroud' in k},('Shroud',)),unlike(G)
# a next level may take a passive again that the plan refunds now
import copy,json,tempfile
c=dict(equipment=[dict(id=1)],jewels=[],passives=dict(hashes=[4])); f=tempfile.mkdtemp()+'/c.json'
def mark(c,boss='Viper Strike, Shroud'): json.dump(c,open(f,'w')); return marks(f,boss,'Fire Trap x2',.8)
m=mark(c); d=copy.deepcopy(c); d['passives']['hashes']+=[4083]; assert mark(d)==m==mark(c,'Shroud, Viper Strike x3'); d['equipment'][0]['id']=2; assert mark(d)['gear']!=m['gear'] and mark(d)['asc']==m['asc'] and mark(c,'Shroud')['asc']!=m['asc'] # another tree or press order leaves the advice as it was, other gear or skills do not
assert later('-1,3,4,5','-1,-2,3')=={2,4,5}
# Cobra Lash keeps its own supports, so a buff is not judged with the ones that are best for it alone. Fire Trap is only in a combo that comes close
from optimize import meant
assert meant(dict(a=1,b=2,c=3,d=4),dict(a=9,x=5),['a','b'],{'a','b','c'})==dict(a=9,c=3) and meant(dict(a=1,b=2,c=3),dict(a=1,b=2,c=3),['a','b'],{'a','b','c'})==dict(a=1,b=2,c=3)
# a plan can be replaced while a window is reading it
import connect,tempfile,threading
d=tempfile.mkdtemp(); [open(d+'/'+f,'w').write(t) for f,t in(('a','[1]'),('b','[2]'))]; f=open(d+'/a'); threading.Timer(.3,f.close).start(); connect.swap(d+'/b',d+'/a'); assert connect.load(d+'/a')==[2]
from overlay import verdict
for v,w in(((5,2,2,''),'Put it on: more damage and a bit more life'),((-3,-1,-1,''),'Keep yours: the new one has less damage and a bit less life'),((0,.1,0,''),'About the same'),((0,.1,0,'',.8,1),'Put it on: as strong, and more rarity'),((0,.1,0,'',.8,-1),'Keep yours: as strong, and more rarity'),((5,2,2,'',.8,-1),'Put it on: more damage and a bit more life'),((5,-4,-6,''),'Put it on: more damage, but less life'),((-1.1,13,-4,''),'Put it on: more life, but a bit less damage'),((-13.6,22,3.5,''),'Keep yours: the new one has less damage, but more life'),((-6,22,20,'',.2),'Put it on: more life, but less damage'),((9,9,9,'short 5 Str'),"Can't wear it yet"),((0,-1.4,3.7,''),'About the same'),((0,-1.4,3.7,'1 charm slot less'),'Keep yours: the new one has 1 charm slot less'),((9,2,2,'1 charm slot less'),'Put it on: more damage and a bit more life'),((9,2,2,'change 1 attribute passive to Intelligence'),'Put it on: more damage and a bit more life')): assert verdict(*v)[0]==w,(v,w)
from trees import layout,tree,where
T=dict(nodes={'1':dict(isNotable=True,name='Big'),'2':{},'3':dict(isNotable=True,name='Mine')}); P={1:(0,0),2:(100,10),3:(100,300)}
assert where(2,{3},T,P)=='right of Big' and where(2,{1},T,P)=='right of Big, which you have' and where(9,{1},T,P)=='',where(2,{3},T,P)
T=tree('Shadow'); assert T['nodes']['34168']['name']=='Assassinate' and tree()['nodes']['34168']['name']=='Crashing Wave'; P,E=layout(T); assert len(P)>3000 and len(E)>3000
from advice import told,trade
# byte for byte what the trade site itself made for this search
assert trade('Conquerors of Wraeclast',32,type="Viper's Bite").endswith('/H4sIAAAAAAAAA6tWKi5JLCktVrKqVsovKMnMz1OyUipOTS4tSkzKSVWq1VEqqSxIBYqFZRakFqkXKzhllqQq6SilZeaUpBaBtRWlFsYjcZGYOWU5ICo3sULJytioFgQAV9enR3AAAAA')
C=dict(gems=dict(list=[dict(skill='Cobra Lash',new=5,url=None,sup=[['Ambrosia I','new'],['Pierce I','from Fire Trap']],boss=0,pack=.02)],unused=['Frost Bomb']),later=[['Blade Vortex','From level 41.']])
assert told(C)=={'Gems to get and move':['Cobra Lash (new, uncut skill gem level 5 or higher): Ambrosia I (new), Pierce I (from Fire Trap)','Not pressed any more: Frost Bomb'],'Late game':['Blade Vortex: From level 41.']},told(C)
# a gem to raise, a support that does nothing, a buff, runes and ascendancy points
C=dict(gems=dict(list=[dict(skill='Shroud',new=None,up=[4,8],url=None,sup=[['Rapid Attacks I','idle']],boss=0,pack=0)],unused=[],todo=[dict(text='Brutality II in Stab',gain='boss +9%',note='Move it from Shroud',url=None),dict(text='Raise Shroud from 4 to 8',gain='small',note='',url=None)],buffs=[dict(skill='Jagged Edge',level=4,spirit=30,free=30,gain='boss +17%')]),asc=dict(used=2,plan=[dict(take='B',big=['A','B'],**{'for':4},v=.05,boss=.09,pack=0,life=0,miss='')],others=[dict(name='Other',big=['C'],**{'for':4},v=.01,boss=.02,pack=0,life=0,miss='',gap=-.04)]),gear=dict(lines=[],runes=[dict(name='Body Rune',text='+60 to maximum Life',gain='+9% life',empty=['Body Armour'],slots=['Boots','Gloves'])],uniques=[]))
assert told(C)=={'Gems to get and move':['Shroud (raise it from level 4 to 8): Rapid Attacks I (does nothing here)'],'Do these in order':['1. Brutality II in Stab: boss +9%. Move it from Shroud','2. Raise Shroud from 4 to 8: small'],'Buffs to keep on':['Jagged Edge (30 of your 30 Spirit): boss +17%'],'Ascendancy points':['All 4 points: B. boss +9%','Every set of Other was tried too. Its best with 4 points is C: boss +2%'],'Items to look for':['Body Rune: +60 to maximum Life (+9% life each). Empty socket: Body Armour. Needs a socket first: Boots, Gloves']},told(C)
from advice import beside,gains,gearlist,joined,keys,known,rises
assert (gains(dict(boss=.5,pack=-.1)),gains(dict(boss=4.38,pack=.06)))==('boss +50%, packs -10%','your combo needs it')
assert rises([dict(name='B',take='A, B',gain='boss +9%',miss='')])==rises(None)==[] # a plan from an older version
assert keys(['Fire Trap','Shroud','Lash','Stab','Ice Trap'],{'Fire Trap':'trap','Ice Trap':'trap','Shroud':'stealth','Stab':'melee'})==[['Left mouse','Stab'],['Right mouse','Lash'],['Q','Shroud'],['E','Fire Trap'],['R','Ice Trap']]
r=lambda s,n,d,l,e=0:dict(slot=s,name=n,text='',v=d+l,dmg=d,life=l,empty=e); g=gearlist(dict(lines=[],uniques=[],runes=[r('Boots','Life',0,.1),r('Gloves','Life',0,.1),r('Helmet','Life',0,.1,1),r('Helmet','Small',0,.05,1),r('Weapon 1','Iron',.05,0),r('Weapon 1','Life',0,.1)]),32,None)['runes']
assert [(x['name'],x['empty'],x['slots']) for x in g]==[('Life',['Helmet'],['Boots','Gloves','Main hand']),('Iron',[],['Main hand'])],g
up=dict(lines=[],uniques=[],runes=[],deeper=[dict(on='Fire Trap',orb="Lesser Jeweller's Orb",sup=['Rearm I'],v=.05,dmg=.06,life=0)],finer=[dict(on='Weapon 2',kind='weapon',v=.1,dmg=.12,life=0),dict(on='Fire Trap',kind='gem',v=.2,dmg=.25,life=0),dict(on='Weapon 1',kind='weapon',v=.004,dmg=.005,life=0)])
assert [[(x['name'],x['on'],x['gain']) for x in gearlist(up,l,None)['cheap']] for l in(11,30)]==[[("Blacksmith's Whetstone",'Off hand','+12% damage'),("Lesser Jeweller's Orb",'Fire Trap','+6% damage')],[("Gemcutter's Prism",'Fire Trap','+25% damage'),("Blacksmith's Whetstone",'Off hand','+12% damage'),("Lesser Jeweller's Orb",'Fire Trap','+6% damage')]] # best first, and no currency that does not drop yet
b=lambda s,n,v:dict(slot=s,name=n,level=33,v=v,dmg=v,life=0,dps=78.2,own=67.2,why='it impales',boss=v,pack=0); shop=dict(lines=[],uniques=[],runes=[],bases=[b('Weapon 1 Swap','Spike Trap',.1),b('Weapon 1 Swap','Bladed Trap',.05),b('Weapon 1','Same',.004)]); k=gearlist(shop,34,'X')['bases']; assert [(x['name'],x['slot'],x['why']) for x in k]==[('Spike Trap','Second weapon set','it impales')] and k[0]['url'].startswith('https://www.pathofexile.com/trade2/') and k[0]['beat']=='Only from 79 damage per second up. Yours has 67.' and trade('X',34,79)!=trade('X',34),k # the best of each slot, if it is worth it, and what it has to beat
# a weapon with a combo of its own says so, and armour only speaks up if another kind is better than the one you wear
f=lambda s,k,v,own:dict(slot=s,kind=k,name='N',level=1,v=v,dmg=0,life=v,own=own); u=lambda n,v:dict(slot='Belt',name=n,base='B',level=1,v=v,dmg=v,life=0,line='',many=1)
k=gearlist(joined(dict(shop,uniques=[u('Same',.1),u('Other',.3)]),dict(bases=[dict(shop['bases'][0],press=['Shroud, Fire Trap',''])],armour=[f('Boots','Evasion/Energy Shield',.1,False),f('Boots','Evasion',0,True),f('Helmet','Evasion',0,True)],uniques=[u('Same',.2)])),34,None)
assert k['bases'][0]['play']==[['a boss','Shroud, Fire Trap']] and [(x['kind'],x['gain']) for x in k['armour']]==[('Evasion and Energy Shield','+10% life'),('Evasion','')] and sorted(x['gain'] for x in k['uniques'])==['+20% damage','+30% damage'],k
# what a stat is worth: movement speed next to damage and life, and how much of each is as good as 1 physical damage or 50 life
w=lambda k,n,a,d,l=0:dict(kind=k,what=n,n=a,dmg=d,life=l,v=.8*d+.2*l); k=gearlist(dict(shop,worth=[w('hit','Physical',20,.3),w('hit','Cold',20,.1),w('hit','Fire',20,0),w('life','Life',50,0,.04),w('life','Armour',100,0,.01),w('life','Cold resistance',10,0,.01),w('more','Attack speed',10,.05),w('more','Chaos damage',10,0),w('walk','Movement speed',10,.02)]),34,None)['worth']
assert k==['10% movement speed = 1.3 physical damage = 100 life, on packs only','1 physical damage on attacks = 3.0 cold','50 life = 40% cold resistance = 400 armour','Damage from 10% more: attack speed +5.1%','Nothing for you: chaos damage'] and gearlist(shop,34,None)['worth']==[],k
# what no score has: Rarity next to clearing faster, flat and increased Stun Threshold as life, lines on both items cancel out, and a line that depends on something else gets no number
F=known('rarity=20.000;stun=1100.000;stuninc=10.000;kills=2.000;lifedrink=900.000;lifecost=10.000'); k=beside(['+15% increased Rarity of Items found','-5% increased Rarity of Items found','-+40 to Stun Threshold','+22% increased Stun Threshold','+?20% reduced Flask Charges used','+?Raven-Touched','+?Same','-?Same','-Life Flasks gain 0.5 charges per Second','+Gain 5 Life per enemy killed','+20% increased Stun Threshold per 10 maximum Runic Ward','+30% increased Light Radius','-30% increased Light Radius'],F)
assert k==(['+10% rarity: up to 8% more rare loot, like clearing that much faster','-40 Stun Threshold: like -40 life, against Stuns only','+22% Stun Threshold: like +220 life, against Stuns only','25% more uses of your flasks','One less life flask use every 20 seconds','+5 life for a kill: like +10 life a second while you clear packs'],['Raven-Touched']),k
k=gearlist(dict(shop,facts='rarity=0.000;kills=2.000',dull=['17% increased Rarity of Items found','Gloves // 20% increased Light Radius','Minions deal 20% increased Damage'],worth=[dict(w('walk','Movement speed',10,.02),pack=.05),dict(w('hit','Physical',20,.3),pack=.1)]),34,None); assert k['other']==['17% increased Rarity of Items found: up to 17% more rare loot, like clearing that much faster','20% increased Light Radius: You see 20% farther in the dark'] and k['none']==['Minions deal #% increased Damage'] and '10% rarity = up to 10% more rare loot = clearing as much faster, like 19% movement speed or 19 physical damage' in k['worth'],k
# the jewel: the colour whose two best lines bring the most, and the way to the socket. Spirit is worth what the next buff brings
R=[dict(r('Gloves','Idol',.09,0),bought=True,text='More'),dict(r('Boots','Idol',.05,0),bought=True,text='More'),dict(r('Boots','Life',0,.1))]; k=gearlist(dict(shop,runes=R,lines=[dict(slot='Boots',text='+30 to Life',v=.02,dmg=0,life=.1)],small=[dict(slot='Gloves',text='+5 to Life',v=.001,dmg=0,life=.005)],dull=['+10 to Mana','Weapon 1 // +20 to Mana']),34,None)
assert [(x['name'],x['slots'],x['gain']) for x in k['special']]==[('Idol',['Gloves'],'+9% damage')] and [x['name'] for x in k['runes']]==['Life'],k # what the Currency Exchange sells: once, where it does the most, and apart from the runes that drop
assert (k['every'],k['none'])==(['+30 to Life (boots): +10.0% life'],['+# to Mana']) and len(k['everyrune'])==2,k # every stat once, with its best roll
j=lambda c,t,d:dict(slot=c,text=t,v=.8*d,dmg=d,life=0); k=gearlist(dict(shop,jewels=[j('Ruby','A',.05),j('Emerald','B',.04),j('Emerald','C',.03),j('Emerald','D',.02)],socket=[2,'Deep Trance']),34,None,dict(spirit=30,skill='Swarm',gain='boss +5%'))
assert (k['jewel']['name'],[t for t,_ in k['jewel']['want']],k['jewel']['gain'],k['jewel']['why'])==('Emerald',['B','C'],'+7% damage','It goes in the empty socket next to Deep Trance, 2 points away.') and k['worth'][-1]=='30 more Spirit = Swarm (boss +5%)' and gearlist(shop,34,None)['jewel'] is None,k
# what lights up at a vendor: good rolls of lines you want, on the kind of weapon you use
import re
from advice import atleast,vendor
for n in(1,2,7,10,14,42,58,99,100,240): assert [x for x in range(1,1500) if re.search(atleast(n)+' life','%d life'%x)]==list(range(int(str(n)[0])*10**(len(str(n))-1),1500)),n
l=lambda s,t,v=.05:dict(slot=s,text=t,v=v); V=dict(vendor(dict(kinds=['Dagger','Trap'],bases=[dict(name='Spike Trap',v=.1)],lines=[l('Weapon 2','Adds 10 to 18 Physical Damage'),l('Weapon 1 Swap','Adds 13 to 23 Physical Damage'),l('Weapon 2','97% increased Physical Damage'),l('Boots','+70 to maximum Life'),l('Boots','20% increased Mana Regeneration Rate and 15% increased Light Radius'),l('Helmet','+30 to maximum Mana',.01)])))
def lit(w,item): return all(any(re.search(p,x,re.I) for x in item.split('\n')) for p in re.findall('"(.*?)"',V[w]))
W='Item Class: %s\n%s\nPhysical Damage: 12-40\n%s'; assert all(len(v)<=250 for v in V.values()) and [lit('Weapons',W%x) for x in(('Daggers','A','Adds 6 to 12 Physical Damage'),('Daggers','A','Adds 2 to 5 Physical Damage'),('Daggers','A','61% increased Physical Damage'),('Claws','A','Adds 6 to 12 Physical Damage'),('Traps','Spike Trap','+5 to Strength'))]==[True,False,True,False,True],V
assert lit('Armour and jewellery','+45 to maximum Life') and not lit('Armour and jewellery','+12 to maximum Life\n+80 to maximum Mana'),V
from advice import lines; from ask import moved
m=moved('1|1|1|1|10|11|Mana back a second=10=12;Mana=100=105|'.split('|'),'x','y'); assert list(lines('5% increased maximum Mana / +5 to Strength',m))==[('5% increased maximum Mana','100 \u2192 105'),('+5 to Strength','')]
import connect
from look import doing; import time; at=time.time()-9.5; assert [doing(q,'Working',at)[0] for q in({},dict(busy='Next: your tree',final=[1]),dict(busy='level 80',sure=True))]==['Working... 9 s','Next: your tree... 9 s','Your list is final. Adding level 80']
assert connect.lock(connect.lock(b'secret'),True)==b'secret' and b'secret' not in connect.lock(b'secret')
print('ok')
