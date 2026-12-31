-- Three questions about what you have next to your combos. env: IN build, COMBO, CLEAR, W, NEW, GEM and SUP as in dress.lua, PART n of OF
-- 1. What to spend Spirit on. Your own buffs are switched off first, so they have to earn their place like any other. Prints FREE|Spirit without them, and
--    BUFF|name|gem level it needs|Spirit|score|boss gain|pack gain|life gain|your level or 0|level it is judged at. OWN|name|level|boss|pack|life is one of yours as it is now. One that moves no number is not listed: this tool cannot judge it. One may cost up to 30 Spirit more than you have, since the campaign gives that much at a time.
-- ponytail: each buff is judged alone, and Meta gems are left out. With Jagged Edge on, Attrition gives 7.2% instead of 7.6%, and Blasphemy with Despair, for all 60 Spirit, less than Jagged Edge alone for 30
-- ponytail: supports on a buff are not tried. Of all that fit a buff and drop in the campaign, none changed a number, and most cost 10 to 40 Spirit
-- 2. With ASC, every ascendancy of your class, with every set of big passives that you can pay for: with the points you have used, with two more, and with all 8. PART n of OF.
--    OWN|ascendancy|points used|big passives, then SET|points|ascendancy|points it needs|big passives|score|boss gain|pack gain|life gain|lines that are not in the math. Gains are seen from what you have now.
-- 3. With ORDER, which gem to get first. FINAL is the supports you should end up with, like SUP. UP levels, like "Skill=8|Skill=7". ADD new buffs, and OFF the ones that go when those come. Prints STEP|skill|sup, up or on|what|boss gain|pack gain|life gain, best next one first.
-- 4. With LEVELS, which of these higher levels, like "Skill=7|Skill=8" with the level you have, cost more mana than they are worth. Prints HOLD|skill.
dofile((LIB:gsub('lib.lua','core.lua')))
local W,LV,GEM=tonumber(os.getenv("W") or "") or .5,build.characterLevel,tonumber(os.getenv("GEM") or "") or 20 local part,of=tonumber(os.getenv("PART") or 0),tonumber(os.getenv("OF") or 1)
local function measure(ov,extra) local r={} for i,x in ipairs{{os.getenv("COMBO"),"boss"},{os.getenv("CLEAR"),"pack"}} do local c=setcombo(extra and extra(x[1]) or x[1],x[2]) local d,o=skilldmg(c,function(g,a,skip) pickskill(g,a) return CF(ov or {},false,nil,skip) end,i>1,ov or {}) r[i]=math.max(d,1e-9) if i==1 then r[3]=math.max(1,(safe(o,c))) end end return r end
local function gain(r,B) return W*.5*(math.log(r[1]/B[1])+math.log(r[2]/B[2]))+(1-W)*math.log(r[3]/B[3]) end
if os.getenv("ASC") then dofile(HERE.."/skips.lua") edge() CF=build.calcsTab:GetMiscCalculator()
  local own,mine,used={},sp.curAscendClassName,0 for _,n in pairs(sp.allocNodes) do if n.ascendancyName==mine then own[n]=true if n.type~="AscendClassStart" then used=used+1 end end end
  local function called(n,i) local o=n.options and n.options[i] if not o then return n.dn end local s=o.name~=n.name and o.name for _,l in ipairs(o.sd or {}) do s=s or l:match("^Grants Skill: (.*)") end return n.name.." ("..(s or i)..")" end
  -- The dart trap goes off with every trap. ponytail: one dart of the cross is taken to hit
  local function darts(t) local function has(set) for n in pairs(set) do if n.dn=="Target: The Lord's Labyrinth" then return true end end end return has(t) and function(text) return (text:gsub("([^,]*Trap)( ?x?%d*)",function(a,b) return a..b..", Dart Traps"..b end)) end end
  local function put(t,on) for n in pairs(t) do n.alloc=on or false sp.allocNodes[n.id]=on and n or nil end end
  local function apply() out() edge() CF=build.calcsTab:GetMiscCalculator() KNOWN={} for i=#ALL,1,-1 do if ALL[i].name=="Dart Traps" then table.remove(ALL,i) end end
    for i,g in ipairs(G) do for j,k in ipairs(g.displaySkillList or {}) do if k.activeEffect.grantedEffect.name=="Dart Traps" then ALL[#ALL+1]={name="Dart Traps",g=i,a=j,d=1,w=1} end end end end
  local function order(a,b) if a[1].id~=b[1].id then return a[1].id<b[1].id end return a[2]<b[2] end
  local names={} for n in pairs(own) do if n.type=="Notable" then names[#names+1]=n.dn end end print(string.format("OWN|%s|%d|%s",mine,used,table.concat(names,";")))
  -- Every set is played, so a passive that only pays off with another one is seen. A set that could take one more big passive for the same points is left out.
  local B,turn,sizes=measure(nil,darts(own)),0,{} for _,x in ipairs{used,used+2,8} do if x>1 and x<=8 then sizes[x]=true end end
  for id,class in pairs(sp.curClass.classes) do if class.startNodeId then sp:SelectAscendClass(id) local asc,root=class.name,sp.nodes[class.startNodeId]
    -- d: how many points away a passive is, p: the one before it
    local d,p,q,h={[root]=0},{},{root},1 while q[h] do local n=q[h] h=h+1 for _,m in ipairs(n.linked) do if d[m]==nil and m.ascendancyName==asc then d[m]=d[n]+1 p[m]=n q[#q+1]=m end end end
    local big={} for _,n in ipairs(q) do if n.type=="Notable" then for i=1,n.options and #n.options or 1 do big[#big+1]={n,i} end end end table.sort(big,order)
    for size=1,8 do if sizes[size] then local seen={}
      local function play(set,points,picks) turn=turn+1 if turn%of~=part then return end local names,dead={},{} for i,b in ipairs(picks) do if b[1].options then choose(b[1],b[2]) end names[i]=called(b[1],b[2]) end
        for n in pairs(set) do for _,l in ipairs(n.sd or {}) do local mods,rest=modLib.parseMod(l) if not impline(l) and not condline(l) and (not mods or rest) and not skipped(l) then dead[#dead+1]=l end end end
        put(set,true) apply() local ok,r=pcall(measure,nil,darts(set)) set[root]=nil put(set) if ok then print(string.format("SET|%d|%s|%d|%s|%.4f|%.4f|%.4f|%.4f|%s",size,asc,points,table.concat(names,";"),gain(r,B),r[1]/B[1]-1,r[2]/B[2]-1,r[3]/B[3]-1,table.concat(dead," / "))) end end
      local function grow(set,points,picks) local more for _,b in ipairs(big) do if not set[b[1]] then local t,c,m={},points,b[1] for n in pairs(set) do t[n]=true end while not t[m] do t[m]=true c=c+1 m=p[m] end
          if c<=size then more=true local x,k={b,unpack(picks)},{} table.sort(x,order) for i,y in ipairs(x) do k[i]=y[1].id..":"..y[2] end k=table.concat(k," ") if not seen[k] then seen[k]=true grow(t,c,x) end end end end if not more and #picks>0 then play(set,points,picks) end end
      grow({[root]=true},0,{}) end end end end
  return end
local KEEP={} for i,g in ipairs(G) do KEEP[i]=g end
-- the build with one more gem or without. Some skills bring a second one along, so everything that was not there before has to go again
local function with(g) for i=#G,1,-1 do G[i]=nil end for i,x in ipairs(KEEP) do G[i]=x end if g then G[#G+1]=g build.skillsTab:ProcessSocketGroup(g) end local o=out() local left=num(o.SpiritUnreserved) edge() CF=build.calcsTab:GetMiscCalculator() return left end
local function gem(d,id,lv) return {nameSpec=d.name,level=lv,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemId=id,skillId=d.grantedEffectId,variantId=d.variantId} end
local function always(e) return e and not e.support and (e.skillTypes[SkillType.HasReservation] or e.skillTypes[SkillType.Persistent]) end
local mine={} for _,g in ipairs(G) do local x=g.gemList[1] if x and x.gemData and g.enabled~=false and not x.gemData.grantedEffect.support and (not mine[x.nameSpec] or num(x.level)>num(mine[x.nameSpec].gemList[1].level)) then mine[x.nameSpec]=g end end
if os.getenv("ORDER") then local todo,S,room,off={},{},{},{} local function list(k,f) for x in (os.getenv(k) or ""):gmatch("[^|]+") do local n,v=x:match("^([^=]+)=?(.*)$") if mine[n] then f(n,v,mine[n]) end end end local function names(t) local h={} for i,x in ipairs(t) do h[x]=true end return h end
  list("FINAL",function(n,v,g) local fin,had={},{} for x in v:gmatch("[^,]+") do fin[#fin+1]=x end for i=2,#g.gemList do had[i-1]=g.gemList[i] end local has={} for _,x in ipairs(had) do has[x.nameSpec]=true end room[g]={had=had,fin=names(fin),size=math.max(#had,#fin)}
    for _,x in ipairs(fin) do if not has[x] then for id,d in pairs(data.gems) do if d.name==x and d.grantedEffect.support then S[#S+1]={n=n,g=g,kind="sup",what=x,gem=gem(d,id,1)} break end end end end end)
  list("UP",function(n,v,g) local x=g.gemList[1] if tonumber(v)>num(x.level) then S[#S+1]={n=n,g=g,kind="up",what=v,was=x.level} end end) list("ADD",function(n,_,g) S[#S+1]={n=n,g=g,kind="on",what=g.gemList[1].level} end) list("OFF",function(n,_,g) off[#off+1]=g end)
  local function try(done) local any for g,r in pairs(room) do for i=#g.gemList,2,-1 do table.remove(g.gemList,i) end local L=g.gemList for _,x in ipairs(r.had) do if r.fin[x.nameSpec] then L[#L+1]=x end end for _,s in ipairs(S) do if done[s] and s.g==g and s.gem then L[#L+1]=s.gem end end for _,x in ipairs(r.had) do if not r.fin[x.nameSpec] and #L-1<r.size then L[#L+1]=x end end end
    for _,s in ipairs(S) do if s.kind=="up" then s.g.gemList[1].level=done[s] and tonumber(s.what) or s.was elseif s.kind=="on" then s.g.enabled=done[s] or false any=any or done[s] end end for _,g in ipairs(off) do g.enabled=not any end
    for _,g in ipairs(KEEP) do build.skillsTab:ProcessSocketGroup(g) end with() KNOWN={} return measure() end
  -- the best next one, on top of what is already done. Gems make each other stronger, so all that are left are tried again each time, except ones that did next to nothing at first
  local done,now={},try({}) for i,s in ipairs(S) do todo[i]=s s.i=i s.v=1e9 end while #todo>0 do for _,s in ipairs(todo) do if math.abs(s.v)>.002 then done[s]=true s.r=try(done) done[s]=nil s.v=gain(s.r,now) end end
    table.sort(todo,function(a,b) if a.v~=b.v then return a.v>b.v end return a.i<b.i end) local s=table.remove(todo,1) done[s]=true local r=math.abs(s.v)>.002 and s.r or try(done) print(string.format("STEP|%s|%s|%s|%.4f|%.4f|%.4f",s.n,s.kind,s.what,r[1]/now[1]-1,r[2]/now[2]-1,r[3]/now[3]-1)) now=r end
  return end
if os.getenv("LEVELS") then local B=measure() for n,v in os.getenv("LEVELS"):gmatch("([^=|]+)=(%d+)") do local g=mine[n] if g then local x=g.gemList[1] local to=x.level x.level=tonumber(v) build.skillsTab:ProcessSocketGroup(g) with() KNOWN={} local r=measure() if B[1]/r[1]+B[2]/r[2]+B[3]/r[3]-3<-.002 then print("HOLD|"..n) end x.level=to build.skillsTab:ProcessSocketGroup(g) end end return end
local own={} for n,g in pairs(mine) do if not g.source and always(g.gemList[1].gemData.grantedEffect) then own[n]=g g.enabled=false end end local FREE=with() print("FREE|"..FREE) local B=measure()
local list={} for id,d in pairs(data.gems) do if (d.Tier or 0)>=1 and always(d.grantedEffect) and not d.grantedEffect.skillTypes[SkillType.Meta] then list[#list+1]={d.name,id,d} end end table.sort(list,function(a,b) return a[1]<b[1] end)
for n,x in ipairs(list) do if n%of==part then local d,g=x[3],own[x[1]] local was=g and num(g.gemList[1].was or g.gemList[1].level) or 0 local lv=math.max(was,gemtop(d,GEM,LV)) if d.Tier<=lv then
    local function row(k) local ok,r=pcall(measure) if not ok then return end local v=gain(r,B) local a,b,c=r[1]/B[1]-1,r[2]/B[2]-1,r[3]/B[3]-1 if k then print(string.format("OWN|%s|%d|%.4f|%.4f|%.4f",d.name,was,a,b,c)) else return v,a,b,c end end
    if g then g.enabled=true g.gemList[1].level=was with() row(true) g.gemList[1].level=lv end local left=with(not g and {label="",enabled=true,gemList={gem(d,x[2],lv)}} or nil)
    if left>=-30 and left<FREE then local v,a,b,c=row() if v and v>.005 then print(string.format("BUFF|%s|%d|%d|%.4f|%.4f|%.4f|%.4f|%d|%d",d.name,d.Tier,FREE-left,v,a,b,c,was,lv)) end end if g then g.enabled=false g.gemList[1].level=was end end end end
