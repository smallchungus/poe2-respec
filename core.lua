-- Shared engine for any class: loads a build, finds its damage skills, scores passive changes.
HERE=LIB:gsub('/lib.lua','')
local env=function(k,d) local v=os.getenv(k) if v==nil or v=="" then return d end return v end
function readfile(p) local f=assert(io.open(p,"rb"),p) local t=f:read("*a") f:close() return t end
local IN=env("IN"); ISJSON=IN:match("%.json$")~=nil
function out() build.buildFlag=true runCallback("OnFrame") return build.calcsTab.mainOutput end
if ISJSON then loadBuildFromJSON(readfile(IN)) else loadBuildFromXML(readfile(IN),"b") end
runCallback("OnFrame")
local I=build.configTab.input
if ISJSON then I.enemyLevel=build.characterLevel I.enemyIsBoss="Boss" I.conditionHitRecently=true end
if (out().CritChance or 0)>=10 then I.conditionCritRecently=true end -- stops "no recent crit" bonuses counting as always on
build.configTab:BuildModList() out()
sp=build.spec G=build.skillsTab.socketGroupList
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
function pickskill(g,a) local part=a and math.floor(a/100) or 0 a=a and a%100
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
local PAT={{"(%d+)%% increased impale magnitude$","mag"},{"(%d+)%% increased magnitude of impales inflicted with spells$","spell"},{"(%d+)%% surpassing chance to extract an additional impale$","more"},{"(%d+)%% increased damage if your hits have extracted impale in the past 8 seconds$","dmg"}}
function impline(l) l=l:lower():gsub("%b{}",""):gsub("^%s*%+?","") for _,p in ipairs(PAT) do local v=l:match("^"..p[1]) if v then return p[2],tonumber(v) end end end
local function impsum(t,lines,sign) for _,l in ipairs(lines or {}) do local k,v=impline(type(l)=="table" and (l.line or "") or l) if k then t[k]=(t[k] or 0)+sign*v end end return t end
local function itemlines(t,item,sign) if item then for _,k in ipairs{"enchantModLines","runeModLines","implicitModLines","explicitModLines"} do impsum(t,item[k],sign) end end return t end
-- total Impale bonuses with some passives or one item changed
function impbonus(ov) local t={} for _,n in pairs(sp.allocNodes) do impsum(t,n.sd,1) end for _,s in pairs(build.itemsTab.slots) do if not s.inactive then itemlines(t,build.itemsTab.items[s.selItemId],1) end end
  for n in pairs(ov.addNodes or {}) do impsum(t,n.sd,1) end for n in pairs(ov.removeNodes or {}) do impsum(t,n.sd,-1) end
  if ov.repSlotName then itemlines(t,build.itemsTab.items[build.itemsTab.slots[ov.repSlotName].selItemId],-1) itemlines(t,ov.repItem,1) end return t end
