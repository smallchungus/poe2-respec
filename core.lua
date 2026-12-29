-- Shared engine for any class: loads a build, finds its damage skills, scores passive changes.
HERE=LIB:gsub('/lib.lua','')
local env=function(k,d) local v=os.getenv(k) if v==nil or v=="" then return d end return v end
function readfile(p) local f=assert(io.open(p,"rb"),p) local t=f:read("*a") f:close() return t end
-- Lines that only count at certain moments of a combo. Path of Building does not read them, so hand it the bonus with a condition. ON holds the
-- conditions the combo meets all the time. The ones in CONDS hold for single uses: "a" + 10000 x index switches one on for one calculation.
CONDS={"Ambushing","MarkBuff","IceBite"} ON={}
local LINES={{"(%d+)%% increased damage with ambushing skills$","Damage","INC","Ambushing"},{"(%d+)%% increased critical hit chance with ambushing skills$","CritChance","INC","Ambushing"},{"(%d+)%% increased critical damage bonus with ambushing skills$","CritMultiplier","INC","Ambushing"},
  {"(%d+)%% increased damage if your hits have extracted impale in the past 8 seconds$","Damage","INC","Extracted"},{"(%d+)%% increased damage if you've inflicted a damaging ailment in the past 8 seconds$","Damage","INC","Ailment"},{"(damage) of ambushing hits with this weapon is lucky$","LuckyHitsChance","BASE","Ambushing",true}}
local function clean(l) return (l:lower():gsub("%b{}",""):gsub("^%s*%+?","")) end
local function when(c) return {type="Condition",var=c} end
function condline(l) l=clean(l) for _,x in ipairs(LINES) do local v=l:match("^"..x[1]) if v then return x,tonumber(v) or 100 end end end
do local parse=modLib.parseMod modLib.parseMod=function(l,...) local x,v=condline(l) if not x then return parse(l,...) end
    -- the calculator does not know which hand strikes when it asks for luck, so each of two weapons gives half
    if x[5] then return {modLib.createMod(x[2],x[3],v,"",when(x[4])),modLib.createMod(x[2],x[3],-v/2,"",when(x[4]),when("DualWielding"))} end return {modLib.createMod(x[2],x[3],v,"",when(x[4]))} end end
