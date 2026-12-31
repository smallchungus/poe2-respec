-- The best support gems for every skill. Supports you already have stay where they are, unless two others are clearly better (SWAP, 3%). env: IN build, NEW, GEM and SUP as in dress.lua, W as in opt.lua.
-- GEMS names split by "|", or "all" for share PART of OF of every skill you press. ONLY the supports worth a look per skill, like "Skill=Support,Support|Skill=Support", which saves most of the time.
-- With COMBO and CLEAR a skill is judged inside those combos. Without them it is judged alone: that is how combos.lua gets to see every skill at its best before it compares them.
local ask4,B,P=os.getenv("GEMS") or "",os.getenv("COMBO") or "",os.getenv("CLEAR") or "" local alone=B=="" and P==""
dofile((LIB:gsub('lib.lua','core.lua'))) MEMO={} FREEMANA=alone -- alone, a skill is pressed far more often than in any combo
local W=tonumber(os.getenv("W") or "") or .5
local TIER=build.characterLevel<45 and 2 or 3 -- typed by hand: stronger support gems do not drop yet at that level
local get=function(g,a) return ask(g,a) end local function family(n) return (n:gsub(" [IVX]+$","")) end
-- Ambrosia empties your mana flask, one drink for every use, and you need that flask for your mana. So it is never picked, and it goes when you have it
local ROOM={} for n,k in (os.getenv("ROOM") or ""):gmatch("([^=|]+)=(%d+)") do ROOM[n]=tonumber(k) end -- how many sockets your gem has. A new one has 2
local function drinks(n) return n:find("^Ambrosia") end
local function best(skill)
  local g,at for i,x in ipairs(G) do if x.gemList[1] and x.enabled~=false and x.gemList[1].nameSpec==skill then g,at=x,i end end if not g then return end
  LONER=false local L=g.gemList local had,keep={},{} for i=2,#L do had[i-1]=L[i] if not drinks(L[i].nameSpec) then keep[#keep+1]=L[i] end end
  local text=alone and {{skill.." x4","boss"},{skill,"pack"}} or {} if not alone then if B~="" then text[#text+1]={B,"boss"} end if P~="" then text[#text+1]={P,"pack"} end end
  local list={} for _,x in ipairs(text) do local ok,s=pcall(setcombo,x[1],x[2]) if ok then local uses for _,p in ipairs(s.parts) do uses=uses or p.g==at end if not(alone and x[2]=="pack" and s.parts[1].still) then list[#list+1]={x[1],x[2],uses} end end end if #list==0 then return end
  -- a combo without this skill keeps its score, so only the others are played again
  local RATED={} local function rate(sup,again) local k={} for i,x in ipairs(sup) do k[i]=x.nameSpec..num(x.level) end table.sort(k) k=table.concat(k,"|") local r=RATED[k] if r and not again then return r[1],r[2] end for i=#L,2,-1 do table.remove(L,i) end for _,x in ipairs(sup) do L[#L+1]=x end build.skillsTab:ProcessSocketGroup(g)
    local alone=apart(g) if alone and LONER then for k in pairs(MEMO) do if k:match(" (%d+) %d+$")==tostring(at) then MEMO[k]=nil end end else MEMO={} end LONER=alone -- what the other skills do stays the same, if this one does not reach them
    for id,p in pairs(KNOWN) do if p.g==at then KNOWN[id]=nil end end
    local v,d=0,{} for _,x in ipairs(list) do if x[3] then local ok,s=pcall(setcombo,x[1],x[2]) if not ok then return end local ok,y=pcall(skilldmg,s,get,true,{}) if not ok then return end d[x[2]]=y v=v+(#list>1 and .5 or 1)*math.log(math.max(y,1e-9)) end end RATED[k]={v,d} return v,d end
  local v0,d0=rate(had) if not v0 then return end local act pickskill(at,1) look() for _,a in ipairs(build.calcsTab.mainEnv.player.activeSkillList) do if a.socketGroup==g then act=a break end end if not act then return end
  local only for n,l in (os.getenv("ONLY") or ""):gmatch("([^=|]+)=([^|]*)") do if n==skill then only=","..l..","  for _,x in ipairs(had) do only=only..x.nameSpec.."," end end end
  local top={} for id,d in pairs(data.gems) do local e=d.grantedEffect if e and e.support and not drinks(d.name) and (not only or only:find(","..d.name..",",1,true)) and (d.Tier or 0)>=1 and d.Tier<=TIER and calcLib.canGrantedEffectSupportActiveSkill(e,act) then local f=family(d.name) if not top[f] or d.Tier>top[f][1] then top[f]={d.Tier,d,id} end end end
  local C={} for _,x in pairs(top) do local d=x[2] C[#C+1]={nameSpec=d.name,level=1,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemId=x[3],skillId=d.grantedEffectId,variantId=d.variantId} end table.sort(C,function(a,b) return a.nameSpec<b.nameSpec end)
  -- Playing both combos for a support takes 40 ms, and most supports do nothing for a skill. A look at every number the calculator gives takes 4: the ones that change none, or only make it cost more mana, are out, unless core.lua reads something in them itself.
  do local ALLON={} for _,k in ipairs(CONDS) do ALLON[k]=true end for k in ("Extracted Ailment StealthBrokenRecently Alert KillsPoisoned Cast1 Cast2 Cast3 Cast4 Stab1 Stab2 Stab3 Stab4 Ailing BoostKills Lit Burns DodgeRolledRecently HitMeleeRecently HitProjectileRecently KilledRecently Shard1 Haz1 Pois1"):gmatch("%w+") do ALLON[k]=true end for _,x in ipairs(RULE.streaks) do ALLON["Streak"..x[1]]=true end
    local b,size={},0 local function changes(c) for i=#L,2,-1 do table.remove(L,i) end L[2]=c build.skillsTab:ProcessSocketGroup(g) local n=#(g.displaySkillList or {}) if not c then size=n elseif n~=size then return true end -- without c: remember what the skill does alone
      for a=1,n do for i,on in ipairs{ALLON,false} do pickskill(at,a) local was=ON ON=on or was local ok,o=pcall(again,at,a) ON=was if not ok then return true end
        if not c then local w={} for k,v in pairs(o) do if type(v)=="number" then w[k]=v end end b[a..":"..i]=w else local w=b[a..":"..i] for k,v in pairs(o) do if type(v)=="number" and w[k]~=v and not (v>(w[k] or 0) and k:find("^%a*Cost%a*$")) then return true end end for k in pairs(w) do if type(o[k])~="number" then return true end end end end end end
    local function read(c) for _,e in ipairs(data.gems[c.gemId].grantedEffectList) do for _,s in ipairs(e.statSets or {}) do for _,x in ipairs(s.constantStats or {}) do if READ[x[1]] then return true end end for _,x in ipairs(s.stats or {}) do if READ[x] then return true end end end end end
    local C2,all={},changes() for _,c in ipairs(C) do if all or read(c) or changes(c) then C2[#C2+1]=c end end C=C2 end
  -- ponytail: one socket after the other, the second one from the 15 that did best in the first, so a pair that only works together can be missed
  local function fill(from) local now={} for i,x in ipairs(from) do now[i]=x end local v,d=rate(now) local C,first=C
    while v and #now<math.max(2,ROOM[skill] or 0) do local good={} for _,c in ipairs(C) do local dup for _,x in ipairs(now) do dup=dup or family(x.nameSpec)==family(c.nameSpec) end if not dup then now[#now+1]=c local x,y=rate(now) now[#now]=nil if x and x>v+.001 then good[#good+1]={x,y,c} end end end
      if #good==0 then break end table.sort(good,function(a,b) return a[1]>b[1] end) if not first then first={} for i=1,math.min(16,#good) do first[i]=good[i][3].nameSpec end end v,d,now[#now+1]=good[1][1],good[1][2],good[1][3] C={} for i=2,math.min(16,#good) do C[i-1]=good[i][3] end end
    return now,v or -1e9,d,first end
  local SWAP=.03 local now,v,d,first=fill(keep) if #had>0 then local n2,v2,d2,f2=fill({}) if v2>v+SWAP then now,v,d=n2,v2,d2 end first=f2 or first end
  -- a support that does nothing here can move to another skill
  if not alone then for i,x in ipairs(had) do local less={} for k,y in ipairs(had) do if k~=i then less[#less+1]=y end end local v=rate(less) if v and v0-v<.001 then print("IDLE|"..skill.."|"..x.nameSpec) end end end
  local own={} for _,x in ipairs(had) do own[x.nameSpec]=true end local t,new={},{} for i,x in ipairs(now) do t[i]=x.nameSpec if not own[x.nameSpec] then new[#new+1]=x.nameSpec end end rate(alone and had or now,true)
  if first then print("TOP|"..skill.."|"..table.concat(first,",")) end
  local function up(k) return d0[k] and d[k]/math.max(d0[k],1e-9)-1 or 0 end if #new>0 then print(string.format("SUP|%s|%s|%s|%.4f|%.4f",skill,table.concat(t,","),table.concat(new,","),up"boss",up"pack")) end end
if ask4=="all" then local t,i,of,part={},0,tonumber(os.getenv("OF") or 1),tonumber(os.getenv("PART") or 0) for _,g in ipairs(G) do local x=g.gemList[1] local e=x and x.gemData and x.gemData.grantedEffect if e and g.enabled~=false and not e.support and not e.skillTypes[SkillType.Persistent] then i=i+1 if i%of==part then t[#t+1]=x.nameSpec end end end ask4=table.concat(t,"|") end
for n in ask4:gmatch("[^|]+") do local t=os.clock() best(n) if os.getenv("TIMES") then print(string.format("TIMES|%s|%.2f|%.2f",n,os.clock()-t,os.clock())) end end
