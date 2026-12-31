-- Item check for the overlay. env: IN build, W damage weight, COMBO, CLEAR and GEAR as in core.lua and opt.lua. One line in = item text with "\1" for line breaks, or WEAR, or TREE key|what is different from this tree|the same after a change, like "+12,-34". One line out = "ITEM ..."
dofile((LIB:gsub('lib.lua','core.lua')))
local W,IT=tonumber(os.getenv("W") or "") or .5,build.itemsTab
local function say(...) io.stdout:write("ITEM ",table.concat({...},"|"),"\n") io.stdout:flush() end
local RES={{"FireResist","fire"},{"ColdResist","cold"},{"LightningResist","lightning"}}
local function measure(ov) local r={d={}}
  for i,s in ipairs(SKILLS) do local d,o=skilldmg(s,function(g,a,skip) pickskill(g,a) return CF(ov,false,nil,skip) end,i>1,ov) r.d[i]=d if i==1 then r.o=o end end
  local o=r.o r.ehp,r.hit=safe(o,SKILLS[1]) return r end
local function ln(a,b) return math.log(math.max(a,1)/math.max(b,1)) end
local B=measure({}) local last
local function check(raw)
  local item=new("Item"):Item(raw) if not item.base then return say("none","That is not gear I can check.") end
  if raw:find("\nUnidentified") then return say("none","Identify it first.") end
  if item.rarity=="RARE" then for _,s in pairs(IT.slots) do local c=IT.items[s.selItemId] if c and c.name==item.name then return say("none","You are already wearing this.") end end end
  item:BuildModList() IT:UpdateSockets() local best
  local ws=build.calcsTab.mainEnv and build.calcsTab.mainEnv.weaponSet or IT.activeItemSet.weaponSet
  for name,slot in pairs(IT.slots) do
    if IT:IsItemValidForSlot(item,name) and not slot.inactive and (not slot.weaponSet or slot.weaponSet==ws) and (slot.weaponSet or slot.shown()) then
      local r=measure({repSlotName=name,repItem=item}) local d=0 for i,s in ipairs(SKILLS) do d=d+s.w*ln(r.d[i],B.d[i]) end
      local e,h=ln(r.ehp,B.ehp),ln(r.hit,B.hit) local v=W*d+(1-W)*(e+h)/2
      if not best or v>best.v or (v==best.v and name<best.name) then best={v=v,d=d,e=e,h=h,o=r.o,name=name,slot=slot} end end end
  if not best then return say("none","Your build has no slot for this.") end
  local w,o,b={},best.o,B.o
  for _,x in ipairs(RES) do local now,was=num(o[x[1]]),num(b[x[1]]) if now<was and now<75 then w[#w+1]=string.format("%s res %d to %d",x[2],was,now) end end
  local lv=num(item.requirements and item.requirements.level) if lv>build.characterLevel then w[#w+1]="needs level "..lv end
  local miss,to=lacks(o) local was,had=lacks(b) for _,a in ipairs(ATTR) do local k,n=a:sub(1,3),(to[a] or 0)-(had[a] or 0) if n>0 then w[#w+1]=miss>was and string.format("short %d %s",math.ceil(num(o["Req"..k])-num(o[k])),k) or string.format("change %d attribute passive%s to %s",n,n>1 and "s" or "",a) end end
  local c=num(b.CharmLimit)-num(o.CharmLimit) if c>0 then w[#w+1]=string.format("%d charm slot%s less",c,c>1 and "s" or "") end
  local skip=0 for _,k in ipairs{"enchantModLines","runeModLines","implicitModLines","explicitModLines"} do for _,l in ipairs(item[k] or {}) do local c=counted(l.line) if c==false or c==nil and l.extra then skip=skip+1 end end end
  if skip>0 then w[#w+1]=skip.." line"..(skip>1 and "s" or "").." not counted" end
  local cur=IT.items[best.slot.selItemId] last={item=item,slot=best.slot}
  local t={} for _,x in ipairs{{"EvadeChance","Dodge","%"},{"Armour","Armour",""},{"EnergyShield","Energy shield",""}} do local was,now=num(b[x[1]]),num(o[x[1]]) if math.floor(was+.5)~=math.floor(now+.5) then t[#t+1]=string.format("%s %.0f to %.0f%s",x[2],was,now,x[3]) end end
  say("ok",best.name,cur and cur.name or "empty slot",string.format("%.2f|%.2f|%.2f",(math.exp(best.d)-1)*100,(math.exp(best.e)-1)*100,(math.exp(best.h)-1)*100),table.concat(w,", "),table.concat(t,", ")) end
-- ponytail: a "+5 to any Attribute" passive on the way counts as nothing here, since nobody chose one yet
local from,A local function tree(key,a,b) local function with(l) local o={addNodes={},removeNodes={}} for sign,id in l:gmatch("([+-])(%d+)") do local n=sp.nodes[tonumber(id)] if n then o[sign=="+" and "addNodes" or "removeNodes"][n]=true end end return measure(o) end
  if a~=from then from,A=a,a=="" and B or with(a) end local r,t=with(b),{} for i,s in ipairs(SKILLS) do t[i]=string.format("%s %+.1f%%",s.kind=="pack" and "Packs" or "Boss",(r.d[i]/math.max(A.d[i],1)-1)*100) end say("tree",key,table.concat(t,"|"),string.format("Life %+.1f%%",(r.ehp/math.max(A.ehp,1)-1)*100)) end
say("ready",SKILLS[1].name..(SKILLS[2] and SKILLS[2].kind=="pack" and ", and packs: "..SKILLS[2].name or ""),build.characterLevel)
for line in io.stdin:lines() do local ok,e=true
  local key,a,b=line:match("^TREE ([%d:]+)|([%d,+-]*)|([%d,+-]*)") if key then ok,e=pcall(tree,key,a,b) if not ok then io.stdout:write("LUA "..tostring(e).."\n") say("tree",key,"Could not work it out") ok=true end
  elseif line=="WEAR" then if last then ok,e=pcall(function() IT:AddItem(last.item,true) last.slot:SetSelItemId(last.item.id) IT:PopulateSlots() out() CF=build.calcsTab:GetMiscCalculator() B=measure({}) last,from=nil,nil say("worn") end) end
  else ok,e=pcall(check,(line:gsub("\r",""):gsub("\1","\n"))) end
  if not ok then io.stdout:write("LUA "..tostring(e).."\n") say("none","Could not check that item.") end end
