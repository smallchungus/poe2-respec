"""The campaign rewards you keep for good: where each one is, which you still miss, and which option to take. Also reads the game's own log for the area you are in, your level and your quest points.
The numbers come from the game's data through steps.lua. The places come from public 1.0 guides (poe2atlas.wiki, poexile.com). python respec/quests.py checks itself."""
import os,re
from collections import namedtuple
Row=namedtuple('Row','act at where level what gives') # at: area ids in the log, the last one is where you hand it in. gives: a passive of the tree, 'book' (2 passive and 2 weapon set points) or the ascendancy points you have after it
ROWS=[Row(*x) for x in(
(1,'G1_2','Clearfell',2,'Kill Beira of the Rotten Pack. Use the head.',34570),
(1,'G1_11','Hunting Grounds',10,'Kill The Crowbell. Read the book.','book'),
(1,'G1_12','Freythorn',11,'Cleanse the altars and kill The King in the Mists. Use the skull.',46213),
(1,'G1_13_1 G1_town','Ogham Farmlands',12,"Find Una's Lute in a hut. Give it to Una in town.",'book'),
(1,'G1_15','Ogham Manor',15,'Kill Candlemass, the Living Rite. Use the essence.',17386),
(2,'G2_4_1','Keth',21,'Kill Kabala, Constrictor Queen. Read the book and keep the relic.','book'),
(2,'G2_6','Valley of the Titans',21,'Put the relics from Keth and The Bone Pits on the altar.',22820),
(2,'G2_13','Trial of the Sekhemas',22,'Finish the trial once.',2),
(2,'G2_8 G2_8a G2_town','Deshar',28,'Take the Final Letter from a fallen messenger. Give it to Shambrin in town.','book'),
(2,'G2_9_2','The Spires of Deshar',30,'Touch the Sisters of Garukhan shrine.',49308),
(3,'G3_3','Jungle Ruins',34,'Kill Mighty Silverfist. Read the book.','book'),
(3,'G3_4 G3_town','The Venom Crypts',35,'Bring the Corpse-snake Venom to Servi in town. Drink one:',52660),
(3,'G3_6_1',"Jiquani's Machinarium",37,'Kill Blackjaw, the Remnant. Use the Flame Core.',49123),
(3,'G3_10_Airlock G3_10','The Temple of Chaos',38,'Finish the Trial of Chaos once. Its key drops from Xyclucian in Chimeral Wetlands.',4),
(3,'G3_7','The Azak Bog',40,'Call Servi and kill Ignagduk, the Bog Witch. Use the skull.',14354),
(3,'G3_16','Aggorat',44,'Put a Sacrificial Heart on the altar and use the dagger.','book'),
(4,'G4_5_1','Abandoned Prison',46,'Find the Goddess of Justice shrine. Take one:',64768),
(4,'G4_3_1','Whakapanu Island',46,'Tribal Medicine: hunt the Great White One. Take one:',61963),
(4,'G4_4_1','Eye of Hinekora',46,"Pass the tests and pay your respects at Navali's Rest.",9654),
(4,'G4_4_2','Halls of the Dead',47,"Tawhoa's test. Take one:",30762),(4,'G4_4_2','Halls of the Dead',47,"Tasalio's test. Take one:",61559),(4,'G4_4_2','Halls of the Dead',47,"Ngamahu's test. Take one:",7855),
(4,'G4_2_2',"Journey's End",47,'Kill Omniphobia, Fear Manifest. Read the book.','book'),
(4,'G4_4_3','Trial of the Ancestors',51,'Beat Yama the White.','book'),
(5,'G5_3_1','The Cisterns',55,"Elwynian's quest: clear the Roach Nests, then use the Mysterious Vial.",48343),
(5,'G5_6','The Grand Arena',56,'Beat Thrax, Cyclops of Trarthus.','book'),
(5,'G5_8_2','Blighted Crypt',58,"Finish Elwynian's quest Blighted Revulsion. Use the skull.",55625),
(5,'G5_4','Den of Pleasure',59,'Beat Armando, the Showman.','book'),
(6,'G6_5',"Oriana's Dream",63,'Kill Oriana, the Fractured. Read the book.','book'),
(6,'G6_6_1','Domain of the Beast',64,'Kill The Beast, then talk to Doryani.','book'),
(7,'ExpeditionSubArea_UhtredBoss','Expedition',65,'Uhtred, in an Expedition Logbook.',7753),(7,'ExpeditionSubArea_VoranaBoss','Expedition',65,'Vorana, in an Expedition Logbook.',44745),(7,'ExpeditionSubArea_MedvedBoss','Expedition',65,'Medved, in an Expedition Logbook.',57906))]
BOOKS=2*sum(r.gives=='book' for r in ROWS)
def key(r): return '%s %s'%(r.at.split()[0],r.gives)
def find():
    """The newest Client.txt of the game, wherever Steam or the installer put it."""
    import winreg
    at=[os.environ.get('ProgramFiles(x86)','')+'/Grinding Gear Games/Path of Exile 2']
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as k: steam=winreg.QueryValueEx(k,'SteamPath')[0]
        at+=[x.replace('\\\\','/')+'/steamapps/common/Path of Exile 2' for x in [steam]+re.findall(r'"path"\s+"([^"]+)"',open(steam+'/steamapps/libraryfolders.vdf',encoding='utf8').read())]
    except OSError: pass
    return max((f for f in(x+'/logs/Client.txt' for x in at) if os.path.isfile(f)),key=os.path.getmtime,default=None)
