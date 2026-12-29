-- Tries on other gems, before anything is worked out. core.lua runs it when one of these is set in env:
-- NEW skills to add, split by "|", or "any" for every skill it could make now and this tool can judge. GEM the highest uncut skill gem you have, if your level would allow better ones.
-- SUP supports, like "Skill=Support,Support|Skill=Support". LEVEL a later level: the skill gems get the best level for it.
local L=tonumber(os.getenv("LEVEL") or "") or build.characterLevel local later,IT=L>build.characterLevel,build.itemsTab
local GEM=tonumber(os.getenv("GEM") or "") or 20 local function top(e) local b=1 for l=1,math.min(20,math.max(1,GEM)) do local x=e.levels[l] if x and num(x.levelRequirement)<=L then b=l end end return b end -- a skill of tier 9 needs a gem of level 9, and so on
local function gem(d,id,lv) return {nameSpec=d.name,level=lv,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemId=id,skillId=d.grantedEffectId,variantId=d.variantId} end
local owned,arms={},{} for _,g in ipairs(G) do for _,x in ipairs(g.gemList) do owned[x.nameSpec]=g if later and x.gemData and not x.gemData.grantedEffect.support then x.level=math.max(x.level,top(x.gemData.grantedEffect)) end end end
for _,s in pairs(IT.slots) do local it=s.weaponSet and IT.items[s.selItemId] if it then arms[it.type]=true end end
-- ponytail: skills with a mechanic that nothing here reads (channelling, totems, most Glory skills) are left out, so a build that wants one has to own it
local READS={["Whispers of the Damned"]=true,["Freezing Mark"]=true,Eclipse=true} local NOT={"Persistent","HasReservation","Channel","SummonsTotem","Warcry","Mark","HasUsageCondition","Meta"}
local function usable(d) local e=d.grantedEffect if e.support or (d.Tier or 0)<1 or d.Tier>top(e) then return false end if READS[d.name] then return arms.Dagger or e.weaponTypes==nil end if d.tags.trap then return arms.Trap and not e.skillTypes[SkillType.Meta] end
  for _,k in ipairs(NOT) do if SkillType[k] and e.skillTypes[SkillType[k]] then return false end end for w in pairs(e.weaponTypes or {}) do if arms[w] and not e.weaponTypes.None then return true end end return false end
local want,add=os.getenv("NEW") or "",{} for id,d in pairs(data.gems) do if not owned[d.name] and d.grantedEffect and (want=="any" and usable(d) or ("|"..want.."|"):find("|"..d.name.."|",1,true) and not d.grantedEffect.support) then add[#add+1]={d,id} end end
table.sort(add,function(a,b) return a[1].name<b[1].name end) for _,x in ipairs(add) do local d=x[1] owned[d.name]={label="",enabled=true,gemList={gem(d,x[2],top(d.grantedEffect))}} G[#G+1]=owned[d.name] print("NEW|"..d.name.."|"..top(d.grantedEffect).."|"..d.Tier.."|"..num((d.grantedEffect.levels[math.max(1,d.Tier)] or {}).levelRequirement)) end
for name,list in (os.getenv("SUP") or ""):gmatch("([^=|]+)=([^|]*)") do local g=owned[name] if g then for i=#g.gemList,2,-1 do table.remove(g.gemList,i) end for s in list:gmatch("[^,]+") do for id,d in pairs(data.gems) do if d.name==s and d.grantedEffect.support then g.gemList[#g.gemList+1]=gem(d,id,1) break end end end end end
for _,g in ipairs(G) do build.skillsTab:ProcessSocketGroup(g) end
