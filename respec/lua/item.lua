-- Item check for the overlay. env: IN build, W damage weight, COMBO, CLEAR and GEAR as in core.lua and opt.lua. One line in = item text with "\1" for line breaks, or WEAR, or TREE key|what is different from this tree|the same after a change, like "+12,-34". One line out = "ITEM ..."
dofile((LIB:gsub('lib.lua','core.lua'))) dofile(HERE.."/climb.lua")
local W,IT=tonumber(os.getenv("W") or "") or .5,build.itemsTab
local function say(...) io.stdout:write("ITEM ",table.concat({...},"|"),"\n") io.stdout:flush() end
local RES={{"FireResist","fire"},{"ColdResist","cold"},{"LightningResist","lightning"}}
-- What you could press in each fight: what the plan says, and orders that find() saw do more with something you wear or could wear. The best one counts, since more mana or a faster weapon asks for another order
local PLAY={} for i,s in ipairs(SKILLS) do PLAY[i]={s.parts and os.getenv(s.kind=="pack" and "CLEAR" or "COMBO") or s} end
local function measure(ov) local r={d={},by={},plan={}}
  for i,L in ipairs(PLAY) do for n,x in ipairs(L) do local s=type(x)=="string" and setcombo(x,SKILLS[i].kind) or x local d,o=skilldmg(s,function(g,a,skip) pickskill(g,a) return CF(ov,false,nil,skip) end,i>1,ov) if n==1 then r.plan[i]=d if i==1 then r.o=o end end -- r.o is always from the same order: the calculator adds what the skill you chose asks for
    if not r.d[i] or d>r.d[i] then r.d[i],r.by[i]=d,x if i==1 then r.ehp,r.hit=safe(o,s) end end end end return r end
