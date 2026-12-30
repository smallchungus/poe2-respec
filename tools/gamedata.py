"""The game's own data as plain text, in gamedata/, and a search over it.
python tools/gamedata.py viper poison        every record that has all of these words. Put words that belong together in quotes
python tools/gamedata.py --in passives shade only in files whose name starts like that. --all prints every record whole, not only the best ones
python tools/gamedata.py --extract [GAME FOLDER]  writes gamedata/ again. Run it after a game patch, git diff then shows what the patch changed. Needs Node and internet, takes about a minute
It only reads the installed game. Not in there, because the game does not ship it: the code that plays a fight out, which runs on the game's servers, and which mods a unique item has (uniques.txt comes from Path of Building)."""
import base64,collections,glob,json,os,re,shutil,struct,subprocess,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=H+'/gamedata'; W=H+'/out/game'; GAME=r'C:\Program Files (x86)\Steam\steamapps\common\Path of Exile 2'
def easy(t): # [Poison|Poisoned] is shown as Poisoned, <rgb(1,2,3)>{text} as text
    t=re.sub(r'\[(?:[^\]|]*\|)?([^\]]*)\]',r'\1',t or ''); t=re.sub(r'<<[^>]*>>|<[^>]*>(?=\{)|<[^> ]*>','',t); return ' '.join(re.sub(r'[{}]','',t).split())