-- One loop of a combo: all damage divided by all time. get(g,a,main) returns the calculator's output for one skill.
local function one(o) return num(o.Speed)>0 and num(o.TotalDPS)/num(o.Speed) or num(o.AverageDamage) end
function loopdmg(s,get,ov) local B=impbonus(ov) local gap=s.gap or 0 local dmg,time,wait,dot,put,stored,want,main=0,gap,0,0,0,0,0,nil local O,cold,mark,burn={},0,nil,0
  for i,p in ipairs(s.parts) do local o=p.mark and {} or get(p.g,p.a,p.main) O[i]=o if p.main then main=o end end
  for i,p in ipairs(s.parts) do local o=O[i] local cd=num(o.TrapCooldown)>0 and num(o.TrapCooldown) or num(o.Cooldown)>0 and num(o.Cooldown) or p.cd
    -- ponytail: an attack held back by its cooldown is given the main skill's time, since the calculator only reports the cooldown
    local t=num(o.CastRate)>0 and 1/num(o.CastRate) or num(o.Speed)>0 and (num(o.Cooldown)>0 and num(o.Speed)<=1.01/num(o.Cooldown) and num(main.Speed)>0 and 1/num(main.Speed) or 1/num(o.Speed)) or p.time
    local hit,chill=one(o),num(o.FreezeBuildupAvg) if p.extra then local x=get(p.g,p.a+100*p.extra.part,false) hit=hit+one(x)*p.extra.n chill=chill+num(x.FreezeBuildupAvg)*p.extra.n end
    p.use=hit*p.strikes*p.n p.t=t*p.strikes*p.n time=time+p.t wait=math.max(wait,p.n*cd) cold=cold+chill*p.strikes*p.n mark=p.mark or mark
    p.ign=math.min(num(o.IgniteDPS),num(o.TotalDotDPS)) p.burn=num(o.IgniteDuration) burn=math.max(burn,p.ign) dot=math.max(dot,num(o.TotalDotDPS)-p.ign)
    local hits=p.n*p.strikes*num(o.HitChance or 100)/100
    if p.puts>0 then local k=hits*p.puts put=put+k stored=stored+k*num(o.PhysicalStoredCombinedAvg)*.3*(1+(p.inc+(B.mag or 0)+(p.spell and B.spell or 0))/100)*p.more
    elseif p.takes>0 then want=want+hits*(p.takes+(B.more or 0)/100) end end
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
  for i,p in ipairs(s.parts) do if p.pop then p.shatters=thaw>0 and math.min(p.n,T/thaw*math.min(most,p.n*math.max(1,4/T))) or 0
      if p.pops>0 then p.use=p.use+p.pops*one(get(p.g,p.a+100*p.pop.ignite,false)) end if p.shatters>0 then p.use=p.use+p.shatters*one(get(p.g,p.a+100*p.pop.freeze,false)) end end dmg=dmg+p.use end
  dot=dot+burn*lit/T
  local got=math.min(put,want) local h=main.MainHand or main local keep=num(h.PhysicalStoredHitAvg)>0 and math.min(1,num(h.PhysicalHitAverage)/num(h.PhysicalStoredHitAvg)) or 1
  local imp=put>0 and got*stored/put*keep or 0 dmg=dmg+imp
  s.info={time=T,busy=time,gap=gap,imp=imp/math.max(dmg,1),dmg=dmg,put=put,want=want,dot=dot/math.max(dot+dmg/T,1),thaw=thaw} return dmg/T+dot,main end
