-- Shared engine for any class: loads a build, finds its damage skills, scores passive changes.
HERE=LIB:gsub('/lib.lua','')
local env=function(k,d) local v=os.getenv(k) if v==nil or v=="" then return d end return v end
-- Every time limit here counts the time this calculator really worked. Next to a game the clock on the wall runs out long before the search is done, and then the answer is worse.
do local ffi=require("ffi") ffi.cdef"int GetProcessTimes(void*,uint64_t*,uint64_t*,uint64_t*,uint64_t*); void* GetCurrentProcess(void);" local t=ffi.new("uint64_t[4]") os.clock=function() ffi.C.GetProcessTimes(ffi.C.GetCurrentProcess(),t,t+1,t+2,t+3) return tonumber(t[2]+t[3])/1e7 end end
function readfile(p) local f=assert(io.open(p,"rb"),p) local t=f:read("*a") f:close() return t end
dofile(HERE.."/rules.lua") dofile(HERE.."/moods.lua") STEALTH,FREEZE,TRAPS,POISON,CLOUDY,PACKS,EMPOWERS,CLONES,MARKS,SWARMS=false,false,false,false,false,false,false,false,false,false
-- Lines that only count at certain moments of a combo. Path of Building does not read them, so hand it the bonus with a condition. ON holds the
-- conditions the combo meets all the time. The ones in CONDS hold for single uses: "a" + 10000 x index switches one on for one calculation.
-- Sees, Weak, Omen, Empowered, Hush, Boost, Primed: they come and go in a fight, see moods.lua
CONDS={"Ambushing","MarkBuff","IceBite","Venom","Whispers","Shade","Rot","Trap1","Lucky","Sees","Weak","Omen","Empowered","Hush","Boost","Primed","OnLeyline","Banner","Infernal","Snipe","Clone","Stale","StaleVenom","Fed","Broken"} IDX={} for i,n in ipairs(CONDS) do IDX[n]=i end ON={} SHARDS=0
-- how many traps went off in the past 8 seconds and how many Poisons you left in the past 4, for passives that count those
local NONE={0,0} TALLY=NONE
function num(x) x=tonumber(x) or 0 if x~=x then return 0 end return math.min(x,1e12) end
local LINES={{"(%d+)%% increased damage with ambushing skills$","Damage","INC","Ambushing"},{"(%d+)%% increased critical hit chance with ambushing skills$","CritChance","INC","Ambushing"},{"(%d+)%% increased critical damage bonus with ambushing skills$","CritMultiplier","INC","Ambushing"},
  {"(%d+)%% increased damage if your hits have extracted impale in the past 8 seconds$","Damage","INC","Extracted"},{"(%d+)%% increased damage if you've inflicted a damaging ailment in the past 8 seconds$","Damage","INC","Ailment"},{"(damage) of ambushing hits with this weapon is lucky$","LuckyHitsChance","BASE","Ambushing",true},
  {"(%d+)%% increased damage with shades$","Damage","INC","Shade"},{"first trap: (%d+)%% increased damage$","Damage","INC","Trap1"},
  {"(%d+)%% increased damage with hits against enemies affected by ailments$","Damage","INC","Ailing",as="%d%% increased Damage with Hits"},
  {"you have (stolen sight) while a blinded enemy is in your presence$","CritChance","INC","Sees",is=RULE.sight,as={"%d%% increased Critical Hit Chance","20%% more Accuracy Rating"}},{"empowered attacks gain (%d+)%% of physical damage as extra fire damage$","PhysicalDamageGainAsFire","BASE","Empowered",as="Attacks Gain %d%% of Physical Damage as Extra Fire Damage"},{"empowered attacks gain (%d+)%% of damage as extra cold damage$","DamageGainAsCold","BASE","Empowered",as="Attacks Gain %d%% of Damage as Extra Cold Damage"},{"(%d+)%% increased physical damage per blinded enemy in your presence$","PhysicalDamage","INC","Sees"},
  -- ponytail: the first hit on a monster of a pack is an Opening Blow, and it takes about two to kill one. A boss loses the 5% of its life that it may miss at once
  {"opening blows deal (%d+)%% increased damage$","Damage","INC","Crowd",as="%d%% increased Damage with Hits",times=.5},{"opening blows have (%d+)%% increased critical damage bonus$","CritMultiplier","INC","Crowd",as="%d%% increased Critical Damage Bonus",times=.5},
  -- what only some runes do. x.count: how many of your pieces are Corrupted, or hold a rune. Poison that works slower deals the same in all
  {"poisons you inflict deal damage (%d+)%% slower$",less="PoisonFaster"},{"gain (%d+)%% of damage as extra damage of a random element per rune socketed in equipped items$",rune="Gain %d%% of Damage as Extra Damage of a random Element"},
  {"(%d+)%% (to chaos resistance) for each corrupted item equipped$",count="corrupted",as="+%d%% %s"},{"(%d+)%% (.+) for each corrupted item equipped$",count="corrupted",as="%d%% %s"},{"(%d+) to armour per (%d+) spirit$",per={"Armour","Spirit"}},
  {"gain maximum energy shield equal to (%d+)%% of total strength requirements of equipped armour items$",count="need",times=.01,as="+%d to maximum Energy Shield"},
  -- ponytail: 5 enemies stand within 3 metres at about half of the hits on a pack, measured with five combos: 44% with the dagger, 96% with Shroud and Cobra Lash. About 4 of them stand within 2 metres
  {"(%d+)%% (%a+ .+) while surrounded$","","","Crowd",as="%d%% %s",times=.5},{"(%d+)%% increased attack speed per enemy within 2 metres$","Speed","INC","Crowd",as="%d%% increased Attack Speed",times=4},
  -- ponytail: you are hidden for about a quarter of the way from pack to pack
  {"(%d+)%% increased movement speed while in stealth$","MovementSpeed","INC","StealthBrokenRecently",as="%d%% increased Movement Speed",times=.25},{"(%d+)%% increased mana regeneration rate while in stealth$","ManaRegen","INC","StealthBrokenRecently",as="%d%% increased Mana Regeneration Rate",times=.25},
  {"(%d+)%% increased movement speed while you have energy shield$","MovementSpeed","INC","Shielded",as="%d%% increased Movement Speed"},
  {"(%d+)%% increased damage with hits against blinded enemies$","Damage","INC","Sees",as="%d%% increased Damage with Hits"},
  {"(%d+)%% increased damage against enemies with fully broken armour$","Damage","INC","Broken",as="%d%% increased Damage"},{"(%d+)%% increased critical damage bonus against enemies with fully broken armour$","CritMultiplier","INC","Broken",as="%d%% increased Critical Damage Bonus"},
  -- ponytail: of the Elemental Ailments only burning, and for the whole fight if the combo burns. A Freeze or Shock is too short or too rare
  {"(%d+)%% increased damage with hits against burning enemies$","Damage","INC","Burning",as="%d%% increased Damage with Hits"},{"(%d+)%% increased damage with hits against enemies affected by elemental ailments$","Damage","INC","Burning",as="%d%% increased Damage with Hits"},{"(%d+)%% increased damage for each type of elemental ailment on enemy$","Damage","INC","Burning",as="%d%% increased Damage"},
  -- an Ambush comes before the enemy is on High Alert
  {"(%d+)%% increased damage against high alert enemies$","Damage","INC","Alert",but="Ambushing"},{"(%d+)%% increased critical damage bonus against high alert enemies$","CritMultiplier","INC","Alert",but="Ambushing"},
  -- ponytail: an enemy spends the last 35% of its life on Low Life, so a third of the bonus all the time
  {"(%d+)%% increased critical hit chance against targets that are on low life$",as="%d%% increased Critical Hit Chance",times=.35},
  -- ponytail: you are on full life for a part of the fight, a guess in rules.lua
  {"(%d+)%% increased attack damage while on full life$",as="%d%% increased Attack Damage",times=RULE.full,no="FullLife"},
  -- ponytail: one Tailwind half of the time, since a hit takes it away
  {"gain (%d+) tailwind when you enter stealth$","Speed","INC","StealthBrokenRecently",as={"%d%% increased Skill Speed","5%% increased Evasion Rating"}},
  {"gain (%d+) killstreak per power of slain enemies$",streak=true},
  {"recover (%d+)%% of maximum mana on kill against enemies affected by necrotic poison$","ManaOnKill","BASE","KillsPoisoned",as="Recover %d%% of maximum Mana on Kill"},{"recover (%d+)%% of maximum life on killing a poisoned enemy$","LifeOnKill","BASE","KillsPoisoned",as="Recover %d%% of maximum Life on Kill"},
  {"(%d+)%% increased attack damage for each different non%-instant spell you've used in the past 8 seconds$","Damage","INC","Cast",each="%d%% increased Attack Damage"},{"(%d+)%% increased spell damage for each different non%-instant attack you've used in the past 8 seconds$","Damage","INC","Stab",each="%d%% increased Spell Damage"},
  -- what some enemies are: as often as bosses are of that kind
  {"(%d+)%% increased damage against demons$",as="%d%% increased Damage",times=RULE.demons},{"(%d+)%% increased damage against undead enemies$",as="%d%% increased Damage",times=RULE.undead},{"(%d+)%% increased duration of ailments on beasts$",as="%d%% increased duration of Ailments on Enemies",times=RULE.beasts},{"(%d+)%% increased immobilisation buildup against constructs$",as="%d%% increased Immobilisation buildup",times=RULE.constructs},
  {"fragment skills deal (%d+)%% increased damage$",as="%d%% increased Damage",type="Fragment"},{"fragment skills have (%d+)%% increased area of effect$",as="%d%% increased Area of Effect",type="Fragment"},{"fragment skills have (%d+)%% increased freeze buildup$",as="%d%% increased Freeze Buildup",type="Fragment"},
  {"(%d+) to maximum runic ward per 5 armour and evasion on equipped body armour",ward={"ArmourOnBody Armour","EvasionOnBody Armour"}},{"(%d+) to maximum runic ward per 5 energy shield on equipped body armour",ward={"EnergyShieldOnBody Armour"}},
  {"fragments have a (%d+)%% chance to detonate a second time$",as="%d%% more Damage",type="Fragment"},{"gain (onslaught) for 8 seconds on killing blow with boosted skills$","Speed","INC","BoostKills",as="You have Onslaught"},
  {"%-(%d+)%% increased spirit reservation efficiency$",as="%d%% reduced Spirit Reservation Efficiency"},
  {"chosen skill has (%d+)%% increased runic ward cost efficiency",as="%d%% increased Runic Ward Cost Efficiency"},
  {"hulking (form)$",as=RULE.hulk},{"(physical damage) from hits also contributes to shock chance$",flag="PhysicalCanShock"},{"boosted skills deal (%d+)%% increased damage$","Damage","INC","Boost"},{"your shades are (spectral)$","PhysicalDamageConvertToChaos","BASE","Shade"},
  -- ponytail: three Adaptations, one of each element
  {"(%d+)%% less damage taken of each elemental damage type per matching adaptation$",as="%d%% less Elemental Damage taken"},
  -- ponytail: half of the hits you take are of a type that also hit you just before
  {"(%d+)%% to maximum resistances of each elemental damage type you have been hit with recently$",as="+%d%% to all Maximum Elemental Resistances",times=.5},
  {"(%d+)%% surpassing chance to pierce a target$",as="%d%% chance to Pierce an Enemy"},{"(%d+)%% chance for projectiles to pierce enemies within 3m distance of you$",as="%d%% chance to Pierce an Enemy",times=.5}, -- ponytail: half of a pack is that close
  {"(%d+)%% increased cast speed for each different spell you've cast in the last eight seconds$","Speed","INC","Cast",each="%d%% increased Cast Speed"},
  {"(%d+)%% increased area of effect for attacks per enemy you've ignited in the past 8 seconds, up to 40%%$","AreaOfEffect","INC","Lit",as="%d%% increased Area of Effect for Attacks",times=10},
  {"enemies ignited by you permanently take 1%% increased fire damage for each second they have ever been ignited by you, up to a maximum of (%d+)%%$","FireDamage","MORE","Burns",as="%d%% more Fire Damage"},
  {"regenerate mana equal to ([%d.]+)%% of maximum life per second$",life="ManaRegen"},{"([%d.]+)%% to all elemental resistances per rune in your equipment$",rune="+%d%% to all Elemental Resistances"}}
