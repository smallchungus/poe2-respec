-- Three questions about what you have next to your combos. env: IN build, COMBO, CLEAR, W, NEW, GEM and SUP as in dress.lua, PART n of OF
-- 1. What to spend Spirit on. Your own buffs are switched off first, so they have to earn their place like any other. Prints FREE|Spirit without them, and
--    BUFF|name|gem level it needs|Spirit|score|boss gain|pack gain|life gain|your level or 0|level it is judged at. OWN|name|level|boss|pack|life is one of yours as it is now. One that moves no number is not listed: this tool cannot judge it. One may cost up to 30 Spirit more than you have, since the campaign gives that much at a time.
-- ponytail: each buff is judged alone, and Meta gems are left out. With Jagged Edge on, Attrition gives 7.2% instead of 7.6%, and Blasphemy with Despair, for all 60 Spirit, less than Jagged Edge alone for 30
-- ponytail: supports on a buff are not tried. Of all that fit a buff and drop in the campaign, none changed a number, and most cost 10 to 40 Spirit
-- 2. With ASC, every ascendancy of your class, with the best sets of big passives that you can pay for: with the points you have used, with two more, and with all 8. PART n of OF. The parts tell each other what they found, see meet() in calc.py.
--    LEARNED|gain=set|... is what it knows about the sets then. The next time that can come in PRIOR, and ROUND is a number that goes up each time.
--    OWN|ascendancy|points used|big passives, then SET|points|ascendancy|points it needs|big passives|score|boss gain|pack gain|life gain|lines that are not in the math|the set, as in ASCEND|boss combo|pack combo. Gains are seen from what you have now.
--    The sets that look best also get the press order that is best for them, since the best set for the old order is often not the best one. ALSO: other combos to try with every set, see core.lua.
-- 3. With ORDER, which gem to get first. FINAL is the supports you should end up with, like SUP. UP levels, like "Skill=8|Skill=7". ADD new buffs, and OFF the ones that go when those come. Prints STEP|skill|sup, up or on|what|boss gain|pack gain|life gain, best next one first.
-- 4. With LEVELS, which of these higher levels, like "Skill=7|Skill=8" with the level you have, cost more mana than they are worth. Prints HOLD|skill.
dofile((LIB:gsub('lib.lua','core.lua')))
local W,LV,GEM=tonumber(os.getenv("W") or "") or .5,build.characterLevel,tonumber(os.getenv("GEM") or "") or 20 local part,of=tonumber(os.getenv("PART") or 0),tonumber(os.getenv("OF") or 1)
local PLAY={{os.getenv("COMBO"),1},{os.getenv("CLEAR"),2}} for kind,text in (os.getenv("ALSO") or ""):gmatch("(%a+):([^|]+)") do PLAY[#PLAY+1]={text,kind=="pack" and 2 or 1} end
local function learn(x) for _,y in ipairs(PLAY) do if y[1]==x[1] and y[2]==x[2] then return end end PLAY[#PLAY+1]=x end
local function measure(ov,extra) local r={by={}} for i,x in ipairs(PLAY) do local k=x[2] local c=setcombo(extra and extra(x[1]) or x[1],k==1 and "boss" or "pack") local d,o=skilldmg(c,function(g,a,skip) pickskill(g,a) return CF(ov or {},false,nil,skip) end,k>1,ov or {}) if d>(r[k] or 0) then r[k]=d r.by[k]=x[1] if k==1 then r[3]=math.max(1,(safe(o,c))) end end end for k=1,3 do r[k]=r[k] or 1e-9 end return r end
-- the same with the press order that is best for this tree, for each of the two fights
local function fit(extra) local r=measure(nil,extra) if extra then return r end for k=1,2 do if r.by[k] then refresh() local C=climber(r.by[k],k==1 and "boss" or "pack") local on={} for _,p in ipairs(C.base.parts) do on[p.name]=true end local x=C.climb(on,nil,nil,true) MEMO,CARE=nil,nil KNOWN={} if x.b and x.d>C.now*1.001 then learn{C.show(x.b),k} end end end return measure() end
local function gain(r,B) return W*.5*(math.log(r[1]/B[1])+math.log(r[2]/B[2]))+(1-W)*math.log(r[3]/B[3]) end
if os.getenv("ASC") then dofile(HERE.."/skips.lua") dofile(HERE.."/climb.lua") edge() CF=build.calcsTab:GetMiscCalculator()
  local own,mine,used={},sp.curAscendClassName,0 local now={id=sp.curAscendClassId,asc=mine,set=own,picks={}} for _,n in pairs(sp.allocNodes) do if n.ascendancyName==mine then own[n]=true if n.type=="AscendClassStart" then now.root=n else used=used+1 end
    if n.type=="Notable" then now.picks[#now.picks+1]={n,(sp.hashOverrides[n.id] or {}).variantIndex or 1} end end end now.points,now.k=used,"now"
  local function called(n,i) local o=n.options and n.options[i] if not o then return n.dn end local s=o.name~=n.name and o.name for _,l in ipairs(o.sd or {}) do s=s or l:match("^Grants Skill: (.*)") end return n.name.." ("..(s or i)..")" end
  -- The dart trap goes off with every trap. ponytail: one dart of the cross is taken to hit
  local function darts(t) local function has(set) for n in pairs(set) do if n.dn=="Target: The Lord's Labyrinth" then return true end end end return has(t) and function(text) return (text:gsub("([^,]*Trap)( ?x?%d*)",function(a,b) return a..b..", Dart Traps"..b end)) end end
  local function put(t,on) for n in pairs(t) do n.alloc=on or false sp.allocNodes[n.id]=on and n or nil end end
  local heavy=true -- only a skill that comes or goes needs the full refresh, which takes as long as playing the set
  local function apply(t) local now=false for n in pairs(t) do for _,l in ipairs(n.sd or {}) do now=now or l:find("^Grants Skill")~=nil end end if now or heavy then out() end heavy=now edge() CF=build.calcsTab:GetMiscCalculator() KNOWN={} for i=#ALL,1,-1 do if ALL[i].name=="Dart Traps" then table.remove(ALL,i) end end
    for i,g in ipairs(G) do for j,k in ipairs(g.displaySkillList or {}) do if k.activeEffect.grantedEffect.name=="Dart Traps" then ALL[#ALL+1]={name="Dart Traps",g=i,a=j,d=1,w=1} end end end end
  local function order(a,b) if a[1].id~=b[1].id then return a[1].id<b[1].id end return a[2]<b[2] end
  local names={} for n in pairs(own) do if n.type=="Notable" then names[#names+1]=n.dn end end print(string.format("OWN|%s|%d|%s",mine,used,table.concat(names,";")))
  -- A set is worth what its big passives add, alone and in twos. So each of them is played alone, and then enough sets that every two were together at least once: a passive that only pays off with another one shows there.
  -- That says what every other set should give. The ones that look best are played too, until none that was not played looks better. A set that could take one more big passive for the same points is left out.
  local B,sizes,jobs,groups,first,V,said=fit(darts(own)),{},{},{},{},{},{} for _,x in ipairs{used,used+2,8} do if x>1 and x<=8 then sizes[x]=true end end
  local function key(asc,picks) local k={asc} for i,y in ipairs(picks) do k[i+1]=y[1].id..":"..y[2] end return table.concat(k," ") end
  for id,class in pairs(sp.curClass.classes) do if class.startNodeId then local asc=class.name local q,d,p,root=ascendancy(id)
    local big={} for _,n in ipairs(q) do if n.type=="Notable" then for i=1,n.options and #n.options or 1 do big[#big+1]={n,i} end end end table.sort(big,order)
    local function job(set,points,picks) return {id=id,asc=asc,root=root,set=set,points=points,picks=picks,k=key(asc,picks)} end
    first[#first+1]=job({[root]=true},0,{}) for _,b in ipairs(big) do if d[b[1]]<=8 then local t,m,picks={[root]=true},b[1],{b} while not t[m] do t[m]=true m=p[m] if m.type=="Notable" then picks[#picks+1]={m,1} end end table.sort(picks,order) first[#first+1]=job(t,d[b[1]],picks) end end
    local last={} for size=1,8 do if sizes[size] then local seen,L={},{} groups[#groups+1]=L last=L
      local function grow(set,points,picks) local more for _,b in ipairs(big) do if not set[b[1]] then local t,c,m,x={},points,b[1],{unpack(picks)} for n in pairs(set) do t[n]=true end while not t[m] do t[m]=true c=c+1 if m.type=="Notable" then x[#x+1]=m==b[1] and b or {m,1} end m=p[m] end
          if c<=size then more=true table.sort(x,order) local k=key(asc,x) if not seen[k] then seen[k]=true grow(t,c,x) end end end end
        if not more and #picks>0 then local x=job(set,points,picks) x.size=size L[#L+1]=x jobs[#jobs+1]=x end end
      grow({[root]=true},0,{}) table.sort(L,function(a,b) return a.k<b.k end) end end
    local new={} local function twos(x,f) for i=2,#x.picks do for j=1,i-1 do f(x.picks[j][1].id..":"..x.picks[j][2].." "..x.picks[i][1].id..":"..x.picks[i][2]) end end end
    for _,x in ipairs(last) do twos(x,function(two) new[two]=true end) end while next(new) do local best,most=nil,0 for _,x in ipairs(last) do local n=0 twos(x,function(two) n=n+(new[two] and 1 or 0) end) if n>most then best,most=x,n end end first[#first+1]=best twos(best,function(two) new[two]=nil end) end end end
  local function play(x,best) if x.id~=sp.curAscendClassId then sp:SelectAscendClass(x.id) end local names,dead={},{} for i,b in ipairs(x.picks) do if b[1].options then choose(b[1],b[2]) end names[i]=called(b[1],b[2]) end
    for n in pairs(x.set) do for _,l in ipairs(n.sd or {}) do local mods,rest=modLib.parseMod(l) if not impline(l) and not condline(l) and (not mods or rest) and not skipped(l) then dead[#dead+1]=l end end end
    put(x.set,true) apply(x.set) local ok,r=pcall(best and fit or measure,unpack(best and {darts(x.set)} or {nil,darts(x.set)},1,2)) x.set[x.root]=nil put(x.set) x.set[x.root]=true if not ok then return -1e9 end
    said[x.k]=string.format("%s|%d|%s|%.4f|%.4f|%.4f|%.4f|%s",x.asc,x.points,table.concat(names,";"),gain(r,B),r[1]/B[1]-1,r[2]/B[2]-1,r[3]/B[3]-1,table.concat(dead," / ").."|"..x.k.."|"..(r.by[1] or "").."|"..(r.by[2] or "")) return gain(r,B),r end
  -- V: what each set is worth, by key. best: give each its own order
  local function run(list,V,best) local L,done,mine={},{},{} for _,x in ipairs(list) do if not V[x.k] and not done[x.k] then done[x.k]=true L[#L+1]=x end end table.sort(L,function(a,b) return a.k<b.k end)
    for i,x in ipairs(L) do if i%of==part then local v,r=play(x,best) V[x.k]=v mine[#mine+1]=string.format("%.17g=%.17g:%s@%s@%s",v,v,x.k,best and r and r.by[1] or "",best and r and r.by[2] or "") end end
    if of>1 then print("ASK|0|"..table.concat(mine,"|")) io.stdout:flush() local new={} for v,k,a,b in io.read():gmatch("|([^:|]+):([^@|]+)@([^@|]*)@([^@|]*)") do V[k]=tonumber(v) new[#new+1]={a,1} new[#new+1]={b,2} end table.sort(new,function(a,b) if a[2]~=b[2] then return a[2]<b[2] end return a[1]<b[1] end) for _,x in ipairs(new) do if x[1]~="" then learn(x) end end end return #L end
  -- What it learned the last time still says how the sets compare, even when all of them moved a bit. So then only a fourth of the first ones are played again, other ones each time.
  local prior,shift,round={},{},tonumber(os.getenv("ROUND") or "") or 0 for v,k in (os.getenv("PRIOR") or ""):gmatch("([^=|]+)=([^|]+)") do prior[k]=tonumber(v) end
  local function value(x) return V[x.k] or prior[x.k] and prior[x.k]+(shift[x.asc] or 0) end
  local function moved() local s,n={},{} for _,L in ipairs{first,jobs} do for _,x in ipairs(L) do if V[x.k] and prior[x.k] then s[x.asc]=(s[x.asc] or 0)+V[x.k]-prior[x.k] n[x.asc]=(n[x.asc] or 0)+1 end end end for asc,v in pairs(s) do shift[asc]=v/n[asc] end end
  local one,two -- what a big passive adds, and what two of them add on top of that
  local function guess(x) local v=value{k=x.asc,asc=x.asc} for i,a in ipairs(x.picks) do local p=a[1].id..":"..a[2] v=v+(one[p] or 0) for j=1,i-1 do v=v+(two[x.picks[j][1].id..":"..x.picks[j][2].." "..p] or 0) end end return v end
  local function learn() moved() one,two={},{} table.sort(first,function(a,b) if #a.picks~=#b.picks then return #a.picks<#b.picks end return a.k<b.k end)
    for _,x in ipairs(first) do if not x.size and #x.picks>0 then for _,a in ipairs(x.picks) do local p=a[1].id..":"..a[2] if not one[p] then one[p]=0 one[p]=value(x)-guess(x) end end end end
    for _=1,30 do for _,x in ipairs(jobs) do local n=#x.picks if n>1 and value(x) then local e=(value(x)-guess(x))/(n*(n-1)/2) for i=2,n do for j=1,i-1 do local t=x.picks[j][1].id..":"..x.picks[j][2].." "..x.picks[i][1].id..":"..x.picks[i][2] two[t]=(two[t] or 0)+e end end end end end end
  -- What is played in one order looks bad when it wants another one. So the sets with the most in them get their own order first, and everything is played in all of those.
  local seeds,n={},{} for i=#first,1,-1 do local x=first[i] if x.size and (n[x.asc] or 0)<2 then n[x.asc]=(n[x.asc] or 0)+1 seeds[#seeds+1]=x end end local tries=run(seeds,{},true) B=select(2,play(now)) or B for k in pairs(said) do said[k]=nil end
  local start={} for i,x in ipairs(first) do if not prior[x.k] or #x.picks==0 or (i+round)%4==0 then start[#start+1]=x end end
  tries=tries+run(start,V) for _=1,8 do learn() local list={} for _,L in ipairs(groups) do for _,x in ipairs(L) do x.v=value(x) or guess(x) end local t={unpack(L)} table.sort(t,function(a,b) if a.v~=b.v then return a.v>b.v end return a.k<b.k end) for i=1,math.min(#t,6) do if not V[t[i].k] then list[#list+1]=t[i] end end end if #list==0 then break end tries=tries+run(list,V) end
  -- The two best sets of each ascendancy and size get their own order, until none without one could be better. Until then a set may be 2% better than it looks.
  local F={} for _=1,6 do local list,had={},{} for _,L in ipairs(groups) do local t={} for _,x in ipairs(L) do if V[x.k] then x.v=F[x.k] or V[x.k]+.02 t[#t+1]=x end end table.sort(t,function(a,b) if a.v~=b.v then return a.v>b.v end return a.k<b.k end)
      local n={} for _,x in ipairs(t) do n[x.asc]=(n[x.asc] or 0)+1 if (n[x.asc]==1 or n[x.asc]==2 and not F[t[1].k]) and not F[x.k] and not had[x.k] then had[x.k]=true list[#list+1]=x end end end if #list==0 then break end tries=tries+run(list,F,true) end
  for _,x in ipairs(jobs) do if said[x.k] then print("SET|"..x.size.."|"..said[x.k]) end end if part==0 then print("TRIES|"..tries.."|"..#jobs) local t,had={},{} moved() for _,L in ipairs{first,jobs} do for _,x in ipairs(L) do local v=value(x) if v and not had[x.k] then had[x.k]=true t[#t+1]=string.format("%.5f=%s",v,x.k) end end end print("LEARNED|"..table.concat(t,"|")) end
  return end
local KEEP={} for i,g in ipairs(G) do KEEP[i]=g end
-- the build with one more gem or without. Some skills bring a second one along, so everything that was not there before has to go again
local function with(g) for i=#G,1,-1 do G[i]=nil end for i,x in ipairs(KEEP) do G[i]=x end if g then G[#G+1]=g build.skillsTab:ProcessSocketGroup(g) end out() edge() CF=build.calcsTab:GetMiscCalculator() return spare() end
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