def words_of(q): return [w.lower().replace('_',' ') for w in q]
def search(q,only='',every=False,out=print):
    q=words_of(q); hits=[]
    for f in sorted(glob.glob(D+'/**/*.txt',recursive=True)):
        name=os.path.relpath(f,D).replace('\\','/')[:-4]
        if only and not name.split('/')[-1].lower().startswith(only.lower()): continue
        text=open(f,encoding='utf8').read()
        for r in text.split('\n\n' if '/' not in name else '\n'):
            low=r.lower().replace('_',' ')
            if all(w in low for w in q): head=low.split('\n')[0]; hits.append((2 if '/' in name else name in('stats','monster_skills','mods_monsters'),-sum(2*bool(re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',head)) or w in head for w in q),len(r),name,r.strip()))
    hits.sort(); room=24000
    for i,(_,_,n,name,r) in enumerate(hits): # the best ones whole, the rest by name
        if every or room>0 and n<room: room-=n; out('%s: %s\n'%(name,r))
        elif i<200: out('%s: %s'%(name,r.split('\n')[0][:160]))
    out('%d found'%len(hits)); return hits
class Game:
    def __init__(s,raw): s.T,s.enums,s.texts=raw['tables'],raw['enums'],raw['words']; s.tree=base64.b64decode(raw['tree']); s.memo,s.names,s.scopes={},{},{}; s.stat=[r['Id'] for r in s.rows('Stats')]; s.odd=collections.Counter()
    def rows(s,t):
        if t not in s.memo: c=s.T[t]['cols']; s.memo[t]=[dict(zip(c,r)) for r in s.T[t]['rows']]
        return s.memo[t]
    def name(s,t,i,deep=0): # what a row is called, for a column that points to it
        if t not in s.T: e=s.enums.get(t) or []; return str(e[i]) if 0<=i<len(e) else str(i)
        if (t,i) not in s.names:
            r=s.rows(t)[i] if 0<=i<len(s.T[t]['rows']) else {}; short=lambda x:str(x).split('/')[-1]; a,b=r.get('Id') or r.get('ID') or r.get('Term'),easy(next((r[k] for k in('Name','DisplayedName') if isinstance(r.get(k),str)),''))
            if not isinstance(a,str): a=s.name(s.T[t]['refs'].get('Id'),a,deep+1) if isinstance(a,int) and s.T[t]['refs'].get('Id') else a and str(a)
            if not a and not b and deep<3:
                for k,v in r.items():
                    if isinstance(v,int) and not isinstance(v,bool) and k in s.T[t]['refs']: a=s.name(s.T[t]['refs'][k],v,deep+1); break
                    if isinstance(v,str) and v: a=v; break
            s.names[t,i]=b if t=='BaseItemTypes' and b else '%s (%s)'%(b,short(a)) if a and b and short(a)!=b else b or (short(a) if a and '/' in a else a) or '%s %d'%(t,i)
        return s.names[t,i]
    # --- a stat and its value, in the words the game shows
    def scope(s,path):
        p=path.lower()
        if p not in s.scopes:
            out,above={},[]; t=s.texts.get(p,'')
            for b in re.split(r'\n(?=description|no_description|include)','\n'+t):
                m=re.match(r'include "(.*)"',b.strip())
                if m: above+=s.scope(m[1]); continue
                L=b.split('\n')
                if not L[0].startswith('description') or len(L)<3: continue
                ids=L[1].split()[1:]; forms=[]
                for l in L[3:]:
                    m=re.match(r'\t+(.*?)\s*"(.*)"\s*(.*)$',l)
                    if m: forms.append((m[1].replace('table_only','').split(),m[2],m[3].split(),'table_only' in m[1]))
                for i in ids: out[i]=(ids,forms)
            s.scopes[p]=[out]+above
        return s.scopes[p]
    def words(s,stats,scope): # stats: name -> (least, most)
        done,lines=set(),[]
        for k in stats:
            d=next((x[k] for x in s.scope('data/statdescriptions/'+scope if '/' not in scope else scope) if k in x),None)
            if not d or d[0][0] in done: continue
            done.add(d[0][0]); v=[list(stats.get(i,(0,0))) for i in d[0]]
            if not any(any(x) for x in v): continue
            fit=lambda c,x:c=='#' or (x!=float(c[1:]) if c[0]=='!' else (lambda a,b:(a=='#' or x>=float(a)) and (b=='#' or x<=float(b)))(*(c.split('|') if '|' in c else (c,c))))
            f=next((f for f in sorted(d[1],key=lambda f:f[3]) if 'gem_quality' not in f[0] and all(fit(c,x[1]) for c,x in zip(f[0],v))),None)
            if f: lines.append(easy(s.fill(f[1],v,f[2])).replace('@',': '))
        return lines
    FACTOR={'negate':-1,'negate_and_double':-2,'double':2,'multiply_by_four':4,'multiply_by_ten':10,'times_twenty':20,'multiply_by_one_hundred':100,'per_minute_to_per_second':1/60,'milliseconds_to_seconds':1/1000,'milliseconds_to_seconds_halved':1/2000,'deciseconds_to_seconds':.1,'divide_by_one_hundred_and_negate':-.01,'divide_by_twenty_then_double':.1,
        **{'divide_by_'+k:1/v for k,v in dict(two=2,three=3,four=4,five=5,six=6,ten=10,twelve=12,fifteen=15,twenty=20,fifty=50,one_hundred=100,one_thousand=1000,ten_thousand=10000).items()}}
    def fill(s,text,v,how):
        i=0
        while i<len(how):
            k=how[i]; key=re.sub(r'_\ddp(_if_required)?$','',k); i+=1
            if k=='reminderstring': i+=1; continue
            if k in('canonical_line','canonical_stat'): i+=k=='canonical_stat'; continue
            n=int(how[i])-1 if i<len(how) and how[i].isdigit() else 0; i+=1
            if n>=len(v): continue
            f=s.FACTOR.get(key); g={'add_one':lambda x:x+1,'subtract_one':lambda x:x-1,'plus_two_hundred':lambda x:x+200,'multiplicative_damage_modifier':lambda x:x+100,'one_hundred_divide_by_value':lambda x:100/x if x else 0}.get(k,(lambda x:x*f) if f else None)
            if g: v[n]=sorted(map(g,v[n]))
            else: s.odd[k]+=1
        def put(m): n=int(m[1] or 0); a,b=v[n] if n<len(v) else (0,0); sign='+' if '+' in (m[2] or '') else ''; t=lambda x:(sign if x>=0 else '')+'%g'%round(x,2); return t(a) if a==b else '(%s-%s)'%(t(a),t(b))
        return re.sub(r'\{(\d*)(:[^}]*)?\}',put,text).replace('\\n',' / ')
def tidy(v): return v is not None and v is not False and v!='' and v!=[] and not (isinstance(v,str) and re.search(r'\.(ao|aoc|dds|epk|pet|ogg|act|mat|bk2|ais|geal|ot|tgt|arm|csd|ui|fxgraph)$|^Art/|^Audio/',v))
WROTE=set()
def write(name,blocks): WROTE.add(name); os.makedirs(os.path.dirname(D+'/'+name) or D,exist_ok=True); b=['\n'.join(x if isinstance(x,list) else [x]) for x in blocks]; open(D+'/'+name+'.txt','w',encoding='utf8',newline='\n').write(('\n' if '/' in name else '\n\n').join(b)+'\n'); return len(b)
# Tables that are only looks, sounds, menus or seasons from Path of Exile 1. The ones in DONE are written out in words instead
SKIP=re.compile(r'Audio|Visual|Art$|Art[A-Z]|Icon|Music|Mtx|Microtransaction|Hideout|NPC|Dialogue|Effect(s|Data)?$|EffectPack|Environment|Topolog|ClientStrings|Achievement|Stash|Layout|Tutorial|Video|Animat|Sound|Credits|Cutscene|Gamepad|Haptic|Shop|FlavourText|Footprint|Particle|Pin|Emote|Character(Text|Event|Creation|Variation)|Words|Leaderboard|Timeline|Notification|Decoration|Preview|Mobile|Kiosk|Conquerors|Heist|Delve|Betrayal|Blight|Legion|Synthesis|Bestiary|Harvest|Talisman|Labyrinth|Warband|Beyond|Incubator|Scarab|Archnemesis|Hellscape|Lake|Crucible|WeaponPassive|Ancestral|Necropolis|Settlers|Village|Mercenary|Sentinel|Elder|Primordial|Kirac|Pantheon|Prophec|Affliction|Azmeri|^Item(Vis|ised)|^Buff(Visual)|Doodad|MapFragment|Atlas(?!Mods)|Execute|^World(Map|Screen)|Login|Quick|Filter|Duplicant|Divination|Metamorph|Chanceable|Statistic|Corpse|Terrain|BloodType|Surge|Gibs|Hair|Safehouse|BYO|Backend|BattlePass|BindableVirtual|Award|AlternateCharacter|MiscObject|Projectile(sArt|Variat)|Chest|Currency(Items|Use|Consume)|Commands|Tencent|Language|Platform|Rulesets?$|Script|CharacterStart|^Gold|MonsterHeights|LeagueInfo|MiscBeams|ShapeShiftBone|RaceTimes|^Pet$|ItemExperience|SessionQuest')
DONE='Mods ModType ModFamily PassiveSkills GrantedEffects GrantedEffectsPerLevel GrantedEffectStatSets GrantedEffectStatSetsPerLevel GrantedEffectQualityStats ActiveSkills SkillGems GemEffects SupportGems Stats KeywordPopups GameConstants BaseItemTypes ArmourTypes WeaponTypes ShieldTypes AttributeRequirements ItemInherentSkills MonsterVarieties SoulCoreStats Tags'.split()
def extract(g):
    R,N,S=g.rows,g.name,g.stat; count={}; pick=lambda t,k:{r[k]:r for r in R(t)}; many=lambda t,k:(lambda d:[d[r[k]].append(r) for r in R(t)] and d)(collections.defaultdict(list))
    typ=[x['Id'] for x in R('ActiveSkillType')]; tag=lambda l:', '.join(N('Tags',i) for i in l)
    def expr(l): # the game lists skill types with AND, OR and NOT after them. Types that are left over: any of them
        st=[]
        for t in(typ[i] for i in l):
            if t in('AND','OR') and len(st)>1: b,a=st.pop(),st.pop(); st.append('(%s %s %s)'%(a,t.lower(),b))
            elif t=='NOT' and st: st.append('not '+st.pop())
            else: st.append(t)
        return ' or '.join(st)
    # --- skills
    GE,SETS,GEMS=R('GrantedEffects'),R('GrantedEffectStatSets'),R('SkillGems'); lv,sl=many('GrantedEffectsPerLevel','GrantedEffect'),many('GrantedEffectStatSetsPerLevel','StatSet'); qual=many('GrantedEffectQualityStats','GrantedEffect'); gem={}
    for x in GEMS:
        for e in x['GemEffects']:
            y=R('GemEffects')[e]
            for i in [y['GrantedEffect'],*(y['AdditionalGrantedEffects'] or [])]: gem.setdefault(i,(x,y))
    source=collections.defaultdict(set)
    for r in R('ItemInherentSkills'):
        for x in r['SkillsGranted']:
            for e in GEMS[x]['GemEffects']: source[R('GemEffects')[e]['GrantedEffect']].add(N('BaseItemTypes',r['BaseItemType']))
    for r in R('PassiveSkills'):
        if r['GrantedSkill'] is not None:
            for e in GEMS[r['GrantedSkill']]['GemEffects']: source[R('GemEffects')[e]['GrantedEffect']].add('the passive '+r['Name'])
    def row(vals): return '%g'%vals[0] if len(set(vals))==1 else ' '.join('%g'%v for v in vals)
    def skill(i):
        e=GE[i]; a=R('ActiveSkills')[e['ActiveSkill']] if e['ActiveSkill'] is not None else {}; x,y=gem.get(i,(None,None)); sup=e['IsSupport']; L=sorted(lv[i],key=lambda r:r['Level'])[:40]
        o=['%s %s [%s]'%('SUPPORT' if sup else 'SKILL' if x else 'MONSTER SKILL',easy(a.get('DisplayedName')) or (N('BaseItemTypes',x['BaseItemType']) if x else e['Id']),e['Id'])]
        if x: o.append('  gem: %s, tier %s, from uncut gem level %s, attributes %s'%(N('BaseItemTypes',x['BaseItemType']),x['Tier'],x['CraftingLevel'],' '.join('%s %d%%'%(k[:3],x[k+'RequirementPercent']) for k in('Strength','Dexterity','Intelligence') if x[k+'RequirementPercent']) or 'none')+(', tags '+', '.join(easy(R('GemTags')[t]['Name']) or R('GemTags')[t]['Id'] for t in y['GemTags']) if y['GemTags'] else ''))
        if source[i]: o.append('  comes with: '+', '.join(sorted(source[i])))
        for t in(a.get('Description'),y and y['SupportText']): t and o.append('  '+easy(t))
        if a.get('ActiveSkillTypes'): o.append('  types: '+', '.join(typ[t] for t in a['ActiveSkillTypes']))
        if a.get('WeaponRequirements') is not None: o.append('  weapon: '+N('ActiveSkillWeaponRequirement',a['WeaponRequirements']))
        if sup:
            for k,t in(('AllowedActiveSkillTypes','supports'),('ExcludedActiveSkillTypes','does not support'),('AddedActiveSkillTypes','makes the skill also')): e[k] and o.append('  %s: %s'%(t,expr(e[k])))
        if not sup and e['CastTime']: o.append('  use time: %g s'%(e['CastTime']/1000))
        if e['CooldownNotRecoverDuringActive']: o.append('  cooldown does not recover while it is active')
        many_=len(L)>1 and '  levels: %s to %s'%(L[0]['Level'],L[-1]['Level']); many_ and o.append(many_)
        for k,t,d in(('Cooldown','cooldown (s)',1000),('StoredUses','uses',1),('AttackSpeedMultiplier','attack speed %',1),('AttackTime','attack time (s)',1000),('Reservation','reservation',1),('CostMultiplier','cost %',1)):
            v=[r[k]/d for r in L]
            if any(v) and not(k=='CostMultiplier' and set(v)=={100}): o.append('  %s: %s'%(t,row(v)))
        if e['CostTypes'] and any(r['CostAmounts'] for r in L): 
            for n,c in enumerate(e['CostTypes']): o.append('  cost %s: %s'%(N('CostTypes',c),row([(r['CostAmounts'] or [0]*9)[n] if n<len(r['CostAmounts'] or []) else 0 for r in L])))
        for n,si in enumerate(z for z in[e['StatSet'],*(e['AdditionalStatSets'] or [])] if z is not None):
            c=SETS[si]; P=sorted(sl[si],key=lambda r:r['GemLevel'])[:40]; lab=c['Label'] is not None and easy(R('GrantedEffectLabels')[c['Label']]['Text']); vals=collections.OrderedDict((S[k],[v]) for k,v in zip(c['ConstantStats'],c['ConstantStatsValues']))
            for k in c['ImplicitStats']: vals[S[k]]=[1]
            for j,p in enumerate(P):
                for k,v in[*zip(p.get('FloatStats') or [],p.get('BaseResolvedValues') or []),*zip(p['AdditionalStats'],p['AdditionalStatsValues']),*((k,1) for k in p.get('AdditionalFlags') or [])]: q=vals.setdefault(S[k],[]); q+=[0]*(j-len(q)); q.append(v)
            if n or lab: o.append('  part %d: %s'%(n+1,lab or c['Id']))
            for k,t,d,b in(('BaseMultiplier','damage %',100,100),('AttackCritChance','crit %',100,0),('SpellCritChance','crit %',100,0)):
                v=[p[k]/d for p in P]
                if any(v): o.append('  %s: %s'%(t,row([w+b for w in v])))
            t={k:(v[0],v[min(len(v),20)-1]) for k,v in vals.items()}; o+=['    "%s"'%w for w in g.words({k:tuple(sorted(v)) for k,v in t.items()},a.get('StatDescription') or ('gem_stat_descriptions.csd' if sup else 'skill_stat_descriptions.csd'))]
            o+=['    %s = %s'%(k,row(v) if v!=[1] else 'yes' if any(S[z]==k for z in c['ImplicitStats']) else '1') for k,v in vals.items()]
        for r in qual[i]: o+=['  20%% quality: "%s"'%w for w in g.words({S[k]:(v/50,v/50) for k,v in zip(r['Stats'],r['StatsValuesPermille'])},a.get('StatDescription') or 'gem_stat_descriptions.csd')]+['  each 1%% quality: %s = %g'%(S[k],v/1000) for k,v in zip(r['Stats'],r['StatsValuesPermille'])]
        return o
    every=[(gem.get(i) is not None,e['IsSupport'],i) for i,e in enumerate(GE)]
    count['skills']=write('skills',[skill(i) for p,u,i in every if p and not u]); count['supports']=write('supports',[skill(i) for p,u,i in every if p and u]); count['monster_skills']=write('monster_skills',[skill(i) for p,u,i in every if not p])
    # --- passives and ascendancies
    pas=R('PassiveSkills'); by={r['PassiveSkillGraphId']:r for r in pas}; b=g.tree; at=13; get=lambda f:(struct.unpack_from('<'+f,b,at),globals())[0]; pos=[at]
    def take(f): v=struct.unpack_from('<'+f,b,pos[0]); pos[0]+=struct.calcsize('<'+f); return v[0] if len(v)==1 else v
    start=[take('q') for _ in range(take('i'))]; near=collections.defaultdict(set)
    for _ in range(take('i')):
        take('ffiiB')
        for _ in range(take('i')):
            k=take('iii')[0]; near[k]
            for _ in range(take('i')): z=take('ii')[0]; near[k].add(z); near[z].add(k)
    assert pos[0]<=len(b) and len(near)>3000,'the tree file has another shape now'
    asc=R('Ascendancy'); title=lambda r:easy(r['Name']) or r['Id']
    def passive(r):
        kind='keystone' if r['IsKeystone'] else 'notable' if r['IsNotable'] else 'jewel socket' if r['IsJewelSocket'] else 'ascendancy start' if r['IsAscendancyStartingNode'] else 'choice' if r['IsMultipleChoiceOption'] else 'small'; st={S[k]:(r['Stat%dValue'%(n+1)],)*2 for n,k in enumerate(r['Stats']) if n<7}; k=r['PassiveSkillGraphId']
        o=['PASSIVE %s [%s] %s%s'%(title(r),k,kind,', '+asc[r['Ascendancy']]['Name'] if r['Ascendancy'] is not None else '')]+['  "%s"'%w for w in g.words(st,'passive_skill_stat_descriptions.csd')]+['  %s = %s'%(a,v[0]) for a,v in st.items()]
        if r['GrantedSkill'] is not None: o.append('  "Grants Skill: %s"'%N('SkillGems',r['GrantedSkill']))
        for z in('SkillPointsGranted','WeaponPointsGranted'): r[z] and o.append('  "Grants %d Passive Skill Point%s"%s'%(r[z],'s' if r[z]>1 else '','' if z[0]=='S' else ' for weapon sets'))
        if r['Characters']: o.append('  start of '+', '.join(N('Characters',c) for c in r['Characters']))
        o.append('  next to: '+', '.join('%s [%d]'%(title(by[z]),z) for z in sorted(near[k]) if z in by) if near.get(k) else '  not on the tree itself'); return o
    mine=[r for r in pas if r['SkillType']==0 and (r['Stats'] or r['PassiveSkillGraphId'] in near or r['GrantedSkill'] is not None)]
    count['passives']=write('passives',[passive(r) for r in mine if r['Ascendancy'] is None]); live={i for i,a in enumerate(asc) if a['Name'] and not a['Disabled'] and 'DNT' not in a['Name']}
    count['ascendancies']=write('ascendancies',[passive(r) for r in sorted(mine,key=lambda r:r['Ascendancy'] or 0) if r['Ascendancy'] in live])
    count['classes']=write('classes',[['CLASS %s'%c['Name'],'  life %s, mana %s, strength %s, dexterity %s, intelligence %s'%tuple(c[k] for k in('BaseMaxLife','BaseMaxMana','BaseStrength','BaseDexterity','BaseIntelligence')),'  unarmed: %s to %s damage, one attack every %s ms'%(c['MinDamage'],c['MaxDamage'],c['WeaponSpeed']),'  ascendancies: '+', '.join(a['Name'] for i,a in enumerate(asc) if i in live and n in(a['Character'] if isinstance(a['Character'],list) else [a['Character']])),'  '+easy(c['Description'])] for n,c in enumerate(R('Characters'))])
    # --- items
    cls=R('ItemClasses'); base=R('BaseItemTypes'); arm,wea,shi,req,inh=(pick(t,'BaseItemType') for t in('ArmourTypes','WeaponTypes','ShieldTypes','AttributeRequirements','ItemInherentSkills')); mods=R('Mods')
    def mstats(m): return {S[m['Stat%d'%n]]:tuple(m['Stat%dValue'%n]) for n in range(1,9) if m['Stat%d'%n] is not None}
    def item(i,x):
        o=['ITEM %s [%s] level %s'%(x['Name'],cls[x['ItemClass']]['Name'] or cls[x['ItemClass']]['Id'],x['DropLevel'])]; r=req.get(i); r and any((r['ReqStr'],r['ReqDex'],r['ReqInt'])) and o.append('  needs: str %s dex %s int %s'%(r['ReqStr'],r['ReqDex'],r['ReqInt']))
        if i in arm: o.append('  '+', '.join('%s %s'%(k,arm[i][k]) for k in('Armour','Evasion','EnergyShield','Ward','IncreasedMovementSpeed') if arm[i][k]))
        if i in wea: w=wea[i]; o.append('  damage %s to %s, %.2f attacks a second, crit %g%%, range %s%s'%(w['DamageMin'],w['DamageMax'],1000/(w['Speed'] or 1000),w['CritChance']/100,w['RangeMax'],', reload %g s'%(w['ReloadTime']/1000) if w['ReloadTime'] else ''))
        if i in shi: o.append('  block %s%%'%shi[i]['Block'])
        for m in x['Implicit_Mods']: o+=['  "%s"'%t for t in g.words(mstats(mods[m]),'stat_descriptions.csd')]
        if i in inh: o.append('  Grants Skill: '+', '.join(N('SkillGems',z) for z in inh[i]['SkillsGranted']))
        if x['Tags']: o.append('  tags: '+tag(x['Tags']))
        return o
    dull=re.compile(r'Hidden|Microtransaction|Quest|Hideout|Divination|Heist|Incubator|Gem$|Gems$'); count['items']=write('items',[item(i,x) for i,x in enumerate(base) if x['Name'] and not dull.search(cls[x['ItemClass']]['Id'])])
    fits=collections.defaultdict(set); [fits[x['ModDomain']].add(cls[x['ItemClass']]['Name'] or cls[x['ItemClass']]['Id']) for x in base if x['Name'] and not dull.search(cls[x['ItemClass']]['Id'])]
    def mod(m):
        st=mstats(m); w=['%s %s'%(N('Tags',t),v) for t,v in zip(m['SpawnWeight_Tags'],m['SpawnWeight_Values'])]
        return ['MOD %s%s [%s] level %s, family %s'%(N('ModGenerationType',m['GenerationType']).lower(),' '+easy(m['Name']) if m['Name'] else '',m['Id'],m['Level'],'+'.join(N('ModFamily',f) for f in m['Families']))]+['  "%s"'%t for t in g.words(st,'stat_descriptions.csd' if m['Domain'] in fits else 'monster_stat_descriptions.csd')]+['  %s = %s'%(k,v[0] if v[0]==v[1] else '%s to %s'%v) for k,v in st.items()]+(['  chance by tag, the first that fits counts: '+', '.join(w)] if any(m['SpawnWeight_Values']) else [])
    kinds=lambda d:sorted(fits[d]); parts=collections.defaultdict(list)
    for m in mods:
        if m['Domain'] in fits: parts['mods_items' if N('ModGenerationType',m['GenerationType'])!='UNIQUE' else 'mods_fixed'].append(mod(m)+['  for: '+(', '.join(kinds(m['Domain'])) if len(kinds(m['Domain']))<6 else 'gear')])
        elif mstats(m): parts['mods_monsters'].append(mod(m))
    for k,v in parts.items(): count[k]=write(k,v)
    rune=many('SoulCoreStats','SoulCore'); count['runes']=write('runes',[['RUNE %s level %s'%(N('BaseItemTypes',x['BaseItemType']),x['RequiredLevel'])]+['  in %s: "%s"%s'%(N('SoulCoreStatCategories',r['StatCategory']),' / '.join(g.words({S[k]:(v,v) for k,v in zip(r[a],r[a+'Values'])},'stat_descriptions.csd')),' (bonded)' if a!='Stats' else '') for r in rune[i] for a in('Stats','BondedStats') if r[a]] for i,x in enumerate(R('SoulCores'))])
    U=[]
    for f in sorted(glob.glob(H+'/pob/src/Data/Uniques/*.lua')): U+=['UNIQUE '+u.strip() for u in re.findall(r'\[\[(.*?)\]\]',open(f,encoding='utf8').read(),re.S)]
    if U: count['uniques']=write('uniques',[re.sub(r'\n+','\n  ',u) for u in U])
    # --- monsters, rules, numbers, stats
    boss,seen=collections.defaultdict(list),collections.defaultdict(list)
    for x in R('WorldAreas'):
        for k,d in(('Bosses_MonsterVarietiesKeys',boss),('Monsters_MonsterVarietiesKeys',seen)):
            for m in x[k] or []: d[m].append('%s (%s, level %s)'%(x['Name'],x['Id'],x['AreaLevel']))
    res=R('MonsterResistances')
    def monster(i,m):
        t=R('MonsterTypes')[m['MonsterType']]; o=['MONSTER %s [%s]%s'%(m['Name'] or '-',m['Id'].replace('Metadata/Monsters/',''),' boss' if m['BossHealthBar'] else ''),'  life %s%%, damage %s%%, one attack every %s ms, crit %g%%, armour %s%%, evasion %s%%, energy shield %s%% of life, experience %s%%'%(m['LifeMultiplier'],m['DamageMultiplier'],m['AttackSpeed'],m['AttackCrit']*100,t['Armour'],t['Evasion'],t['EnergyShieldFromLife'],m['ExperienceMultiplier'])]
        for r in(t['MonsterResistances'] if isinstance(t['MonsterResistances'],list) else [t['MonsterResistances']]): r is not None and o.append('  resistances %s: '%res[r]['Id']+', '.join('%s %s'%(k.lower(),' '.join('/'.join(map(str,res[r]['%s%d'%(k,n)])) if isinstance(res[r]['%s%d'%(k,n)],list) else str(res[r]['%s%d'%(k,n)]) for n in range(1,6))) for k in('Fire','Cold','Lightning','Chaos')))
        for k in('Mods','Mods2','Special_Mods','Endgame_Mods'):
            for z in m[k] or []: o+=['  %s"%s"'%('in maps: ' if k=='Endgame_Mods' else '',w) for w in g.words(mstats(mods[z]),'monster_stat_descriptions.csd')] or ['  mod '+mods[z]['Id']]
        if m['GrantedEffects']: o.append('  skills: '+', '.join(GE[z]['Id'] for z in m['GrantedEffects']))
        if m['Tags']: o.append('  tags: '+tag(m['Tags']))
        for d,t in((boss,'boss of'),(seen,'lives in')): d[i] and o.append('  %s: %s'%(t,', '.join(dict.fromkeys(d[i]))))
        return o
    count['monsters']=write('monsters',[monster(i,m) for i,m in enumerate(R('MonsterVarieties'))])
    count['rules']=write('rules',['RULE %s [%s]\n  %s'%(easy(x['Term']),x['Id'],easy(x['Definition'])) for x in R('KeywordPopups') if x['Definition']]); count['numbers']=write('numbers',['NUMBER %s = %g'%(x['Id'],x['Value']/(x['Divisor'] or 1)) for x in R('GameConstants')])
    said=set(); forms={}
    for sc in('stat_descriptions.csd','passive_skill_stat_descriptions.csd','skill_stat_descriptions.csd','gem_stat_descriptions.csd','monster_stat_descriptions.csd'):
        for d in g.scope('data/statdescriptions/'+sc):
            for k,(ids,f) in d.items(): forms.setdefault(k,' | '.join(dict.fromkeys(easy(re.sub(r'\{(\d*)[^}]*\}',lambda m:'#',x[1])) for x in f if not x[3])))
    count['stats']=write('stats',['STAT %s%s'%(k,'\n  "%s"'%forms[k] if forms.get(k) else '') for k in S])
    # --- every other table, one row a line
    n=0
    for t in sorted(g.T):
        if SKIP.search(t) or t in DONE or not g.T[t]['rows']: continue
        ref=g.T[t]['refs']; cell=lambda k,v:' + '.join(cell(k,z) for z in v) if isinstance(v,list) else N(ref[k],v) if k in ref and isinstance(v,int) and not isinstance(v,bool) else 'yes' if v is True else '%g'%v if isinstance(v,float) else easy(str(v)) if isinstance(v,str) else str(v)
        rows=[(N(t,i),' | '.join('%s=%s'%(k,cell(k,v)) for k,v in r.items() if tidy(v) and not(k[0]=='?' and v in(0,-1)) and k not in('Id','HASH16','HASH32'))) for i,r in enumerate(R(t))]
        n+=1; write('tables/'+t,['%s | %s'%x for x in rows if x[1]] or ['(empty)'])
    count['tables']=n
    for f in glob.glob(D+'/**/*.txt',recursive=True): os.path.relpath(f,D).replace('\\','/')[:-4] in WROTE or os.remove(f) # a table the game no longer has
    return count
def load(game=GAME): # the decoded game. It is only read again after a patch
    os.makedirs(W,exist_ok=True); f=W+'/game.json'; index=game+'/Bundles2/_.index.bin'
    if not os.path.exists(f) or os.path.exists(index) and os.path.getmtime(index)>os.path.getmtime(f):
        if not os.path.isdir(W+'/node_modules/pathofexile-dat'): open(W+'/package.json','w').write('{}'); subprocess.run([shutil.which('npm'),'install','--ignore-scripts','--silent','pathofexile-dat@16.1.1'],cwd=W,check=True)
        subprocess.run([shutil.which('node'),H+'/tools/extract.mjs',game,'game.json'],cwd=W,check=True)
    return Game(json.load(open(f,encoding='utf8')))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8'); a=sys.argv[1:]
    if a[:1]==['--extract']: g=load(*a[1:2]); print(', '.join('%d %s'%(v,k) for k,v in extract(g).items())); g.odd and print('Values shown without their rule: '+', '.join(g.odd))
    elif a: every='--all' in a; a=[x for x in a if x!='--all']; only=''; i=a.index('--in') if '--in' in a else -1; (only:=a[i+1],a.__delitem__(slice(i,i+2))) if i>=0 else 0; search(a,only,every)
    else: print(__doc__)
