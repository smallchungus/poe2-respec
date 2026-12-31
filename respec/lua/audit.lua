-- Lists everything on this character that the score leaves out. env: IN build, COMBO and CLEAR as in opt.lua, SURE what the score knew the last time, one a line, so that it is not taken off again. Nothing is guessed:
-- every passive line, item line and support gem is taken off once, and if no number moves, the score does not know it. Then come the gem effects that nobody reads.
dofile((LIB:gsub('lib.lua','core.lua')))
local get=function(g,a,full) pickskill(g,a) return CF({},false,nil,not full) end
local USE={"TotalEHP","PhysicalMaximumHitTaken","FireMaximumHitTaken","ColdMaximumHitTaken","LightningMaximumHitTaken","ChaosMaximumHitTaken","Life","EnergyShield","Mana","ManaUnreserved","SpiritUnreserved","EffectiveMovementSpeedMod","StunThreshold","AilmentThreshold","LifeRegenRecovery","LifeLeechGainRate","LifeOnHitRate","Str","Dex","Int","ReqStr","ReqDex","ReqInt"}
local function look() local r,main={},nil for i,s in ipairs(SKILLS) do local d,o=skilldmg(s,function(g,a,skip) return get(g,a,not skip) end,i>1,{}) r[i]=d main=main or o end for _,k in ipairs(USE) do r[#r+1]=num(main[k]) end
  local all={} for k,v in pairs(main) do if type(v)=="number" then all[k]=v end end return r,all end
local function moved(a,b) for k,v in pairs(a) do if math.abs(num(v)-num(b[k]))>1e-6*math.max(1,math.abs(num(v))) then return true end end return false end
local R,A=look() local n,miss=0,0
-- most lines already show in one number of the strongest skill, and that takes one question instead of two whole fights
local M=SKILLS[1] local function first() local o,t=get(M.g,M.a,true),{} for i,k in ipairs(USE) do t[i]=num(o[k]) end t[#t+1]=num(o.AverageDamage) return t end local FIRST=first()
-- not about damage or staying alive, or not used by any score here
local FINE={{"rarity","Loot"},{"light radius","Looks"},{"experience","Levelling"},{"gold","Loot"},{"flask","Flasks and charms"},{"charm","Flasks and charms"},{"requirement","Checked apart"}}
local SURE={} for l in (os.getenv("SURE") or ""):gmatch("[^\n]+") do SURE[l]=true end
local function tell(from,line) n=n+1 local k=(from.."|"..line):gsub("\n"," ") if SURE[k] then print("KNOWN|"..k) return end if moved(FIRST,first()) then print("KNOWN|"..k) return end local r,a=look() if moved(R,r) then print("KNOWN|"..k) return end local why=moved(A,a) and "Changes something, but nothing in the score" or line:find("Accuracy") and "Does nothing for you now: you already hit every time" or "Not read, never happens in this combo, or too small to move a number" for _,f in ipairs(FINE) do if line:lower():find(f[1]) then why=f[2] end end
  miss=miss+1 print("MISS|"..from.."|"..line:gsub("[|\n]"," ").."|"..why) end
for _,x in pairs(sp.allocNodes) do for i,l in ipairs(x.sd or {}) do if l~="" then local off={} for _,m in ipairs(x.mods and x.mods[i] and x.mods[i].list or {}) do off[#off+1]=m end
    if condline(l) then local gone={} for _,w in ipairs(modLib.parseMod(l)) do for _,m in ipairs(x.modList) do if m.source=="Combo" and not gone[m] and m.name==w.name and (m.value==w.value or type(w.value)=="table") then gone[m]=true off[#off+1]=m break end end end end -- what core.lua made of this line
    local was={} for k,m in ipairs(off) do was[k]=m.name m.name="Off" end x.sd[i]="" tell(x.dn,l) x.sd[i]=l for k,m in ipairs(off) do m.name=was[k] end end end end
for _,s in pairs(build.itemsTab.slots) do local it=not s.inactive and build.itemsTab.items[s.selItemId] if it and it.type~="Flask" and it.type~="Charm" then for _,k in ipairs{"enchantModLines","runeModLines","implicitModLines","explicitModLines"} do for _,l in ipairs(it[k] or {}) do
    local was={l.line,l.modList,l.range,l.extra} l.line,l.modList,l.range="",{},nil it:BuildModList() local text=was[3] and itemLib.applyRange(was[1],was[3],l.valueScalar,l.corruptedRange) or was[1] tell(it.name,text) l.line,l.modList,l.range,l.extra=was[1],was[2],was[3],was[4] it:BuildModList() end end end end
local redo=function() out() if SKILLS[1].parts then entries() else CF=build.calcsTab:GetMiscCalculator() end end
local used={} for _,s in ipairs(SKILLS) do for _,p in ipairs(s.parts or {s}) do used[p.g]=true end end
local late for g in pairs(used) do for _,x in ipairs(G[g].gemList) do local e=x.gemData and x.gemData.grantedEffect if e and e.support and x.enabled~=false then local from,line=G[g].gemList[1].nameSpec or "gem",(x.nameSpec or e.name).." (support gem)" if SURE[from.."|"..line] then tell(from,line) else x.enabled=false redo() tell(from,line) x.enabled=true late=true end end end end if late then redo() end
-- effects of the gems in the combo that neither Path of Building nor core.lua reads, in the game's own words. No words means the game does not show it either.
local seen={} for _,f in ipairs(ALL) do if used[f.g] then pickskill(f.g,f.a) out() for _,x in ipairs(build.calcsTab.mainEnv.player.mainSkill.effectList) do local ge=x.grantedEffect local ss=ge.statSets and ge.statSets[x.statSet and x.statSet.index or 1] if ss then local L=ss.levels and ss.levels[x.level or 1] or {}
  local function see(id,v) n=n+1 local m=ss.statMap[id] if (m and #m>0) or READ[id] or id:find("description_mode") or seen[ge.id..id] then return end seen[ge.id..id]=true local ok,t=pcall(data.describeStats,{[id]=tonumber(v) or 1},ss.statDescriptionScope or "skill_stat_descriptions") t=ok and t and t[1] if t then miss=miss+1 print("MISS|"..ge.name.."|"..t:gsub("[|\n]"," ").."|Gem effect that is not read") end end
  for _,c in ipairs(ss.constantStats or {}) do see(c[1],c[2]) end for i,id in ipairs(ss.stats or {}) do see(id,L[i] or 1) end end end end end
local a,b=look() assert(not moved(R,a) and not moved(A,b),"the audit changed the build") print("AUDIT|"..n.."|"..miss)