-- The best order of the same skills for what is worn now. r: what measure() says about it
local function find(r)
  for i,x in ipairs(r.by) do if type(x)=="string" then refresh() local C=climber(x,SKILLS[i].kind) local on={} for _,p in ipairs(C.base.parts) do on[p.name]=not p.dart or nil end local y=C.climb(on)
    MEMO,CARE=nil,nil KNOWN={} if y.b and y.d>C.now*1.001 then local t=C.show(y.b) for _,z in ipairs(PLAY[i]) do t=z~=t and t end PLAY[i][#PLAY[i]+1]=t or nil end end end end
-- Only to look for the presses: puts an item on, and with nothing said, everything back as it was
local function wear(slot,item) local was={} for n,s in pairs(IT.slots) do was[n]=s.selItemId end local function now() IT:PopulateSlots() out() wipeGlobalCache() KNOWN={} CF=build.calcsTab:GetMiscCalculator() end
  IT:AddItem(item,true) slot:SetSelItemId(item.id) now() return function() for n,s in pairs(IT.slots) do s:SetSelItemId(was[n] or 0) end IT:DeleteItem(item,true) item.id=nil now() end end
local function ln(a,b) return math.log(math.max(a,1)/math.max(b,1)) end
local B=measure({}) local last,fitted,from
local function rate(ov) local r,d=measure(ov),0 for i,s in ipairs(SKILLS) do d=d+s.w*ln(r.d[i],B.d[i]) end local e,h=ln(r.ehp,B.ehp),ln(r.hit,B.hit) return {v=W*d+(1-W)*(e+h)/2,d=d,e=e,h=h,o=r.o,r=r} end
-- What the item says about itself against what the math makes of it: a line that is read wrong, or a base that a patch changed, shows here
local function differs(raw,x) local a,w,t=x.armourData or {},x.weaponData and x.weaponData[1] or {},{} local function see(name,is,at) local said=raw:match("\n"..name..": "..(at or "").."([%d.]+)") said=tonumber(said) if said and math.abs(said-num(is))>math.max(name:find("Chance") and .06 or said<10 and .02 or 1,said*.01) then t[name]=true end end
  see("Armour",a.Armour) see("Evasion Rating",a.Evasion) see("Energy Shield",a.EnergyShield) see("Physical Damage",w.PhysicalMin) see("Physical Damage",w.PhysicalMax,"%d+%-") see("Attacks per Second",w.AttackRate) see("Critical Hit Chance",w.CritChance) local l={} for k in pairs(t) do l[#l+1]=k:lower() end table.sort(l) return l end
local function check(raw)
  local item=new("Item"):Item(raw) if not item.base then return say("none","That is not gear I can check.") end
  if raw:find("\nUnidentified") then return say("none","Identify it first.") end
  if item.rarity=="RARE" then for _,s in pairs(IT.slots) do local c=IT.items[s.selItemId] if c and c.name==item.name then return say("none","You are already wearing this.") end end end
  item:BuildModList() IT:UpdateSockets() local best
  local ws=build.calcsTab.mainEnv and build.calcsTab.mainEnv.weaponSet or IT.activeItemSet.weaponSet
  for name,slot in pairs(IT.slots) do local other=IT.items[slot.selItemId] -- a weapon also fits your second set, in place of one of the same kind
    if IT:IsItemValidForSlot(item,name) and not slot.inactive and (not slot.weaponSet or slot.weaponSet==ws or other and other.type==item.type) and (slot.weaponSet or slot.shown()) then
      local b=rate({repSlotName=name,repItem=item}) b.name,b.slot=name,slot if not best or b.v>best.v or (b.v==best.v and name<best.name) then best=b end end end
  if not best then return say("none","Your build has no slot for this.") end
  do local ov,name,slot={repSlotName=best.name,repItem=item},best.name,best.slot if not fitted then find(B) fitted=true end local off=wear(slot,item) find(best.r) off() B,from=measure({}),nil best=rate(ov) best.name,best.slot=name,slot end
  local w,o,b={},best.o,B.o
  for _,x in ipairs(RES) do local now,was=num(o[x[1]]),num(b[x[1]]) if now<was and now<75 then w[#w+1]=string.format("%s res %d to %d",x[2],was,now) end end
  local lv=num(item.requirements and item.requirements.level) if lv>build.characterLevel then w[#w+1]="needs level "..lv end
  local miss,to=lacks(o) local was,had=lacks(b) for _,a in ipairs(ATTR) do local k,n=a:sub(1,3),(to[a] or 0)-(had[a] or 0) if n>0 then w[#w+1]=miss>was and string.format("short %d %s",math.ceil(num(o["Req"..k])-num(o[k])),k) or string.format("change %d attribute passive%s to %s",n,n>1 and "s" or "",a) end end
  local c=num(b.CharmLimit)-num(o.CharmLimit) if c>0 then w[#w+1]=string.format("%d charm slot%s less",c,c>1 and "s" or "") end
  -- every line of the new one with a +, of the old one with a -, and a ? for what the math does not read: advice.py says what those without a score do
  local cur,own=IT.items[best.slot.selItemId],{} for sign,x in pairs{["+"]=item,["-"]=cur} do for _,k in ipairs{"enchantModLines","runeModLines","implicitModLines","explicitModLines"} do for _,l in ipairs(x[k] or {}) do local c=counted(l.line)
    own[#own+1]=sign..((c==false or c==nil and l.extra) and "?" or "")..(l.range and itemLib.applyRange(l.line,l.range,l.valueScalar,l.corruptedRange) or l.line):gsub("[|\n]"," ") end end end table.sort(own)
  local odd=differs(raw,item) if odd[1] then w[#w+1]="its "..table.concat(odd," and ").." is read wrong, so do not trust this" end
  for i,d in ipairs(best.r.d) do if d>best.r.plan[i]*1.03 and best.r.by[i]~=B.by[i] then w[#w+1]="the best presses change, so Optimize after you put it on" break end end
  last={item=item,slot=best.slot}
  local t={} for _,x in ipairs{{"EvadeChance","Dodge","%"},{"Armour","Armour",""},{"EnergyShield","Energy shield",""},{"FireResist","Fire res","%",1},{"ColdResist","Cold res","%",1},{"LightningResist","Lightning res","%",1},{"ChaosResist","Chaos res","%",1}} do local was,now=num(b[x[1]]),num(o[x[1]]) if math.floor(was+.5)~=math.floor(now+.5) and (now>was or not x[4]) then t[#t+1]=string.format("%s %.0f to %.0f%s",x[2],was,now,x[3]) end end
  say("ok",best.name,cur and cur.name or "empty slot",string.format("%.2f|%.2f|%.2f",(math.exp(best.d)-1)*100,(math.exp(best.e)-1)*100,(math.exp(best.h)-1)*100),table.concat(w,", "),table.concat(t,", "),table.concat(own,"\2"),yardsticks(SKILLS[2] and SKILLS[2].kind=="pack" and B.d[2] or SKILLS[1].kind=="pack" and B.d[1])) end
-- ponytail: a "+5 to any Attribute" passive on the way counts as nothing here, since nobody chose one yet
local A local function tree(key,a,b) local function with(l) local o={addNodes={},removeNodes={}} for sign,id in l:gmatch("([+-])(%d+)") do local n=sp.nodes[tonumber(id)] if n then o[sign=="+" and "addNodes" or "removeNodes"][n]=true end end return measure(o) end
  if a~=from then from,A=a,a=="" and B or with(a) end local r,t=with(b),{} for i,s in ipairs(SKILLS) do t[i]=string.format("%s %+.1f%%",s.kind=="pack" and "Packs" or "Boss",(r.d[i]/math.max(A.d[i],1)-1)*100) end say("tree",key,table.concat(t,"|"),string.format("Life %+.1f%%",(r.ehp/math.max(A.ehp,1)-1)*100)) end
say("ready",SKILLS[1].name..(SKILLS[2] and SKILLS[2].kind=="pack" and ", and packs: "..SKILLS[2].name or ""),build.characterLevel)
for line in io.stdin:lines() do local ok,e=true
  local key,a,b=line:match("^TREE ([%d:]+)|([%d,+-]*)|([%d,+-]*)") if key then ok,e=pcall(tree,key,a,b) if not ok then io.stdout:write("LUA "..tostring(e).."\n") say("tree",key,"Could not work it out") ok=true end
  elseif line=="WEAR" then if last then ok,e=pcall(function() IT:AddItem(last.item,true) last.slot:SetSelItemId(last.item.id) IT:PopulateSlots() out() CF=build.calcsTab:GetMiscCalculator() B=measure({}) last,from,fitted=nil,nil,nil say("worn") end) end
  else ok,e=pcall(check,(line:gsub("\r",""):gsub("\1","\n"))) end
  if not ok then io.stdout:write("LUA "..tostring(e).."\n") say("none","Could not check that item.") end end
