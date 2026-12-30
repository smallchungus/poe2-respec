-- Passive tree search for any build. env: IN build, OUT prefix, POINTS spare points, R max refunds, W damage weight, SKILL, COMBO what you press on a boss, CLEAR what you press on packs, SEED, SECS
-- GOAL: passives of a later tree, numbers split by commas. None of them gets refunded, and any other one has to be worth the refund it costs you later.
-- TAKE: passives to take, numbers split by commas. Then nothing is searched, and this plan is worked out.
dofile((LIB:gsub('lib.lua','core.lua')))
local E=function(k,d) return tonumber(os.getenv(k) or "") or d end
local PTS,R,W,SEED,SECS=E("POINTS",0),E("R",10),E("W",.5),E("SEED",1),E("SECS",40) math.randomseed(SEED)
local GOAL if os.getenv("GOAL") then GOAL={} for id in os.getenv("GOAL"):gmatch("%d+") do GOAL[tonumber(id)]=true end end
local START for _,n in pairs(sp.allocNodes) do if n.type=="ClassStart" then START=n end end
-- jewels such as Split Personality let the tree also start at another class
local ROOTS={START} for _,sl in pairs(build.itemsTab.sockets or {}) do local it=build.itemsTab.items[sl.selItemId] local c=it and it.jewelData and it.jewelData.alternateClassStart
  if c then for _,n in pairs(sp.nodes) do if n.type=="ClassStart" and n~=START and n.dn==c:upper() then ROOTS[#ROOTS+1]=n end end end end
local ISROOT={} for _,n in ipairs(ROOTS) do ISROOT[n]=true end
-- What the search may touch. Everything else in the build is locked.
local function free(n) return not n.ascendancyName and (n.type=="Normal" or n.type=="Notable") and #n.linked>0 and not n.isMultipleChoiceOption and not n.containJewelSocket end
local all,ORIG,LOCK,N0={},{},{},0
for _,n in pairs(sp.allocNodes) do if n~=START and not n.ascendancyName and #n.linked>0 then all[n]=true end end
-- some nodes need several others first (Aspect of the Sisters needs three)
local function unlocked(m,seen) for _,id in ipairs(m.unlockConstraint and m.unlockConstraint.nodes or {}) do local x=sp.nodes[id] if x and not seen[x] and not (x.ascendancyName and x.alloc) and (all[x] or not all[m]) then return false end end return true end
-- normal points cannot path through weapon set points
local function reach(set) local seen,q,c,wait={},{},0,{} for _,n in ipairs(ROOTS) do seen[n]=true q[#q+1]=n end
  while #q>0 do while #q>0 do local n=table.remove(q) for _,m in ipairs(n.linked) do if set[m] and not seen[m] and ((n.allocMode or 0)==0 or n.allocMode==m.allocMode) then
      if unlocked(m,seen) then seen[m]=true c=c+1 q[#q+1]=m else wait[m]=true end end end end
    for m in pairs(wait) do if seen[m] then wait[m]=nil elseif unlocked(m,seen) then wait[m]=nil seen[m]=true c=c+1 q[#q+1]=m end end end
  return seen,c end
local r0=reach(all) for n in pairs(all) do if r0[n] then ORIG[n]=true N0=N0+1 end end
local function size(s) local c=0 for _ in pairs(s) do c=c+1 end return c end
local function conn(s) local _,c=reach(s) return c==size(s) end
local function copy(s) local c={} for k in pairs(s) do c[k]=true end return c end
local BUDGET=N0+PTS
local function regen(o) return num(o.LifeRegenRecovery)+num(o.LifeLeechGainRate)+num(o.LifeOnHitRate) end
local ALL evals=0
-- PoB's fast mode reuses items and gems, which a passive change leaves alone. One calculator per skill, since each keeps its own state.
-- It is only used to search: every new best plan is scored again by the full calculator.
local FAST={requirementsItems=true,requirementsGems=true,skills=true} local fcf={}
local function calc(g,a,ov,skip,fast) pickskill(g,a) if not fast then return CF(ov,false,nil,skip) end
  local k=g.."/"..a if not fcf[k] then local C=build.calcsTab local was=C.miscCalculator C.miscCalculator={C.calcs.getMiscCalculator(build)} fcf[k]=C:GetMiscCalculator() C.miscCalculator=was end FAST.skipEHP=skip return fcf[k](ov,false,FAST) end
local B,BF -- the starting build, scored in full and in fast mode
local function score(set,fast) evals=evals+1
  local add,rem,flex={},{},0
  for n in pairs(set) do if not ORIG[n] then add[n]=true if n.isAttribute then flex=flex+1 end end end
  for n in pairs(ORIG) do if not set[n] then rem[n]=true end end
  local ov,r={addNodes=add,removeNodes=rem},{dmg={}}
  for i,s in ipairs(SKILLS) do local fast=fast and not s.slow
    local d,o=skilldmg(s,function(g,a,skip) return calc(g,a,ov,skip,fast) end,i>1,ov) r.dmg[i]=d
    if i==1 then r.ehp,r.hit=safe(o,s)
      r.need=0 for _,a in ipairs{"Str","Dex","Int"} do r.need=r.need+math.max(0,num(o["Req"..a])-num(o[a])) end r.need=math.max(0,r.need-5*flex)
      r.life,r.es,r.mana,r.ms,r.rec,r.spirit,r.manafree=num(o.Life),num(o.EnergyShield),num(o.Mana),num(o.EffectiveMovementSpeedMod),regen(o),num(o.SpiritUnreserved),num(o.ManaUnreserved) r.stun,r.ail=num(o.StunThreshold),num(o.AilmentThreshold) end end
  -- fast mode can be off by a fixed amount (it may count Spirit from granted skills twice), so measure from its own start
  if fast and BF then for k,v in pairs(r) do if k=="dmg" then for i,d in ipairs(v) do if BF.dmg[i]>0 then v[i]=d*B.dmg[i]/BF.dmg[i] end end
    elseif (k=="ehp" or k=="hit") and BF[k]>0 then r[k]=v*B[k]/BF[k] else r[k]=v+B[k]-BF[k] end end end
  return r end
B=score(ORIG) score(ORIG,true) BF=score(ORIG,true) -- the first fast call builds its state in full, only the second shows the offset
for i,d in ipairs(B.dmg) do if math.abs(BF.dmg[i]-d)>d*.001 then SKILLS[i].slow=true end end BF=nil BF=score(ORIG,true) -- fast mode cannot do some triggered skills
local function ln(a,b) return math.log(math.max(a,1)/math.max(b,1)) end
local function parts(r) local d=0 for i,s in ipairs(SKILLS) do d=d+s.w*ln(r.dmg[i],B.dmg[i]) end return d,.5*ln(r.ehp,B.ehp)+.5*ln(r.hit,B.hit) end
-- Floors: things the score ignores must not quietly get worse.
local function short(r) local d,s=parts(r) local t=0 if #SKILLS>1 and SKILLS[1].parts then for i in ipairs(SKILLS) do local x=ln(r.dmg[i],B.dmg[i]) if x<-.03 then t=t-.03-x end end end local function need(v,floor,scale) if v<floor-1e-9 then t=t+(floor-v)/math.max(math.abs(scale or floor),1) end end
  if d<-.03 then t=t-.03-d end if s<-.03 then t=t-.03-s end
  need(r.stun,B.stun*.9) need(r.ail,B.ail*.9) need(-r.need,-B.need,50) need(r.spirit,math.min(0,B.spirit),50) need(r.mana,B.mana*.9) need(r.manafree,math.min(B.manafree,B.manafree*.85),B.mana) need(r.ms,B.ms-.001) need(r.rec,B.rec-math.abs(B.rec)*.1) return t end
local function legal(r) return short(r)==0 end
local function val0(r) local d,s=parts(r) return W*d+(1-W)*s end
local function obj(r) return val0(r)-3*short(r) end -- the search may pass through a plan that breaks a floor, but never keeps one
local function unread(n) for _,l in ipairs(n.sd or {}) do local c,m,e=counted(l) if c==nil then m,e=modLib.parseMod(l) c=m and not e end if not c then return true end end end
local function extra(n) return (n.extra or n.unknown) and (not SKILLS[1].parts or unread(n)) end -- text Path of Building could not read
-- it sometimes drops a line without saying so: such a node is worth more than its score, so never refund it
local dropped=unread
-- standalone value of each node, and locks
assert(N0>=size(all)*.5,"could not find where this tree starts")
local val,why,TAKE={},{},os.getenv("TAKE")
-- Passives with the same text do the same, so each text is worked out once. ponytail: a jewel that changes passives around it breaks that
-- RATE "1/6": only work out the first of six shares and print it. VALS: a file with all of those, so that several searches of the same build do not each start with this.
local same,RATE,mine,turn={},os.getenv("RATE"),nil,0 local function text(n,sign) return sign..(n.isAttribute and "attribute" or table.concat(n.sd or {},"/")) end
if RATE then local a,b=RATE:match("(%d+)/(%d+)") mine=function() turn=turn+1 return turn%tonumber(b)==tonumber(a)%tonumber(b) end elseif os.getenv("VALS") then for s,id,v,o in readfile(os.getenv("VALS")):gmatch("RATE|(.)(%d+)|(%S+)|(%S+)") do same[text(sp.nodes[tonumber(id)],s)]={tonumber(v),tonumber(o)} end end
local function once(n,sign) local k=text(n,sign) if not same[k] then if mine and not mine() then same[k]={0,0} return 0,0 end local s=copy(ORIG) s[n]=sign=="+" or nil local r=score(s,true) same[k]={val0(r),obj(r)} if mine then print(string.format("RATE|%s%d|%.9g|%.9g",sign,n.id,unpack(same[k]))) end end return unpack(same[k]) end
local function sorted(t) local l={} for n in pairs(t) do l[#l+1]=n end table.sort(l,function(a,b) return a.id<b.id end) return l end
if not TAKE then for _,n in ipairs(sorted(ORIG)) do local v,o=once(n,"-") val[n]=math.max(0,-v)
  local k=not free(n) and "fixed" or (n.allocMode or 0)~=0 and "weapon set" or (extra(n) or dropped(n)) and "unreadable" or (os.getenv("FREE")==nil and not n.isAttribute and val[n]<5e-4) and "no effect seen" or nil
  if GOAL and GOAL[n.id] then k="later tree" elseif GOAL and k=="no effect seen" then k=nil end -- the later tree already judged those
  val[n]=math.max(0,-o) -- losing a node that breaks a floor costs more than its damage and defence
  if k then LOCK[n]=true why[n]=k end end end
-- a passive with a line that nobody reads may be taken for its other lines, but not if that line sounds like a price you pay
local function price(n) for _,l in ipairs(n.sd or {}) do local x=l:lower() if (x:find("^lose ") or x:find("reflected back") or x:find("applied to you") or x:find("slower") or x:find("less effect")) and unread({sd={l}}) then return true end end end
local function ok(n) return free(n) and not price(n) and (n.allocMode or 0)==0 and not n.isOnlyWeaponSet end
local REACH=10 -- how many points away a passive may be. With 7, a passive 8 points away that was worth 42% more damage was missed. ponytail: anything further is found once the plan has grown towards it
local function bfs(set,maxd) local d,p,q,h={},{},{},1 for _,n in ipairs(ROOTS) do d[n]=0 q[#q+1]=n end for n in pairs(set) do if (n.allocMode or 0)==0 then d[n]=0 q[#q+1]=n end end
  while h<=#q do local n=q[h] h=h+1 if d[n]<maxd then for _,m in ipairs(n.linked) do if d[m]==nil and not set[m] and ok(m) then d[m]=d[n]+1 p[m]=n q[#q+1]=m end end end end return d,p end
if not TAKE then local far=bfs(ORIG,REACH) for _,n in ipairs(sorted(far)) do if far[n]>0 and #(n.sd or {})>0 then val[n]=math.max(0,(once(n,"+"))) end end end if RATE then return end if os.getenv("TIMES") then print("TIMES|"..evals.."|"..os.clock().."|slow "..tostring(SKILLS[1].slow).." "..tostring(SKILLS[2] and SKILLS[2].slow)) end
local function refunds(s) local c=0 for n in pairs(ORIG) do if not s[n] then c=c+1 end end return c end
local function off(s) local c=0 for n in pairs(GOAL and s or {}) do if not ORIG[n] and not GOAL[n.id] then c=c+1 end end return c end
local function pay(s) return .003*(refunds(s)+off(s)) end -- a refund costs gold and clicks, so it has to earn something
local best,bs=copy(ORIG),0
local t0,memo=os.clock(),{}
local function try(s) local k={} for n in pairs(s) do if not ORIG[n] then k[#k+1]=n.id end end for n in pairs(ORIG) do if not s[n] then k[#k+1]=-n.id end end table.sort(k) k=table.concat(k,",")
  if memo[k] then return memo[k] end local r=score(s,true) local o=obj(r)-pay(s)
  if o>bs+1e-9 and legal(r) then r=score(s) o=obj(r)-pay(s) if o>bs+1e-9 and legal(r) then best,bs=copy(s),o end end memo[k]=o return o end
-- drop the cheapest nodes that can go without cutting others off, until the tree fits
local function trim(s,new) while size(s)>BUDGET do local full,t,done=refunds(s)>=R,{},false
    for n in pairs(s) do if not LOCK[n] and not new[n] and not (full and ORIG[n]) then t[#t+1]={n,(val[n] or 0)*(.8+.4*math.random())+1e-5*math.random()} end end
    table.sort(t,function(a,b) return a[2]<b[2] end)
    for _,e in ipairs(t) do s[e[1]]=nil if conn(s) then done=true break end s[e[1]]=true end if not done then return false end end return refunds(s)<=R end
-- keep taking the best of the most promising paths until none helps
local function fill(s,o,kick) local miss=0 -- kick: first take one path even if it makes the plan worse
  while miss<2 and os.clock()-t0<SECS do local d,p=bfs(s,REACH) local c={}
    for n,dd in pairs(d) do if dd>0 then local v,m=0,n while m and not s[m] and not ISROOT[m] do v=v+(val[m] or 0) m=p[m] end if v>0 then c[#c+1]={n,v/dd*(.6+.8*math.random())} end end end
    table.sort(c,function(a,b) return a[2]>b[2] end) if kick and c[1] then c[1]=c[math.random(math.min(#c,40))] end for i=7,math.min(14,#c) do local j=math.random(i,math.max(i,math.min(#c,60))) c[i],c[j]=c[j],c[i] end -- plus 8 long shots: some nodes only pay off together
    local bt,bo=nil,kick and -9 or o+1e-6
    for i=1,kick and 1 or math.min(14,#c) do local t,new,m=copy(s),{},c[i][1] while m and not s[m] and not ISROOT[m] do t[m]=true new[m]=true m=p[m] end
      if trim(t,new) then local v=try(t) if v>bo then bt,bo=t,v end end end
    kick=false if bt then s,o,miss=bt,bo,0 else miss=miss+1 end end
  return s,o end
-- What a passive is worth depends on the rest of the plan: attack speed is worth little once cooldowns are the limit. So value the tree again on the best plan so far.
local valued=0 local function revalue() valued=bs for n in pairs(val) do if (best[n] or ORIG[n]) and not LOCK[n] then local s,had=copy(best),best[n] s[n]=not had or nil local o,b=obj(score(s,true)),bs+pay(best) val[n]=math.max(0,had and b-o or o-b) end end end
local cs,cv if TAKE then for id in TAKE:gmatch("%d+") do best[assert(sp.nodes[tonumber(id)],"no such passive")]=true end assert(conn(best) and size(best)<=BUDGET,"that plan does not hold together") SECS=0 else local s=copy(ORIG)
  -- FIRST: what the last plan told you to take. Start from it, as far as it still fits
  for id in (os.getenv("FIRST") or ""):gmatch("%d+") do local n=sp.nodes[tonumber(id)] if n and ok(n) and not s[n] and size(s)<BUDGET then s[n]=true end end if not conn(s) then s=copy(ORIG) end cs,cv=fill(s,try(s)) end
while os.clock()-t0<SECS do if bs>valued then revalue() end local s,add=copy(cs),{} for n in pairs(cs) do if not ORIG[n] then add[#add+1]=n end end
  -- undo a random part of the plan, give back refunded nodes, then rebuild
  for _=1,math.random(1,math.max(1,#add)) do local i=math.random(math.max(1,#add)) local n=add[i] if n and s[n] then s[n]=nil if not conn(s) then s[n]=true end end end
  local back={} for n in pairs(ORIG) do if not s[n] then back[#back+1]={n,(val[n] or 0)*(.5+math.random())} end end table.sort(back,function(a,b) return a[2]>b[2] end)
  local go=true while go and size(s)<BUDGET do go=false for _,e in ipairs(back) do if not s[e[1]] then s[e[1]]=true if conn(s) then go=true break end s[e[1]]=nil end end end
  local o s,o=fill(s,try(s),math.random()<.5) if o>cv or math.random()<math.exp((o-cv)/.004) then cs,cv=s,o end
  if math.random()<.1 then cs,cv=copy(best),bs end
end
-- drop swaps that do not earn their refund: try undoing each added leaf for a refunded node
local r=score(best) local take,ref={},{}
for n in pairs(best) do if not ORIG[n] then take[#take+1]=n end end for n in pairs(ORIG) do if not best[n] then ref[#ref+1]=n end end
-- With nothing to refund the plan can be taken in any order, so head for what gives the most for each point, with the passives on the way to it included.
local TURN,TO={},{} if not TAKE and #ref==0 and #take>1 then local cur,at,k=copy(ORIG),0,0 while k<#take do local bv,bs,bp
    for _,n in ipairs(take) do if not cur[n] then local from,q,h,hit={[n]=n},{n},1,nil -- the shortest way back to the tree so far
      while q[h] and not hit do for _,m in ipairs(q[h].linked) do if cur[m] or ISROOT[m] then hit=q[h] break elseif best[m] and not from[m] then from[m]=q[h] q[#q+1]=m end end h=h+1 end
      if hit then local path,s={hit},copy(cur) while path[#path]~=n do path[#path+1]=from[path[#path]] end for _,x in ipairs(path) do s[x]=true end
        if conn(s) then local v=val0(score(s,true)) local per=(v-at)/#path-1e-5*#path if not bv or per>bv then bv,bs,bp=per,{s,v},path end end end end end
    if not bp then TURN={} break end for _,x in ipairs(bp) do k=k+1 TURN[x]=k if x~=bp[#bp] then TO[x]=bp[#bp].dn end end cur,at=bs[1],bs[2] end end
-- apply for real, choosing attributes for +5 nodes, then rescore from the changed build itself
local function real() out() CF=build.calcsTab:GetMiscCalculator() local keep=ORIG ORIG=best local q=score(best) ORIG=keep return q end
for _,n in ipairs(ref) do n.alloc=false sp.allocNodes[n.id]=nil end
local flex={} for _,n in ipairs(take) do n.alloc=true n.allocMode=0 sp.allocNodes[n.id]=n if n.isAttribute then flex[#flex+1]=n.id end end
local attr={} for _,id in ipairs(flex) do local bi,bo for i=1,3 do sp:SwitchAttributeNode(id,i) sp:BuildAllDependsAndPaths() best={} for _,n in pairs(sp.allocNodes) do if n~=START and not n.ascendancyName and #n.linked>0 and reach then best[n]=true end end
    local q=real() local v=val0(q)-(math.max(0,q.need-B.need-5*(#flex-#(function() local t={} for k in pairs(attr) do t[#t+1]=k end return t end)()-1)))*.1 if not bo or v>bo then bi,bo=i,v end end
  sp:SwitchAttributeNode(id,bi) attr[id]=({"Strength","Dexterity","Intelligence"})[bi] end
sp:BuildAllDependsAndPaths() best={} for _,n in pairs(sp.allocNodes) do if n~=START and not n.ascendancyName and #n.linked>0 then best[n]=true end end
local q=real() local d,s=parts(q)
-- the finished plan played press by press: the pack fight to read along, the boss fight as a second opinion on the formula
local A,PK,TWO for i,x in ipairs(SKILLS) do local get=function(g,a) return calc(g,a,{},true) end if x.kind=="pack" then PK={name=x.name,before=B.dmg[i],after=q.dmg[i],log={}} packs(x,get,{},function(t,m) PK.log[#PK.log+1]=string.format("%.1f s: %s",t,m) end) PK.kill=x.pack.kill elseif x.info then A=x TWO=replay(x,get,{})/math.max(q.dmg[i],1) end end
local lost,nf=0,0 for n in pairs(best) do nf=nf+1 end if nf~=N0+#take-#ref+(size(all)-N0) then lost=N0+#take-#ref+(size(all)-N0)-nf end
pickskill(SKILLS[1].g,SKILLS[1].a) out()
local fin={} for id,n in pairs(sp.allocNodes) do if not ISROOT[n] and #n.linked>0 then fin[#fin+1]={id=id,mode=n.allocMode or 0} end end
if unmute then unmute() end local OUT=os.getenv("OUT") local f=assert(io.open(OUT..".xml","wb")) f:write((build:SaveDB("b"))) f:close()
-- plan file
local function js(v) if type(v)=="table" then if v[1]~=nil or next(v)==nil then local t={} for _,x in ipairs(v) do t[#t+1]=js(x) end return "["..table.concat(t,",").."]" end local t={} for k,x in pairs(v) do t[#t+1]=js(tostring(k))..":"..js(x) end return "{"..table.concat(t,",").."}" elseif type(v)=="number" then return string.format("%.6g",v) elseif type(v)=="boolean" then return tostring(v) end return '"'..tostring(v):gsub('[%c"\\]',function(c) return string.format("\\u%04x",c:byte()) end)..'"' end
local function info(n) local L={} for _,m in ipairs(n.linked) do L[#L+1]=m.id end return {id=n.id,turn=TURN[n] or false,to=TO[n] or false,name=attr[n.id] or n.dn,notable=n.type=="Notable",text=table.concat(n.sd or {}," / "),links=L,val=val[n] or 0,needs=(function() local t={} for _,id in ipairs(n.unlockConstraint and n.unlockConstraint.nodes or {}) do local x=sp.nodes[id] if x and not x.ascendancyName and (all[x] or not all[n]) then t[#t+1]=id end end return t end)()} end
local keep,T,Rf,lk={},{},{},{} for n in pairs(ORIG) do keep[#keep+1]=info(n) end for _,n in ipairs(take) do T[#T+1]=info(sp.nodes[n.id]) end for _,n in ipairs(ref) do Rf[#Rf+1]=info(n) end
for n,k in pairs(why) do if k=="unreadable" or k=="no effect seen" then lk[#lk+1]={name=n.dn,why=k,text=table.concat(n.sd or {}," / ")} end end
local sk={} for i,x in ipairs(SKILLS) do sk[i]={name=x.name,weight=x.w,before=B.dmg[i],after=q.dmg[i],limited=x.thr~=nil,kind=x.kind or ""} end
f=assert(io.open(OUT..".json","wb")) f:write(js{final=fin,lost=lost,level=build.characterLevel,class=sp.curClassName,ascendancy=sp.curAscendClassName,clear=PK or false,loop=A and {check=TWO,time=A.info.time,busy=A.info.busy,gap=A.info.gap,imp=A.info.imp*(1-A.info.dot),dot=A.info.dot,put=A.info.put,want=A.info.want,after=A.info.after,sick=A.info.sick,parts=(function() local t={} for i,p in ipairs(A.parts) do t[i]={name=p.name,n=p.n,pops=p.pops,shatters=p.shatters or 0,amb=p.amb or 0,boost=p.boost or 0,frags=p.frags or 0,share=p.use/math.max(A.info.dmg,1)*(1-A.info.dot),time=p.t} end return t end)()} or false,thaw=A and A.info.thaw or 0,impale=not IMPALE and (function() for _,k in ipairs(build.calcsTab.mainEnv.player.activeSkillList) do if (k.activeEffect.grantedEffect.description or ""):find("Impal") then return true end end return false end)(),starts=(function() local t={} for i,n in ipairs(ROOTS) do t[i]=n.id end return t end)(),orig=keep,take=T,refund=Rf,locked=lk,skills=sk,score=val0(q),legal=legal(q),search=bs+pay(best),evals=evals,points=PTS,
  dmg=math.exp(d)-1,before={ehp=B.ehp,hit=B.hit,life=B.life,es=B.es,mana=B.mana,ms=B.ms,rec=B.rec,need=B.need,spirit=B.spirit},after={ehp=q.ehp,hit=q.hit,life=q.life,es=q.es,mana=q.mana,ms=q.ms,rec=q.rec,need=q.need,spirit=q.spirit}}) f:close()
print(string.format("RES lost=%d %s %s dmg%+.1f%% ehp%+.1f%% hit%+.1f%% search=%.4f real=%.4f legal=%s evals=%d take=%d refund=%d",lost,sp.curAscendClassName,SKILLS[1].name,(math.exp(d)-1)*100,(q.ehp/B.ehp-1)*100,(q.hit/B.hit-1)*100,bs+pay(best),val0(q),tostring(legal(q)),evals,#take,#ref))