local IN=env("IN"); ISJSON=IN:match("%.json$")~=nil
function out() build.buildFlag=true runCallback("OnFrame") return build.calcsTab.mainOutput end
if ISJSON then loadBuildFromJSON(readfile(IN)) else loadBuildFromXML(readfile(IN),"b") end
runCallback("OnFrame")
local I=build.configTab.input
if ISJSON then I.enemyLevel=build.characterLevel I.enemyIsBoss="Boss" I.conditionHitRecently=true end
if (out().CritChance or 0)>=10 then I.conditionCritRecently=true end -- stops "no recent crit" bonuses counting as always on
build.configTab:BuildModList() out()
sp=build.spec G=build.skillsTab.socketGroupList
for _,n in pairs(sp.nodes) do for _,l in ipairs(n.sd or {}) do local x,v=condline(l) if x then n.modList:NewMod(x[2],x[3],v,"Combo",when(x[4])) end end end
do local make=build.calcsTab.GetMiscCalculator build.calcsTab.GetMiscCalculator=function(self) local f,base=make(self)
    return function(ov,...) local c={NOW} for k in pairs(ON) do c[#c+1]=k end if #c>0 then local x={} for k,v in pairs(ov or {}) do x[k]=v end x.conditions=c ov=x end return f(ov,...) end,base end end
local AG=not ISJSON and build.mainSocketGroup or nil local AS=AG and G[AG] and G[AG].mainActiveSkill -- the skill the build's author picked
-- Traps can only be thrown with a trap weapon. Path of Building does not know, and would throw them with the other weapon set.
do local has={} for _,s in pairs(build.itemsTab.slots) do local it=s.weaponSet and build.itemsTab.items[s.selItemId] if it and it.type=="Trap" then has[s.weaponSet]=true end end
  for _,g in ipairs(G) do local trap,ok for _,x in ipairs(g.gemList) do if x.gemData and x.gemData.tags and x.gemData.tags.trap then trap=true end end
    for n=1,3 do ok=ok or has[n] and g["set"..n]~=false end if trap and ok then for n=1,3 do if not has[n] then g["set"..n]=false end end end end out() end
CF=build.calcsTab:GetMiscCalculator()
function num(x) x=tonumber(x) or 0 if x~=x then return 0 end return math.min(x,1e12) end
-- Some skills have separate parts, such as the blast from popping a Freeze. "a" + 100 x part picks one of those.
POP={ConcussiveTrapPlayer={freeze=2,ignite=3}}
EXTRA={FreezingTrapPlayer={part=2,n=6}} -- "Creates 6 small explosions"
local SPLIT={} for i,g in ipairs(G) do for _,x in ipairs(g.gemList) do for _,ge in ipairs(x.gemData and x.gemData.grantedEffectList or {}) do if POP[ge.id] or EXTRA[ge.id] then SPLIT[i]=SPLIT[i] or {} table.insert(SPLIT[i],{gem=x,id=ge.id,was=x.statSet and x.statSet[ge.id]}) end end end end
function pickskill(g,a) NOW=a and CONDS[math.floor(a/1e4)] a=a and a%1e4 local part=a and math.floor(a/100) or 0 a=a and a%100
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
do local found,all={},{}
  for i,g in ipairs(G) do if g.enabled~=false and g.slotEnabled~=false and g.gemList[1] then
    pickskill(i,1) CF({},false,nil,true) out()
    local n=g.displaySkillList and #g.displaySkillList or 0 local best,thr
    for a=1,n do local s=g.displaySkillList[a] pickskill(i,a) local ok,o=pcall(CF,{},false,nil,true)
      all[#all+1]={g=i,a=a,d=ok and sustained(o) or 0,name=s.activeEffect.grantedEffect.name}
      if ok then local e=s.activeEffect.grantedEffect
        if num(o.AverageDamage)==0 and num(o.Cooldown)>0 and num(o.Speed)>0 then thr=a end
        local d=sustained(o) if d>0 and (not best or d>best.d) then best={g=i,a=a,d=d,name=e.name} end end end
    if best then if thr and thr~=best.a then pickskill(i,thr) local r=num(CF({},false,nil,true).Speed) pickskill(i,best.a) best.thr=thr best.d=sustained(CF({},false,nil,true),r) end found[#found+1]=best end end end
  table.sort(found,function(x,y) return x.d>y.d end)
  local want=env("SKILL") local seen={} local a
  if AG and G[AG] and not want then pickskill(AG,AS) local o=CF({},false,nil,true) out() local x=G[AG].displaySkillList and G[AG].displaySkillList[AS]
    a={g=AG,a=AS,d=sustained(o),name=x and x.activeEffect.grantedEffect.name or "?",w=1}
    for _,f in ipairs(found) do if f.g==AG and f.a==AS then a=f a.w=1 end end end
  if a and a.d>0 then SKILLS[1]=a else
  if want then for _,f in ipairs(found) do if f.name:lower()==want:lower() and #SKILLS==0 then SKILLS[1]=f f.w=1 end end assert(#SKILLS==1,"skill not found: "..want)
  else for _,f in ipairs(found) do if #SKILLS<3 and not seen[f.name] and f.d>=found[1].d*.2 then seen[f.name]=true SKILLS[#SKILLS+1]=f end end
    local t=0 for _,f in ipairs(SKILLS) do t=t+f.d end for _,f in ipairs(SKILLS) do f.w=f.d/t end end end
  FOUND=found ALL=all
end
-- Impale: Path of Building has no PoE 2 version yet, so the combo score adds it from the game's own text.
-- A hit stores 30% of its physical damage before armour, times magnitude. An attack that cannot Impale takes one out and adds it to its hit.
local PAT={{"(%d+)%% increased impale magnitude$","mag"},{"(%d+)%% increased magnitude of impales inflicted with spells$","spell"},{"(%d+)%% surpassing chance to extract an additional impale$","more"},{"(%d+) to maximum darkness$","dark"},{"enemies are intimidated for (%d+) seconds when you immobilise them$","intim"},{"traps have (%d+)%% surpassing chance to rearm$","rearm"},
  {"(%d+)%% increased cooldown recovery rate$","cdr"},{"(%d+)%% increased cooldown recovery rate for throwing traps$","trapcdr"}} -- these two are for the cooldown of traps, which the calculator does not report
function impline(l) l=clean(l) for _,p in ipairs(PAT) do local v=l:match("^"..p[1]) if v then return p[2],tonumber(v) end end end
-- Is this line in the score of the current combo? nil: an ordinary line, ask Path of Building
function counted(l) local x=condline(l) if x then return ON[x[4]] or x[4]=="Ambushing" and STEALTH or false end
  local k=impline(l) if k=="cdr" or k=="trapcdr" then return nil elseif k=="rearm" then return TRAPS or false elseif k then return k=="dark" and STEALTH or k=="intim" and FREEZE or k~="dark" and k~="intim" and IMPALE or false end end
local function impsum(t,lines,sign) for _,l in ipairs(lines or {}) do local k,v=impline(type(l)=="table" and (l.range and itemLib.applyRange(l.line,l.range,l.valueScalar,l.corruptedRange) or l.line or "") or l) if k then t[k]=(t[k] or 0)+sign*v end end return t end
local function itemlines(t,item,sign) if item then for _,k in ipairs{"enchantModLines","runeModLines","implicitModLines","explicitModLines"} do impsum(t,item[k],sign) end end return t end
-- total bonuses of the kinds in PAT with some passives or one item changed
function impbonus(ov) local t={} for _,n in pairs(sp.allocNodes) do impsum(t,n.sd,1) end for _,s in pairs(build.itemsTab.slots) do if not s.inactive then itemlines(t,build.itemsTab.items[s.selItemId],1) end end
  for n in pairs(ov.addNodes or {}) do impsum(t,n.sd,1) end for n in pairs(ov.removeNodes or {}) do impsum(t,n.sd,-1) end
  if ov.repSlotName then itemlines(t,build.itemsTab.items[build.itemsTab.slots[ov.repSlotName].selItemId],-1) itemlines(t,ov.repItem,1) end return t end
-- One loop of a combo: all damage divided by all time. get(g,a,main) returns the calculator's output for one skill.
function one(o) return num(o.Speed)>0 and num(o.TotalDPS)/num(o.Speed) or num(o.AverageDamage) end
-- Stealth: Traps and Marks keep it, any other skill ends it. An Attack that ends it is an Ambush: it spends all Darkness for 2% more damage each,
-- and if it is Melee, Shades repeat it for half. Cooldowns stand still while hidden, but entering gives every Trap one use back.
-- ponytail: a Shade is taken to be in range and alive (6 seconds) when you strike.
local function stealth(s,B) local hid,shade,dark,cap,hidden,enter=false,0,0,30+(B.dark or 0),0,0 for _,p in ipairs(s.parts) do p.amb,p.ambx=0,0 end
  for lap=1,2 do hidden,enter=0,0 for _,i in ipairs(s.seq) do local p=s.parts[i] or {} local t=i<0 and -i or p.t/p.n
      if p.stealth then hid,shade,enter=true,math.min(3,shade+1),enter+1 dark=math.min(cap,dark+p.dark)
      elseif hid and (i<0 or p.trap or p.ismark) then hidden=hidden+t
      elseif hid then hid=false if p.attack then if lap==2 then p.amb=p.amb+1 p.ambx=p.ambx+(1+dark*.02)*(1+(p.melee and shade*.5 or 0)) end dark=0 end shade=0 end end end
  return hidden,enter end
local function cdr(B,p) return (B.cdr or 0)+(p.trap and B.trapcdr or 0) end
function loopdmg(s,get,ov) local B=s.B or impbonus(ov) local gap=s.gap or 0 local dmg,time,wait,dot,put,stored,want,main=0,gap,0,0,0,0,0,nil local O,cold,mark,burn,poi,pdur={},0,nil,0,0,0 local mp
  for i,p in ipairs(s.parts) do local o=p.mark and {} or get(p.g,p.a,p.main) O[i]=o if p.main then main,mp=o,p end end
  for i,p in ipairs(s.parts) do local o=O[i] p.cool=num(o.TrapCooldown)>0 and num(o.TrapCooldown) or num(o.Cooldown)>0 and num(o.Cooldown) or p.cd/(1+(p.cdinc+cdr(B,p))/100)
    -- ponytail: a rearmed trap goes off again after 4 seconds, taken to hit. Its second rearm is left out.
    local again=p.trap and 1+(B.rearm or 0)/100 or 1
    -- ponytail: an attack held back by its cooldown is given the main skill's time, since the calculator only reports the cooldown
    local t=num(o.CastRate)>0 and 1/num(o.CastRate) or num(o.Speed)>0 and (num(o.Cooldown)>0 and num(o.Speed)<=1.01/num(o.Cooldown) and num(main.Speed)>0 and 1/num(main.Speed) or 1/num(o.Speed)) or p.time
    local hit,chill=one(o),num(o.FreezeBuildupAvg) if p.extra then local x=get(p.g,p.a+100*p.extra.part,false) hit=hit+one(x)*p.extra.n chill=chill+num(x.FreezeBuildupAvg)*p.extra.n end
    p.hit=hit*p.strikes*again p.use=p.hit*p.n p.t=t*p.strikes*p.n time=time+p.t cold=cold+chill*p.strikes*p.n*again mark=p.mark or mark
    p.ign=math.min(num(o.IgniteDPS),num(o.TotalDotDPS)) p.burn=num(o.IgniteDuration) burn=math.max(burn,p.ign) dot=math.max(dot,num(o.TotalDotDPS)-p.ign)
    p.hits=p.n*p.strikes*again*num(o.HitChance or 100)/100 poi=poi+p.hits*math.min(1,num(o.PoisonChance)/100) pdur=math.max(pdur,num(o.PoisonDuration)) p.ext=0
    if p.puts>0 then local k=p.hits*p.puts put=put+k stored=stored+k*num(o.PhysicalStoredCombinedAvg)*.3*(1+(p.inc+(B.mag or 0)+(p.spell and B.spell or 0))/100)*p.more
    elseif p.takes>0 then p.ext=p.hits*(p.takes+(B.more or 0)/100) want=want+p.ext end end
  local hidden,enter=0,0 if s.stealth then hidden,enter=stealth(s,B) for i,p in ipairs(s.parts) do if p.both then p.less=num(O[i].OffHand and O[i].OffHand.AverageDamage)>0 and p.both or 1 end end for i,p in ipairs(s.parts) do if p.both and p.takes>0 then local k=p.amb*p.strikes*(p.less-1>.01 and 1 or 0)*num(O[i].HitChance or 100)/100*(p.takes+(B.more or 0)/100) p.ext=p.ext+k want=want+k end end end
  for _,p in ipairs(s.parts) do if p.cool>0 then wait=math.max(wait,math.max(0,p.n-(p.trap and enter or 0))*p.cool+hidden) end
    if (p.amb or 0)>0 then local x=one(get(p.g,p.a+1e4,false))*p.strikes*p.less p.boost=x*p.ambx/p.amb/math.max(p.hit,1) p.use=p.use+x*p.ambx-p.hit*p.amb end end
  local T=math.max(time,wait,1e-3)
  -- ponytail: poison and other stacks are cut by the share of time spent dodging. Too harsh for long bleeds, model durations if that matters.
  dot=dot*(1-gap/T)
  -- Burn: walk the loop in the order it was typed. The strongest Ignite lasts until it runs out or is popped. The second lap is the one that counts.
  local now,til,lit=0,-1,0 for _,p in ipairs(s.parts) do p.pops=0 end
  for lap=1,2 do for _,i in ipairs(s.seq) do local p=s.parts[i] or {} local e=now+(i<0 and -i or p.t/p.n)*T/math.max(time,1e-3) if lap==2 then lit=lit+math.max(0,math.min(e,til)-now) end now=e
    if p.pop and p.pop.ignite and til>now then til=now if lap==2 then p.pops=p.pops+1 end elseif burn>0 and (p.ign or 0)>=burn*.5 then til=now+p.burn end end end
  -- Freeze: 100% buildup, or 70% on a boss with Freezing Mark. A boss can be popped 3 times per Freeze.
  -- ponytail: buildup counts as 0 for 14 seconds after a Freeze, players report it is much slower then. Replace when the real rule is known.
  local ice=cold*(1+(mark or 0)/100)/T local thaw=ice>0 and (mark and 70 or 100)/ice+14 or 0 local most=build.configTab.input.enemyIsBoss=="None" and 1 or 3
  local got=math.min(put,want) local shards=0
  for i,p in ipairs(s.parts) do if p.pop then p.shatters=thaw>0 and math.min(p.n,T/thaw*math.min(most,p.n*math.max(1,4/T))) or 0
      if p.pops>0 then p.use=p.use+p.pops*one(get(p.g,p.a+100*p.pop.ignite,false)) end if p.shatters>0 then p.use=p.use+p.shatters*one(get(p.g,p.a+100*p.pop.freeze,false)) end end
    -- ponytail: Ice Fragments fly out in a cone, so one per trap is taken to hit
    if p.frag and got>0 and p.ext>0 then p.frags=math.min(p.hits,got*p.ext/want) local x=p.frags*one(get(p.g,p.frag,false)) p.use=p.use+x shards=shards+x end dmg=dmg+p.use end
  dot=dot+burn*lit/T
  -- Buffs that start with a Freeze. ponytail: measured on the main skill and given to all of them.
  local after=0 if thaw>0 then after=math.min(1,(B.intim or 0)/thaw)*.1 for _,x in ipairs(s.after or {}) do after=after+math.min(1,x[2]/thaw)*(one(get(mp.g,mp.a+1e4*x[1],false))/math.max(one(main),1)-1) end end dmg=dmg*(1+after)
  local h=main.MainHand or main local keep=num(h.PhysicalStoredHitAvg)>0 and math.min(1,num(h.PhysicalHitAverage)/num(h.PhysicalStoredHitAvg)) or 1
  -- Taking an Impale out of a Poisoned enemy also sets off an explosion of the same size.
  local sick=1-math.exp(-poi/T*pdur) local imp=put>0 and got*stored/put*keep*(1+sick) or 0 dmg=dmg+imp
  s.info={time=T,busy=time,gap=gap,imp=imp/math.max(dmg,1),dmg=dmg,put=put,want=want,dot=dot/math.max(dot+dmg/T,1),thaw=thaw,after=after,sick=put>0 and sick or 0,shards=shards/math.max(dmg,1),hidden=hidden,enter=enter} return dmg/T+dot,main end
-- "Shrapnel Trap, Dagger Stab x4" -> one scored entry. May be called again with another combo.
MUTED={} function unmute() for _,m in ipairs(MUTED) do m[1].enableGlobal1=m[2] m[1].enableGlobal2=m[3] end MUTED={} end
local ADDED={} local function buff(cond,text) if ADDED[cond] then return end ADDED[cond]=true
  for _,n in pairs(sp.allocNodes) do if n.type=="ClassStart" then for _,m in ipairs(modLib.parseMod(text) or {}) do m[#m+1]=when(cond) n.modList:AddMod(m) end return end end end
-- What the loop needs to know about one skill, read once from its own text and numbers
KNOWN={} local function facts(g,a) local p={g=g,a=a} pickskill(g,a) out() local env=build.calcsTab.mainEnv local k=env.player.mainSkill local e=k.activeEffect local id=e.grantedEffect.id local function is(t) return k.skillTypes[SkillType[t]] and true or false end
  p.strikes=k.skillData.averageBurstHits or 1 p.time=num(e.grantedEffect.castTime) p.puts,p.inc,p.more,p.takes,p.spell=0,0,1,is"Attack" and 1 or 0,not is"Attack"
  p.attack,p.melee,p.trap,p.ismark,p.stealth,p.dark,p.less=is"Attack",is"Melee",is"Trapped" or is"ThrowsTrap",is"Mark",is"GrantsStealth",0,1 p.still=not(p.trap or p.ismark or p.stealth or is"UsableWhileMoving" or is"Travel")
  p.pop=POP[id] p.extra=EXTRA[id] p.after={} if id=="FreezingTrapPlayer" then for _,f in ipairs(ALL) do if f.g==g and f.name=="Ice Fragments" then p.frag=f.a end end end
  local lv=e.grantedEffect.levels and e.grantedEffect.levels[e.level or 1] p.cd=lv and num(lv.cooldown) or 0 local block
  -- a trap's cooldown belongs to the throw, a second effect of the same gem
  local gem=e.srcInstance and e.srcInstance.gemData for _,ge in ipairs(gem and gem.grantedEffectList or {}) do local l=ge.levels and ge.levels[e.level or 1] p.cd=math.max(p.cd,l and num(l.cooldown) or 0) end
  p.cdinc=env.player.modDB:Sum("INC",p.trap and {keywordFlags=KeywordFlag.Trap} or nil,"CooldownRecovery")-cdr(impbonus({}),p) local S={} -- what does not come from the lines in PAT
  for _,x in ipairs(k.effectList) do local ss=(x.grantedEffect.statSets or {})[x.statSet and x.statSet.index or 1] or {} local function add(id,v) v=num(v) S[id]=(S[id] or 0)+v if id=="active_skill_impale_magnitude_+%_final" then p.more=p.more*(1+v/100) elseif id=="cannot_extract_impale" then block=true end end
    for _,c in ipairs(ss.constantStats or {}) do add(c[1],c[2]) end local L=ss.levels and ss.levels[x.level or 1] for i,id in ipairs(ss.stats or {}) do if id:find("impale") or id:find("freezing_mark") or id:find("ice_bite") or id:find("ambushing") or id:find("entering_stealth") then add(id,L and L[i] or 1) end end end
  local function stat(id) return S[id] or 0 end p.puts=stat"inflict_impale_X_times_on_hit" p.inc=stat"impale_magnitude_+%" p.takes=p.takes+stat"extract_up_to_X_additional_impale_stacks_on_hit" if block or p.puts>0 then p.takes=0 end
  p.mark=S["freezing_mark_hit_damage_freeze_multiplier_+%_final"] p.dark=stat"support_enter_shadow_gain_darkness_on_entering_stealth"
  -- "When Ambushing, both weapons Hit separately with 30% less damage". The calculator gives the average of the two.
  local l=S["active_skill_damage_+%_final_while_dual_wielding_when_ambushing"] if l then p.both=2*(1+l/100) end
  local v=S["freezing_mark_damage_buff_damage_%_to_gain_as_cold"] if v then buff("MarkBuff","Gain "..v.."% of Damage as Extra Cold Damage") p.after[1]={2,stat"base_secondary_skill_effect_duration"/1000} end
  v=S["support_ice_bite_buff_grant_%_added_cold_attack_damage"] if v then buff("IceBite","Attacks Gain "..v.."% of Damage as Extra Cold Damage") table.insert(p.after,{3,stat"support_ice_bite_base_buff_duration"/1000*(build.configTab.input.enemyIsBoss=="None" and 1 or 1+stat"support_ice_bite_vs_unique_buff_duration_+%_final"/100)}) end
  return p end
function setcombo(text) unmute() ON={} local parts,names,seq,gap={},{},{},0 for _,f in ipairs(ALL) do if not names[f.name] then names[f.name]=true names[#names+1]=f.name end end
  local function stop(m) error("USERMSG "..m.." Skills in this build: "..table.concat(names,", ")..".",0) end
  for w in text:gmatch("[^,;+>\n]+") do w=w:gsub("^%s+",""):gsub("%s+$","") local c=w:match("%s[xX*]%s*(%d+)$") local n=tonumber(c or w:match("^(%d+)%s*[xX*]%s") or 1) w=w:gsub("%s[xX*]%s*%d+$",""):gsub("^%d+%s*[xX*]%s+","")
    if w:lower():match("^dodge") then local d=tonumber(w:match("(%d*%.?%d+)%s*%a*$")) if not d or d<=0 or d>30 then stop("Say how many seconds you dodge, like: Dodge 2s.") end gap=gap+d seq[#seq+1]=-d
    elseif w~="" then local hit,part for _,f in ipairs(ALL) do if f.name:lower()==w:lower() and (not hit or f.d>hit.d) then hit=f elseif f.name:lower():find(w:lower(),1,true) and (not part or f.d>part.d) then part=f end end hit=hit or part
      if not hit then stop("There is no skill called \""..w:sub(1,40).."\".") end if n<1 or n>50 then stop("Use between 1 and 50 of each skill.") end
      local old for _,p in ipairs(parts) do if p.g==hit.g and p.a==hit.a then old=p end end if #seq+n>200 then stop("That combo is too long.") end if old then old.n=old.n+n else parts[#parts+1]={g=hit.g,a=hit.a,n=n,name=hit.name} end
      local at for i,p in ipairs(parts) do if p.g==hit.g and p.a==hit.a then at=i end end for _=1,n do seq[#seq+1]=at end end end
  if #parts==0 or #parts>8 then stop("Type 1 to 8 skills, like: Skill A, Skill B x3.") end
  -- Only skills you press, and ones that are always on, may give their buffs, curses or exposure. Freezing Mark is handled in the loop.
  local used={} for _,p in ipairs(parts) do used[p.g]=true end
  local function mute(g) for _,x in ipairs(g.gemList) do MUTED[#MUTED+1]={x,x.enableGlobal1,x.enableGlobal2} x.enableGlobal1=false x.enableGlobal2=false end end
  for i,g in ipairs(G) do if not used[i] and g.enabled~=false then local on for _,k in ipairs(g.displaySkillList or {}) do on=on or k.skillTypes[SkillType.Persistent] or k.skillTypes[SkillType.HasReservation] end if not on then mute(g) end end end
  out() CF=build.calcsTab:GetMiscCalculator()
  local best,ail,redo local after={} STEALTH,FREEZE,TRAPS=false,false,false
  for _,p in ipairs(parts) do local id=p.g.."/"..p.a if not KNOWN[id] then KNOWN[id]=facts(p.g,p.a) redo=true end for k,v in pairs(KNOWN[id]) do p[k]=v end for _,x in ipairs(p.after) do after[#after+1]=x end pickskill(p.g,p.a) local o=CF({},false,nil,true) STEALTH=STEALTH or p.stealth TRAPS=TRAPS or p.trap
    ail=ail or math.min(100,num(o.IgniteChance))+math.min(100,num(o.PoisonChance))+math.min(100,num(o.BleedChance))>=40 -- ponytail: likely enough to always have been one in the past 8 seconds
    FREEZE=FREEZE or num(o.FreezeBuildupAvg)>0 redo=redo or p.mark
    local d=p.n*p.strikes*one(o) if not best or d>best[1] then best={d,p} end end
  -- ponytail: "Recently" is 4 seconds, and a Shroud loop takes 6 or more, so this is a bit too kind
  for _,p in ipairs(parts) do if p.mark then mute(G[p.g]) end end
  best[2].main=true local t,puts,takes={},false,false for i,p in ipairs(parts) do t[i]=p.name..(p.n>1 and " x"..p.n or "") puts=puts or p.puts>0 takes=takes or p.takes>0 end IMPALE=puts and takes if gap>0 then t[#t+1]=string.format("Dodge %gs",gap) end
  ON.Extracted=IMPALE or nil ON.Ailment=ail or nil ON.StealthBrokenRecently=STEALTH or nil if redo then out() CF=build.calcsTab:GetMiscCalculator() end
  return {name=table.concat(t," + "),g=best[2].g,a=best[2].a,w=1,parts=parts,seq=seq,gap=gap,stealth=STEALTH,after=after} end
if env("COMBO") then SKILLS={setcombo(env("COMBO"))} end
-- damage of one scored entry, and the main skill's full output. calc(g,a,skipEHP) runs the calculator.
function skilldmg(s,calc,skip,ov) if s.parts then return loopdmg(s,function(g,a,main) return calc(g,a,skip or not main) end,ov) end
  local rate if s.thr then rate=num(calc(s.g,s.thr,true).Speed) end local o=calc(s.g,s.a,skip) return sustained(o,rate),o end
