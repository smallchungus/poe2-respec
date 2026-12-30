-- Passive tree search for any build. env: IN build, OUT prefix, POINTS spare points, W damage weight, SKILL, COMBO what you press on a boss, CLEAR what you press on packs, FLOOR
-- TAKE: a plan, as the numbers of the passives to take, split by commas, with a minus in front of the ones to refund. It is worked out and written to OUT.
-- SERVE: stay open and answer questions, one a line. search.py asks several of these at the same time. A plan is written like TAKE, and is always the difference with the build in IN.
--   VALUE|plan|share|shares|known   what taking or losing each passive does to every number the score looks at, seen from this plan
--   SET|plan|rows                   search from this plan with those values
--   SEARCH|seed|ms|points|refunds|hold   thousands of trees, scored by adding those values up. The best ones, small changes and big ones. With hold the plan itself stays as it is
--   TRY|plan|plan...                the real score of each, if it keeps the rules, the points it needs, and its refunds
--   DONE|plan|out                   works that plan out, writes it, and stops
dofile((LIB:gsub('lib.lua','core.lua')))
local E=function(k,d) return tonumber(os.getenv(k) or "") or d end
local PTS,W=E("POINTS",0),E("W",.5)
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
-- Floors: things the score ignores must not quietly get worse. FLOOR is how much one of the two combos may lose.
local FLOOR=E("FLOOR",.03) local function short(r) local d,s=parts(r) local t=0 if #SKILLS>1 and SKILLS[1].parts then for i in ipairs(SKILLS) do local x=ln(r.dmg[i],B.dmg[i]) if x<-FLOOR then t=t-FLOOR-x end end end local function need(v,floor,scale) if v<floor-1e-9 then t=t+(floor-v)/math.max(math.abs(scale or floor),1) end end
  if d<-.03 then t=t-.03-d end if s<-.03 then t=t-.03-s end
  need(r.stun,B.stun*.9) need(r.ail,B.ail*.9) need(-r.need,-B.need,50) need(r.spirit,math.min(0,B.spirit),50) need(r.mana,B.mana*.9) need(r.manafree,math.min(B.manafree,B.manafree*.85),B.mana) need(r.ms,B.ms-.001) need(r.rec,B.rec-math.abs(B.rec)*.1) return t end