-- "Shrapnel Trap, Dagger Stab x4" -> one scored entry in SKILLS
local text=env("COMBO")
if text then local parts,names,seq,gap={},{},{},0 for _,f in ipairs(ALL) do if not names[f.name] then names[f.name]=true names[#names+1]=f.name end end
  local function stop(m) error("USERMSG "..m.." Skills in this build: "..table.concat(names,", ")..".",0) end
  for w in text:gmatch("[^,;+>\n]+") do w=w:gsub("^%s+",""):gsub("%s+$","") local c=w:match("%s[xX*]%s*(%d+)$") local n=tonumber(c or w:match("^(%d+)%s*[xX*]%s") or 1) w=w:gsub("%s[xX*]%s*%d+$",""):gsub("^%d+%s*[xX*]%s+","")
    if w:lower():match("^dodge") then local d=tonumber(w:match("(%d*%.?%d+)%s*%a*$")) if not d or d<=0 or d>30 then stop("Say how many seconds you dodge, like: Dodge 2s.") end gap=gap+d seq[#seq+1]=-d
    elseif w~="" then local hit,part for _,f in ipairs(ALL) do if f.name:lower()==w:lower() and (not hit or f.d>hit.d) then hit=f elseif f.name:lower():find(w:lower(),1,true) and (not part or f.d>part.d) then part=f end end hit=hit or part
      if not hit then stop("There is no skill called \""..w:sub(1,40).."\".") end if n<1 or n>50 then stop("Use between 1 and 50 of each skill.") end
      local old for _,p in ipairs(parts) do if p.g==hit.g and p.a==hit.a then old=p end end if #seq+n>200 then stop("That combo is too long.") end if old then old.n=old.n+n else parts[#parts+1]={g=hit.g,a=hit.a,n=n,name=hit.name} end
      local at for i,p in ipairs(parts) do if p.g==hit.g and p.a==hit.a then at=i end end for _=1,n do seq[#seq+1]=at end end end
  if #parts==0 or #parts>8 then stop("Type 1 to 8 skills, like: Skill A, Skill B x3.") end
  -- Only skills you press, and ones that are always on, may give their buffs, curses or exposure. Freezing Mark is handled in the loop.
  local used={} for _,p in ipairs(parts) do used[p.g]=true end MUTED={}
  local function mute(g) for _,x in ipairs(g.gemList) do MUTED[#MUTED+1]={x,x.enableGlobal1,x.enableGlobal2} x.enableGlobal1=false x.enableGlobal2=false end end
  for i,g in ipairs(G) do if not used[i] and g.enabled~=false then local on for _,k in ipairs(g.displaySkillList or {}) do on=on or k.skillTypes[SkillType.Persistent] or k.skillTypes[SkillType.HasReservation] end if not on then mute(g) end end end
  function unmute() for _,m in ipairs(MUTED) do m[1].enableGlobal1=m[2] m[1].enableGlobal2=m[3] end end
  out() CF=build.calcsTab:GetMiscCalculator()
  local best for _,p in ipairs(parts) do pickskill(p.g,p.a) out() local k=build.calcsTab.mainEnv.player.mainSkill local o=CF({},false,nil,true) local e=k.activeEffect
    p.strikes=k.skillData.averageBurstHits or 1 p.time=num(e.grantedEffect.castTime) p.cd=0 p.puts,p.inc,p.more,p.takes,p.spell=0,0,1,k.skillTypes[SkillType.Attack] and 1 or 0,not k.skillTypes[SkillType.Attack]
    p.pop=POP[e.grantedEffect.id] p.extra=EXTRA[e.grantedEffect.id]
    local lv=e.grantedEffect.levels and e.grantedEffect.levels[e.level or 1] p.cd=lv and num(lv.cooldown) or 0 local block
    -- a trap's cooldown belongs to the throw, a second effect of the same gem
    local gem=e.srcInstance and e.srcInstance.gemData for _,ge in ipairs(gem and gem.grantedEffectList or {}) do local l=ge.levels and ge.levels[e.level or 1] p.cd=math.max(p.cd,l and num(l.cooldown) or 0) end
    p.cd=p.cd/(1+build.calcsTab.mainEnv.player.modDB:Sum("INC",nil,"CooldownRecovery")/100)
    for _,x in ipairs(k.effectList) do local ss=(x.grantedEffect.statSets or {})[x.statSet and x.statSet.index or 1] or {} local function add(id,v) v=num(v) if id=="inflict_impale_X_times_on_hit" then p.puts=p.puts+v elseif id=="active_skill_impale_magnitude_+%_final" then p.more=p.more*(1+v/100) elseif id=="impale_magnitude_+%" then p.inc=p.inc+v elseif id=="extract_up_to_X_additional_impale_stacks_on_hit" then p.takes=p.takes+v elseif id=="cannot_extract_impale" then block=true elseif id=="freezing_mark_hit_damage_freeze_multiplier_+%_final" then p.mark=v end end
      for _,c in ipairs(ss.constantStats or {}) do add(c[1],c[2]) end local L=ss.levels and ss.levels[x.level or 1] for i,id in ipairs(ss.stats or {}) do if id:find("impale") or id:find("freezing_mark_hit") then add(id,L and L[i] or 1) end end end
    if block or p.puts>0 then p.takes=0 end local d=p.n*p.strikes*(num(o.Speed)>0 and num(o.TotalDPS)/num(o.Speed) or num(o.AverageDamage)) if not best or d>best[1] then best={d,p} end end
  for _,p in ipairs(parts) do if p.mark then mute(G[p.g]) out() CF=build.calcsTab:GetMiscCalculator() end end
  best[2].main=true local t,puts,takes={},false,false for i,p in ipairs(parts) do t[i]=p.name..(p.n>1 and " x"..p.n or "") puts=puts or p.puts>0 takes=takes or p.takes>0 end IMPALE=puts and takes if gap>0 then t[#t+1]=string.format("Dodge %gs",gap) end
  if IMPALE then for _,n in pairs(sp.nodes) do for _,l in ipairs(n.sd or {}) do local k,v=impline(l) if k=="dmg" then n.modList:NewMod("Damage","INC",v,"Impale combo") end end end out() CF=build.calcsTab:GetMiscCalculator() end
  SKILLS={{name=table.concat(t," + "),g=best[2].g,a=best[2].a,w=1,parts=parts,seq=seq,gap=gap}}
end
-- damage of one scored entry, and the main skill's full output. calc(g,a,skipEHP) runs the calculator.
function skilldmg(s,calc,skip,ov) if s.parts then return loopdmg(s,function(g,a,main) return calc(g,a,skip or not main) end,ov) end
  local rate if s.thr then rate=num(calc(s.g,s.thr,true).Speed) end local o=calc(s.g,s.a,skip) return sustained(o,rate),o end
