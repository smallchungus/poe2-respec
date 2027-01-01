-- Saves the build as it could be. env: IN build, OUT file to write, NEW, GEM, SUP and LEVEL as in dress.lua. With a later LEVEL the gear gets the best bases and rolls for it too.
local make=new dofile((LIB:gsub('lib.lua','core.lua')))
local L=tonumber(os.getenv("LEVEL") or "") or build.characterLevel local later,IT=L>build.characterLevel,build.itemsTab
for n in (os.getenv("WANT") or ""):gmatch("[^|]+") do for _,d in pairs(data.gems) do local e=d.grantedEffect if d.name==n and e and not e.support then local t=(e.description or ""):match("^.-%.%s") or e.description or "" print("WANT|"..n.."|"..(d.Tier or 1).."|"..num((e.levels[math.max(1,d.Tier or 1)] or {}).levelRequirement).."|"..t) break end end end
do local t={} for _,s in pairs(IT.slots) do local it=s.weaponSet and IT.items[s.selItemId] if it then t[#t+1]=it.type end end table.sort(t) print("WHO|"..tostring(sp.curClassName).."|"..tostring(sp.curAscendClassName).."|"..table.concat(t,",")) end
local plain={} for n in pairs(PLAIN) do plain[#plain+1]=n end table.sort(plain) for _,n in ipairs(plain) do print("PLAIN|"..n) end
for _,g in ipairs(G) do local x=g.gemList[1] if x and x.gemData and g.enabled~=false and not x.gemData.grantedEffect.support then local t={} for i=2,#g.gemList do t[#t+1]=g.gemList[i].nameSpec end print(string.format("HAVE|%s|%d|%s|%s",gemname(g),num(x.level),table.concat(t,","),x.gemData.grantedEffect.skillTypes[SkillType.Persistent] and "on" or "press"))
  local t=x.gemData.grantedEffect.skillTypes print("KIND|"..x.nameSpec.."|"..(t[SkillType.ThrowsTrap] and "trap" or t[SkillType.GrantsStealth] and "stealth" or t[SkillType.Melee] and "melee" or "other")) end end
if later then local function flat(l) return (l:gsub("%b{}",""):gsub("%b()","#"):gsub("[%d.]+","#")) end
  build.characterLevel=L build.characterLevelAutoMode=false build.configTab.input.enemyLevel=L
  for _,s in pairs(IT.slots) do local it=IT.items[s.selItemId] if it and it.base and it.explicitModLines and (it.rarity=="RARE" or it.rarity=="MAGIC" or it.rarity=="NORMAL") then
    -- the same item with the best base of its kind and the best roll its lines can have at that level, in the middle of the range
    local own=flat(it.base.implicit or "") local req=num(it.base.req and it.base.req.level) for _,b in pairs(data.itemBases) do local r=num(b.req and b.req.level) if b.type==it.base.type and b.subType==it.base.subType and flat(b.implicit or "")==own and not b.hidden and r<=L and r>req then it.baseName,it.base,it.armourData,req=b.name,b,nil,r end end
    -- a late weapon has both physical lines, if its kind can roll them: without that, today's weapons would decide which skills look good
    if s.weaponSet and it.base.weapon then for _,l in ipairs{"Adds 1 to 2 Physical Damage","1% increased Physical Damage"} do local has for _,m in ipairs(it.explicitModLines) do has=has or flat(m.line)==flat(l) end if not has then for _,x in pairs(data.itemMods.Item) do if #x==1 and flat(x[1])==flat(l) and it:GetModSpawnWeight(x)>0 then it.explicitModLines[#it.explicitModLines+1]={line=l,modTags={}} break end end end end end
    for _,m in ipairs(it.explicitModLines) do local bl,bt=0 for _,x in pairs(data.itemMods.Item) do if #x==1 and num(x.level)<=L and num(x.level)>bl and flat(x[1])==flat(m.line) and it:GetModSpawnWeight(x)>0 then bl,bt=x.level,x[1] end end
      if bt then m.line=bt:gsub("%((%-?[%d.]+)%-(%-?[%d.]+)%)",function(a,b) local v=(tonumber(a)+tonumber(b))/2 return tostring(v>=2 and math.floor(v+.5) or v) end) m.range=nil end end
    if it.type=="Boots" and L>=65 then local has for _,m in ipairs(it.explicitModLines) do local v=num(tonumber(m.line:match("^([%d.]+)%% increased Movement Speed"))) if v>0 then has=true if v<30 then m.line="30% increased Movement Speed" end end end
      if not has then it.explicitModLines[#it.explicitModLines+1]={line="30% increased Movement Speed",modTags={}} end end
    local raw=it:BuildRaw() local y=make("Item"):Item(raw) y.id=it.id IT.items[it.id]=y y:BuildModList() print("ITEM|"..y.name.."|"..tostring(y.baseName)) end end end
build.configTab:BuildModList() IT:PopulateSlots() out()
-- What players call ready for maps: 75% fire, cold and lightning resistance after the penalty of 60% that starts at level 65, ten more than that, so that giving back a passive with some costs nothing, and 40% chaos
if later and L>=65 then local I,t=build.configTab.input,{} I.resistancePenalty=-60 build.configTab:BuildModList() out() local o=build.calcsTab.mainOutput
  for _,x in ipairs{{"Fire",75,10},{"Cold",75,10},{"Lightning",75,10},{"Chaos",40,0}} do local miss=math.ceil(x[2]-num(o[x[1].."ResistTotal"])) print("NEED|"..x[1]:lower().."|"..math.max(0,miss)) if miss+x[3]>0 then t[#t+1]=string.format("+%d%% to %s Resistance",miss+x[3],x[1]) end end
  I.customMods=(I.customMods or "").."\n"..table.concat(t,"\n") build.configTab:BuildModList() out() end
local used=0 for _,n in pairs(sp.allocNodes) do if n.type~="ClassStart" and not n.ascendancyName and #n.linked>0 and (n.allocMode or 0)==0 then used=used+1 end end
local o=build.calcsTab.mainOutput print(string.format("GROWN|%d|%d|%d|need %d/%d/%d have %d/%d/%d",L,used,num(o.Life),num(o.ReqStr),num(o.ReqDex),num(o.ReqInt),num(o.Str),num(o.Dex),num(o.Int)))
local f=assert(io.open(os.getenv("OUT"),"wb")) f:write((build:SaveDB("b"))) f:close()