LINE=re.compile(rb'^\S+ \S+ \d+ \w+ \[\w+ Client \d+\] (?:Generating level \d+ area "([^"]+)"|: (\S+) \([^)\r\n]*\) is now level (\d+)|: You have received (\d+) Passive Skill Points?\.)',re.M)
class Log:
    """What the game wrote about you: the area, your level, and where you got passive points. Chat and everything else in there is skipped."""
    def __init__(s,name=None,path=None): s.name,s.path,s.pos=name,path or find(),0; s.area=s.level=s.who=None; s.acts=[]; s.got=[]; s.whole=False
    @property
    def act(s): return max((a for a in s.acts if min(r.level for r in ROWS if r.act==a)<=(s.level or 99)+8),default=None) # the furthest one, also while you are back in an older one. Far above your level it was another character
    @property
    def points(s): return sum(n for _,n in s.got) if s.whole else None # only when the log goes back to the start of this character
    def read(s):
        """True if something changed since the last look."""
        try: size=os.path.getsize(s.path or '')
        except OSError: return False
        if size<s.pos: s.pos=0 # a new file
        if size==s.pos: return False
        with open(s.path,'rb') as f: s.pos=max(s.pos,size-64*2**20); f.seek(s.pos); b=f.read() # ponytail: a log over 64 MB is only read from its end, so quest points stay unknown there
        b=b[:b.rfind(b'\n')+1]; s.pos+=len(b); new=False
        for m in LINE.finditer(b):
            area,name,level,n=m.groups(); new=True
            if area:
                s.area=area.decode(); a=re.match(r'G(\d)_',s.area); s.acts+=[int(a[1])] if a else [7]*s.area.startswith('Map')
            elif name:
                name=name.decode('utf8','replace')
                if s.name and name!=s.name: continue # a build from a link has no name, then it is whoever levelled last
                if name!=s.who: s.who,s.got,s.whole=name,[],False
                s.level=int(level)
                if s.level==2: s.got,s.whole,s.acts=[],True,s.acts[-1:]
            else: s.got.append((s.area,int(n))) # ponytail: points of another character played in between count too, the log does not say whose they are
        return new
