-- For check_game.py: writes what Path of Building knows about every gem, the game's constants and its rule texts to OUT, as JSON.
-- With ASK (and IN, any build) it writes who reads what instead: every passive line, and every number of every gem that neither Path of Building nor this tool uses.
local function save(t) local f=assert(io.open(os.getenv("OUT"),"w")) f:write(require("dkjson").encode(t)) f:close() end
if os.getenv("ASK") then dofile((LIB:gsub('lib.lua','core.lua'))) local out,own={passives={},skills={}},"" for _,f in ipairs{"core.lua","packs.lua","gems.lua","combos.lua","buffs.lua","grow.lua","dress.lua","rules.lua"} do own=own..readfile(HERE.."/"..f) end
  for _,n in pairs(sp.nodes) do if n.dn and n.sd and n.sd[1] then local t={} for i,l in ipairs(n.sd) do local m=n.mods and n.mods[i] t[i]={(l:gsub("\n"," ")),(condline(l) or impline(l)) and "this tool" or m and m.list and #m.list>0 and not m.extra and "Path of Building" or "NOBODY"} end out.passives[n.dn]=t end end
  for _,g in pairs(data.gems) do for _,e in ipairs(g.grantedEffectList) do local t={} for _,s in ipairs(e.statSets or {}) do local function see(k) if s.statMap and s.statMap[k]==nil and not own:find(k,1,true) then t[k]=true end end for _,c in ipairs(s.constantStats or {}) do see(c[1]) end for _,k in ipairs(s.stats or {}) do see(k) end end out.skills[e.id]=t end end
  return save(out) end
local out={skills={},const=data.gameConstants,texts={}} for id,x in pairs(LoadModule("Data/KeywordPopups")) do out.texts[id]=x.description end
for _,g in pairs(data.gems) do for _,e in ipairs(g.grantedEffectList) do local sets,use={},{}
  for k,s in ipairs(e.statSets or {}) do local levels={} for l,x in pairs(s.levels or {}) do local v={} for i=1,#(s.stats or {}) do v[i]=x[i] or 0 end levels[tostring(l)]={mult=x.baseMultiplier,vals=v} end sets[k]={const=s.constantStats or {},stats=s.stats or {},levels=levels} end
  for l,x in pairs(e.levels or {}) do use[tostring(l)]={uses=x.storedUses or 0,cd=x.cooldown or 0} end out.skills[e.id]={sets=sets,levels=use} end end
save(out)
