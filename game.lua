-- For check_game.py: writes what Path of Building knows about every gem, the game's constants and its rule texts to OUT, as JSON.
local out={skills={},const=data.gameConstants,texts={}} for id,x in pairs(LoadModule("Data/KeywordPopups")) do out.texts[id]=x.description end
for _,g in pairs(data.gems) do for _,e in ipairs(g.grantedEffectList) do local sets,use={},{}
  for k,s in ipairs(e.statSets or {}) do local levels={} for l,x in pairs(s.levels or {}) do local v={} for i=1,#(s.stats or {}) do v[i]=x[i] or 0 end levels[tostring(l)]={mult=x.baseMultiplier,vals=v} end sets[k]={const=s.constantStats or {},stats=s.stats or {},levels=levels} end
  for l,x in pairs(e.levels or {}) do use[tostring(l)]={uses=x.storedUses or 0,cd=x.cooldown or 0} end out.skills[e.id]={sets=sets,levels=use} end end
local f=assert(io.open(os.getenv("OUT"),"w")) f:write(require("dkjson").encode(out)) f:close()