def left(have,asc,log,done=()):
    """The rows you do not have yet. have: passives from quests you own, asc: ascendancy points you spent, done: rows you ticked off."""
    out=[]
    for r in ROWS:
        got=[a for a,_ in log.got if a and a.startswith('G%d_'%r.act)]
        if r.gives=='book': ok=len(got)>=sum(x.gives=='book' and x.act==r.act for x in ROWS) or any(a in r.at.split() for a in got) or log.points==BOOKS or not log.whole and r.act<(log.act or 0) # a log that starts later cannot tell, so older books are left out
        else: ok=r.gives in have if r.gives>9 else asc>=r.gives
        if not ok and key(r) not in done: out.append(r)
    return out
def pick(options,dry=False):
    """Best option first, and why. Damage and life decide. If they do not move, mana does when you run short of it, and else the number that grows most."""
    grow=lambda o:sum((o[k][1]/o[k][0]-1)*w for k,w in(('boss',.5),('pack',.5),('life',1)) if o.get(k) and o[k][0]>0); most=lambda o:max((abs(float(re.sub(r'[^\d.-]','',b))/max(abs(float(re.sub(r'[^\d.-]','',a))),1)-1) for _,a,b in o['stats']),default=0)
    o=sorted(options,key=grow,reverse=True)
    if grow(o[0])-grow(o[-1])>.002: return o,''
    if not any(x['stats'] for x in o): return o,None
    if dry: o=sorted(o,key=lambda x:'Mana' in x['text'],reverse=True)
    if dry and 'Mana' in o[0]['text']: return o,'You run short on mana, and none of these adds damage.'
    return sorted(o,key=most,reverse=True),'None of these adds damage. This one moves your numbers most.'
if __name__=='__main__':
    import tempfile
    f=tempfile.mktemp(); t='2026/12/25 15:37:32 1 a [%s Client 1] %s\n'; w=lambda *x:open(f,'ab').write(''.join(t%y for y in x).encode())
    w(('INFO',': Me (Shadow) is now level 2'),('DEBUG','Generating level 15 area "G1_town" with seed 1'),*[('INFO',': You have received 2 Passive Skill Points.')]*2,('INFO',': You have received 2 Weapon Set Passive Skill Points.'),('INFO',': Other (Witch) is now level 90'),('INFO','#You: : You have received 9 Passive Skill Points.'))
    l=Log('Me',f); assert l.read() and not l.read() and (l.points,l.level,l.act,l.area)==(4,2,1,'G1_town'); assert not [r for r in left({},0,l) if r.act==1 and r.gives=='book']
    w(('INFO',': Me (Shadow) is now level 34'),('DEBUG','Generating level 34 area "G3_3" with seed 1'),('INFO',': You have received 2 Passive Skill Points.')); assert l.read() and l.points==6 and l.act==3; n=[r.where for r in left({34570,17386,46213},2,l)]
    assert 'Jungle Ruins' not in n and 'Aggorat' in n and 'Clearfell' not in n and 'Trial of the Sekhemas' not in n and 'The Temple of Chaos' in n; assert len(left({34570},2,l,{'G3_16 book'}))==len(left({34570},2,l))-1; assert BOOKS==24
    w(('DEBUG','Generating level 21 area "G2_6" with seed 1'),('DEBUG','Generating level 65 area "MapX" with seed 1')); l.read(); assert l.act==3 and l.area=='MapX'
    w(('INFO',': Other (Witch) is now level 90')); o=Log(None,f); o.read(); assert (o.who,o.level,o.points)==('Other',90,None)
    l.whole=False; l.got=[]; assert not [r for r in left({},0,l) if r.gives=='book' and r.act<3] and l.points is None
    a=dict(boss=[1,1],life=[1,1],stats=[['Stun threshold','600','700']],text='25% increased Stun Threshold'); b=dict(boss=[1,1],life=[1,1],stats=[['Mana back a second','10','11']],text='25% increased Mana Regeneration Rate'); c=dict(a,life=[1,1.1])
    assert pick([a,b])[0][0] is a and pick([a,b],True)[0][0] is b and pick([b,c],True)[0][0] is c; os.remove(f); print('ok')