local function legal(r) return short(r)==0 end
local function val0(r) local d,s=parts(r) return W*d+(1-W)*s end
local function obj(r) return val0(r)-3*short(r) end -- the search may pass through a plan that breaks a floor, but never keeps one
local function unread(n) for _,l in ipairs(n.sd or {}) do local c,m,e=counted(l) if c==nil then m,e=modLib.parseMod(l) c=m and not e end if not c then return true end end end
local function extra(n) return (n.extra or n.unknown) and (not SKILLS[1].parts or unread(n)) end -- text Path of Building could not read
-- it sometimes drops a line without saying so: such a node is worth more than its score, so never refund it
local dropped=unread
assert(N0>=size(all)*.5,"could not find where this tree starts")
local val,why,TAKE={},{},os.getenv("TAKE") local OUT=os.getenv("OUT")
local function refunds(s) local c=0 for n in pairs(ORIG) do if not s[n] then c=c+1 end end return c end
local PAY=.003 -- a refund costs gold and clicks, so it has to earn something
local function pay(s) return PAY*refunds(s) end
local function plan(s) local k={} for n in pairs(s) do if not ORIG[n] then k[#k+1]=n.id end end for n in pairs(ORIG) do if not s[n] then k[#k+1]=-n.id end end table.sort(k) return table.concat(k,",") end
local function parse(t) local s=copy(ORIG) for sign,id in t:gmatch("(%-?)(%d+)") do local n=sp.nodes[tonumber(id)] if n then s[n]=sign=="" or nil end end return s end
-- a passive with a line that nobody reads may be taken for its other lines, but not if that line sounds like a price you pay
local function price(n) for _,l in ipairs(n.sd or {}) do local x=l:lower() if (x:find("^lose ") or x:find("reflected back") or x:find("applied to you") or x:find("slower") or x:find("less effect")) and unread({sd={l}}) then return true end end end
local OK={} local function ok(n) if OK[n]==nil then OK[n]=free(n) and not price(n) and (n.allocMode or 0)==0 and not n.isOnlyWeaponSet end return OK[n] end
local REACH=10 -- how many points away a passive may be. With 7, a passive 8 points away that was worth 42% more damage was missed. ponytail: anything further is found once the plan has grown towards it
-- How far every passive is from the tree, and the way there. Of two ways that are as short, the one with the better passives on it, give or take some luck. to: stop at the first of these
local function bfs(set,maxd,to) local d,p,g,q,h={},{},{},{},1 for _,n in ipairs(ROOTS) do d[n]=0 g[n]=0 q[#q+1]=n end for n in pairs(set) do if (n.allocMode or 0)==0 then d[n]=0 g[n]=0 q[#q+1]=n end end
  while h<=#q do local n=q[h] h=h+1 if to and to[n] then return d,p,n end if d[n]<maxd then local k=d[n]+1 for _,m in ipairs(n.linked) do if not set[m] and (d[m]==nil and (ok(m) or to and to[m]) or d[m]==k) then local v=g[n]+(val[m] or 0)*(.7+.6*math.random())
    if d[m]==nil then d[m]=k p[m]=n g[m]=v q[#q+1]=m elseif v>g[m] then p[m]=n g[m]=v end end end end end return d,p end
local function sorted(t) local l={} for n in pairs(t) do l[#l+1]=n end table.sort(l,function(a,b) return a.id<b.id end) return l end
-- Every number the score looks at, in a form where the effects of passives add up well: damage and defence as logarithms, the rest as it is.
local ADDS={"need","mana","ms","rec","spirit","manafree","stun","ail"} local ND=#SKILLS+2
local function flat(r) local t={} for i,d in ipairs(r.dmg) do t[i]=math.log(math.max(d,1e-9)) end t[ND-1],t[ND]=math.log(math.max(r.ehp,1)),math.log(math.max(r.hit,1)) for i,k in ipairs(ADDS) do t[ND+i]=r[k] end return t end
local PSEUDO={dmg={}} local function unflat(t) local r=PSEUDO for i=1,ND-2 do r.dmg[i]=math.exp(t[i]) end r.ehp,r.hit=math.exp(t[ND-1]),math.exp(t[ND]) for i,k in ipairs(ADDS) do r[k]=t[ND+i] end r.need=math.max(0,r.need) return r end
-- Passives with the same text do the same, so each text is worked out once. ponytail: a jewel that changes passives around it breaks that
local function text(n,sign) return sign..(n.isAttribute and "attribute" or table.concat(n.sd or {},"/")) end
local function near(x) local t={} for _,n in ipairs(sorted(x)) do t[#t+1]={n,"-"} end local far=bfs(x,REACH) for _,n in ipairs(sorted(far)) do if far[n]>0 and #(n.sd or {})>0 then t[#t+1]={n,"+"} end end return t end
local function value(x,share,shares,known) local seen,turn,out,s={},0,{},copy(x) local b=flat(score(x,true))
  for _,e in ipairs(near(x)) do local n,sign=e[1],e[2] local k=text(n,sign) if not seen[k] and (not known or known[k]) then seen[k]=true turn=turn+1 if turn%shares==share then
      s[n]=sign=="+" or nil local f=flat(score(s,true)) s[n]=x[n] local any for i=1,#f do f[i]=f[i]-b[i] if math.abs(f[i])>1e-7 then any=true end end
      if any then for i=1,#f do f[i]=string.format("%.7g",f[i]) end out[#out+1]=sign..n.id..":"..table.concat(f,",") end end end end return out end
local X,XF,D,LAST -- the plan the values belong to, its numbers, and the values
local function set(x,rows) X,D=x,{} XF=flat(score(x,true)) for sign,id,v in rows:gmatch("([+-])(%d+):([^;]+)") do local t={} for d in v:gmatch("[^,]+") do t[#t+1]=tonumber(d) end D[text(sp.nodes[tonumber(id)],sign)]=t end
  local function with(d) local t={} for i=1,#XF do t[i]=XF[i]+d[i] end return unflat(t) end local r=unflat(XF) local v0,o0=val0(r),obj(r) val={}
  local first=not LAST LAST=true
  for _,e in ipairs(near(x)) do local n,sign=e[1],e[2] local d=D[text(n,sign)] local v,o=0,0 if d then local r=with(d) v,o=val0(r)-v0,obj(r)-o0 end
    if sign=="-" and first then local k=not free(n) and "fixed" or (n.allocMode or 0)~=0 and "weapon set" or (extra(n) or dropped(n)) and "unreadable" or (os.getenv("FREE")==nil and not n.isAttribute and -v<5e-4) and "no effect seen" or nil if k then LOCK[n]=true why[n]=k end end
    val[n]=math.max(0,sign=="-" and -o or o) end end -- losing a passive that breaks a floor costs more than its damage and defence
local BUDGET,R,BASE=0,0,ORIG
local function lost(s) local c=0 for n in pairs(BASE) do if not s[n] then c=c+1 end end return c end
local sum={} local function guess(s) for i=1,#XF do sum[i]=XF[i] end
  local function add(d) if d then for i=1,#sum do sum[i]=sum[i]+d[i] end end end for n in pairs(s) do if not X[n] then add(n.plus) end end for n in pairs(X) do if not s[n] then add(n.minus) end end
  return obj(unflat(sum))-(BASE==ORIG and pay(s) or 0) end
-- drop the cheapest passives that can go without cutting others off, until the tree fits
local function trim(s,new) while size(s)>BUDGET do local full,t,done=lost(s)>=R,{},false
    for n in pairs(s) do if not LOCK[n] and not new[n] and not (full and BASE[n]) then t[#t+1]={n,(val[n] or 0)*(.8+.4*math.random())+1e-5*math.random()} end end
    table.sort(t,function(a,b) return a[2]<b[2] end)
    for _,e in ipairs(t) do s[e[1]]=nil if conn(s) then done=true break end s[e[1]]=true end if not done then return false end end return lost(s)<=R end
-- Takes a piece out of the middle of the tree and joins the rest up again another way. Returns nothing if there is no other way.
local function reroute(s) local t={} for n in pairs(s) do if not LOCK[n] then t[#t+1]=n end end if #t==0 then return end local n,gone=t[math.random(#t)],{} for _=1,math.random(1,5) do gone[n]=true s[n]=nil local c={} for _,m in ipairs(n.linked) do if s[m] and not LOCK[m] then c[#c+1]=m end end if #c==0 then break end n=c[math.random(#c)] end
  local new={} for _=1,4 do local seen,c=reach(s) if c==size(s) then return s,new end local on,off={},{} for x in pairs(s) do if seen[x] then on[x]=true else off[x]=true end end
    local _,p,hit=bfs(on,REACH,off) if not hit then return end local m=p[hit] while m and not on[m] and not ISROOT[m] do s[m]=true new[m]=true m=p[m] end end end
local function search(seed,ms,hold) math.randomseed(seed) for n in pairs(sp.nodes) do local x=sp.nodes[n] x.plus,x.minus=nil,nil end for n in pairs(val) do n.plus,n.minus=D[text(n,"+")],D[text(n,"-")] end
  BASE=hold and X or ORIG local t0,stop=os.clock(),ms/1000 local best,bs,memo,by=copy(X),guess(X),{},{} local size0=size(X)
  -- the best tree for every number of changes: a small change is guessed better than a big one
  local function try(s) local c=0 for n in pairs(s) do if not X[n] then c=c+1 end end for n in pairs(X) do if not s[n] then c=c+1 end end local o=guess(s) if o>bs+1e-9 then best,bs=copy(s),o end
    local k=c<=4 and c or math.floor(math.log(c)*3+.5) if c>0 and (not by[k] or o>by[k][1]) then by[k]={o,copy(s)} end return o end
  -- keep taking the best of the most promising paths until none helps
  local function fill(s,o,kick) local miss=0 -- kick: first take one path even if it makes the plan worse
    while miss<2 and os.clock()-t0<stop do local d,p=bfs(s,REACH) local c={}
      for n,dd in pairs(d) do if dd>0 then local v,m=0,n while m and not s[m] and not ISROOT[m] do v=v+(val[m] or 0) m=p[m] end if v>0 then c[#c+1]={n,v/dd*(.6+.8*math.random())} end end end
      table.sort(c,function(a,b) return a[2]>b[2] end) if kick and c[1] then c[1]=c[math.random(math.min(#c,40))] end for i=7,math.min(14,#c) do local j=math.random(i,math.max(i,math.min(#c,60))) c[i],c[j]=c[j],c[i] end -- plus 8 long shots: some passives only pay off together
      local bt,bo=nil,kick and -9 or o+1e-6
      for i=1,kick and 1 or math.min(14,#c) do local t,new,m=copy(s),{},c[i][1] while m and not s[m] and not ISROOT[m] do t[m]=true new[m]=true m=p[m] end
        if trim(t,new) then local v=try(t) if v>bo then bt,bo=t,v end end end
      kick=false if bt then s,o,miss=bt,bo,0 else miss=miss+1 end end
    return s,o end
  local cs,cv=fill(copy(X),guess(X)) local rounds=0
  while os.clock()-t0<stop do rounds=rounds+1 local s,add=copy(cs),{} for n in pairs(cs) do if not BASE[n] then add[#add+1]=n end end
    -- undo a random part of the plan, give back refunded passives, then rebuild
    if #add>0 then for _=1,math.random(1,#add) do local n=add[math.random(#add)] if s[n] then s[n]=nil if not conn(s) then s[n]=true end end end end
    local back={} for n in pairs(BASE) do if not s[n] then back[#back+1]={n,(val[n] or 0)*(.5+math.random())} end end table.sort(back,function(a,b) return a[2]>b[2] end)
    local go=true while go and size(s)<BUDGET do go=false for _,e in ipairs(back) do if not s[e[1]] then s[e[1]]=true if conn(s) then go=true break end s[e[1]]=nil end end end
    if math.random()<.4 then local t,new=reroute(copy(cs)) if t and (size(t)<=BUDGET or trim(t,new)) and lost(t)<=R then s=t end end
    local o s,o=fill(s,try(s),math.random()<.5) if o>cv or math.random()<math.exp((o-cv)/.004) then cs,cv=s,o end
    if math.random()<.1 then cs,cv=copy(best),bs end end
  local t={plan(best)} for _,x in pairs(by) do t[#t+1]=plan(x[2]) end return t,bs,rounds end
local best=copy(ORIG) local bs=0
if os.getenv("SERVE") then local function say(...) io.stdout:write("\nSRV|",table.concat({...},"|"),"\n") io.stdout:flush() end say("READY",N0,#SKILLS)
  while true do local l=io.read("*l") if not l then os.exit(0) end local c={} for x in (l.."|"):gmatch("(.-)|") do c[#c+1]=x end
    if c[1]=="VALUE" then local known if c[5] and c[5]~="" then known={} for sign,id in c[5]:gmatch("([+-])(%d+)") do local k=text(sp.nodes[tonumber(id)],"") known["+"..k],known["-"..k]=true,true end end say("VAL",table.concat(value(parse(c[2]),tonumber(c[3]),tonumber(c[4]),known),";"),evals)
    elseif c[1]=="SET" then set(parse(c[2]),c[3]) say("SET")
    elseif c[1]=="SEARCH" then BUDGET,R=N0+tonumber(c[4]),c[6]=="1" and 0 or tonumber(c[5]) local t,o,n=search(tonumber(c[2]),tonumber(c[3]),c[6]=="1") say("PLANS",table.concat(t,";"),o,n)
    elseif c[1]=="TRY" then local t={} for i=2,#c do local s=parse(c[i]) local r=score(s,true) t[#t+1]=string.format("%.9g,%d,%d,%d",obj(r)-pay(s),conn(s) and legal(r) and 1 or 0,size(s)-N0,refunds(s)) end say("TRIED",table.concat(t,";"))
    elseif c[1]=="DONE" then best=parse(c[2]) OUT=c[3] break end end end
if TAKE then best=parse(TAKE) end assert(conn(best),"that plan does not hold together") bs=obj(score(best))-pay(best)
-- drop swaps that do not earn their refund: try undoing each added leaf for a refunded node
local r=score(best) local take,ref={},{}
for n in pairs(best) do if not ORIG[n] then take[#take+1]=n end end for n in pairs(ORIG) do if not best[n] then ref[#ref+1]=n end end
-- With nothing to refund the plan can be taken in any order, so head for what gives the most for each point, with the passives on the way to it included.
local TURN,TO={},{} if os.getenv("TURN") and #ref==0 and #take>1 then local cur,at,k=copy(ORIG),0,0 while k<#take do local bv,bs,bp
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
if unmute then unmute() end local f=assert(io.open(OUT..".xml","wb")) f:write((build:SaveDB("b"))) f:close()
-- plan file
local function js(v) if type(v)=="table" then if v[1]~=nil or next(v)==nil then local t={} for _,x in ipairs(v) do t[#t+1]=js(x) end return "["..table.concat(t,",").."]" end local t={} for k,x in pairs(v) do t[#t+1]=js(tostring(k))..":"..js(x) end return "{"..table.concat(t,",").."}" elseif type(v)=="number" then return string.format("%.6g",v) elseif type(v)=="boolean" then return tostring(v) end return '"'..tostring(v):gsub('[%c"\\]',function(c) return string.format("\\u%04x",c:byte()) end)..'"' end
local function info(n) local L={} for _,m in ipairs(n.linked) do L[#L+1]=m.id end return {id=n.id,turn=TURN[n] or false,to=TO[n] or false,name=attr[n.id] or n.dn,notable=n.type=="Notable",text=table.concat(n.sd or {}," / "),links=L,val=val[n] or 0,needs=(function() local t={} for _,id in ipairs(n.unlockConstraint and n.unlockConstraint.nodes or {}) do local x=sp.nodes[id] if x and not x.ascendancyName and (all[x] or not all[n]) then t[#t+1]=id end end return t end)()} end
local keep,T,Rf,lk={},{},{},{} for n in pairs(ORIG) do keep[#keep+1]=info(n) end for _,n in ipairs(take) do T[#T+1]=info(sp.nodes[n.id]) end for _,n in ipairs(ref) do Rf[#Rf+1]=info(n) end
for n,k in pairs(why) do if k=="unreadable" or k=="no effect seen" then lk[#lk+1]={name=n.dn,why=k,text=table.concat(n.sd or {}," / ")} end end
local sk={} for i,x in ipairs(SKILLS) do sk[i]={name=x.name,weight=x.w,before=B.dmg[i],after=q.dmg[i],limited=x.thr~=nil,kind=x.kind or ""} end
f=assert(io.open(OUT..".json","wb")) f:write(js{final=fin,lost=lost,level=build.characterLevel,class=sp.curClassName,ascendancy=sp.curAscendClassName,clear=PK or false,loop=A and {check=TWO,time=A.info.time,busy=A.info.busy,gap=A.info.gap,imp=A.info.imp*(1-A.info.dot),dot=A.info.dot,put=A.info.put,want=A.info.want,after=A.info.after,sick=A.info.sick,parts=(function() local t={} for i,p in ipairs(A.parts) do t[i]={name=p.name,n=p.n,pops=p.pops,shatters=p.shatters or 0,amb=p.amb or 0,boost=p.boost or 0,frags=p.frags or 0,share=p.use/math.max(A.info.dmg,1)*(1-A.info.dot),time=p.t} end return t end)()} or false,thaw=A and A.info.thaw or 0,impale=not IMPALE and (function() for _,k in ipairs(build.calcsTab.mainEnv.player.activeSkillList) do if (k.activeEffect.grantedEffect.description or ""):find("Impal") then return true end end return false end)(),starts=(function() local t={} for i,n in ipairs(ROOTS) do t[i]=n.id end return t end)(),orig=keep,take=T,refund=Rf,locked=lk,skills=sk,score=val0(q),legal=legal(q),search=bs+pay(best),evals=evals,points=PTS,
  dmg=math.exp(d)-1,before={ehp=B.ehp,hit=B.hit,life=B.life,es=B.es,mana=B.mana,ms=B.ms,rec=B.rec,need=B.need,spirit=B.spirit},after={ehp=q.ehp,hit=q.hit,life=q.life,es=q.es,mana=q.mana,ms=q.ms,rec=q.rec,need=q.need,spirit=q.spirit}}) f:close()
print(string.format("RES lost=%d %s %s dmg%+.1f%% ehp%+.1f%% hit%+.1f%% search=%.4f real=%.4f legal=%s evals=%d take=%d refund=%d",lost,sp.curAscendClassName,SKILLS[1].name,(math.exp(d)-1)*100,(q.ehp/B.ehp-1)*100,(q.hit/B.hit-1)*100,bs+pay(best),val0(q),tostring(legal(q)),evals,#take,#ref))
