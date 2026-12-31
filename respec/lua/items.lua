-- Which lines, runes and uniques to look for on each piece of gear. Every line that could roll at your level, and every rune that drops at it, is added to what you wear, one at a time. env: IN, COMBO, CLEAR, W, SHARD n of OF
-- DULL|line says which lines changed nothing at all. The next time those can come in DULL, split by "|". Then eight of them go on at once, and one by one only if that changes something.
dofile((LIB:gsub('lib.lua','core.lua')))
local W,IT,LV=tonumber(os.getenv("W") or "") or .5,build.itemsTab,build.characterLevel local sh,of=tonumber(os.getenv("SHARD") or 0),tonumber(os.getenv("OF") or 1)
local function ln(a,b) return math.log(math.max(a,1e-9)/math.max(b,1e-9)) end
local function measure(ov) local r={d={}} for i,s in ipairs(SKILLS) do local d,o=skilldmg(s,function(g,a,skip) pickskill(g,a) return CF(ov,false,nil,skip) end,i>1,ov) r.d[i]=d r.o=r.o or o end
  local o=r.o r.ehp,r.hit=safe(o,SKILLS[1]) return r end
-- The level from which each common rune drops, as the game's own item list has it (repoe-fork.github.io/poe2). That is well above the level you may use it at.
-- ponytail: named runes, idols and soul cores are left out, since nobody can count on finding one. If you own one, the item check knows it.
local DROPS={} for kinds,from in pairs{["Adept Charging Desert Glacial Iron Resolve Robust Storm Tempered Ward"]={5,31,52,65},["Body Mind"]={11,37,57,65},["Stone Vision"]={16,41,59,65},["Inspiration Rebirth"]={21,45,62,65}} do for k in kinds:gmatch("%a+") do for i,t in ipairs{"Lesser ","","Greater ","Perfect "} do DROPS[t..k.." Rune"]=from[i] end end end
IT:UpdateSockets() local names={} for name,slot in pairs(IT.slots) do local it=IT.items[slot.selItemId] if it and it.base and it.rarity~="UNIQUE" and not name:find("Flask") and not name:find("Charm") and not name:find("Jewel") then names[#names+1]=name end end table.sort(names)
-- A line like "+50 to maximum Life" gives the same on every piece, so it is only tried on one of them. Lines that may change the piece itself are tried on each: all those of weapons, and the defences of armour.
local OWN={"armour","evasion","energy shield","ward","block","requirement"} for _,n in pairs(sp.allocNodes) do for _,l in ipairs(n.sd or {}) do if l:lower():find("bonuses gained from") then OWN={""} end end end -- then it does matter where a line is
local tries,keys={},{} local function piece(name) local raw=IT.items[IT.slots[name].selItemId]:BuildRaw() local x=new("Item"):Item(raw) x:BuildModList() return raw,x end
for _,name in ipairs(names) do do local _,base=piece(name) local best={}
  for _,m in pairs(data.itemMods.Item) do if m.level and m.level<=LV and (m.type=="Prefix" or m.type=="Suffix") and base:GetModSpawnWeight(m)>0 then local k=m.type..m.group if not best[k] or m.level>best[k].level then best[k]=m end end end
  -- RUNE|slot|name|line|score|damage gain|life gain|empty sockets
  for rune,mods in pairs(data.itemMods.Runes) do local t,lv={},0 for _,k in ipairs{base:GetSocketedAugmentTypes()} do for _,l in ipairs(mods[k] or {}) do if l:find("%-%d") then lv=99 elseif not l:find("^Bonded:") then t[#t+1]=l end end lv=math.max(lv,mods[k] and num(mods[k].levelReq) or 0) end
    if #t>0 and math.max(lv,DROPS[rune] or 99)<=LV and num(base.base.socketLimit)>0 then best[rune]={type="Rune",runes=t} end end
  local empty=num(base.itemSocketCount) for _,r in ipairs(base.runes or {}) do if r~="None" then empty=empty-1 end end
  for id,m in pairs(best) do local t=m.runes or {} for _,l in ipairs(m.runes and {} or m) do t[#t+1]=(l:gsub("%((%-?[%d.]+)%-(%-?[%d.]+)%)",function(a,b) local v=(tonumber(a)+tonumber(b))/2 return tostring(v>=2 and math.floor(v+.5) or v) end)) end
    local k=table.concat(t," // ") local low,own=k:lower(),name:find("Weapon") for _,w in ipairs(OWN) do own=own or low:find(w,1,true) end if own then k=name.." // "..k end if not tries[k] then tries[k]={} keys[#keys+1]=k end table.insert(tries[k],{name=name,t=t,empty=empty,rune=m.runes and id}) end end end
table.sort(keys) local BASE,DULL,todo,full={},{},{},{} for k in (os.getenv("DULL") or ""):gmatch("[^|]+") do DULL[k]=true end
for _,k in ipairs(keys) do table.sort(tries[k],function(a,b) return a.name<b.name end) local name=tries[k][1].name if not DULL[k] then todo[#todo+1]={k} else local l=full[name] if not l or #l==8 then l={} full[name]=l todo[#todo+1]=l end l[#l+1]=k end end
local function try(l) local t={} for _,k in ipairs(l) do for _,x in ipairs(tries[k][1].t) do t[#t+1]=x end end local L=tries[l[1]] local name=L[1].name if not BASE[name] then local raw,x=piece(name) BASE[name]={raw,measure({repSlotName=name,repItem=x})} end local raw,B=unpack(BASE[name]) local dull
    pcall(function() local x=new("Item"):Item(raw.."\n"..table.concat(t,"\n")) x:BuildModList() local r=measure({repSlotName=name,repItem=x}) local d=0 for i,s in ipairs(SKILLS) do d=d+s.w*ln(r.d[i],B.d[i]) end local v=W*d+(1-W)*.5*(ln(r.ehp,B.ehp)+ln(r.hit,B.hit))
      dull=math.abs(r.ehp/B.ehp-1)<1e-9 and math.abs(r.hit/B.hit-1)<1e-9 for i,s in ipairs(SKILLS) do dull=dull and math.abs(ln(r.d[i],B.d[i]))<1e-9 end if dull then for _,k in ipairs(l) do print("DULL|"..k) end end
      if #l==1 and v>.004 then for _,x in ipairs(L) do print(string.format((x.rune and "RUNE|%s|"..x.rune:gsub("%%","%%%%").."|%s|" or "LINE|%s|%s|").."%.4f|%.4f|%.4f|%d",x.name,table.concat(t," and "),v,math.exp(d)-1,math.exp(.5*(ln(r.ehp,B.ehp)+ln(r.hit,B.hit)))-1,x.empty)) end end end) if #l>1 and not dull then for _,k in ipairs(l) do try{k} end end end
for n,l in ipairs(todo) do if n%of==sh then try(l) end end
-- KIND|type of a weapon you use, for the vendor search. Which weapons and which kinds of armour fit the build is worked out in gear.lua
for n,name in ipairs(names) do local it=IT.items[IT.slots[name].selItemId] if n%of==sh and it.base.weapon then print("KIND|"..it.type) end end
-- Uniques: tried on like any other item. The line that names a mechanic of your skills is shown with it, since the calculator does not read every line.
local WORDS,use={"Impal","Poison","Trap","Hazard","Shade","Darkness","Ambush","Stealth"},{} for _,s in ipairs(SKILLS) do for _,p in ipairs(s.parts or {s}) do pickskill(p.g,p.a) look() local d=build.calcsTab.mainEnv.player.mainSkill.activeEffect.grantedEffect.description or "" for _,w in ipairs(WORDS) do if d:find(w) then use[w]=true end end end end
local now,every=measure({}),{} for _,list in pairs(data.uniques) do for _,raw in pairs(type(list)=="table" and list or {}) do if type(raw)=="string" then every[#every+1]=raw end end end table.sort(every) -- every share has to see the same order, or some are left out
for n,raw in ipairs(every) do if n%of==sh then pcall(function() local x=new("Item"):Item("Rarity: UNIQUE\n"..raw) if not x.base then return end x:BuildModList() local lv=num(x.requirements and x.requirements.level) local best
  for _,name in ipairs(names) do if IT:IsItemValidForSlot(x,name) and (not name:find("Weapon") or x.type==IT.items[IT.slots[name].selItemId].type) then local v,d,e=0,0,0 if lv<=LV then local r=measure({repSlotName=name,repItem=x}) for i,s in ipairs(SKILLS) do d=d+s.w*ln(r.d[i],now.d[i]) end e=.5*(ln(r.ehp,now.ehp)+ln(r.hit,now.hit)) v=W*d+(1-W)*e
      for _,a in ipairs{"Str","Dex","Int"} do local m=num(r.o["Req"..a])-num(r.o[a]) if m>0 and m>num(now.o["Req"..a])-num(now.o[a]) then v=nil end end end -- not enough of an attribute to wear it
    if v and (not best or v>best[1]) then best={v,name,d,e} end end end
  if not best or lv>LV then return end local line,many=nil,0 for _,m in ipairs(x.explicitModLines or {}) do for w in pairs(use) do if m.line:find(w) and not m.line:find(" on [Yy]ou") and not m.line:find("^Cannot be") and not m.line:find("^Immun") then line=line or m.line many=many+1 end end end
  for _,m in ipairs(x.explicitModLines or {}) do if m.line:find("^You have no ") or m.line:find("^Your .* zero") then line=m.line end end -- the price comes first
  if best[1]>.01 then print(string.format("UNIQUE|%s|%s|%s|%d|%.4f|%.4f|%.4f|%s|%d",best[2],x.title or x.name,tostring(x.baseName),lv,best[1],math.exp(best[3])-1,math.exp(best[4])-1,line or "",many)) end end) end end