local function clean(l) return (l:lower():gsub("%b{}",""):gsub("^%s*%+?","")) end
local function when(c) return {type="Condition",var=c} end
function condline(l) l=clean(l) for _,x in ipairs(LINES) do local v,w=l:match("^"..x[1]) if v then return x,tonumber(v) or x.is or 100,w end end end
-- Defences are for when you do get hit, so there "if you have been Hit Recently" holds. The calculator takes it that you were not, and damage keeps that.
local GUARD={} for n in ("Evasion Armour ArmourAndEvasion EvasionAndEnergyShield ArmourAndEnergyShield Defences EnergyShield DeflectionRating DeflectChance EvadeChance BlockChance DamageTaken DamageTakenWhenHit PhysicalDamageTaken ElementalDamageTaken FireDamageTaken ColdDamageTaken LightningDamageTaken ChaosDamageTaken PhysicalDamageReduction"):gmatch("%a+") do GUARD[n]=true end
-- "on targets that are not Poisoned": the calculator always takes it that they are not. "Stale" is an enemy that is Poisoned already, see stale()
local function hurt(l) for _,m in ipairs(l or {}) do for _,t in ipairs(m) do if t.type=="ActorCondition" and t.actor=="enemy" and t.var=="Poisoned" and t.neg then t.type,t.actor,t.var="Condition",nil,"Stale" end end if GUARD[m.name] then for _,t in ipairs(m) do if t.type=="Condition" and t.var=="BeenHitRecently" then t.var="Hurt" end end end end return l end
do local parse=modLib.parseMod modLib.parseMod=function(l,...) local x,v,w=condline(l) if not x then local y,e=parse(l,...) return hurt(y),e end
    local t={} local function add(text,cond) for _,y in ipairs(parse(text) or {}) do if cond then y[#y+1]=when(cond) end if x.type then y[#y+1]={type="SkillType",skillType=SkillType[x.type]} end if x.no then y[#y+1]={type="Condition",var=x.no,neg=true} end t[#t+1]=y end end
    if x.less then return {modLib.createMod(x.less,"INC",-v,"")} end if x.per then return {modLib.createMod(x.per[1],"BASE",v,"",{type="PerStat",stat=x.per[2],div=tonumber(w)})} end
    if x.count then local n=0 for _,s in pairs(build and build.itemsTab and build.itemsTab.slots or {}) do local i=not s.inactive and build.itemsTab.items[s.selItemId] n=n+(i and (x.count=="corrupted" and (i.corrupted and 1 or 0) or i.base and i.base.armour and num(i.requirements and i.requirements.str) or 0) or 0) end if n==0 then return {} end v=v*n end
    if x.as then for _,text in ipairs(type(x.as)=="table" and x.as or {x.as}) do add(text:format(math.floor(v*(x.times or 1)+.5),w),x[4]) end return t end
    if x.each then for i=1,4 do add(x.each:format(v),x[4]..i) end return t end if x.streak then for _,s in ipairs(RULE.streaks) do add(s[3]:format(s[2]),"Streak"..s[1]) end return t end
    if x.ward then for _,s in ipairs(x.ward) do t[#t+1]=modLib.createMod("Ward","BASE",v,"",{type="PerStat",stat=s,div=5}) end return t end if x.flag then return {modLib.createMod(x.flag,"FLAG",true,"")} end if x.life then return {modLib.createMod(x.life,"BASE",1,"",{type="PercentStat",stat="Life",percent=v})} end if x.rune then local n=0 for _,s in pairs(build and build.itemsTab and build.itemsTab.slots or {}) do local i=not s.inactive and build.itemsTab.items[s.selItemId] n=n+(i and i.runes and #i.runes or 0) end add(x.rune:format(v*n)) return t end
    if x.but then return {modLib.createMod(x[2],x[3],v,"",when(x[4]),{type="Condition",var=x.but,neg=true})} end
    -- the calculator does not know which hand strikes when it asks for luck, so each of two weapons gives half
    if x[5] then return {modLib.createMod(x[2],x[3],v,"",when(x[4])),modLib.createMod(x[2],x[3],-v/2,"",when(x[4]),when("DualWielding"))} end return {modLib.createMod(x[2],x[3],v,"",when(x[4]))} end end
local IN=env("IN"); ISJSON=IN:match("%.json$")~=nil
function out() build.buildFlag=true runCallback("OnFrame") return build.calcsTab.mainOutput end
-- A full refresh takes 100 ms, mostly for windows nobody sees and mana warnings. look() only works out the chosen skill (2 ms), without the texts that explain each number.
-- The calculator reads the build again every time, so fresh() only has to forget old results.
function look() local C=build.calcsTab C.mainEnv=C.calcs.initEnv(build,"MAIN") C.mainEnv.buildBreakdown=false C.calcs.perform(C.mainEnv,true) C.mainOutput=C.mainEnv.player.output return C.mainOutput end
-- Path of Building works out every skill you have for every number, and all of your other weapon set if a skill uses that. few() leaves out the ones that cannot change the chosen skill:
-- not always on, and with nothing that reaches other skills, or with that switched off. Takes half the time. What it cannot tell is how many attributes your gems need
function lasting(g) for _,k in ipairs(g.displaySkillList or {}) do if k.skillTypes[SkillType.Persistent] or k.skillTypes[SkillType.HasReservation] then return true end end end
function apart(g) if not g.displaySkillList or lasting(g) then return false end for _,x in ipairs(g.gemList) do if x.enableGlobal1 or x.enableGlobal2 then for _,e in ipairs(x.gemData and x.gemData.grantedEffectList or {}) do if e.hasGlobalEffect then return false end end end end return true end
local function few(f,...) local main,off=G[build.mainSocketGroup],{} if main and not main.source and not lasting(main) then for _,g in ipairs(G) do if g~=main and g.enabled and apart(g) then off[g]=g.displaySkillList g.enabled=false end end end
  local ok,o=pcall(f,...) for g,l in pairs(off) do g.enabled=true g.displaySkillList=l end if not ok then error(o,0) end return o end
function fresh() wipeGlobalCache() CF=CF or build.calcsTab:GetMiscCalculator() end
-- Throwing a trap makes a Hazard, but Path of Building only marks the throw as one, so "increased Hazard Damage" never reached the blast.
for _,e in pairs(data.skills) do if e.skillTypes and e.skillTypes[SkillType.TriggeredByTrap] then e.skillTypes[SkillType.Hazard]=true end end
-- Overwhelming Presence: the stat has a new name since. ponytail: Path of Building has one threshold for all ailments, so the serpent of Viper's Bite comes a bit sooner too
data.skillStatMap["skill_overwhelming_pressure_aura_enemy_ailment_threshold_+%_final"]=data.skillStatMap["skill_overwhelming_pressure_aura_enemy_ailment_threshold_+%_final"] or {modLib.createMod("EnemyAilmentThreshold","MORE",nil,0,0,{type="GlobalEffect",effectType="AuraDebuff",effectName="Overwhelming Presence"})}
-- Path of Building does not read what these supports take away, only what they cost
for _,s in ipairs{"support_multithrow_damage_+%_final","support_chain_reaction_damage_+%_final"} do data.skillStatMap[s]=data.skillStatMap[s] or {modLib.createMod("Damage","MORE",nil)} end
if ISJSON then loadBuildFromJSON(readfile(IN)) else loadBuildFromXML(readfile(IN),"b") end
-- GEAR: a character that was just imported. The build stays as it is, but wears this
if env("GEAR") then for name,s in pairs(build.itemsTab.slots) do if not name:find("Jewel") then s:SetSelItemId(0) end end for _,x in ipairs(require("dkjson").decode(readfile(env("GEAR"))).equipment) do build.importTab:ImportItem(x) end build.itemsTab:PopulateSlots() end
runCallback("OnFrame")
if __mainObject__.promptMsg then error("Path of Building could not open this build: "..__mainObject__.promptMsg,0) end -- it shows that in a window and goes on, with the build from before
local I=build.configTab.input
if ISJSON then I.enemyLevel=build.characterLevel I.enemyIsBoss="Boss" I.conditionHitRecently=true end
-- Stops "no recent crit" bonuses counting as always on. It asks every skill, since the one that happens to be selected is another one in a saved plan, which then scored 2% less than the plan said
do local L,now=build.skillsTab.socketGroupList,build.mainSocketGroup for i,g in ipairs(L) do if not I.conditionCritRecently and g.enabled~=false and g.displaySkillList and g.displaySkillList[1] then build.mainSocketGroup=i if num(look().CritChance)>=10 then I.conditionCritRecently=true end end end build.mainSocketGroup=now look() end
-- The calculator thinks a hit has as much Physical damage as Fire, Cold and Lightning. This is what bosses really throw, see RULE.throws. Whoever typed the hit of an enemy into the Configuration tab keeps that
do local C=build.configTab local old,calcs=C.BuildModList,build.calcsTab.calcs local function total() local v=0 for _,x in ipairs(RULE.throws) do v=v+num(C.placeholder["enemy"..x[1].."Damage"]) end return v end
  function C:BuildModList(...) old(self,...) local v=self.input.enemyIsBoss=="Boss" and data.monsterDamageTable[self.enemyLevel]*RULE.throw or total() for _,x in ipairs(RULE.throws) do self.placeholder["enemy"..x[1].."Damage"]=v*x[2] end end
  -- One hit is nearly always of one type, so Armour meets all of it and not only the Physical share. And nothing is rounded to whole percents here, or a small piece of armour looks like it does nothing
  function calcs.armourReduction(armour,raw) return calcs.armourReductionF(armour,I.enemyPhysicalDamage and raw or math.max(raw,total())) end
  function calcs.monsterHitChance(evasion,accuracy) return accuracy<0 and 5 or math.max(5,math.min(100,100-95*evasion/(evasion+4*accuracy))) end
  function calcs.deflectChance(rating,accuracy) return rating<1 and 0 or math.min(data.misc.DeflectionChanceCap,150-150*accuracy/(accuracy+.12*rating)) end end
build.configTab:BuildModList()
sp=build.spec G=build.skillsTab.socketGroupList
-- TREE: the build with this tree instead, written like opt.lua writes a plan
if env("TREE") then for sign,id in env("TREE"):gmatch("(%-?)(%d+)") do local n=sp.nodes[tonumber(id)] if n then n.alloc=sign=="" if n.alloc then n.allocMode=0 end sp.allocNodes[n.id]=n.alloc and n or nil end end sp:BuildAllDependsAndPaths() end
-- An attribute passive you have can be changed where it is, in the refund window, with everything behind it in place. lacks() is how many of them you still miss for your gear and gems (o has what you need and what you have)
-- after changing the ones you can spare, and how many each attribute is short. own: what each of your passives gives, if that is not what the build has. ponytail: 5 points each, also when something raises your attributes
ATTR={"Strength","Dexterity","Intelligence"} function lacks(o,own) local miss,spare,to=0,0,{} if not own then own={} for _,n in pairs(sp.allocNodes) do if n.isAttribute then own[n.dn]=(own[n.dn] or 0)+1 end end end
  for _,a in ipairs(ATTR) do local k=a:sub(1,3) local m=num(o["Req"..k])-num(o[k]) if m>0 then to[a]=math.ceil(m/5) miss=miss+to[a] else spare=spare+math.min(own[a] or 0,math.floor(-m/5)) end end return math.max(0,miss-spare),to end
-- the best level you can get a skill gem to now: with your best uncut one, your level and your attributes. "later" leaves out the attributes, since those grow. Attribute passives change as much as it takes to get the gem at all, but only one of them for a higher level
-- Blasphemy holds a Curse, and with each Curse it is another buff. So it goes by both names, like "Blasphemy (Despair)"
CURSES={"Despair","Elemental Weakness","Vulnerability"} function gemname(g) local a,b=g.gemList[1],g.gemList[2] return a and (a.nameSpec=="Blasphemy" and b and "Blasphemy ("..b.nameSpec..")" or a.nameSpec) end
function gemof(n) for id,d in pairs(data.gems) do if d.name==n and d.grantedEffect and not d.grantedEffect.support then return d,id end end end
-- a curse does nothing to enemies above a level that depends on the gem's
function strong(d,lv,L) local x=d.grantedEffect.statSets[1] for i,n in ipairs(x.stats or {}) do if n=="skill_curses_cannot_apply_to_targets_above_level" then local v=x.levels[lv][i] return v==0 or v>=math.min(L,data.misc.MaxEnemyLevel) end end return true end
function gemtop(d,max,L,later) local o,b=build.calcsTab.mainOutput,1 local first=num((d.grantedEffect.levels[math.max(1,num(d.Tier))] or {}).levelRequirement) local function ok(l) local r,over={},false for _,k in ipairs{"Str","Dex","Int"} do local q=calcLib.getGemStatRequirement(l,d["req"..k] or 0,false) r[k],r["Req"..k]=num(o[k]),math.max(q,num(o["Req"..k])) over=over or q>r[k] end if not over then return true end local short,to=lacks(r) local n=0 for _,k in pairs(to) do n=n+k end return short==0 and (n<2 or l<=first) end
  for l=1,math.min(20,math.max(1,max)) do local x=d.grantedEffect.levels[l] if x and num(x.levelRequirement)<=L and (later or ok(num(x.levelRequirement))) then b=l end end return b end
-- PLAIN: the attack that comes with a weapon, as long as you put no support in it. It is there, but you do not use it
PLAIN={} for _,g in ipairs(G) do if g.source=="Default Attack" and #g.gemList==1 then PLAIN[g.gemList[1].nameSpec]=true end end
if env("NEW") or env("SUP") or env("LEVEL") or env("RAISE") or env("ORDER") then dofile(HERE.."/dress.lua") end
-- Your own gems first, and what passives and items bring along after them. Those come and go with every tree that is tried, and a skill is remembered by its place in this list
do local main,t,given=G[build.mainSocketGroup or 0],{},{} for _,g in ipairs(G) do local l=g.source and given or t l[#l+1]=g end for _,g in ipairs(given) do t[#t+1]=g end for i,g in ipairs(t) do G[i]=g if g==main then build.mainSocketGroup=i end end MAIN=build.mainSocketGroup end -- MAIN: the skill the build is saved with. Playing a combo picks others
-- The Grand Heist can give you Maligaro's Perfection, an arm to wear. The tree only has its name, the item has the line. ponytail: its own skill, Maligaro's Extraction, is not in the math
for _,n in pairs(sp.tree.nodes) do for _,o in ipairs(n.options or {}) do if o.name=="Maligaro's Perfection" then o.sd={"Extract an additional Impale on Hit"} end end end for _,n in pairs(sp.nodes) do if n.dn=="Maligaro's Perfection" then n.sd={"Extract an additional Impale on Hit"} end end
-- adds a bonus to a list that belongs to the tree. The next question may be about another build, so again.lua cuts the lists back to how long they were
modLib.added=modLib.added or {} local function give(l,m) modLib.added[l]=modLib.added[l] or #l l:AddMod(m) end
-- It may have the bonus already: Path of Building reads every ascendancy passive you have again when it opens a build, with the lines above added to what it knows
local function has(l,m) for _,x in ipairs(l) do if x.value==m.value and modLib.compareModParams(x,m) then return true end end end
local TOLD={} local function tell(n) if TOLD[n.modList] then return end TOLD[n.modList]=true hurt(n.modList) for _,l in ipairs(n.sd or {}) do if condline(l) then for _,m in ipairs(modLib.parseMod(l)) do m.source="Combo" if not has(n.modList,m) then give(n.modList,m) end end end end end
-- a passive that lets you pick one of several: takes the i-th. Its list of effects is the same one every time, so what this adds to it is only added once
function choose(n,i) sp:SwitchVariantNode(n.id,n.options[i].effectId) tell(sp.nodes[n.id]) end
for _,n in pairs(sp.nodes) do tell(n) end
-- after passives came or went. That makes a new list for every passive with a choice in it, without what tell() added
function rebuild() sp:BuildAllDependsAndPaths() for _,n in pairs(sp.allocNodes) do tell(n) end end
-- the passives of one ascendancy of your class, nearest first, how many points away each is, and the one before it. Also makes that the ascendancy of the build
function ascendancy(id) if id~=sp.curAscendClassId then sp:SelectAscendClass(id) end local c=sp.curClass.classes[id] local root=sp.nodes[c.startNodeId] local d,p,q,h={[root]=0},{},{root},1
  while q[h] do local n=q[h] h=h+1 for _,m in ipairs(n.linked) do if d[m]==nil and m.ascendancyName==c.name then d[m]=d[n]+1 p[m]=n q[#q+1]=m end end end return q,d,p,root end
-- ASCEND: the build with these ascendancy passives instead, written like buffs.lua writes a set: "Name 123:1 456:2", every big passive with the choice in it
if env("ASCEND") then for _,n in pairs(sp.allocNodes) do if n.ascendancyName then n.alloc=false sp.allocNodes[n.id]=nil end end local name=env("ASCEND"):gsub(" %d+:%d+","")
  for id,c in pairs(sp.curClass.classes) do if c.name==name and c.startNodeId then local q,_,p,root=ascendancy(id) local on={[root]=true} for i,o in env("ASCEND"):gmatch(" (%d+):(%d+)") do for _,n in ipairs(q) do if n.id==tonumber(i) then if n.options then choose(n,tonumber(o)) end while n and not on[n] do on[n]=true n=p[n] end break end end end
    for n in pairs(on) do n.alloc=true sp.allocNodes[n.id]=n end out() end end end
do local make=build.calcsTab.GetMiscCalculator build.calcsTab.GetMiscCalculator=function(self) local f,base=make(self)
    return function(ov,...) local c={"Hurt",NOW} if NOW=="Shade" then c[3]="Ambushing" elseif NOW=="Clone" then c[3]="Shade" elseif NOW=="Whispers" or NOW=="Infernal" then c[3]="Empowered" elseif NOW=="StaleVenom" then c[2],c[3]="Stale","Venom" end for k in pairs(ON) do c[#c+1]=k end for i=1,SHARDS do c[#c+1]="Shard"..i end for i=1,TALLY[1] do c[#c+1]="Haz"..i end for i=1,TALLY[2] do c[#c+1]="Pois"..i end if #c>0 then local x={} for k,v in pairs(ov or {}) do x[k]=v end x.conditions=c ov=x end
      local _,fast,skip=... if fast then skip=fast.skipEHP and not fast.whole end if skip then return few(f,ov,...) end return f(ov,...) end,base end end
local AG=not ISJSON and build.mainSocketGroup or nil local AS=AG and G[AG] and G[AG].mainActiveSkill -- the skill the build's author picked
-- Traps can only be thrown with a trap weapon. Path of Building does not know, and would throw them with the other weapon set.
function traps() local has={} for _,s in pairs(build.itemsTab.slots) do local it=s.weaponSet and build.itemsTab.items[s.selItemId] if it and it.type=="Trap" then has[s.weaponSet]=true end end
  for _,g in ipairs(G) do local trap,ok for _,x in ipairs(g.gemList) do if x.gemData and x.gemData.tags and x.gemData.tags.trap then trap=true end end
    for n=1,3 do ok=ok or has[n] and g["set"..n]~=false end if trap and ok then for n=1,3 do if not has[n] then g["set"..n]=false end end end end look() end
traps()
CF=build.calcsTab:GetMiscCalculator()
-- Some skills have separate parts, such as the blast from popping a Freeze. "a" + 100 x part picks one of those.
POP={ConcussiveTrapPlayer={freeze=2,ignite=3}}
EXTRA={FreezingTrapPlayer={part=2,n=6,stat="freezing_trap_number_of_secondary_explosions"},ConductiveRunesPlayer={part=2,n=2}} -- "Creates 6 small explosions". ponytail: a boss stands on 2 of the 10 runes
CLOUD={PestilentVolleyPlayer=3,ReleaseToxinsPlayer=2} -- they leave a gas cloud, and a Detonator skill sets it off. The number is the explosion's part of the skill
FAN={PestilentVolleyPlayer="knives",WhirlingBladesPlayer="whirl",EtherealKnivesPlayer="fan",ShadowExtractionPlayer="spin"} -- several knives of one use, or two turns, hit the same enemy
COPY={ShadowAssaultPlayer="Shade Dash",ShadowExtractionPlayer="Backstab"} -- what the Shade does that they make
TURNS={VipersBitePlayer=true} SPREADS={CobraLashPlayer=true} ORBIT={BladeVortexPlayer=2} -- blades that circle around you. The number is their part of the skill
SNAKE={VipersBitePlayer=2} -- Viper's Bite makes regular Poison Necrotic, and a strong one also calls a serpent. Cobra Lash leaves it as it is and copies it to everyone it hits after that (since patch 1.0.1)
local SPLIT={} function split() for _,l in pairs(SPLIT) do for _,x in ipairs(l) do if x.gem.statSet then x.gem.statSet[x.id]=x.was end end end SPLIT={} for i,g in ipairs(G) do for _,x in ipairs(g.gemList) do for _,ge in ipairs(x.gemData and x.gemData.grantedEffectList or {}) do if POP[ge.id] or EXTRA[ge.id] or CLOUD[ge.id] or SNAKE[ge.id] or ORBIT[ge.id] then SPLIT[i]=SPLIT[i] or {} table.insert(SPLIT[i],{gem=x,id=ge.id,was=x.statSet and x.statSet[ge.id]}) end end end end end split()
-- A combo for a boss and one for packs can be scored side by side. Each has its own enemy, conditions and switched-off buffs. "a" + 1000000 means packs.
SET={} CUR,FOES="boss",{} local SOFT=setmetatable({},{__mode="k"}) local function flags() local t={} for _,g in ipairs(G) do for _,x in ipairs(g.gemList) do t[x]={x.enableGlobal1,x.enableGlobal2} end end return t end
local function setflags(t) for x,f in pairs(t) do x.enableGlobal1=f[1] x.enableGlobal2=f[2] end end
-- The calculator keeps how hard an enemy hits apart from the rest, in one table for all enemies, so that one is put back too
local function copy(t) local c={} for k,v in pairs(t) do c[k]=v end return c end
local function foe(kind) local C=build.configTab local P=C.placeholder if not FOES.boss then FOES.boss={C.input,C.modList,C.enemyModList,copy(P)} end
  if not FOES[kind] then local was=C.input.enemyIsBoss C.input.enemyIsBoss="None" C:BuildModList() FOES[kind]={copy(C.input),C.modList,C.enemyModList,copy(P)} C.input.enemyIsBoss=was end
  C.input,C.modList,C.enemyModList=unpack(FOES[kind],1,3) for k in pairs(P) do P[k]=nil end for k,v in pairs(FOES[kind][4]) do P[k]=v end local L=C.enemyModList if not SOFT[L] then SOFT[L]=true L:AddMod(modLib.createMod("SelfCritChance","BASE",RULE.weaks,"Combo",{type="ActorCondition",actor="enemy",var="Weak"})) end end
local function use(kind) if CUR==kind then return end CUR=kind foe(kind) local s=SET[kind] if s then setflags(s.flags) ON=s.on end end
function pickskill(g,a) if a then use(a>=1e6 and "pack" or "boss") a=a%1e6 end NOW=a and CONDS[math.floor(a/1e4)] a=a and a%1e4 local part=a and math.floor(a/100) or 0 a=a and a%100
  for _,x in ipairs(SPLIT[g] or {}) do x.gem.statSet=x.gem.statSet or {} x.gem.statSet[x.id]=part>0 and part or x.was end
  build.mainSocketGroup=g G[g].mainActiveSkill=a G[g].mainActiveSkillCalcs=a end
-- sustained damage: hits limited by the cooldown of the skill that throws/uses them, plus damage over time
function sustained(o,rate)
  if o.Minion then return num(o.Minion.CombinedDPS) end
  local dot=num(o.TotalDotDPS)
  if rate then return num(o.AverageDamage)*rate+dot end
  return math.max(num(o.TotalDPS)+dot,num(o.WithImpaleDPS))
end
SKILLS={}
-- every skill you have, and the strongest ones. Again after you put on something that brings skills along.
function inventory() local found,all={},{} SKILLS={}
  wipeGlobalCache() look() -- fills in every group's list of skills
  for _,g in ipairs(G) do if g.source and g.enabled~=false and #(g.displaySkillList or {})==0 then out() break end end -- a skill that the weapon of the other set brings along is still empty the first time
  for i,g in ipairs(G) do if g.enabled~=false and g.slotEnabled~=false and g.gemList[1] then
        local n=g.displaySkillList and #g.displaySkillList or 0 local best,thr
    for a=1,n do local s=g.displaySkillList[a] pickskill(i,a) local ok,o=pcall(CF,{},false,nil,true)
      all[#all+1]={g=i,a=a,d=ok and sustained(o) or 0,name=s.activeEffect.grantedEffect.name,given=g.source~=nil}
      if ok then local e=s.activeEffect.grantedEffect
        if num(o.AverageDamage)==0 and num(o.Cooldown)>0 and num(o.Speed)>0 then thr=a end
        local d=sustained(o) if d>0 and (not best or d>best.d) then best={g=i,a=a,d=d,name=e.name} end end end
    if best then if thr and thr~=best.a then pickskill(i,thr) local r=num(CF({},false,nil,true).Speed) pickskill(i,best.a) best.thr=thr best.d=sustained(CF({},false,nil,true),r) end found[#found+1]=best end end end
  table.sort(found,function(x,y) return x.d>y.d end)
  local want=env("SKILL") local seen={} local a
  if AG and G[AG] and not want then pickskill(AG,AS) local o=CF({},false,nil,true) look() local x=G[AG].displaySkillList and G[AG].displaySkillList[AS]
    a={g=AG,a=AS,d=sustained(o),name=x and x.activeEffect.grantedEffect.name or "?",w=1}
    for _,f in ipairs(found) do if f.g==AG and f.a==AS then a=f a.w=1 end end end
  if a and a.d>0 then SKILLS[1]=a else
  if want then for _,f in ipairs(found) do if f.name:lower()==want:lower() and #SKILLS==0 then SKILLS[1]=f f.w=1 end end assert(#SKILLS==1,"skill not found: "..want)
  else for _,f in ipairs(found) do if #SKILLS<3 and not seen[f.name] and f.d>=found[1].d*.2 then seen[f.name]=true SKILLS[#SKILLS+1]=f end end
    local t=0 for _,f in ipairs(SKILLS) do t=t+f.d end for _,f in ipairs(SKILLS) do f.w=f.d/t end end end
  FOUND=found ALL=all
end
inventory()
-- Impale: Path of Building has no PoE 2 version yet, so the combo score adds it from the game's own text.
-- A hit stores a share of its physical damage before armour, times magnitude. An attack that cannot Impale takes one out and adds it to its hit.
local PAT={{"(%d+)%% increased impale magnitude$","mag"},{"^impaling hits with this weapon impale %+(%d+) time","puts"},{"(%d+)%% increased magnitude of impales inflicted with spells$","spell"},{"(%d+)%% surpassing chance to extract an additional impale$","more"},{"(%d+) to maximum darkness$","dark"},{"impales inflicted are (spectral)$","ghost"},{"enemies are intimidated for (%d+) seconds when you immobilise them$","intim"},{"traps have (%d+)%% surpassing chance to rearm$","rearm"},{"hazards have (%d+)%% surpassing chance to rearm$","rearm"},
  {"(%d+)%% increased damage with shades$","shade"},{"(%d+) to shade limit$","shades"},{"(%d+)%% increased shade duration$","shadetime"},{"you can apply %+(%d+) maximum impales on targets$","impales"},{"(%d+)%% increased magnitude of poison you inflict per impale on target$","fester"},
  {"(%d+)%% chance to wither on hit for 4 seconds per necrotic poison on targets$","rotwither"},{"(%d+)%% chance to wither on hit for 4 seconds with ambushing dagger skills$","ambwither"},{"(%d+)%% increased withered magnitude$","withermag"},{"cannot inflict (non%-necrotic poison) on targets already inflicted with non%-necrotic poison$","onepoison"},{"non%-necrotic poison you inflict has (%d+)%% chance to be re%-inflicted as necrotic poison after expiring, with an unscalable duration of 16 seconds$","relapse"},
  {"(%d+)%% increased magnitude of poison you inflict on targets that are not poisoned$","firstrot"},{"(%d+)%% chance to poison on hit against enemies that are not poisoned$","firstrot"},
  {"regenerate (%d+) darkness per second$","darkregen"},{"skills that consume darkness count as consuming (%d+)%% increased amount of darkness$","darkeff"},{"enemies within 2 metres of your shades are (haunted)$","haunted"},
  {"(%d+)%% increased impale magnitude per necrotic poison on target, up to a maximum of 45%%$","perrot"},{"(%d+)%% increased impale magnitude per impale you have extracted in the past 8 seconds, up to 40%%$","perpull"},
  -- the ones that come and go, or that happen when you are hit: see moods.lua
  {"you have (stolen sight) while a blinded enemy is in your presence$","sees"},{"(%d+)%% increased physical damage per blinded enemy in your presence$","sees"},{"(%d+)%% increased damage with hits against blinded enemies$","vsblind"},{"(%d+)%% increased [%a ]+ against enemies with fully broken armour$","vsbroken"},{"(%d+)%% increased effect of fully broken armour$","brokenmag"},
  {"(%d+)%% increased effect of your mark skills$","markmag"},{"mark skills have (%d+)%% increased skill effect duration$","marktime"},{"mark skills have (%d+)%% increased use speed$","markspeed"},{"(%d+)%% increased blind effect$","blindmag"},{"(%d+)%% increased blind duration$","blindtime"},
  {"inflict (%d+) critical weakness on enemies within 3 metres of shades you create$","weakshade"},{"apply (%d+) critical weakness to enemies when consuming a mark on them$","weakmark"},{"(%d+)%% increased magnitude of critical weakness inflicted$","weakmag"},
  {"gain (%d+)%% increased critical hit chance each second, up to 40%%%. this critical hit chance is lost whenever you critically hit$","omen"},{"(%d+)%% increased magnitude of poison you inflict per shade you have$","mercy"},{"1%% increased chaos damage per darkness spent in the last 8 seconds up to (%d+)%%$","hush"},
  {"chaos area damage dealt when extracting impales inflicts (neurotoxin)$","numb"},{"skills detonated by detonators deal (%d+)%% more damage$","blast"},{"(non%-persistent area fire skills) are detonators$","fireboom"},{"ambushing hits inflict corrupted blood equal to (%d+)%% of damage$","blood"},{"ambushing hits with this weapon inflict corrupted blood on%s+hit equal to (%d+)%% of damage dealt$","handblood"},{"gain (%d+) killstreak per power of slain enemies$","streak"},{"empowered attacks deal (%d+)%% increased damage$","emps"},{"empowered attacks gain (%d+)%% of [%a ]*damage as extra %a+ damage$","emps"},
  {"hits with (empowered attacks) impale$","empputs"},{"your (strikes) are vampirically boosted once every 6 seconds$","boost"},{"(strikes) deal splash damage$","splash"},{"projectiles have (%d+)%% additional chance to chain$","chain"},{"dagger skills have (%d+)%% chance to double number of projectiles fired$","double"},
  {"(intimidate) enemies in your presence on kill$","scare"},{"gain (%d+) reaper's touch per power of slain rare or unique enemies$","reap"},{"(%d+)%% of damage from hits is taken from your nearest shade's life before you$","shield"},{"shades have (%d+)%% increased maximum life$","shadelife"},{"(deflect all hits) while in stealth$","deflecthid"},
  {"grants skill: (into the shadows)$","slink"},{"grants skill: (scapegoat)$","goat"},{"grants skill: (leylines)$","ley"},{"hazards gain (%d+)%% critical damage bonus per second while armed, up to 100%%$","primed"},{"withered also causes enemies to deal (%d+)%% reduced damage$","entropy"},{"you recoup (%d+)%% of damage taken by your shades as life$","substitute"},
  {"(freeze you inflict with hazards) can be consumed an additional time$","sapper"},{"(%d+)%% surpassing chance per monster power for freeze you inflict to be consumable %+1 time before being removed$","rhythm"},{"(extract an additional impale) on hit$","extra"},{"enemies blinded by you have (%d+)%% reduced critical hit chance$","dimcrit"},
  {"1%% increased blind effect per darkness spent in the last 8 seconds up to (%d+)%%$","blindmag"}, -- ponytail: all of it, since an Ambush spends that much and Shroud Blinds in the same few seconds
  {"your shades are (spectral)$","spectral"},{"(impales) inflicted with this weapon are electrified$","electric"},{"(%d+)%% increased effect of intimidate$","intimmag"},{"(%d+)%% increased effect of intimidate inflicted by boosted skills$","intimmag"},{"boosted skills have a (%d+)%% chance to intimidate on hit$","boostscare"},{"recover (%d+) mana when you kill an enemy with a critical hit$","critmana"},
  {"(%d+)%% chance for damage of enemies hitting you to be unlucky$","unlucky"},{"(%d+)%% chance to avoid death from hits$","nodeath"},{"(ignites you inflict spread) to other enemies that","spread"},
  {"projectile attacks have a (%d+)%% chance to fire two additional projectiles while moving$","run"},{"projectiles have (%d+)%% chance to fork if you've dealt a melee hit in the past eight seconds$","fork"},{"second trap: (%d+)%% increased immobilisation buildup$","fr2"},
  -- traps that wait until Stealth breaks go off in the order you threw them
  {"(traps triggered by breaking stealth) [%a ]+:$","order"},{"first trap: %+(%d+)%% surpassing chance to rearm$","re1"},{"second trap: %+(%d+)%% surpassing chance to rearm$","re2"},{"third trap: %+(%d+)%% surpassing chance to rearm$","re3"},{"first trap: (%d+)%% increased damage$","dm1"},
  {"first trap: (%d+)%% chance for damage with hits to be lucky$","lk1"},{"second trap: (%d+)%% chance for damage with hits to be lucky$","lk2"},{"third trap: (%d+)%% chance for damage with hits to be lucky$","lk3"},
  {"skills which throw traps have %+(%d+) cooldown uses?$","trapuse"},{"(%d+) to trap limit$","traps"},{"non%-instant skills with cooldowns have %+(%d+) cooldown uses?$","use"},{"(%d+)%% chance per ailment on enemies you kill to gain a cooldown use of your traps$","catalyst"},
  {"(%d+)%% increased cooldown recovery rate$","cdr"},{"(%d+)%% increased cooldown recovery rate for throwing traps$","trapcdr"}} -- these two are for the cooldown of traps, which the calculator does not report
local LINES={} function impline(l) local x=LINES[l] if x==nil then x=false local s=clean(l) for _,p in ipairs(PAT) do local v=s:match("^"..p[1]) if v then x={p[2],tonumber(v) or 1} break end end LINES[l]=x end if x then return x[1],x[2] end end
-- Is this line in the score of the current combo? nil: an ordinary line, ask Path of Building
function counted(l) local x=condline(l) if x then local c=x[4] if x.streak then return true elseif not c then return nil end for _,s in pairs(SET) do if s.on[c] or s.on[c.."1"] then return true end end if c=="Trap1" then return STEALTH and TRAPS end return (c=="Ambushing" or c=="Shade" or c=="Sees") and STEALTH or c=="Shade" and CLONES or false end
  local k=impline(l) if not k or k=="cdr" or k=="trapcdr" or k=="withermag" or k=="firstrot" then return nil end
  local on={emps=EMPOWERS,omen=true,boost=true,slink=true,ley=true,weakshade=STEALTH,weakmag=STEALTH,blindmag=STEALTH,blindtime=STEALTH,hush=STEALTH,blood=STEALTH,handblood=STEALTH,shield=STEALTH,shadelife=STEALTH and impbonus({}).shield~=nil,goat=STEALTH,deflecthid=STEALTH,dimcrit=STEALTH,mercy=STEALTH and POISON,entropy=POISON,substitute=STEALTH and impbonus({}).shield~=nil,
    vsblind=STEALTH,vsbroken=SWARMS,brokenmag=SWARMS,markmag=MARKS,marktime=MARKS,markspeed=MARKS,weakmark=FREEZE,rhythm=FREEZE,sapper=FREEZE and TRAPS,primed=STEALTH and TRAPS,blast=CLOUDY,fireboom=CLOUDY,boostscare=true,unlucky=true,nodeath=true,intimmag=true,critmana=PACKS,run=PACKS,fork=PACKS,spread=PACKS,splash=PACKS,chain=PACKS,double=PACKS,scare=PACKS,reap=PACKS} if on[k]~=nil then return on[k] or false end
  on={onepoison=POISON,relapse=POISON,darkregen=STEALTH,darkeff=STEALTH,rotwither=POISON,ambwither=POISON and STEALTH,haunted=POISON and STEALTH,dark=STEALTH,traps=STEALTH,shades=STEALTH or CLONES,shadetime=(STEALTH or CLONES) and PACKS,intim=FREEZE,rearm=TRAPS,trapuse=PACKS and TRAPS,use=PACKS,catalyst=PACKS and TRAPS} if k=="order" or k:find("^%a%a[123]$") then return STEALTH and TRAPS or false end if on[k]~=nil or k:find"wither$" or k:find"^dark" or k:find"poison$" or k=="relapse" or k=="haunted" or k=="shadetime" or k=="trapuse" or k=="use" or k=="catalyst" then return on[k] or false end return IMPALE or false end
local function impsum(t,lines,sign) for _,l in ipairs(lines or {}) do local k,v=impline(type(l)=="table" and (l.range and itemLib.applyRange(l.line,l.range,l.valueScalar,l.corruptedRange) or l.line or "") or l) if k then t[k]=(t[k] or 0)+sign*v end end return t end
-- The game wraps long lines, and a saved item then has two halves that mean nothing. So those are put back together, before anything is saved. The Corrupted Blood of a Bloodletting Dagger once counted only until then, and every roll after it moved to the next line
local KINDS={"enchantModLines","runeModLines","implicitModLines","explicitModLines"} local function mend(it) if it.whole then return end it.whole=true local was for _,k in ipairs(KINDS) do local L,i=it[k] or {},1 while L[i] do local l=L[i] local one=l.line:gsub("%s*\n%s*"," ") if impline(one) then l.line=one end
  if was and not impline(was.line) and impline(was.line.." "..l.line) then was.line=was.line.." "..l.line table.remove(L,i) else was=l i=i+1 end end end end
for _,it in pairs(build.itemsTab.items) do mend(it) end
local function itemlines(t,item,sign) if item then mend(item) for _,k in ipairs(KINDS) do impsum(t,item[k],sign) end end return t end
-- total bonuses of the kinds in PAT with some passives or one item changed
function impbonus(ov) local t={} for _,n in pairs(sp.allocNodes) do impsum(t,n.sd,1) end for _,s in pairs(build.itemsTab.slots) do if not s.inactive then itemlines(t,build.itemsTab.items[s.selItemId],1) end end
  for n in pairs(ov.addNodes or {}) do impsum(t,n.sd,1) end for n in pairs(ov.removeNodes or {}) do impsum(t,n.sd,-1) end
  if ov.repSlotName then itemlines(t,build.itemsTab.items[build.itemsTab.slots[ov.repSlotName].selItemId],-1) itemlines(t,ov.repItem,1) end
  if t.handblood then local many,has,n={},{},0 for name,s in pairs(build.itemsTab.slots) do local w,it=s.weaponSet,build.itemsTab.items[s.selItemId] if w and it and it.base and it.base.weapon then many[w]=(many[w] or 0)+1 has[w]=has[w] or name==ov.repSlotName or itemlines({},it,1).handblood end end
    for w in pairs(has) do n=n+many[w] end t.blood=(t.blood or 0)+t.handblood/math.max(1,n) end return t end -- each weapon only for its own Hits. ponytail: both Hit equally hard here
-- One loop of a combo: all damage divided by all time. get(g,a,main) returns the calculator's output for one skill.
function one(o) return num(o.Speed)>0 and num(o.TotalDPS)/num(o.Speed) or num(o.AverageDamage) end
-- An enemy burns (or is poisoned) with chance "on", for "dps", until "till". A hit adds the same with chance k. Returns the three again. The strongest one counts.
function kindle(on,dps,till,now,k,d,t) if on<=0 or till<=now then return k,d,now+t end local new=1-(1-on)*(1-k) if new<=0 then return 0,0,till end
  local old,both,first=on*(1-k),on*k,(1-on)*k -- it stays as it was, both burn, or this is the first
  return new,(old*dps+both*math.max(d,dps)+first*d)/new,(old*till+both*(d>=dps*.5 and math.max(till,now+t) or till)+first*(now+t))/new end
-- Bleeding is {chance, damage per second, until}. gush() adds what a hit leaves "late" seconds from now, and returns what that changes before it is there. drip() is its damage in the next dt seconds.
function gush(S,now,k,d,t,late) local old=drip(S,now,late) S[1],S[2],S[3]=kindle(S[1],S[2],S[3],now,k,d,late+t) return old-drip(S,now,late) end
function drip(S,now,dt) return S[1]*S[2]*math.max(0,math.min(dt,S[3]-now)) end
-- The combo as a timeline: every press in the order typed, with its charges, cooldowns, waiting, Stealth and burns. It plays one whole boss fight (RULE.fight), and the damage is the average of that.
-- Every charge is ready when the fight starts, and the combo repeats until it is over. Mana starts full and what you cannot pay for does not count.
-- Stealth: Traps and Marks keep it, any other skill ends it. An Attack that ends it is an Ambush: it spends all Darkness for more damage,
-- and if it is Melee, Shades repeat it. Cooldowns stand still while hidden, but entering gives every Trap one use back.
-- ponytail: a Shade is taken to be in range and alive (6 seconds) when you strike.
-- Poison on one enemy: a list of {how many, damage per second, until, seconds it lasts, "necrotic", "gas" or "own"}. A 30% chance is 0.3 of a Poison.
-- Only the strongest few regular ones count. Necrotic ones have no limit, but gas clouds keep only one on an enemy. "own" is the Necrotic one of Plague Bearer, which does not fill it again.
-- With Lethal Venom the list has one=true, no regular one gets in while another lasts, and re, the chance that one that runs out comes back as a Necrotic one.
-- ponytail: that one is taken to be as strong as before, 30% faster damage included. The game's files only give its 16 seconds
local function stronger(a,b) if a[2]~=b[2] then return a[2]>b[2] end return a[3]>b[3] end
function infect(v,most,k,d,now,dur,kind,had) if k<=1e-9 or d<=0 then return end if kind=="gas" then for i=#v,1,-1 do if v[i][5]=="gas" then table.remove(v,i) end end end
  if v.one and not kind then local had=0 for _,x in ipairs(v) do if not x[5] and x[3]>now then had=had+x[1] end end k=math.min(1,k)*(1-math.min(1,had)) if k<=1e-9 then return end end
  v[#v+1]={k,d,now+dur,dur,kind,had} if kind then return end for i=2,#v do local x,j=v[i],i-1 while j>0 and stronger(x,v[j]) do v[j+1]=v[j] j=j-1 end v[j+1]=x end for i=1,#v do local x=v[i] if x and not x[5] then x[1]=math.min(x[1],most) most=most-x[1] end end for i=#v,1,-1 do if v[i][1]<=1e-9 then table.remove(v,i) end end end
function ill(v,now) if v.sick and now>=v.sick then return 1 end local q=1 for _,x in ipairs(v) do if x[3]>now then q=q*(1-math.min(1,x[1])) end end return 1-q end -- chance that it is Poisoned
function bane(v,now,dt,look) local d,own,back=0,0,{} for i=#v,1,-1 do local x=v[i] local y=x[1]*x[2]*math.max(0,math.min(dt,x[3]-now)) d=d+y if x[5]=="own" then own=own+y end if x[3]<=now+dt then
    if v.re and not x[5] then local y={x[1]*v.re,x[2],x[3]+RULE.relapse,RULE.relapse,"necrotic"} d=d+y[1]*y[2]*(math.min(now+dt,y[3])-math.max(now,x[3])) if y[3]>now+dt then back[#back+1]=y end end
    if not look then table.remove(v,i) end end end if not look then for _,y in ipairs(back) do v[#v+1]=y end end return d,own end -- its damage in the next dt seconds, and how much of that is Plague Bearer's own
-- regular Poison becomes Necrotic with chance k and starts again. Returns the damage still to come from it.
function turn(v,now,k) local sum,t=0,{} for i=#v,1,-1 do local x=v[i] if not x[5] and x[3]>now then t[#t+1]={x[1]*k,x[2],now+x[4],x[4],"necrotic"} sum=sum+x[1]*k*x[2]*x[4] x[1]=x[1]*(1-k) if x[1]<=1e-9 then table.remove(v,i) end end end for _,x in ipairs(t) do v[#v+1]=x end return sum end
-- Withered on one enemy: a list of {how many, until}. wither() adds what h hits leave, wilt() says how much stronger damage over time is in the next dt seconds.
-- ponytail: other "increased damage taken" on the enemy adds up with this in the game, here it multiplies. Only matters with a curse or Intimidate.
-- own: the chance a skill has by itself (Withering Touch), which can be more than 100%.
function wither(w,v,now,h,B,amb,own) if own and own>0 then w[#w+1]={h*own,now+4} end if not B.rotwither and not B.ambwither then return end local k=amb and B.ambwither or 0 for _,x in ipairs(v) do if x[5] and x[3]>now then k=k+x[1]*(B.rotwither or 0) end end if k>0 then w[#w+1]={h*math.min(1,k/100),now+4} end end
function wilt(w,now,dt,B) if #w==0 or dt<=0 then return 1 end local n,one,had=0,RULE.wither*(1+(B.withermag or 0)/100),PRESENCE or 0 for i=#w,1,-1 do n=n+w[i][1]*math.max(0,math.min(dt,w[i][2]-now))/dt if w[i][2]<=now then table.remove(w,i) end end return 1+math.min(RULE.withers-had,n)*one/(1+had*one) end
-- Eclipse needs Glory from a whole fight's worth of Darkness, so it only counts with SHOT, once.
-- With SHOT set, a combo is scored by what it does once, from a full start, within that many seconds: burst instead of damage per second.
SHOT=tonumber(env("SHOT"))
-- Impales wait on the enemy, at most 20, and an Attack that takes one out adds its stored damage to the hit. Poison is a share of the hit, so it grows with it.
-- How likely the boss is still alive after t seconds, and how many of those seconds count
function still(t) if SHOT then return 1 end return math.max(0,math.min(1,.5+(1-t/RULE.fight)/2/RULE.fade)) end
function span(t) local a,e=RULE.fight*(1-RULE.fade),RULE.fight*(1+RULE.fade) if SHOT or t<=a then return t end t=math.min(t,e) return t-(t-a)^2/2/(e-a) end
-- Wounds from Impales taken out of a Poisoned enemy, a list of {when, how many}. How many it has now, after n more.
function fester(L,now,n) if n and n>0 then L[#L+1]={now,n} end local sum=0 for i=#L,1,-1 do if now-L[i][1]>=RULE.woundtime then table.remove(L,i) else sum=sum+L[i][2] end end return math.min(RULE.wounds,sum) end
local function walk(s,B,slip,pace) local pow,gas,gone=0,0,0 s.booms=0 local P,c,now,til,on,hid,slunk,dark,lit,hidden=s.parts,{},0,-1,0,false,false,0,0,0 local cap=RULE.darkmax+(B.dark or 0) if B.darkregen and not B.slowdark then dark=cap end local tox=s.tox and s.tox.x local tc,tg=1e9,-1 s.toxes=0 local beam,bc=s.beam and s.beam.x,1e9 local H=mood(true,0) local E,late=RULE.fight*(1+RULE.fade),0 -- late: how long until this press does something
  local banner,swarm=s.banner,s.swarm local glory,gloried,flag=banner and banner.need*RULE.glory or 0,-9,-1 -- how full the Banner is, when it last got something, until when it stands
  local planned,placed,scraps=-1,0,0 -- Contingency Plan runs until then, Traps that wait in Stealth, Ordnance from Scrap Collector
  local deep=RULE.darkness*(1+(B.darkeff or 0)/100) -- what one Darkness adds to an Ambush
  local v,emp,nova,near,wave,waves,A,Z,W={},{0,0},nil,0,nil,0,{0,0},{0,0},{got=0,pop=0,imp=0,venom=0,sick=0,haz=0,rotten=0,numbs=0,blind=0,made=0,icy=0,wound=0,bear=0} local gore,sore,due={0,0,-1},{},{} local pulls,nth,full={},0,RULE.impales+(B.impales or 0) -- A: Impales on the enemy and what one stores, Z: Spectral ones
  local past={} for i,p in ipairs(P) do past[i]={} p.amb,p.ambx,p.pops,p.got,p.sum,p.snakes,p.novad,p.step=0,0,0,0,0,0,0,0 p.max=(p.uses+(p.trap and B.trapuse or 0)+(B.use or 0))*p.twice c[i]=p.cool>0 and p.max or 1 end local eclipse=-1
  local wet={} -- Withered on the enemy
  local bear,stored=s.bear,s.bear and s.bear.most*RULE.glory or 0 -- what Plague Bearer has saved up. ponytail: at the start as full as a Banner, since the same packs fill both
  local land,boils,before=nil,0,0 -- before: the last skill you pressed
  local function flow(dt) local g=dt>0 and (span(now+dt)-span(now))/dt or 0 local more=wilt(wet,now,dt,B) W.rotten=W.rotten+(more-1)/RULE.wither*dt*g more=more*shocked(H,now,dt) lit=lit+(on*pow*math.max(0,math.min(now+dt,til)-now)+drip(gore,now,dt))*more*g if hid then hidden=hidden+dt*g end local hurts=fester(sore,now+dt/2)*RULE.wound W.wound=W.wound+hurts*dt*g local d,own=bane(v,now,dt) own=d>0 and own/d or 0 d=d*more*numbed(H,B,now,dt)*(1+hurts) if bear then stored=math.min(bear.most,stored+bear.part*d*(1-own)) end W.venom=W.venom+d*g dark=math.min(cap,dark+(B.darkregen or 0)*dt) now=now+dt if til<=now then on=0 pow=0 end
    if not hid then tc=tc+dt bc=bc+dt for i,p in ipairs(P) do if p.cool>0 then c[i]=math.min(p.max,c[i]+dt/p.cool) end end end end
  local function go(till) while not SHOT and till-now>1 and till>RULE.fight*(1-RULE.fade) do flow(1) end flow(math.max(0,till-now)) end -- in steps while the fight may end, since what counts then changes
  -- time passes, and what is due happens on the way: {when, what, also while you are hidden}. A Trap waits until you are not
  local function pass(dt) local till=now+dt while due[1] do local k for i,x in ipairs(due) do if (not hid or x[3]) and x[1]<=till and (not k or x[1]<due[k][1]) then k=i end end if not k then break end local x=table.remove(due,k) go(x[1]) x[2]() end go(till) end
  v.one,v.re,v.sick=B.onepoison,B.relapse and B.relapse/100,swarm and 1 or nil
  -- with its Armour Fully Broken, an enemy takes more Physical damage from hits. The swarms need a while for that, and do it again when it is back
  local function cracked(x) if not swarm or now%(swarm.at+RULE.brokentime)<swarm.at then return 1 end return x end
  local hot=-1 -- S[3]: which part of these Impales is Electrified
  local function light(q,n,g) if q and n*q[1]*q[2]>0 then local S={on,pow,til} lit=lit+g*gush(S,now,math.min(1,n)*q[1],q[2],q[3],late) on,pow,til=S[1],S[2],S[3] end end
  local function put(S,n,x,e) if n>0 then S[3]=((S[3] or 0)*S[1]+(e or 0)*n)/(S[1]+n) if now<H.gloom then dark=math.min(cap,dark+n) end S[2]=(S[1]*S[2]+n*x)/(S[1]+n) S[1]=math.min(full,S[1]+n) end end
  -- You enter Stealth, with skill p or because you were hit. ponytail: Shroud again while hidden only leaves another Shade, no use and no Darkness, since the text does not say
  local function hide(p) local first=not hid hid,slunk=true,not p if first then nth,placed=0,0 for k,q in ipairs(P) do if q.trap then c[k]=math.min(q.max,c[k]+1) end end end if p then conjure(H,B,now) if p.blinds then dazzle(H,B,now) end if first then dark=math.min(cap,dark+p.dark) end end end
  -- Shock is damage the enemy takes: it makes hits and Poison stronger, but not the Poison and Impales a hit leaves
  -- h hits land, each "up" times as strong as the calculator says, "k" of that because of bonuses that come and go. x holds the Poison of these hits. imp: they leave Impales, so they take none out.
  -- ponytail: a Shade stands next to the boss for as long as it lasts
  function land(p,x,h,up,k,amb,imp) local g=still(now+late) wither(wet,v,now,h,B,amb,p.wilts*(x.sour or 0)*up) local shade=(B.haunted or B.mercy) and ghosts(H,now) or 0 local rot=(1+(p.rot or 0)*((B.fester or 0)*(A[1]+Z[1])+(B.mercy or 0)*shade))*(B.haunted and shade>0 and 1+RULE.haunted or 1) local n=imp and 0 or h*(x.takes>0 and x.takes+(B.more or 0)/100+(B.extra or 0) or 0) local a=math.min(Z[1],n) local b=math.min(A[1],n-a) local extra=0
    if a+b>0 then local q=ill(v,now) extra=(a*Z[2]+b*A[2])/h Z[1],A[1]=Z[1]-a,A[1]-b pulls[#pulls+1]={now,a+b} p.got=p.got+(a+b)*g W.got=W.got+(a+b)*g W.pop=W.pop+(a+b)*q*g fester(sore,now,(a+b)*q) W.imp=W.imp+g*(a*Z[2]*(1+RULE.spectral)*(B.numb and now<H.numb and 1+RULE.numbed or 1)+b*A[2]*(1+q*RULE.burst+(A[3] or 0)*RULE.electric))*x.keep*cracked(snapped(B)/x.keep)*(amb and 1+(B.blood or 0)/100 or 1)*shocked(H,now)
      if B.numb then sting(H,Z[2]*RULE.spectral*x.keep,a,s.tough,now) end end
    if x.turns then local d=turn(v,now,math.min(1,h)) if p.snake and d>=p.lure*s.tough then p.snakes=p.snakes+g p.novad=p.novad+p.snake.d*k*shocked(H,now)*g land(p,p.snake,p.snake.h,k,k) end end
    if x.vk>0 then W.sick=W.sick+x.vk*h*g if late>0 then W.venom=W.venom-late*g*(1-ill(v,now))*math.min(1,h)*x.vk*x.vd*up*rot*(1+fester(sore,now)*RULE.wound) end for i=1,math.ceil(h-1e-9) do infect(v,s.most,x.vk*math.min(1,h-i+1),x.vd*(up+extra/x.pre)*rot*(p.stale and p.stale~=1 and 1-ill(v,now+late)*(1-p.stale) or 1),now+late,x.vt,x.kind) end end
    if x.bk>0 and h>0 then local n=math.floor(h) lit=lit+g*gush(gore,now,1-(1-x.bk)^n*(1-x.bk*(h-n)),x.bd*(up+extra/x.raw),x.bt,late) end end
  -- Traps wait while you are hidden. If Detonate is what ends that, all of them count as Ambushing and get the bonus of your Darkness
  local function sprung(at) for k=1,#s.seq-1 do local q=P[s.seq[(at+k-1)%#s.seq+1]] if q and not (q.calm or q.quiet or q.stealth) then return q.deto end end end
  local laps,rounds,threw=0,0 while rounds==0 or not SHOT and now<E and rounds<500 do rounds=rounds+1 for at,i in ipairs(s.seq) do if not SHOT and now>=E then break end local was=still(now) if i<0 then pass(-i) else local p,skip=P[i],false
      if banner and glory>=banner.need and now>=flag and not hid then pass(banner.t) glory,flag=0,now+banner.lasts end
      if bear and stored>=bear.most-1e-9 and not hid then stored=0 pass(bear.t*pace) W.bear=W.bear+bear.d*shocked(H,now)*still(now) infect(v,s.most,bear.vk,bear.vd,now,bear.vt,"own") end local up2,quick=1,1 if now<flag then up2,quick=p.band or 1,p.bant or 1 end
      if struck(H,B,now,hid) then hide() end -- hidden because you were hit: you need no Shroud, and what is not ready then would never be
      if hid and slunk then if p.stealth then skip=true pass(.1) elseif p.cool>0 and c[i]<1-1e-9 then hid,H.broke=false,now end end
      if p.night and not (p.demons and dread(H,now)>=RULE.dread) then skip=true pass(.01) end
      if not skip then if p.cool>0 then local need=1 if p.stealth and not hid then for k=at+1,#s.seq do local q=P[s.seq[k]] if q and q.stealth then need=need+1 elseif q and not q.calm and not q.quiet then break end end end
        -- cooldowns stand still while hidden, so what is missing then never comes back
        if p.trap and scraps>=1 and c[i]<need-1e-9 then scraps=scraps-1 c[i]=c[i]+1 end
        if c[i]<need-1e-9 then if not p.choice and (need>p.max or hid) then return 1e6,0,0,W end local rest=(need-c[i])*p.cool if p.choice then skip=true elseif not SHOT and now+rest>=E then pass(E-now) skip=true else pass(rest) end end if not skip then c[i]=c[i]-1 end end end
      if p.darts then skip=not threw else threw=p.trap and not skip end if not skip then
      if p.eclipse and SHOT then eclipse,dark=now+p.t+RULE.eclipse,cap end local dim=now+p.t/p.n<=eclipse -- during Eclipse every attack counts as used from Stealth, and keeps Darkness
      local up,hits,quiet,amb=1,p.h,(hid or dim) and p.quiet,false local out=(hid or dim) and not (p.stealth or p.calm or p.quiet) if out then hid=false end
      if past[i].rest and past[i].rest>now then pass(math.min(past[i].rest-now,SHOT and 99 or math.max(0,E-now))) end pass(p.t/p.n*pace*quick*brisk(p,past[i],now)*rush(p,out and not slip,before==i)) local own=not out and p.torture and dark>=p.torture-1e-9 local much=own and p.torture or dark -- own: Dark Torture spends Darkness, and it counts as an attack out of Stealth -- Stealth ends when you start the skill
      late=p.delay local g,many=still(now+late),1 -- many: how many Traps this throw brings
      -- Viper Strike out of Stealth: the next melee attacks are Empowered and also set off a Virulent Burst
      local final,m if p.copy then final,m=combo(p,(out or own) and not slip,before==i) hits=hits*m end if p.blade and before~=i then pass(p.blade.start*quick) end before=i
      local ring=near>0 and p.melee and p.attack local k,strong=1,ring if p.h>0 then k,strong=lift(H,B,p.win,now,hits,ring or waves>0 and p.melee and p.attack) end local big=1 for q=1,2 do local r=p.empr and p.empr[q] if r and emp[q]>0 then strong=true big=big*(1+(r-1)*math.min(1,emp[q])) emp[q]=math.max(0,emp[q]-1) end end k=k*up2 up=k*big
      if p.stealth then hide(p) elseif out and slip and not dim then out,dark,H.broke=false,0,now -- the opener did not come off: a normal hit
      elseif out or own then if out then H.broke=now end if p.deto then spend(H,dark,now) dark=0 end if p.attack and not p.later then local x=(1+much*deep*p.dull)*(1+(p.melee and ghosts(H,now)*RULE.echo*p.shader or 0)) up,amb=up*(p.ambr or 1)*x,true p.amb=p.amb+g p.ambx=p.ambx+x*g if p.less~=1 then hits=hits*2 up=up*p.less/2 end if not dim then spend(H,much,now) dark=dark-much end end end
      if p.demons then p.sum=p.sum+1 local n,y=unleash(H,B,p,now),p.whip for j=1,math.floor(y.lasts/y.every) do due[#due+1]={now+j*y.every,function() local k=fed(H,y,now) land(p,y,y.h*n*RULE.prowl,k,k) p.novad=p.novad+n*RULE.prowl*y.d*k*shocked(H,now)*still(now) end,true} end end
      if p.empby==3 then waves,wave=p.emp,p.wave elseif p.emp then emp[p.empby]=p.emp end if p.scare then H.cow,H.cowed=now+p.scare,RULE.intimidate*(1+(B.intimmag or 0)/100) end if p.snipe then H.snipe=1 end if p.plan then planned=now+p.planfor end if p.totem then H.totem,H.pulse=now+p.lasts,p.pulse/(1+(p.cdinc+(B.cdr or 0))/100) end
      -- Release Toxins, a skill some Trap weapons come with: a gas cloud just before a Trap goes off, so a Fire Trap sets off its own
      if tox and p.trap and tc>=tox.cool-1e-9 then tc=0 tg=now+tox.time infect(v,s.most,tox.vk,tox.vd*(1-ill(v,now)*(1-tox.stale)),now,tox.vt,"gas") end if tox and p.boom and now<=tg then s.toxes=s.toxes+g light(tox.spark,1,g) tg=-1 end
      -- Conduit, another one of those: a beam of Lightning when a Trap goes off
      if beam and p.trap and bc>=beam.cool-1e-9 then bc=0 land(p,beam,beam.h,1,1) p.novad=p.novad+beam.d*shocked(H,now)*g jolt(H,beam.zap,beam.zapd,1,now) end
      local held=(p.trap or p.darts) and pulses(H,now) or 0
      -- p.multi: how many Traps one throw brings. In Stealth they pile up, up to your Trap Limit. far: how many of them reach the boss, as a share of p.multi
      local far=1
      if p.trap then local m=p.multi+(now<planned and p.extratraps or 0) if hid then local room=RULE.traps+(B.traps or 0)+(now<planned and 4 or 0)-placed m=math.max(0,math.min(m,room)) placed=placed+m end many=m>0 and 1+(m-1)*RULE.arc or 0 far=many/p.multi W.haz=W.haz+p.again*(1+held)*m*g scraps=math.min(3,scraps+(s.scrap or 0)*p.again*m)
        if hid then local sum=0 for j=1,m do local w=j==1 and 1 or RULE.arc nth=nth+1 if nth==2 then W.icy=W.icy+w*p.chill/p.multi*(B.fr2 or 0)/100*g end sum=sum+w*(1+(B["re"..nth] or 0)/100/p.again)*(nth==1 and p.first or 1)*(1+(B["lk"..nth] or 0)/100*(p.luck-1))*(1+p.chainup*(nth-1)) end hits=hits/p.multi*sum up=up*(1+(p.win.primed or 0)) else hits=hits*far end W.icy=W.icy+p.chill*(far-1)*g end if held>0 then hits=hits*(1+held*(p.trap and RULE.held or 1)) end
      local spring=1 if p.trap and hid and s.deto and not slip and sprung(at) then spring,amb=(p.ambr or 1)*(1+dark*deep),true end
      -- a Trap that goes off again does so RULE.rearm seconds later, which may be after the fight. re: how much of all it does comes from that
      local re=p.trap and not SHOT and 1-1/p.again or 0
      if p.blade then hits=math.min(hits,A[1]+Z[1]) end -- it only hits who has an Impale
      p.sum=p.sum+(quiet and 0 or (g*(1-re)*spring+(re>0 and re*still(now+late+RULE.rearm) or 0))*up*hits/math.max(p.h,1e-9)*(amb and 1+(B.blood or 0)/100 or 1)*shocked(H,now)*cracked(p.brk)) if banner and p.attack and hits>0 and now>=gloried+RULE.glorytime-1e-9 then glory,gloried=math.min(banner.need,glory+banner.gain),now end
      if quiet and p.puts>0 then put(Z,p.h/p.fan*RULE.fanhidden*p.put,p.store/p.more*swell(p,B,v,now,pulls)) elseif p.h>0 then local was,ghost,sick=A[1]+Z[1],Z[1],p.blade and ill(v,now) local imp=strong and B.empputs and p.attack and p.takes>0 land(p,p,hits*(1-re),up*spring,k,amb,imp) if p.elec then A[3]=1-(1-(A[3] or 0))*math.max(0,1-hits) end
        if p.blade then local b=p.blade p.novad=p.novad+b.arms*RULE.turns*p.t/p.n*b.d*shocked(H,now)*g local n,x=forge(b,hits,was-A[1]-Z[1],ghost-Z[1]+(was-ghost-A[1])*(A[3] or 0),sick) for j=1,n>0 and b.last or 0 do due[#due+1]={now+j/RULE.turns,function() land(p,x,n,1,1) p.novad=p.novad+n*x.d*shocked(H,now)*still(now) end,true} end end
        local to,e,n,x=B.ghost and Z or A,B.electric and not p.trap and 1 or 0,(imp and p.h or p.h*p.put)*far,imp and p.estore*up or p.store*swell(p,B,v,now,pulls) if p.delay>0 then due[#due+1]={now+p.delay,function() put(to,n*(1-re),x,e) end} else put(to,n,x,e) end -- the Impales of a Trap are there when it goes off, not when you throw it
        if re>0 then due[#due+1]={now+p.delay+RULE.rearm,function() land(p,p,hits*re,up,k) put(to,n*re,x) if p.fire*p.ign>0 and not p.pop then on,pow,til=kindle(on,pow,til,now,math.min(1,p.again-1)*(1-(1-p.fire)^many),p.ign*up,p.burn) end end} end
        if p.finds and hits>0 and not W.found then W.found=0 weaken(H,p.finds,now) end if waves>0 and p.melee and p.attack then waves=waves-1 land(p,wave,wave.h,k,k) p.novad=p.novad+wave.d*k*shocked(H,now)*g end
        if p.lava and hits>0 and now>=hot and til>now then hot=now+p.lava.cool local n=on*math.min(1,hits) land(p,p.lava,p.lava.h*n,k,k) p.novad=p.novad+p.lava.d*n*k*shocked(H,now)*g end
        if ring then near=near-1 land(p,nova,nova.h,k,k) p.novad=p.novad+nova.d*k*shocked(H,now)*g end if (out or own) and p.burst then nova,near=p.burst,p.novas end end
      -- a Shade that acts by itself, and the others with it
      if final then local n=copies(H,B,p,H,now) if n>0 then for _=1,n do land(p,p.copy,p.copy.h,k,k) end p.novad=p.novad+n*p.copy.d*k*shocked(H,now)*g end end
      if p.h>0 then jolt(H,p.zap,p.zapd,hits,now) end if p.engulf and p.h>0 then if p.delay>0 then due[#due+1]={now+p.delay,function() engulf(H,H,now) end} else engulf(H,H,now) end end if p.boil then boils=boils+1 local mine,q=boils,p.boil for j=1,math.floor(RULE.ventfor/RULE.vent+.5) do due[#due+1]={now+j*RULE.vent,function() if mine==boils then land(p,q,q.h*(s.paid or 1),1,1) p.novad=p.novad+q.d*shocked(H,now)*still(now) end end,true} end end -- a volcano throws Ice Fragments for a while, the last one you made
      if p.cloud then gas,gone=RULE.clouds*ill(v,now),now+RULE.cloudtime local x for _,y in ipairs(v) do if not x or y[2]>x[2] then x=y end end if x then local old=0 for _,y in ipairs(v) do if y[5]=="gas" and y[3]>now then old=y[1] end end W.venom=W.venom-late*g*math.max(0,gas-old)*x[2] infect(v,s.most,gas,x[2],now,x[4],"gas") end elseif p.boom and gas>0 then if now<gone then s.booms=s.booms+gas*g light(s.spark,gas,g) end gas=0 end
      -- the strongest Ignite lasts until it runs out or is popped, and the pop can light the enemy again. "on" is the chance that it burns, "pow" how strong.
      local burst=p.pop and p.pop.ignite and til>now if burst or p.fire*p.ign>0 then if til<=now then on=0 end local old=on*pow*math.min(late,math.max(0,til-now)) -- a Trap lights or pops when it lands. Until then the last burn goes on
        if burst then p.pops=p.pops+on*g on=on*p.refire pow=p.reign til=now+late+p.burn2 else on,pow,til=kindle(on,pow,til,now,1-(1-p.fire)^many,p.ign*up,late+p.burn+(held>0 and H.totem-now or 0)) end lit=lit+(old-on*pow*math.min(late,math.max(0,til-now)))*g end late=0 end end laps=laps+(was+still(now))/2/#s.seq end end
  if SHOT and now<H.reign then pass(math.min(SHOT,H.reign)-now) end
  if SHOT then W.venom=W.venom+bane(v,now,99)*(1+fester(sore,now)*RULE.wound/2) lit=lit+on*pow*math.max(0,til-now)+drip(gore,now,99) end -- what still ticks after the last press
  local real=span(now)/math.max(now,1e-9) W.numbs,W.blind,W.made,W.gone=H.numbt/RULE.numb,H.blinded*real,H.made*real,(H.gone or 0)*real laps=math.max(laps,1e-3)
  for _,p in ipairs(P) do for _,k in ipairs{"amb","ambx","pops","got","sum","snakes","novad"} do p[k]=p[k]/laps end end for k in pairs(W) do W[k]=W[k]/laps end s.booms=s.booms/laps s.toxes=s.toxes/laps return math.max(span(now)/laps,1e-3),lit/laps,hidden/laps,W end
-- Culling Strike: a boss with little enough life left dies to the next hit, whatever its damage type. Damage over time never does that. So you only have to do the rest of its life, which is worth this much more damage.
function culls(L) local most=0 for _,x in ipairs(L) do local p=x.p or x if (x.chance or p.h or 0)>0 and not p.ismark then most=math.max(most,x.cull or 0) end end return 1/(1-math.min(.95,most)) end
-- One Ignite or Bleeding that a hit leaves, per second. The calculator's own number has the chance in it already, and counting that twice made a small chance worth next to nothing.
function lone(o,k) local t,f=num(o[k.."Duration"]),o.OffHand local w=f and o.MainHand and num(f[k.."DPS"]) or 0 return t>0 and num(o[k.."UnmitigatedDamage"])/t*num(o[k.."EffMult"] or 1)*(w>0 and num(o[k.."DPS"])/w or 1) or 0 end
-- what a gas cloud does when it blows up: damage, and the chance, strength and time of its burn
function blast(o) return one(o),{math.min(1,num(o.IgniteChance)/100)*num(o.HitChance or 100)/100,lone(o,"Ignite"),num(o.IgniteDuration)} end
-- the Poison one hit leaves, and the Bleeding: p.bk is its chance, p.bd what it does per second. Only the strongest Bleeding counts.
-- ponytail: an enemy that walks takes twice as much from Bleeding. Nobody knows how much a boss walks, so here it stands still
-- The calculator's own Poison number is for a skill used without a break, this is a single one.
-- With two weapons the calculator says what the second one leaves, as if both did. So that number is scaled to what they leave on average, and so is what armour leaves of their damage.
-- ponytail: where only one Poison counts, the stronger one would win. Work the two out one by one if a build has such weapons that differ a lot.
function venom(p,o) local h,f=o.MainHand or o,o.OffHand if f and num(f.AverageDamage)<=0 then f=nil end local function sum(k) return num(h[k])+num(f and f[k]) end local two=f and num(f.PoisonDamage)>0 and o.MainHand and num(o.PoisonDamage)/num(f.PoisonDamage) or 1
  p.keep=sum"PhysicalStoredHitAvg">0 and math.min(1,sum"PhysicalHitAverage"/sum"PhysicalStoredHitAvg") or 1 -- what armour leaves of physical damage
  p.cull=num(o.CullPercent)/100 p.bk,p.bd,p.bt,p.raw=math.min(1,num(o.BleedChance)/100),lone(o,"Bleed"),num(o.BleedDuration),math.max(1,num(o.PhysicalStoredCombinedAvg))
  p.vk=math.min(1,num(o.PoisonChance)/100) p.vt=num(o.PoisonDuration) p.vd=p.vt>0 and num(o.PoisonUnmitigatedDamage)/p.vt*num(o.PoisonEffMult or 1)*two or 0 p.pre=math.max(1,num(o.PhysicalStoredCombinedAvg)+num(o.ChaosStoredCombinedAvg)) p.sour=sum"ChaosHitAverage"/(f and 2 or 1)*math.max(1,num(h.CritEffect or 1))/math.max(1,num(o.EnemyAilmentThreshold)) p.kind=o.GasCloudPoison and "gas" or o.NecroticPoison and "necrotic" or nil
  return p.kind and 1 or math.max(1,num(o.PoisonStacksMax)) end
-- Blade Vortex: an Impale it takes out becomes a blade that circles around you. d and the Poison are one hit of one blade. last: how often a blade hits a boss, start: seconds until it spins, arms: your own weapons, which circle along while you hold it.
-- ponytail: a boss stands inside the circle and meets every blade once per turn. Blades that you bring along from the last pack are left out there
function blades(p,o,get) local y=get(p.g,p.a+100*p.orbit+1e4*IDX.Venom,false) local b={d=one(y),r=num(y.AreaOfEffectRadiusMetres)+RULE.orbit,arms=p.dual and 2 or 1,last=p.orbits,start=RULE.spinup/math.max(.1,num(o.Speed))*(p.dual and RULE.vortexdual or 1),takes=0} b.most=venom(b,y) b.vd=b.vd*RULE.vortexrot return b end
-- blades from "got" Impales that "hits" hits took out, "ghost" of them Spectral ones, with chance "sick" from a Poisoned enemy: how many, and what each does. More than one Impale at a time makes one blade that is stronger.
function whip(p,get) local y=get(p.g,p.demons,false) local hit=num(y.HitChance or 100)/100 local q={d=one(y),h=hit,chance=hit,takes=1,ig=0,igd=0,igt=0,ice=0,r=0,name="Shade Whip",every=1/math.max(.1,num(y.Speed)),lasts=p.lasts,fed=one(get(p.g,p.demons+1e4*IDX.Fed,false))/math.max(one(y),1)-1} return q,venom(q,y) end
function forge(b,hits,got,ghost,sick) local n=math.min(hits,got) if n<=1e-9 then return 0 end local k=(1+(got/n-1)*RULE.vortexmore)*(1+ghost/got*RULE.vortexghost) local x={} for i,v in pairs(b) do x[i]=v end x.d,x.vk,x.vd,x.bd=b.d*k,sick,b.vd*k,b.bd*k return n,x end
-- how much stronger an Impale gets from Necrotic Poison on the enemy, and from the Impales you took out in the past 8 seconds
function swell(p,B,v,now,pulls) if not B.perrot and not B.perpull then return 1 end local rot,got=0,0 for _,x in ipairs(v) do if x[5] and x[3]>now then rot=rot+x[1] end end for i=#pulls,1,-1 do if now-pulls[i][1]>8 then table.remove(pulls,i) else got=got+pulls[i][2] end end
  return 1+(math.min(45,(B.perrot or 0)*rot)+math.min(40,(B.perpull or 0)*got))/(100+p.inc+(B.mag or 0)+(p.spell and B.spell or 0)) end
-- How strong the Poison of a skill is on an enemy that is Poisoned already. Not every skill leaves some itself: that of Viper's Bite comes from its serpent, that of Blade Vortex from the blades. ponytail: the first part that Poisons speaks for all, and a lower chance counts as a weaker Poison
function stale(x,p,get) local L={p.a} L[#L+1]=SNAKE[p.id] and p.a+100*SNAKE[p.id] or nil for _,k in ipairs{"nova","clone","waved","vent","erupt"} do L[#L+1]=p[k] or nil end x.stale=1
  for _,a in ipairs(L) do local y,z={},{} venom(y,get(p.g,a+(p.orbit and 1e4*IDX.Venom or 0),false)) if y.vk*y.vd>0 then venom(z,get(p.g,a+1e4*IDX[p.orbit and "StaleVenom" or "Stale"],false)) x.stale=z.vk*z.vd/(y.vk*y.vd) return end end end
-- What passives add to some uses only: the strike a Shade repeats, traps that wait for Stealth to break, and what the bonuses that come and go are worth to this skill (x.win, see moods.lua). x.rot is what 1% more Poison magnitude gives
function perks(p,x,get,B,s) x.first,x.luck,x.shader,x.rot,x.stale,x.crack=1,1,1,0,1,1 local w={crit=0} x.win=w p.put=p.puts>0 and p.puts+(p.trap and B.puts or 0) or 0 local function part(c,d) return one(get(p.g,p.a+1e4*IDX[c],false))/math.max(one(get(p.g,p.a+(d and 1e4*IDX[d] or 0),false)),1) end if p.mark or p.ismark then p.quick=1+(B.markspeed or 0)/100 return end
  if s.stealth and p.trap then if B.dm1 then x.first=part("Trap1") end if B.lk1 then x.luck=part("Lucky") end elseif s.stealth and (B.shade or B.spectral) and p.melee and p.attack then x.shader=part("Shade","Ambushing") end
  if B.firstrot then stale(x,p,get) end if B.fester or B.mercy then local a,b={},{} venom(a,get(p.g,p.a,false)) venom(b,get(p.g,p.a+1e4*IDX.Rot,false)) x.rot=a.vd>0 and (b.vd/a.vd-1)/10 or 0 end
  if not p.hits0 then return end local function win(k,c,m) local v=(part(c)-1)*(m or 1) if math.abs(v)>1e-4 then w[k]=v end end local hides=s.stealth or B.slink or s.dusk
  if (B.sees or B.vsblind) and (s.stealth or p.engulf) then win("sees","Sees",1+(B.sees and B.blindmag or 0)/100) end if B.vsbroken and s.swarm then x.crack=part("Broken") end if B.weakshade and (hides or B.goat) then win("weak","Weak",1+(B.weakmag or 0)/100) end if B.hush and hides then win("hush","Hush") end
  if (B.boost or p.vamp) and p.strike then win("boost","Boost") end if B.emps and p.attack and p.melee and not p.trap and (s.nova or B.boost or p.vamp or s.waved) then win("emp","Empowered") end if B.primed and p.trap and hides then w.primed=part("Primed")-1 end
  if B.omen or s.snipe then local o=get(p.g,p.a,false) w.crit=math.min(1,num((o.MainHand or o).CritChance)/100) end if B.omen then win("omen","Omen") end if s.snipe then win("snipe","Snipe",1+(B.markmag or 0)/100) end end
-- how much of a hit is physical
function solid(o) local h,all=o.MainHand or o,0 for _,k in ipairs{"Physical","Lightning","Cold","Fire","Chaos"} do all=all+num(h[k.."HitAverage"]) end return all>0 and num(h.PhysicalHitAverage)/all or 0 end
-- A Killstreak gives some things that depend on the moment. The rest is in LINES
local function streak(pack) return RULE.streak[build.characterLevel>=65 and 2 or 1]*(pack and .5 or 1) end
-- Grim Bargain. ponytail: you land a critical hit every 4 seconds, but there was none before the fight
function tiers(B,pack,s) local grim=s and s.aids and s.aids.grim if not B.streak and not grim then return B end local t={} for k,v in pairs(B) do t[k]=v end
  if grim then t.slowdark=not B.darkregen t.darkregen=(B.darkregen or 0)+gemstat(grim,"skill_buff_grants_base_darkness_regeneration_per_minute_if_have_crit_recently")/60 t.darkeff=(B.darkeff or 0)+gemstat(grim,"skill_buff_grants_skills_count_as_consuming_darkness_amount_+%") end if not B.streak then return t end if streak(pack)>=RULE.streakcrit[1] then t.omen=(t.omen or 0)+RULE.streakcrit[2] end if streak(pack)>=RULE.streakscare then t.scare=1 end return t end
-- Physical damage from hits on an enemy whose Armour is Fully Broken
function snapped(B) return 1+RULE.broken*(1+(B.brokenmag or 0)/100) end
-- The buffs that start when an enemy Freezes: {condition, seconds, how much of it}
function aftermath(s,B) if not B.weakmark and not B.markmag and not B.marktime then return s.after or {} end local t={} for _,x in ipairs(s.after or {}) do t[#t+1]=(x[1]==IDX.MarkBuff or x[1]==IDX.Weak) and {x[1],x[2]*(1+(x[1]==IDX.MarkBuff and B.marktime or 0)/100),(x[3] or 1)*(1+(B.markmag or 0)/100)} or x end if not B.weakmark then return t end for _,p in ipairs(s.parts) do if p.mark then t[#t+1]={IDX.Weak,RULE.weaktime,B.weakmark/RULE.weaks*(1+(B.weakmag or 0)/100)} break end end return t end
-- A Leyline makes everything stronger while you stand on it and it still has Runic Ward to drain
function leyline(B,o) if not B.ley or num(o.Ward)<=0 then return 1 end local L=data.skills.AscendancyLeylinesPlayer local ss,lv=L.statSets[1],1 for i,x in ipairs(L.levels) do if num(x.levelRequirement)<=build.characterLevel then lv=i end end lv=math.min(lv,20) local drain,more
  for i,id in ipairs(ss.stats) do if id=="skill_leylines_ward_degeneration_per_minute" then drain=ss.levels[lv][i]/60 elseif id=="skill_leylines_damage_+%_final" then more=ss.levels[lv][i]/100 end end local t=num(o.Ward)/drain return 1+more*RULE.stand*t/(t+8) end
-- seconds one use takes, and the cooldown of a skill. Used by both ways of playing a combo.
-- ponytail: an attack held back by its cooldown is given the main skill's time, since the calculator only reports the cooldown
function usetime(o,p,main) if p.mark or p.ismark then return p.time/(p.quick or 1) end return num(o.CastRate)>0 and 1/num(o.CastRate) or num(o.Speed)>0 and (num(o.Cooldown)>0 and num(o.Speed)<=1.01/num(o.Cooldown) and num(main.Speed)>0 and 1/num(main.Speed) or 1/num(o.Speed)) or p.time end
function cooltime(o,p,B) return num(o.TrapCooldown)>0 and num(o.TrapCooldown) or num(o.Cooldown)>0 and num(o.Cooldown) or p.cd/(1+(p.cdinc+(B.cdr or 0)+(p.trap and B.trapcdr or 0))/100)/p.cdmore end
-- a Trap has to fly and arm, and some skills go off after a while
function delay(o,p) return p.trap and RULE.arm+.2 or p.later and math.max(num(o.Duration),num(o.DetonationTime)) or 0 end
local function cdr(B,p) return (B.cdr or 0)+(p.trap and B.trapcdr or 0) end
local function loop(s,get,ov) local B=tiers(s.B or impbonus(ov),false,s) local gap=s.gap or 0 local dmg,time,dot,put,stored,want,main=0,gap,0,0,0,0,nil local O,cold,mark={},0,nil local mp s.most=1
  for i,p in ipairs(s.parts) do local o=p.mark and {} or get(p.g,p.a,p.main) if p.bare then o={CastRate=o.CastRate,ManaCost=o.ManaCost} end O[i]=o if p.main then main,mp=o,p end end
  for i,p in ipairs(s.parts) do local o=O[i] p.cool=cooltime(o,p,B) perks(p,p,get,B,s) p.boom=p.deton or B.fireboom and p.firearea
    -- ponytail: a rearmed trap is taken to go off again and hit. Its second rearm is left out.
    local again=p.trap and 1+((B.rearm or 0)+p.rearm)/100 or 1
    local t=usetime(o,p,main) p.again,p.delay=again,delay(o,p)
    local hit,chill=one(o),num(o.FreezeBuildupAvg) if p.extra then local x=get(p.g,p.a+100*p.extra.part,false) hit=hit+one(x)*p.extra.n chill=chill+num(x.FreezeBuildupAvg)*p.extra.n end
    if p.cloud then s.blast,s.spark=blast(get(p.g,p.a+100*p.cloud,false)) end s.most=math.max(s.most,venom(p,o)) if p.spreads then p.vk=0 end s.tough=num(o.EnemyAilmentThreshold)>0 and o.EnemyAilmentThreshold or s.tough or 1
    local fan=p.fan*p.multi p.hit=hit*p.strikes*again*fan p.use=p.hit*p.n p.t=t*p.strikes*p.n time=time+p.t p.chill=chill*p.strikes*again*p.multi cold=cold+p.chill*p.n p.zap,p.zapd=num(o.ShockChance)/100,num(o.ShockEffectMod or 1) mark=p.mark and p.mark*(1+(B.markmag or 0)/100) or mark
    p.ign=lone(o,"Ignite") p.burn=num(o.IgniteDuration) p.fire=math.min(1,num(o.IgniteChance)/100)*num(o.HitChance or 100)/100 if p.pop then local y=get(p.g,p.a+100*p.pop.ignite,false) p.refire,p.reign,p.burn2=math.min(1,num(y.IgniteChance)/100),lone(y,"Ignite"),num(y.IgniteDuration) end dot=math.max(dot,num(o.TotalDotDPS)-num(o.IgniteDPS)-num(o.PoisonDPS)-num(o.BleedDPS))
    p.h=p.strikes*again*fan*p.hands*num(o.HitChance or 100)/100 p.hits=p.h*p.n p.ext,p.store,p.snake,p.burst,p.empr,p.ambr=0,0,nil,nil,nil,nil if p.mark or p.ismark or p.emp or p.plan or p.totem or p.night or p.stealth and not p.attack then p.h=0 end if p.demons then local most p.whip,most=whip(p,get) s.most=math.max(s.most,most) end p.extratraps=s.plan or 0
    p.brk=s.swarm and p.keep>0 and (1+solid(o)*(snapped(B)/p.keep-1))*p.crack or 1 if s.banner and not p.mark and not p.ismark then local x=get(p.g,p.a+1e4*IDX.Banner,false) p.band,p.bant=p.attack and one(o)>0 and one(x)/one(o) or 1,math.min(1,usetime(x,p,main)/math.max(t,1e-9)) end
    if B.empputs and p.attack then p.estore=num(o.PhysicalStoredCombinedAvg)*RULE.impale*(1+(p.inc+(B.mag or 0))/100)*p.more end p.wardcost=num(o.WardCost)
    if p.puts>0 then local k=p.hits*p.put p.store=num(o.PhysicalStoredCombinedAvg)*RULE.impale*(1+(p.inc+(B.mag or 0)+(p.spell and B.spell or 0))/100)*p.more put=put+k stored=stored+k*p.store
    elseif p.takes>0 then p.ext=p.hits*(p.takes+(B.more or 0)/100) want=want+p.ext end
    if p.trap and s.deto then p.ambr=one(get(p.g,p.a+1e4,false))/math.max(one(o),1) end
    if p.attack and not p.trap and not p.later then if (s.stealth or p.torture) and not p.stealth then if p.both then p.less=num(o.OffHand and o.OffHand.AverageDamage)>0 and p.both or 1 end p.ambr=one(get(p.g,p.a+1e4,false))/math.max(one(o),1) end if s.emps then p.empr={} for q,c in ipairs(EMPS) do if s.emps[q] and (q==1 or p.melee) then p.empr[q]=one(get(p.g,p.a+1e4*IDX[c],false))/math.max(one(o),1) end end end end
    if p.vent then local y=get(p.g,p.vent,false) local q={h=RULE.vents*num(y.HitChance or 100)/100,takes=p.takes,d=RULE.vents*one(y)} s.most=math.max(s.most,venom(q,y)) p.boil=q end
    -- ponytail: the serpent bites twice and is taken to hit
    if p.waved then local y=get(p.g,p.waved,false) p.wave={h=1,takes=1,d=one(y)} s.most=math.max(s.most,venom(p.wave,y)) end
    -- ponytail: in the game each of its projectiles hits or misses by itself, here all of them hit a bit
    if p.erupt then local y=get(p.g,p.erupt,false) local n=num(y.ProjectileCount)*RULE.lava local q={h=n*num(y.HitChance or 100)/100,takes=1,d=n*one(y),cool=num(y.Cooldown)} s.most=math.max(s.most,venom(q,y)) p.lava=q else p.lava=nil end
    if p.orbit then p.blade=blades(p,o,get) s.most=math.max(s.most,p.blade.most) end
    if p.clone then local y=get(p.g,p.clone+((B.shade or B.spectral) and 1e4*IDX.Clone or 0),false) local q={h=(p.dual and 2 or 1)*num(y.HitChance or 100)/100,takes=1,d=one(y)} s.most=math.max(s.most,venom(q,y)) p.copy=q end
    if p.nova then local y=get(p.g,p.nova,false) local q={h=1,takes=p.takes,d=one(y)} s.most=math.max(s.most,venom(q,y)) p.burst=q end
    if SNAKE[p.id] then local y=get(p.g,p.a+100*SNAKE[p.id],false) local q={h=2*p.hands,takes=p.takes,d=2*one(y)} s.most=math.max(s.most,venom(q,y)<100 and venom(q,y) or 1) q.kind="necrotic" p.snake=q end end
  if s.tox then local x,o={},get(s.tox.g,s.tox.a,false) venom(x,o) x.stale=1 if B.firstrot then stale(x,s.tox,get) end x.cool,x.time,x.blast,x.spark=num(o.Cooldown),num(o.Duration)>0 and o.Duration or 4,blast(get(s.tox.g,s.tox.a+100*CLOUD.ReleaseToxinsPlayer,false)) s.tox.x=x end
  if s.beam then local y=get(s.beam.g,s.beam.a,false) local q={h=num(y.HitChance or 100)/100,takes=1,d=one(y),cool=num(y.Cooldown),zap=num(y.ShockChance)/100,zapd=num(y.ShockEffectMod or 1)} s.most=math.max(s.most,venom(q,y)) s.beam.x=q end
  s.bear=nil if s.aids and s.aids.bearer and s.aids.store and not s.unborne then local b,c=s.aids.bearer,s.aids.store local y=get(b.g,b.a,false) local q={d=one(y),t=usetime(y,b,main),most=gemstat(c,"plague_bearer_maximum_stored_poison_damage"),part=gemstat(c,"plague_bearer_gains_%_of_damage_from_inflicted_poisons")/100} venom(q,y) s.bear=q end
  -- The same fight at every pace in RULE.pace, and what they bring on average. If the first stab out of Stealth may fail, every second one is a fight where it does.
  local T,lit,hidden,W local paces,slips=SHOT and {1} or RULE.pace,s.stealth and RULE.slip>0 if slips and #paces<2 then paces={paces[1],paces[1]} end local K,sum={"amb","ambx","pops","got","sum","snakes","novad"},nil
  for n,pace in ipairs(paces) do local miss=slips and n%2==0 local part=slips and (miss and RULE.slip/math.floor(#paces/2) or (1-RULE.slip)/math.ceil(#paces/2)) or 1/#paces
    local now={walk(s,B,miss,pace)} now[5],now[6]=s.booms,s.toxes for i,p in ipairs(s.parts) do for _,k in ipairs(K) do now[#now+1]=p[k] end end local w=now[4] now[4]=0
    if not sum then sum,W={},{} for i=1,#now do sum[i]=0 end for k in pairs(w) do W[k]=0 end end for i=1,#now do sum[i]=sum[i]+now[i]*part end for k,x in pairs(w) do W[k]=(W[k] or 0)+x*part end end
  T,lit,hidden,s.booms,s.toxes=sum[1],sum[2],sum[3],sum[5],sum[6] local at=6 for i,p in ipairs(s.parts) do for _,k in ipairs(K) do at=at+1 p[k]=sum[at] end end
  for _,p in ipairs(s.parts) do p.use=p.hit*p.sum+p.novad if p.amb>0 then p.boost=p.ambr*p.less*p.ambx/p.amb end end
  -- ponytail: other damage over time is cut by the share of time spent dodging. Too harsh for long ones, model durations if that matters.
  dot=dot*(1-gap/T)
  -- Freeze: 100% buildup, or 70% on a boss with Freezing Mark. A boss can be popped 3 times per Freeze.
  -- ponytail: buildup counts as 0 for 14 seconds after a Freeze, players report it is much slower then. Replace when the real rule is known.
  local ice=(cold+W.icy)*(1+(mark or 0)/100)/T local thaw=ice>0 and (mark and RULE.marked or 100)/ice+RULE.frozenrest or 0 local most=build.configTab.input.enemyIsBoss=="None" and mostpops(B) or mostpops(B,true) local later=aftermath(s,B)
  -- A fight ends, so a Freeze that needs 8 of 10 seconds is worth little. froze: how many there are per loop. lasts: the share of the fight in which something that starts with a Freeze and takes t seconds is up
  local F=SHOT or RULE.fight local first=thaw>0 and thaw-RULE.frozenrest or 0 local froze=thaw>0 and (math.max(0,math.min(1,(F-first)/2))+math.max(0,(F-first)/thaw-.5))*T/F or 0
  local function lasts(t) local n,at=0,first while thaw>0 and at<F do n=n+math.min(t,F-at) at=at+thaw end return math.min(1,n/F) end
  -- Buffs that start with a Freeze. ponytail: measured on the main skill and given to all of them.
  local scary,cowed=RULE.intimidate*(1+(B.intimmag or 0)/100),lasts(B.intim or 0)+math.min(1,(B.intim or 0)*W.numbs/T) for _,p in ipairs(s.parts) do if p.win and p.win.boost and B.boostscare then cowed=cowed+math.min(1,B.boostscare/100*p.h)*RULE.cowedtime/6 break end end cowed=math.min(1,cowed)
  local after=0 if thaw>0 then for _,x in ipairs(later) do after=after+lasts(x[2])*(one(get(mp.g,mp.a+1e4*x[1],false))/math.max(one(main),1)-1)*(x[3] or 1) end end after=after+cowed*scary
  -- A pop always lands while those buffs are up, so it gets them in full. The division takes back the share that everything gets below.
  local function popped(p) local a=p.a+100*p.pop.freeze local x=one(get(p.g,a,false)) local up=1+((B.intim or 0)>0 and scary or 0) for _,y in ipairs(later) do up=up+(one(get(p.g,a+1e4*y[1],false))/math.max(x,1)-1)*(y[3] or 1) end return x*up/(1+after) end
  local got=W.got local shards=0
  for i,p in ipairs(s.parts) do if p.pop then p.shatters=thaw>0 and math.min(p.n,froze*math.min(most,p.n*math.max(1,RULE.freeze/T))) or 0
      if p.pops>0 then p.use=p.use+p.pops*one(get(p.g,p.a+100*p.pop.ignite,false)) end if p.shatters>0 then p.use=p.use+p.shatters*popped(p) end end
    -- ponytail: Ice Fragments fly out in a cone, so one per trap is taken to hit
    if p.frag and p.got>0 then p.frags=math.min(p.hits,p.got) local x=p.frags*one(get(p.g,p.frag,false)) p.use=p.use+x shards=shards+x end dmg=dmg+p.use end
  dmg=dmg*(1+after) local det=1+(B.blast or 0)/100
  -- Taking an Impale out of a Poisoned enemy also sets off a small explosion, and leaves a wound that makes Poison stronger.
  local sick=got>0 and W.pop/got or 0 local imp=W.imp dmg=dmg+imp+W.bear+(s.booms*(s.blast or 0)+(s.tox and s.toxes*s.tox.x.blast or 0))*det
  local wound,poison=W.wound/T,W.venom/T dot=dot+poison+lit/T local ley=leyline(B,main) dmg,dot,imp=dmg*ley,dot*ley,imp*ley
  -- Mana: a combo that costs more than you get back is only as good as what you can pay for. Only one Leech works at a time, for a second, so it counts for as long as you press that skill.
  -- The calculator's GainRate is empty for skills it shows by their average hit, like Viper Strike, and has what you gain on hit in it already
  local cost,back=0,num(main.ManaRegenRecovery)*T local pool,heal=num(main.ManaUnreserved),(num(main.LifeRegenRecovery)+num(main.LifeRecoupRecoveryAvg))*T for i,p in ipairs(s.parts) do local o=O[i] heal=heal+p.t*num(o.LifeLeechRateTotal)+p.hits*num(o.LifeOnHit) cost=cost+(p.demons and p.sum or p.n)*(p.cost or num(o.ManaCost)) back=back+p.t*num(o.ManaLeechRateTotal)+p.hits*num(o.ManaOnHit) end
  -- Runic Ward that skills cost comes out of the same purse
  local wc,wb=0,0 for _,p in ipairs(s.parts) do wc=wc+p.n*p.wardcost end if s.paid then s.wpay=s.paid else s.wpay=wc>0 and math.min(1,(num(main.WardRegenRecovery)*T+num(main.Ward)*(SHOT and 1 or T/RULE.long))/wc) or 1 end
  -- a volcano you cannot pay for never comes, so it takes out no Impales either: once more without those
  if s.wpay<1 then for _,p in ipairs(s.parts) do if p.boil and not s.paid then s.paid=s.wpay local d,m=loop(s,get,ov) s.paid=nil return d,m end end for _,p in ipairs(s.parts) do if p.wardcost>0 then dmg=dmg-p.use*(1-s.wpay)*(1+after)*ley end end end
  local pay=(FREEMANA or cost<=0) and 1 or math.min(1,(back+pool*(SHOT and 1 or T/RULE.long))/cost) s.pay=pay
  s.info={B=B,cowed=cowed*scary/RULE.intimidate*RULE.cowed,made=W.made/T,blind=W.blind/T,rotten=W.rotten/T,still=math.min(.9,(W.numbs*RULE.numb+froze*RULE.freeze)/T),cost=cost,back=back,heal=heal/T,guard=s.cloak and {W.gone/T*s.cloak[1],s.cloak[2]} or nil,lasts=not FREEMANA and cost>back and pool/(cost-back)*T or nil,time=T,busy=time,got=got,gap=gap,imp=imp/math.max(dmg,1),dmg=dmg,put=put,want=want,dot=dot/math.max(dot+dmg/T,1),thaw=thaw,after=after,sick=sick,poison=poison/math.max(dot+dmg/T,1),wound=wound,shards=shards/math.max(dmg,1),hidden=hidden,tally={math.min(5,math.floor(W.haz/T*8+.5)),math.min(10,math.floor(W.sick/T*4+.5))}} if SHOT then return (dmg+dot*T)*math.min(1,SHOT/T)*pay,main end return (dmg/T+dot)*pay*culls(s.parts),main end
-- Jagged Edge: every Impale you take out leaves a shard on your weapons for 8 seconds, and shards add physical damage to melee hits. SHARDS is how many the combo keeps up, and s.near a guess at that, which saves a second look when it is right.
-- How many Impales come out does not depend on the shards, so the first round with all of them gives the number. ponytail: packs get none, they die before shards add up.
-- Some buffs grow while you fight, and the calculator wants to be told how far they are. ponytail: a boss that stays close for the whole fight, and nothing on packs
-- Wind Dancer gains a stage every so often and loses all of them when you are hit, so what counts is how many it has on average between two hits
local GROW={WitheringPresencePlayer={"Multiplier:WitheredStack",function(ss,lv) return ss.constantStats[1][2]/ss.levels[lv][1] end},AttritionPlayer={"Multiplier:EnemyPresenceSeconds",function() return (SHOT or RULE.fight)/2 end},
  WindDancerPlayer={"Multiplier:WindDancerStacks",function(ss,lv) local each,n=ss.levels[lv][1]/1000,0 for i=1,3 do n=n+math.max(0,RULE.hurt-i*each)/RULE.hurt end return n end,me=true}}
AIDS={WarBannerPlayer="banner",RavenousSwarmPlayer="swarm",ScrapCollectorPlayer="scrap",GrimBargainPlayer="grim",HeraldOfAshPlayer="ash",HeraldOfIcePlayer="ice",HeraldOfPlaguePlayer="plague",PlagueBearerNovaPlayer="bearer",PlagueBearerPlayer="store",CloakOfDarknessPlayer="cloak"} -- spirit gems that the fight and packs() play
-- a number of a gem, at its level
function gemstat(x,name) local fine=0 for _,q in ipairs(x.e.qualityStats or {}) do if q[1]==name then fine=math.floor(q[2]*num(x.q)+1e-9) end end -- what the quality of the gem adds
  for _,set in ipairs(x.e.statSets) do for i,n in ipairs(set.stats) do if n==name then return set.levels[x.lv][i]+fine end end for _,c in ipairs(set.constantStats or {}) do if c[1]==name then return c[2]+fine end end end error("USERMSG The game's data about "..x.e.name.." has changed, so a combo rule has to be checked: "..name,0) end
local function growing() local now={} for _,k in ipairs(build.calcsTab.mainEnv.player.activeSkillList) do local e=k.activeEffect now[e.grantedEffect.id]=e end
  for id,x in pairs(GROW) do local C=FOES.boss or {nil,build.configTab.modList,build.configTab.enemyModList} local L=C[x.me and 2 or 3] x[3]=x[3] or modLib.createMod(x[1],"BASE",0,"Combo") if x.at~=L then x.at=L L:AddMod(x[3]) end local e=now[id] x[3].value=e and math.floor(x[2](e.grantedEffect.statSets[1],e.level)+.5) or 0 end PRESENCE=GROW.WitheringPresencePlayer[3].value end
local JAG,JAGTIME,ready=0,8,false function edge() look() growing() local db=build.calcsTab.mainEnv.player.modDB JAG=db:Sum("BASE",nil,"Multiplier:JaggedEdgeShardsLimit")
  if JAG>0 then for _,c in ipairs(data.skills.JaggedEdgePlayer.statSets[1].constantStats) do if c[1]=="skill_buff_grants_jagged_edge_base_buff_duration_ms" then JAGTIME=c[2]/1000 end end
    CF=build.calcsTab:GetMiscCalculator() end
  USES=false for _,n in pairs(sp.allocNodes) do for _,l in ipairs(n.sd or {}) do USES=USES or l:lower():find("hazard triggered in the") or l:find("Poison you have inflicted Recently") end end
  if not ready then ready=true for _,n in pairs(sp.allocNodes) do if n.type=="ClassStart" then local function many(k,var,c) for i=1,k do give(n.modList,modLib.createMod(var,"BASE",1,"Combo",when(c..i))) end end many(40,"Multiplier:JaggedEdgeShards","Shard") many(5,"Multiplier:HazardsTriggeredPast8s","Haz") many(10,"Multiplier:PoisonAppliedRecently","Pois")
    give(n.modList,modLib.createMod("LuckyHitsChance","BASE",100,"Combo",when("Lucky"))) for k,text in pairs(MOODS) do for _,m in ipairs(modLib.parseMod(text)) do m[#m+1]=when(k) give(n.modList,m) end end CF=build.calcsTab:GetMiscCalculator() break end end end end
edge()
-- Plague Bearer takes a second to let go. On a boss you do that only where it is worth more than going on with the combo.
local function bout(s,get,ov) s.unborne=nil local d,m=loop(s,get,ov) if not s.bear then return d,m end s.unborne=true local e=loop(s,get,ov) if e>=d then return e,m end s.unborne=nil return loop(s,get,ov) end
local function sharded(s,get,ov) s.shards=0 if JAG==0 then return bout(s,get,ov) end local n=s.near or JAG SHARDS=n local d,m=bout(s,get,ov) s.shards=s.info.got>0 and math.min(JAG,math.floor(s.info.got/s.info.time*JAGTIME+.5)) or 0
  if s.shards~=n then SHARDS=s.shards d,m=bout(s,get,ov) end SHARDS=0 return d,m end
-- The first time a combo is played, its traps and Poisons are counted. From then on passives that need those get the number.
function counting(s,play) TALLY=(USES or not MEMO) and s.tally or NONE local a,b,c=play() if not s.tally then s.tally=s.info and s.info.tally or c if USES then TALLY=s.tally a,b=play() end end TALLY=NONE return a,b end
local function whole(s,get,ov) return counting(s,function() return sharded(s,get,ov) end) end
-- A curse you press is on the enemy for a while, not always, and it takes a moment before it lands. off: what the combo is worth without it, as a share.
function loopdmg(s,get,ov) local d,m=whole(s,get,ov) local h=s.hex if h then local on=math.min(1,h.p.n*h.p.hex[1]/s.info.time)*(1-math.min(1,h.p.hex[2]/(SHOT or RULE.fight))) d=d*(on+(1-on)*h.off) end return d,m end
-- What keeps you alive: effective life, and the biggest hit you survive. Some passives let mana take a part of each hit, but the calculator thinks all your mana is there for that.
-- What the combo leaves you of it in a boss fight has to last for RULE.bars full bars of life.
-- The Spirit you have left. A buff can be on with only one of your weapon sets, and each set has to pay for what is on with it, so the one with the least counts.
-- Also returns all the Spirit you have, and a skill of the set that has it.
-- A skill that is off is not the one to ask with: the calculator counts the chosen skill as on, and a buff would take its Spirit
-- ponytail: when one set has more Spirit, from its weapon, only that one counts, since you would have the buffs on with that one
function spare() local v,most,had,with=0,-1,{} for _,x in ipairs(ALL) do local n=G[x.g] and build.skillsTab:GetSocketGroupWeaponSet(G[x.g]) if n and not had[n] and G[x.g].enabled~=false then had[n]=true pickskill(x.g,x.a)
  local o=CF({},false,nil,true) local all,left=num(o.Spirit),num(o.SpiritUnreserved) if all>most then v,most,with=left,all,x elseif all==most then v=math.min(v,left) end end end return v,most,with end
-- The biggest hit counts each type as often as bosses use it. A hit with a red flash cannot be evaded.
local function gets(evade) return 1-evade*(1-RULE.flash) end
function safe(o,s) local ehp,hit,e=num(o.TotalEHP),0,num(o.EvadeChance)/100 for _,x in ipairs(RULE.throws) do hit=hit+x[2]*math.log(math.min(1e6,math.max(1,num(o[x[1].."MaximumHitTaken"])))) end hit=math.exp(hit) if e<1 then ehp=ehp*(1-e)/gets(e) end local i,by=s and s.info,num(o.sharedMoMHitPool)-num(o.LifeHitPool or o.Life)
  -- Life you get back helps for as long as a boss that keeps hitting needs to kill you, which the calculator knows. It does nothing against the biggest hit
  -- Cloak of Darkness: Guard for the Darkness you spend takes damage in place of your life. ponytail: taken to be used up before it runs out
  ehp=ehp*(1+((i and i.heal or num(o.LifeRegenRecovery))+(i and i.guard and i.guard[1] or 0))*num(o.EHPSurvivalTime)/math.max(1,num(o.PhysicalTotalHitPool))) if i and i.guard then hit=hit*(1+i.guard[1]*i.guard[2]/math.max(1,num(o.PhysicalTotalHitPool))) end
  if i and i.cost and by>0 then local k=1-math.max(0,by-math.max(0,num(o.ManaUnreserved)-(i.cost-i.back)/i.time*RULE.long)/RULE.bars)/math.max(1,num(o.PhysicalTotalHitPool)) ehp,hit=ehp*k,hit*k end if not i or not i.B then return ehp,hit end
  -- Shades that take a part of each hit for you, for as long as their life lasts. The biggest hit only meets one if one stands there.
  local B,pool=i.B,math.max(1,num(o.PhysicalTotalHitPool)) if B.shield and i.made>0 then local k,life=B.shield/100,shadelife()*(1+(B.shadelife or 0)/100) local there=math.min(1,i.made*RULE.shadetime*(1+(B.shadetime or 0)/100)) ehp=ehp*(1+math.min(k/(1-k)*there,i.made*RULE.long*life/(RULE.bars*pool))*(1+(B.substitute or 0)/100)) hit=hit*(1+there*(math.min(1/(1-k),1+life/pool)-1)) end
  -- a Blinded boss misses more, Stolen Sight makes that better, and its critical hits get rarer
  if i.blind>0 then local m=1+(B.blindmag or 0)/100 local e=math.min(.94,num(o.EvadeChance)/100) local x=4*e/(.95-e)*(B.sees and 1+.2*m or 1)/(1-.2*m) ehp=ehp*(1+i.blind*(gets(e)/gets(.95*x/(x+4))-1)) local c=num(o.EnemyCritEffect) if B.dimcrit and c>1 then ehp=ehp*c/(1+(c-1)*(1-B.dimcrit/100*i.blind)) end end
  if B.deflecthid then ehp=ehp/(1-RULE.deflect*(1-num(o.DeflectChance)/100)*i.hidden/i.time) end if B.entropy then ehp=ehp/(1-math.min(.5,B.entropy/100*i.rotten)) end
  -- Intimidated enemies deal less, an unlucky hit is the weaker of two, and some hits that would kill you do not
  ehp=ehp/(1-i.cowed)/(1-(B.unlucky or 0)/100*RULE.vary/3)/(1-(B.nodeath or 0)/100)
  return ehp/(1-i.still),hit end -- and while it is Frozen or paralysed it does nothing
-- the life of one Shade, by the level of the skill that makes it
function shadelife() local best=0 for _,g in ipairs(G) do for _,k in ipairs(g.enabled~=false and g.displaySkillList or {}) do local e=k.activeEffect local ss=e.grantedEffect.statSets[1] for i,id in ipairs(ss.stats or {}) do if id=="skill_shade_base_maximum_life" then best=math.max(best,num(ss.levels[e.level] and ss.levels[e.level][i])) end end end end return best end
-- The calculator's answer for one skill. combos.lua tries thousands of sets of the same skills, so with MEMO on an answer is kept for as long as
-- the conditions, and the gems that change other skills, are switched the same way. Only for scripts that change nothing else.
local WIDE={} for _,g in ipairs(G) do for _,x in ipairs(g.gemList) do for _,e in ipairs(x.gemData and x.gemData.grantedEffectList or {}) do if e.hasGlobalEffect then WIDE[#WIDE+1]=x break end end end end
-- CARE: the conditions that anything in this build asks for. With it set, two sets of skills that only differ in other conditions share their answers.
function cares() look() local c,e={},build.calcsTab.mainEnv local function see(m) for _,t in ipairs(m) do if t.var then c[t.var]=true end for _,v in ipairs(t.varList or {}) do c[v]=true end end if type(m.value)=="table" and m.value.mod then see(m.value.mod) end end
  for _,db in ipairs{e.player.modDB,e.enemyDB} do for _,l in pairs(db.mods) do for _,m in ipairs(l) do see(m) end end end
  for _,k in ipairs(e.player.activeSkillList) do for _,l in ipairs{k.baseSkillModList,k.skillModList} do for _,m in ipairs(l) do see(m) end end end return c end
-- The tree and the items stay as they are then too, so each skill has a calculator that keeps those
local SAMETREE,quick={nodeAlloc=true,requirementsItems=true,skipEHP=true},{}
function again(g,a) local k=(G[g].usingSkillSet or 0)+(a>=1e6 and 10 or 0) if not quick[k] then local C=build.calcsTab local was=C.miscCalculator C.miscCalculator={C.calcs.getMiscCalculator(build)} quick[k]=C:GetMiscCalculator() C.miscCalculator=was end return quick[k]({},false,SAMETREE) end
-- from here on for the build as it is now, with other passives than before
function refresh() MEMO,quick={},{} end
-- Each shard of Jagged Edge adds the same damage, so what lies between none and all of them needs no calculator
local function blend(a,b,t) local r={} for k,y in pairs(b) do local x=a[k] r[k]=type(y)=="number" and type(x)=="number" and x+(y-x)*t or (k=="MainHand" or k=="OffHand") and type(x)=="table" and type(y)=="table" and blend(x,y,t) or y end return r end
function ask(g,a) pickskill(g,a) if not MEMO then return CF({},false,nil,true) end if SHARDS>0 and SHARDS<JAG then local n=SHARDS SHARDS=0 local lo=ask(g,a) SHARDS=JAG local hi=ask(g,a) SHARDS=n return lo==hi and lo or blend(lo,hi,n/JAG) end
  local t={} for k in pairs(ON) do if not CARE or CARE[k] then t[#t+1]=k end end table.sort(t) t[#t+1]=SHARDS t[#t+1]=TALLY[1] t[#t+1]=TALLY[2] for _,x in ipairs(WIDE) do t[#t+1]=x.enableGlobal1 and (x.enableGlobal2 and "3" or "1") or x.enableGlobal2 and "2" or "0" end
  t[#t+1]=g t[#t+1]=a local k=table.concat(t," ") MEMO[k]=MEMO[k] or again(g,a) return MEMO[k] end
-- "Shrapnel Trap, Dagger Stab x4" -> one scored entry. May be called again with another combo.
local FIRST=flags() function unmute() use("boss") setflags(FIRST) end
local ADDED={} local function buff(cond,...) if ADDED[cond] then return end ADDED[cond]=true
  for _,n in pairs(sp.allocNodes) do if n.type=="ClassStart" then for _,text in ipairs{...} do for _,m in ipairs(modLib.parseMod(text) or {}) do m[#m+1]=when(cond) give(n.modList,m) end end return end end end
EMPS={"Whispers","Infernal"} -- what makes the next attacks stronger
-- What the loop needs to know about one skill, read once from its own text and numbers
READ={["cannot_extract_impale"]=true,["active_skill_impale_magnitude_+%_final"]=true} -- gem stats this file reads itself, for audit.lua
ENGULF={BladeOfNightPlayer=true,NullTrapPlayer=true} -- they leave enemies Engulfed in Darkness
-- The first answer for a skill also has everything that facts() reads, so with MEMO on that costs nothing extra
local ENV do local C=build.calcsTab.calcs local perform=C.perform C.perform=function(e,...) perform(e,...) ENV=e end end
local function first(g,a) if not MEMO then few(look) return end local C,all=build.calcsTab,MEMO MEMO={} ask(g,a) for k,o in pairs(MEMO) do all[k]=o end MEMO=all C.mainEnv,C.mainOutput=ENV,ENV.player.output end
KNOWN={} local function facts(g,a) local p={g=g,a=a} pickskill(g,a) first(g,a) local env=build.calcsTab.mainEnv local k=env.player.mainSkill local e=k.activeEffect local id=e.grantedEffect.id local function is(t) return k.skillTypes[SkillType[t]] and true or false end
  p.id=id p.dual=num(env.player.output.OffHand and env.player.output.OffHand.AverageDamage)>0 p.strikes=k.skillData.averageBurstHits or 1 p.fan=FAN[id] and RULE[FAN[id]] or 1 p.turns,p.spreads=TURNS[id],SPREADS[id] p.quiet=is"DoesNotBreakStealth" p.hands=k.skillData.doubleHitsWhenDualWielding and num(env.player.output.OffHand and env.player.output.OffHand.AverageDamage)>0 and 2 or 1 p.time=num(e.grantedEffect.castTime) p.puts,p.inc,p.more,p.takes,p.spell=0,0,1,is"Attack" and 1 or 0,not is"Attack"
  p.attack,p.melee,p.trap,p.ismark,p.stealth,p.dark,p.less=is"Attack",is"Melee",is"Trapped" or is"ThrowsTrap",is"Mark",is"GrantsStealth",0,1 p.still=not(p.trap or p.ismark or p.stealth or is"UsableWhileMoving" or is"Travel")
  p.eclipse=id=="EclipsePlayer" p.cloud=CLOUD[id] p.deton=is"Detonator" p.firearea=is"Area" and is"Fire" and not is"Persistent" p.strike=is"Strike" p.dagger=e.grantedEffect.weaponTypes and e.grantedEffect.weaponTypes.Dagger or false p.blinds=id=="ShroudPlayer" p.prey=id=="BloodstalkerPlayer" p.darts=id=="ReleaseDartsPlayer" p.calm=p.trap or p.ismark or p.darts p.isspell=is"Spell" p.instant=is"Instant"
  if id=="IzarosPrototypePlayer" then p.totem,p.lasts,p.pulse=true,constant(id,"base_totem_duration")/1000,constant("IzarosPrototypePulsePlayer","base_cooldown_modifiable_repeat_interval_ms")/1000 end
  p.pop=POP[id] p.extra=EXTRA[id] if p.extra and p.extra.stat then local x=e.grantedEffect.statSets[1] for i,n in ipairs(x.stats) do if n==p.extra.stat then p.extra={part=p.extra.part,n=x.levels[e.level][i]} end end end p.after={} if id=="FragmentsOfThePastPlayer" then for _,f in ipairs(ALL) do if f.g==g and f.name=="Ice Fragments" then p.vent=f.a+(a>=1e6 and 1e6 or 0) end end end if id=="FreezingTrapPlayer" then for _,f in ipairs(ALL) do if f.g==g and f.name=="Ice Fragments" then p.frag=f.a+(a>=1e6 and 1e6 or 0) end end end
  if id=="ViperStrikePlayer" then for _,f in ipairs(ALL) do if f.g==g and f.name=="Virulent Burst" then p.nova=f.a+(a>=1e6 and 1e6 or 0) end end end
  if ORBIT[id] then p.orbit,p.still,p.strikes,p.orbits=ORBIT[id],false,RULE.hold,gemstat({e=e.grantedEffect,lv=e.level,q=e.quality},"blade_vortex_maximum_number_of_hits_per_blade") buff("Venom","100% chance to Poison on Hit") end
  -- Nightmare: its demons only come if something in this build makes Shades
  if id=="NightmarePlayer" then p.night,p.still,p.choice,p.lasts=true,false,true,num(env.player.output.Duration) for _,x in ipairs(G) do for _,y in ipairs(x.enabled~=false and x.displaySkillList or {}) do if y.skillTypes[SkillType.CreatesShades] and y.activeEffect.grantedEffect.id~=id then for _,f in ipairs(ALL) do if f.g==g and f.name=="Shade Whip" then p.demons=f.a+(a>=1e6 and 1e6 or 0) end end end end end if p.demons then buff("Fed",MOODS.Fed) end end
  if COPY[id] then for _,f in ipairs(ALL) do if f.g==g and f.name==COPY[id] then p.clone=f.a+(a>=1e6 and 1e6 or 0) end end p.three=p.clone and id=="ShadowAssaultPlayer" end
  local lv=e.grantedEffect.levels and e.grantedEffect.levels[e.level or 1] p.cd=lv and num(lv.cooldown) or 0 local block
  -- a trap's cooldown belongs to the throw, a second effect of the same gem
  local gem=e.srcInstance and e.srcInstance.gemData for _,ge in ipairs(gem and gem.grantedEffectList or {}) do local l=ge.levels and ge.levels[e.level or 1] p.cd=math.max(p.cd,l and num(l.cooldown) or 0) end
  p.cdinc=env.player.modDB:Sum("INC",p.trap and {keywordFlags=KeywordFlag.Trap} or nil,"CooldownRecovery")-cdr(impbonus({}),p) local S={} -- what does not come from the lines in PAT
  for _,x in ipairs(k.effectList) do local ss=(x.grantedEffect.statSets or {})[x.statSet and x.statSet.index or 1] or {} local function add(id,v) v=num(v) S[id]=(S[id] or 0)+v if id=="active_skill_impale_magnitude_+%_final" then p.more=p.more*(1+v/100) elseif id=="cannot_extract_impale" then block=true end end
    for _,c in ipairs(ss.constantStats or {}) do add(c[1],c[2]) end local L=ss.levels and ss.levels[x.level or 1] for i,id in ipairs(ss.stats or {}) do add(id,L and L[i] or 1) end end
  local function stat(id) READ[id]=true return S[id] or 0 end p.puts=stat"inflict_impale_X_times_on_hit" p.inc=stat"impale_magnitude_+%" p.takes=p.takes+stat"extract_up_to_X_additional_impale_stacks_on_hit" if block or p.puts>0 then p.takes=0 end
  p.curse=is"AppliesCurse" and not is"Mark" p.deto=id=="DetonatePlayer" p.bare=p.curse or p.deto if p.deto then p.still=false end if p.curse and not is"HasReservation" and stat"skill_curses_cannot_apply_to_targets_above_level">0 then p.hex={num(env.player.output.Duration),stat"curse_delay_duration_ms"/1000,stat"skill_curses_cannot_apply_to_targets_above_level"} end
  p.mark=stat"freezing_mark_hit_damage_freeze_multiplier_+%_final" if id=="AssassinsMarkPlayer" then p.mark=stat"skill_buff_grants_enemy_immobilisation_buildup_+%" p.after={{IDX.Weak,RULE.weaktime,1+stat"critical_weakness_effect_+%"/100}} end if p.mark==0 then p.mark=nil end p.dark=stat"support_enter_shadow_gain_darkness_on_entering_stealth"
  if p.dual then p.fan=p.fan+stat"display_hits_X_additional_times_while_dual_wielding" end -- Shadow Extraction hits once more with the main hand
  -- "When Ambushing, both weapons Hit separately with 30% less damage". The calculator gives the average of the two.
  local l=stat"active_skill_damage_+%_final_while_dual_wielding_when_ambushing" if l~=0 then p.both=2*(1+l/100) end
  local v=stat"freezing_mark_damage_buff_damage_%_to_gain_as_cold" if v~=0 then buff("MarkBuff","Gain "..v.."% of Damage as Extra Cold Damage") p.after[1]={IDX.MarkBuff,stat"base_secondary_skill_effect_duration"/1000} end
  p.wilts,p.wild,p.plagues=stat"withered_on_hit_chance_%_for_every_100%_target_ailment_threshold_dealt_as_chaos_damage"/100,stat"support_ignite_proliferation_radius"/10,stat"support_bursting_plague_store_%_poison_applied_magnitude_towards_burst"/100 p.elec=id=="ElectrocutionTrapPlayer"
  p.vamp=stat"support_vampiric_strikes_empower_after_x_ms">0 p.encore=stat"repeat_last_step_of_combo_attack">0 v=stat"support_crescendo_non_final_strike_attack_speed_+%" if v>0 then local had=k.skillModList:Sum("INC",k.skillCfg,"Speed") p.rush=(100+had)/(100+had-v) end
  if stat"support_volcanic_eruption_%_chance_to_trigger_vs_ignited_enemies">0 then for i,x in ipairs(G[g].displaySkillList) do if x.activeEffect.grantedEffect.id=="TriggeredVolcanicEruptionPlayer" then p.erupt=i+(a>=1e6 and 1e6 or 0) end end end
  p.lure=stat"viper_bite_expected_ailment_threshold_%_poison_damage_to_create_serpent"/100
  p.engulf=ENGULF[id] v=stat"support_dark_torture_darkness_cost" if v>0 and p.attack and p.melee then p.torture=v end p.dull=1+stat"skill_count_as_consuming_darkness_amount_+%_final"/100
  p.novas=stat"viper_strike_on_first_hit_from_stealth_empower_the_next_X_melee_attacks_to_trigger_poison_nova"
  v=stat"dark_whispers_cry_gain_all_damage_%_as_chaos" if v~=0 then buff("Whispers","Gain "..v.."% of Damage as Extra Chaos Damage") p.empby=1 end
  v=stat"infernal_cry_exerted_attack_all_damage_%_to_gain_as_fire_%" if v~=0 then buff("Infernal","Gain "..v.."% of Damage as Extra Fire Damage") p.empby=2 end
  v=stat"warcry_intimidate_for_ms" if v~=0 then p.scare,p.empby=v/1000,3 for _,f in ipairs(ALL) do if f.g==g and f.name=="Shockwave" then p.waved=f.a+(a>=1e6 and 1e6 or 0) end end end
  if p.empby then p.emp=math.max(1,math.floor(RULE.power/math.max(1,stat"warcry_empowers_per_X_monster_power")))/(1-stat"chance_for_exerted_attacks_to_not_reduce_count_%"/100) end
  v=stat"enemy_additional_critical_strike_multiplier_against_self" if v~=0 then buff("Snipe",v.."% increased Critical Damage Bonus") p.snipe=true end
  if p.ismark and a>=1e6 then p.mark,p.snipe,p.after=nil,nil,{} end -- ponytail: a Mark is on one enemy, so on packs it only takes time
  p.choice=p.choice or p.empby~=nil or p.snipe -- you press these when they are ready, and go on without them when they are not
  p.multi,p.chainup,p.finds=1+stat"base_number_of_additional_traps_to_attempt_to_throw",stat"support_chain_reaction_damage_+%_final_per_trap_in_stealth_trigger_sequence"/100,stat"apply_X_stacks_of_critical_weakness_on_hit_vs_enemies_on_full_life" if p.finds==0 then p.finds=nil end
  v=stat"contingency_plan_additional_traps_to_attempt_to_throw" if v~=0 then p.choice,p.plan,p.planfor=true,v,stat"base_skill_effect_duration"/1000 end
  v=stat"support_ice_bite_buff_grant_%_added_cold_attack_damage" if v~=0 then buff("IceBite","Attacks Gain "..v.."% of Damage as Extra Cold Damage") table.insert(p.after,{IDX.IceBite,stat"support_ice_bite_base_buff_duration"/1000*(build.configTab.input.enemyIsBoss=="None" and 1 or 1+stat"support_ice_bite_vs_unique_buff_duration_+%_final"/100)}) end
  -- what matters for packs: charges, how fast you still walk, and how many enemies one use reaches
  p.chains=stat"number_of_additional_chains_to_add_after_hitting_the_first_poisoned_target" p.proj=is"Projectile" and not p.trap p.chained=1+stat"support_chain_hit_damage_+%_final_after_chaining"/100 p.pierced=1+stat"support_pierce_projectile_damage_+%_final_if_pierced_enemy"/100 p.later=is"DetonatesAfterTime" p.wide=stat"pestilent_volley_explosion_radius_+_if_target_poisoned"/10 p.dash=p.stealth and stat"shadow_smoke_bomb_travel_distance"/10 or 0 p.resets=stat"skill_reset_a_cooldown_charge_only_from_empty_on_kill_with_any_skill"~=0
  p.hits0=num(env.player.output.AverageDamage)>0 p.cost=p.ismark and num(env.player.output.ManaCost) or nil p.rearm=0 for _,f in ipairs(ALL) do if p.trap and f.g==g and f.a~=a%100 then pickskill(g,f.a+(a>=1e6 and 1e6 or 0)) few(look) local h=build.calcsTab.mainEnv.player.mainSkill if h.skillTypes[SkillType.ThrowsTrap] then k=h p.rearm=h.skillModList:Sum("BASE",h.skillCfg,"HazardRearmChance")
      -- you pay for the throw. The calculator leaves out what the supports of the trap itself add to that. ponytail: passives that make traps cheaper are not seen when they are tried one by one
      local on={} for _,x in ipairs(h.effectList) do on[x.grantedEffect]=true end p.cost=num(build.calcsTab.mainEnv.player.output.ManaCostRaw) for _,x in ipairs(G[g].gemList) do local y=x.gemData and x.gemData.grantedEffect if y and y.support and not on[y] then p.cost=p.cost*(1+num(y.levels[1] and y.levels[1].manaMultiplier)/100) end end p.cost=math.floor(p.cost) end end end
  p.cdmore=k.skillModList and k.skillModList:More(k.skillCfg,"CooldownRecovery") or 1
  -- twice as many uses. The support sits on the throw of a trap, not on its blast
  p.twice=1 local throw={} for _,x in ipairs(k.effectList) do for _,c in ipairs((x.grantedEffect.statSets or {{}})[1].constantStats or {}) do throw[c[1]]=c[2] end for _,id in ipairs((x.grantedEffect.statSets or {{}})[1].stats or {}) do if id=="support_double_number_of_cooldown_uses" then READ[id]=true p.twice=2 end end end
  local function on(id) READ[id]=true return num(throw[id]) end v=on"support_measured_speed_attack_speed_+%_final_per_stack" if v>0 then p.beat={v/100,on"support_measured_speed_maximum_stacks",on"support_measured_speed_disabled_ms"/1000} end
  local o=build.calcsTab.mainEnv.player.output p.uses=math.max(p.multi>1 and 0 or 1,num(o.StoredUses)) p.move=k.skillTypes[SkillType.UsableWhileMoving] and num(o.MovementSpeedWhileUsingSkill)/math.max(num(o.EffectiveMovementSpeedMod),.01) or 0
  if p.orbit then p.move=RULE.vortexwalk p.cost=num(o.ManaPerSecondCost)*p.strikes/math.max(.1,num(o.Speed)) end
  if p.cloud then p.move=0 end return p end -- you jump back, so it does not get you further
function setcombo(text,kind) kind=kind or "boss" SET[kind]=nil CUR=nil use(kind) setflags(FIRST) ON={} local PACK=kind=="pack" and 1e6 or 0 local parts,names,seq,gap={},{},{},0 for _,f in ipairs(ALL) do if not names[f.name] then names[f.name]=true names[#names+1]=f.name end end
  -- Target: The Lord's Labyrinth: every Trap lets a Dart Trap go off. You do not press that, so it is not in the text of a combo, it does not end Stealth, and without a Trap there is none (threw). ponytail: one dart of the cross is taken to hit
  local dart for _,f in ipairs(ALL) do if f.name=="Dart Traps" then dart=f end end
  local function add(f,n) for i,p in ipairs(parts) do if p.g==f.g and p.a==f.a+PACK then p.n=p.n+n return i end end parts[#parts+1]={g=f.g,a=f.a+PACK,n=n,name=f.name,dart=f==dart} return #parts end
  local function stop(m) error("USERMSG "..m.." Skills in this build: "..table.concat(names,", ")..".",0) end
  for w in text:gmatch("[^,;+>\n]+") do w=w:gsub("^%s+",""):gsub("%s+$","") local c=w:match("%s[xX*]%s*(%d+)$") local n=tonumber(c or w:match("^(%d+)%s*[xX*]%s") or 1) w=w:gsub("%s[xX*]%s*%d+$",""):gsub("^%d+%s*[xX*]%s+","")
    if w:lower():match("^dodge") then local d=tonumber(w:match("(%d*%.?%d+)%s*%a*$")) if not d or d<=0 or d>30 then stop("Say how many seconds you dodge, like: Dodge 2s.") end gap=gap+d seq[#seq+1]=-d
    elseif w~="" then local hit,part for _,f in ipairs(ALL) do if f.name:lower()==w:lower() and (not hit or f.d>hit.d) then hit=f elseif f.name:lower():find(w:lower(),1,true) and (not part or f.d>part.d) then part=f end end hit=hit or part
      if not hit then stop("There is no skill called \""..w:sub(1,40).."\".") end if n<1 or n>50 then stop("Use between 1 and 50 of each skill.") end
      if #seq+n>200 then stop("That combo is too long.") end local at,too=add(hit,n),dart and hit.name:find("Trap$") and add(dart,n) for _=1,n do seq[#seq+1]=at seq[#seq+1]=too or nil end end end
  if #parts==0 or #parts>(dart and 9 or 8) then stop("Type 1 to 8 skills, like: Skill A, Skill B x3.") end
  -- Only skills you press, and ones that are always on, may give their buffs, curses or exposure. Freezing Mark is handled in the loop.
  local used={} for _,p in ipairs(parts) do used[p.g]=true end
  local function mute(g) for _,x in ipairs(g.gemList) do x.enableGlobal1=false x.enableGlobal2=false end end
  -- ponytail: packs die before a curse or exposure you press has paid off, so those are left out there. A Mark is only left out once it has been read, since the calculator takes one without its effect for a punch
  if kind=='pack' then for g in pairs(used) do local mark for _,x in ipairs(G[g].gemList) do local e=x.gemData and x.gemData.grantedEffect mark=mark or e and e.skillTypes and e.skillTypes[SkillType.Mark] end if not mark then used[g]=nil end end end
  for i,g in ipairs(G) do if not used[i] and g.enabled~=false then if not lasting(g) then mute(g) end end end
  fresh()
  local best,ail,redo,burns local after={} local emp,nova,emps,waved,snipe,plan,deto,dusk STEALTH,FREEZE,TRAPS,POISON,CLOUDY,CLONES,MARKS,SWARMS=false,false,false,false,false,false,false,false local casts,stabs=0,0
  for _,p in ipairs(parts) do local id=p.g.."/"..p.a if not KNOWN[id] then KNOWN[id]=facts(p.g,p.a) redo=true end for k,v in pairs(KNOWN[id]) do p[k]=v end for _,x in ipairs(p.after) do after[#after+1]=x end local o=ask(p.g,p.a) STEALTH=STEALTH or p.stealth or SHOT and p.eclipse if p.empby and p.empby<3 then emps=emps or {} emps[p.empby]=true end waved=waved or p.waved snipe=snipe or p.snipe plan=plan or p.plan deto=deto or p.deto dusk=dusk or p.torture~=nil emp=emp or p.emp nova=nova or p.nova TRAPS=TRAPS or p.trap CLOUDY=CLOUDY or p.cloud~=nil CLONES=CLONES or p.clone~=nil if not p.instant then casts,stabs=casts+(p.isspell and 1 or 0),stabs+(p.attack and 1 or 0) end
    ail=ail or math.min(100,num(o.IgniteChance))+math.min(100,num(o.PoisonChance))+math.min(100,num(o.BleedChance))>=40 -- ponytail: likely enough to always have been one in the past 8 seconds
    burns=burns or num(o.IgniteChance)>=40 POISON=POISON or num(o.PoisonChance)>0 FREEZE=FREEZE or num(o.FreezeBuildupAvg)>0 redo=redo or p.ismark MARKS=MARKS or p.ismark and PACK==0
    p.big=(p.ismark or p.bare) and 0 or p.strikes*one(o) local d=(PACK>0 and 1 or p.n)*p.big if not best or d>best[1] then best={d,p} end end
  local own=impbonus({}) if own.slink then STEALTH=true end -- hits you take hide you, with or without Shroud
  -- ponytail: "Recently" is 4 seconds, and a Shroud loop takes 6 or more, so this is a bit too kind
  for _,p in ipairs(parts) do if p.mark or p.ismark and PACK>0 or p.hex and p.hex[3]<num(build.calcsTab.mainEnv.enemyLevel) then mute(G[p.g]) p.hex=nil end end
  best[2].main=true local t,puts,takes={},false,false for _,p in ipairs(parts) do if not p.dart then t[#t+1]=p.name..(p.n>1 and " x"..p.n or "") end puts=puts or p.puts>0 takes=takes or p.takes>0 end IMPALE=puts and takes if gap>0 then t[#t+1]=string.format("Dodge %gs",gap) end
  -- ponytail: on a boss with an ailment every hit counts as one on an enemy with ailments, the first of the fight too. On packs none does
  ON.DodgeRolledRecently=gap>0 or nil ON.Extracted=IMPALE or nil ON.Ailment=ail or nil ON.StealthBrokenRecently=STEALTH or nil ON.Alert=STEALTH or nil ON.KillsPoisoned=PACK>0 and POISON or nil for i=1,4 do ON["Cast"..i]=casts>=i or nil ON["Stab"..i]=stabs>=i or nil end for _,x in ipairs(RULE.streaks) do ON["Streak"..x[1]]=streak(PACK>0)>=x[1] or nil end EMPOWERS=nova and STEALTH or emp~=nil ON.Ailing=ail and PACK==0 or nil ON.BoostKills=PACK>0 and own.boost and best[2].strike or nil ON.Lit=burns and PACK>0 or nil ON.Burns=burns and PACK==0 or nil ON.Burning=burns or nil ON.Crowd=PACK>0 or nil ON.Shielded=PACK>0 and num(build.calcsTab.mainEnv.player.output.EnergyShield)>0 or nil ON.KilledRecently=PACK>0 or nil for _,p in ipairs(parts) do if p.attack and p.hits0 and not(p.stealth and PACK>0) then if p.melee then ON.HitMeleeRecently=true elseif p.proj then ON.HitProjectileRecently=true end end end if redo then fresh() end
  local real=STEALTH STEALTH=STEALTH or dusk or false -- lines about Darkness and Ambushes count with Dark Torture too, but it does not hide you
  local s={dusk=dusk,name=table.concat(t," + "),g=best[2].g,a=best[2].a,w=1,parts=parts,seq=seq,gap=gap,stealth=real,emp=emp,emps=emps,waved=waved,snipe=snipe,plan=plan,nova=nova,after=after,kind=kind,deto=deto and real,flags=flags(),on=ON} SET[kind]=s
  -- skills that work without a press. s.aids: the spirit gems among them, see packs.lua
  s.aids={} for i,g in ipairs(G) do for j,k in ipairs(g.enabled~=false and g.displaySkillList or {}) do local e=k.activeEffect local id=e.grantedEffect.id if TRAPS and id=="ReleaseToxinsPlayer" then s.tox={g=i,a=j+PACK} CLOUDY=true elseif TRAPS and id=="TrapConduitBeamPlayer" then s.beam={g=i,a=j+PACK} elseif AIDS[id] then s.aids[AIDS[id]]={g=i,a=j,e=e.grantedEffect,lv=e.level,q=e.quality} end end end s.aids.swarm=s.aids.swarm or SWARM -- SWARM: as if you had it, see combos.lua
  local x=PACK==0 and s.aids.banner if x then buff("Banner",gemstat(x,"base_skill_buff_attack_damage_+%_final_to_apply").."% more Attack Damage",gemstat(x,"base_skill_buff_banner_attack_speed_+%_to_apply").."% increased Attack Speed",gemstat(x,"base_skill_buff_banner_accuracy_+%_to_apply").."% increased Accuracy Rating")
    s.banner={need=gemstat(x,"active_skill_requires_X_glory"),gain=RULE.power*gemstat(x,"active_skill_generates_mp_%_glory_per_attack_hit")/100*(1+gemstat(x,"glory_generated_from_unique_monsters_+%_final")/100),t=x.e.castTime,lasts=gemstat(x,"base_skill_effect_duration")/1000} end
  -- ponytail: what a curse adds is worked out once for these skills, in the order they are typed in. Mana is left out of that, since a curse that is off costs none. Two curses in one combo: only the last one counts, as in the game
  for _,p in ipairs(parts) do if p.hex and PACK==0 then local free=FREEMANA FREEMANA=true local with=whole(s,ask,{}) local gems=G[p.g].gemList local was={} for i,x in ipairs(gems) do was[i]={x.enableGlobal1,x.enableGlobal2} end mute(G[p.g]) fresh() local none=whole(s,ask,{}) FREEMANA=free for i,x in ipairs(gems) do x.enableGlobal1,x.enableGlobal2=was[i][1],was[i][2] end fresh() s.hex={p=p,off=with>0 and math.min(1,none/with) or 1} end end
  x=s.aids.scrap if x then s.scrap=gemstat(x,"surpassing_chance_%_to_gain_x_scrap_part_remnants_on_grenade_or_trap_detonation")/100/gemstat(x,"x_scrap_parts_become_1_ordnance") end
  x=s.aids.cloak if x then s.cloak={gemstat(x,"skill_buff_grants_gain_X_guard_per_darkness_consumed"),gemstat(x,"skill_buff_grants_guard_on_darkness_consumed_duration_ms")/1000} end
  -- the swarms attack who is within 4 metres, always Poison, and break Armour. at: when all of it is gone
  x=s.aids.swarm if x then SWARMS=true local e=data.skills.RavenousSwarmAttack.statSets[1].levels[x.lv][1] local n=gemstat(x,"ravenous_swarm_maximum_swarm_count") look() s.swarm={n=n,at=1+num(build.calcsTab.mainEnv.enemyDB:Sum("BASE",nil,"Armour"))/math.max(1,e*n/data.minions.RavenousSwarm.attackTime)} end return s end
dofile(HERE.."/packs.lua")
-- the combos you typed become the scored entries. audit.lua calls it again after it changed a gem.
-- ALSO: other combos that may turn out better, like "boss:Skill A x3|pack:Skill B". Only opt.lua and buffs.lua read those.
function entries() KNOWN={} SKILLS={} local was={} local function add(text,kind) if text then local s=setcombo(text,kind) SKILLS[#SKILLS+1]=s s.w=env("COMBO") and env("CLEAR") and .5 or 1 for _,n in ipairs{"IMPALE","STEALTH","FREEZE","TRAPS","POISON","CLONES","MARKS","SWARMS"} do was[n]=was[n] or _G[n] _G[n]=was[n] end end end add(env("COMBO"),"boss") add(env("CLEAR"),"pack") for kind,text in (env("ALSO") or ""):gmatch("(%a+):([^|]+)") do add(text,kind) SET[#SKILLS]=SKILLS[#SKILLS] end for i=2,1,-1 do if SKILLS[i] then SET[SKILLS[i].kind]=SKILLS[i] end end PACKS=env("CLEAR")~=nil CUR=nil use(SKILLS[1].kind) CF=build.calcsTab:GetMiscCalculator() end
if env("COMBO") or env("CLEAR") then entries() end
-- damage of one scored entry, and the main skill's full output. calc(g,a,skipEHP) runs the calculator. A fight asks for some numbers twice, and those are only worked out once.
function skilldmg(s,calc,skip,ov) if s.parts then if SET[s.kind]~=s then SET[s.kind]=s CUR=nil end local had={}
    return (s.kind=="pack" and packs or loopdmg)(s,function(g,a,main) local light=skip or not main local k=table.concat({g,a,SHARDS,TALLY[1],TALLY[2]}," ") local h=had[k] if not h or h.light and not light then h={calc(g,a,light)} h.light=light had[k]=h end return h[1],h[2] end,ov) end
  local rate if s.thr then rate=num(calc(s.g,s.thr,true).Speed) end local o=calc(s.g,s.a,skip) return sustained(o,rate),o end
-- What stats that are in no score are measured against, as "name=number": for beside() in advice.py. minute: packs you clear in one
function yardsticks(minute) local p=build.calcsTab.mainEnv.player local m,o,T=p.modDB,p.output,build.itemsTab local f={life=num(o.Life),es=num(o.EnergyShield),rarity=m:Sum("INC",nil,"LootRarity"),stun=num(o.Life)+m:Sum("BASE",nil,"StunThreshold"),stuninc=m:Sum("INC",nil,"StunThreshold"),ail=m:Sum("BASE",nil,"AilmentThreshold"),ailinc=m:Sum("INC",nil,"AilmentThreshold"),
    shield=num(o.EnergyShieldRecharge)/(1+m:Sum("INC",nil,"EnergyShieldRecharge")/100),kills=num(minute)/60*(PACK.n[1]+PACK.n[2]+PACK.n[3])/3}
  for _,s in pairs(T.slots) do local d=(T.items[s.selItemId] or {}).flaskData if d and not s.inactive then local k=d.lifeTotal and "life" or "mana" f[k.."drink"]=d.lifeTotal or d.manaTotal f[k.."cost"]=d.chargesUsed end end
  local t={} for k,v in pairs(f) do t[#t+1]=string.format("%s=%.3f",k,num(v)) end table.sort(t) return table.concat(t,";") end
