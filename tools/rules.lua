-- What this tool does with every line of every skill, support gem and passive. tools/rules.py runs it and writes docs/rules/ from what it prints:
-- TRIED|gem: the plan tries this one. GEM|name|skill or support|level it needs|Spirit|weapons|types|fits a skill the plan tries|what it does. LINE|gem|kind|status|line. PASSIVE|status|line|reason|names
-- status: pob (Path of Building reads it), tool (respec/lua reads it), open (nobody does)
dofile((LIB:gsub('lib.lua','core.lua'))) dofile(HERE.."/skips.lua")
local SRC="" for _,f in ipairs{"core","packs","moods","rules","buffs","dress"} do local h=assert(io.open(HERE.."/"..f..".lua","rb")) SRC=SRC..h:read("*a") h:close() end
local function flat(l) return (l:gsub("%s*\n%s*"," ; "):gsub("|","/"):gsub("%s+$","")) end
local function bare(l) return (l:gsub("%-?[%d.]+","#"):gsub("%(#%-?#%)","#")) end
local function read(set,s) local m=set.statMap and set.statMap[s] or data.skillStatMap[s] if m and m[1] then return "pob" end if #s>12 and SRC:find(s,1,true) then return "tool" end end
local seen={} for _,x in ipairs(G) do local e=x.gemList[1] and x.gemList[1].gemData if e and not e.grantedEffect.support then seen[e.name]=true end end for n in pairs(seen) do print("TRIED|"..n) end
local acts={} for i,x in ipairs(G) do if x.enabled~=false then pickskill(i,1) end end look() for _,a in ipairs(build.calcsTab.mainEnv.player.activeSkillList) do acts[#acts+1]=a end
local function fits(g) for _,a in ipairs(acts) do if calcLib.canGrantedEffectSupportActiveSkill(g,a) then return "yes" end end return "no" end
local list={} for id,d in pairs(data.gems) do if d.grantedEffect then list[#list+1]={d.name,id,d} end end table.sort(list,function(a,b) if a[1]~=b[1] then return a[1]<b[1] end return a[2]<b[2] end)
for _,x in ipairs(list) do local d=x[3] local g=d.grantedEffect local w,t={},{} for n in pairs(g.weaponTypes or {}) do w[#w+1]=n end table.sort(w) for n,k in pairs(SkillType) do if g.skillTypes and g.skillTypes[k] then t[#t+1]=n end end table.sort(t)
  local L=g.levels[math.max(1,math.min(#g.levels,10))] or {} print(table.concat({"GEM",d.name,g.support and "support" or "skill",num(d.Tier),num(L.spiritReservationFlat),table.concat(w,","),table.concat(t,","),g.support and fits(g) or "yes",flat(g.description or "")},"|"))
  local had={} for _,ge in ipairs(d.grantedEffectList or {g}) do for i,set in ipairs(ge.statSets or {}) do local st=calcLib.buildSkillInstanceStats({level=math.max(1,math.min(#ge.levels,g.support and 1 or 10)),quality=0,statSet={index=i}},ge,set) local scope=set.statDescriptionScope or "skill_stat_descriptions"
    local out,map=data.describeStats(st,scope) local got={} for s,v in pairs(st) do local r=type(v)=="number" and v~=0 and read(set,s) if r then for _,l in ipairs((data.describeStats({[s]=v},scope))) do got[bare(l)]=got[bare(l)]=="tool" and "tool" or r end end end
    for _,l in ipairs(out) do local r=got[bare(l)] or map[l] and read(set,map[l]) or "open" l=flat(l) if l~="" and not had[l] then had[l]=true print(table.concat({"LINE",d.name,g.support and "support" or "skill",r,l},"|")) end end end end end
-- passives: the whole tree, and both ascendancies of the Shadow
local P,order={},{} local function see(who,l) l=flat(l) if l=="" then return end local x=P[l] if not x then local mods,rest=modLib.parseMod((l:gsub(" ; "," "))) local how=(condline(l) or impline(l)) and "tool" or mods and not rest and "pob" or "open" x={how,how=="open" and skipped(l) or "",{},0} P[l]=x order[#order+1]=l end if not x[3][who] then x[3][who]=true x[4]=x[4]+1 end end
for _,n in pairs(sp.tree.nodes) do if (n.type=="Notable" or n.type=="Normal" or n.type=="Keystone") and (not n.ascendancyName or n.ascendancyName=="Assassin" or n.ascendancyName=="Infiltrator") then for _,l in ipairs(n.sd or {}) do see(n.dn,l) end for _,o in ipairs(n.ascendancyName and n.options or {}) do for _,l in ipairs(o.sd or {}) do see(o.name,l) end end end end
table.sort(order) for _,l in ipairs(order) do local x=P[l] local k={} for n in pairs(x[3]) do k[#k+1]=n end table.sort(k) print(table.concat({"PASSIVE",x[1],l,x[2],table.concat(k,", ",1,math.min(3,#k))..(#k>3 and " and "..(#k-3).." more" or "")},"|")) end
print("RES ok")
