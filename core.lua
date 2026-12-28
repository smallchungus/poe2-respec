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
CF=build.calcsTab:GetMiscCalculator()
function num(x) x=tonumber(x) or 0 if x~=x then return 0 end return math.min(x,1e12) end
function pickskill(g,a) build.mainSocketGroup=g G[g].mainActiveSkill=a G[g].mainActiveSkillCalcs=a end
-- sustained damage: hits limited by the cooldown of the skill that throws/uses them, plus damage over time
function sustained(o,rate)
  if o.Minion then return num(o.Minion.CombinedDPS) end
  local dot=num(o.TotalDotDPS)
  if rate then return num(o.AverageDamage)*rate+dot end
  return math.max(num(o.TotalDPS)+dot,num(o.WithImpaleDPS))
end
SKILLS={}
do local found={}
  for i,g in ipairs(G) do if g.enabled~=false and g.slotEnabled~=false and g.gemList[1] then
    pickskill(i,1) CF({},false,nil,true) out()
    local n=g.displaySkillList and #g.displaySkillList or 0 local best,thr
    for a=1,n do local s=g.displaySkillList[a] pickskill(i,a) local ok,o=pcall(CF,{},false,nil,true)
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
  FOUND=found
end
