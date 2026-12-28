-- Passive tree search for any build. env: IN build, OUT prefix, POINTS spare points, R max refunds, W damage weight, SKILL, SEED, SECS
dofile((LIB:gsub('lib.lua','core.lua')))
local E=function(k,d) return tonumber(os.getenv(k) or "") or d end
local PTS,R,W,SEED,SECS=E("POINTS",0),E("R",10),E("W",.5),E("SEED",1),E("SECS",40) math.randomseed(SEED)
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
local function score(set) evals=evals+1
  local add,rem,flex={},{},0
  for n in pairs(set) do if not ORIG[n] then add[n]=true if n.isAttribute then flex=flex+1 end end end
  for n in pairs(ORIG) do if not set[n] then rem[n]=true end end
  local ov,r={addNodes=add,removeNodes=rem},{dmg={}}
  for i,s in ipairs(SKILLS) do local rate
    if s.thr then pickskill(s.g,s.thr) rate=num(CF(ov,false,nil,true).Speed) end
    pickskill(s.g,s.a) local o=CF(ov,false,nil,i>1) r.dmg[i]=sustained(o,rate)
    if i==1 then r.ehp=num(o.TotalEHP) r.hit=math.min(num(o.PhysicalMaximumHitTaken),num(o.FireMaximumHitTaken),num(o.ColdMaximumHitTaken),num(o.LightningMaximumHitTaken))
      r.need=0 for _,a in ipairs{"Str","Dex","Int"} do r.need=r.need+math.max(0,num(o["Req"..a])-num(o[a])) end r.need=math.max(0,r.need-5*flex)
      r.life,r.es,r.mana,r.ms,r.rec,r.spirit,r.manafree=num(o.Life),num(o.EnergyShield),num(o.Mana),num(o.EffectiveMovementSpeedMod),regen(o),num(o.SpiritUnreserved),num(o.ManaUnreserved) r.stun,r.ail=num(o.StunThreshold),num(o.AilmentThreshold) end end
  return r end
local B=score(ORIG)
local function ln(a,b) return math.log(math.max(a,1)/math.max(b,1)) end
local function parts(r) local d=0 for i,s in ipairs(SKILLS) do d=d+s.w*ln(r.dmg[i],B.dmg[i]) end return d,.5*ln(r.ehp,B.ehp)+.5*ln(r.hit,B.hit) end
-- Floors: things the score ignores must not quietly get worse.
local function legal(r) local d,s=parts(r) return d>-.03 and s>-.03 and r.stun>=B.stun*.9 and r.ail>=B.ail*.9 and r.need<=B.need and r.spirit>=math.min(0,B.spirit) and r.mana>=B.mana*.9 and r.manafree>=math.min(B.manafree,B.manafree*.85) and r.ms>=B.ms-.001 and r.rec>=B.rec-math.abs(B.rec)*.1 end
local function val0(r) local d,s=parts(r) return W*d+(1-W)*s end
local function obj(r) return legal(r) and val0(r) or -9 end
local function extra(n) return n.extra or n.unknown end -- text Path of Building could not read
-- standalone value of each node, and locks
assert(N0>=size(all)*.5,"could not find where this tree starts")
local val,why={},{}
for n in pairs(ORIG) do local s=copy(ORIG) s[n]=nil val[n]=math.max(0,-val0(score(s)))
  local k=not free(n) and "fixed" or (n.allocMode or 0)~=0 and "weapon set" or extra(n) and "unreadable" or (os.getenv("FREE")==nil and not n.isAttribute and val[n]<5e-4) and "no effect seen" or nil
  if k then LOCK[n]=true why[n]=k end end
local function ok(n) return free(n) and not extra(n) and (n.allocMode or 0)==0 and not n.isOnlyWeaponSet end
local function bfs(set,maxd) local d,p,q,h={},{},{},1 for _,n in ipairs(ROOTS) do d[n]=0 q[#q+1]=n end for n in pairs(set) do if (n.allocMode or 0)==0 then d[n]=0 q[#q+1]=n end end
  while h<=#q do local n=q[h] h=h+1 if d[n]<maxd then for _,m in ipairs(n.linked) do if d[m]==nil and not set[m] and ok(m) then d[m]=d[n]+1 p[m]=n q[#q+1]=m end end end end return d,p end
for n,d in pairs((bfs(ORIG,8))) do if d>0 and #(n.sd or {})>0 then local s=copy(ORIG) s[n]=true val[n]=math.max(0,val0(score(s))) end end
local function leaves(set) local t={} for n in pairs(set) do if not LOCK[n] then local s=copy(set) s[n]=nil if conn(s) then t[#t+1]=n end end end return t end
local function refunds(s) local c=0 for n in pairs(ORIG) do if not s[n] then c=c+1 end end return c end
local best,bs,cs,cv=copy(ORIG),0,copy(ORIG),0
local t0=os.clock()
while os.clock()-t0<SECS do
  local f=(os.clock()-t0)/SECS local temp=.002*(1-f)^2+.0003 local s=copy(cs)
  local d,p=bfs(s,7) local c,tot={},0
  for n,dd in pairs(d) do if dd>0 then local v,m=0,n while m and not s[m] and not ISROOT[m] do v=v+(val[m] or 0) m=p[m] end local w=(v/dd+1e-5)^1.4 tot=tot+w c[#c+1]={n,w} end end
  local x,m=math.random()*tot,nil for _,e in ipairs(c) do x=x-e[2] if x<=0 then m=e[1] break end end
  local new={} while m and not s[m] and not ISROOT[m] do s[m]=true new[m]=true m=p[m] end
  local good=true
  while good and size(s)>BUDGET do local full,bn,bv=refunds(s)>=R,nil,1e9
    for _,n in ipairs(leaves(s)) do if not new[n] and not (full and ORIG[n]) then local v=(val[n] or 0)*(.6+.8*math.random())+1e-5*math.random() if v<bv then bv=v bn=n end end end
    if bn then s[bn]=nil else good=false end end
  if good and refunds(s)<=R and conn(s) then local o=obj(score(s))
    if o>cv or math.random()<math.exp((o-cv)/temp) then cs,cv=s,o if o>bs+1e-9 then best,bs=copy(s),o end end end
  if math.random()<.01 then cs,cv=copy(best),bs end
end
-- drop swaps that do not earn their refund: try undoing each added leaf for a refunded node
local r=score(best) local take,ref={},{}
for n in pairs(best) do if not ORIG[n] then take[#take+1]=n end end for n in pairs(ORIG) do if not best[n] then ref[#ref+1]=n end end
-- apply for real, choosing attributes for +5 nodes, then rescore from the changed build itself
local function real() out() CF=build.calcsTab:GetMiscCalculator() local keep=ORIG ORIG=best local q=score(best) ORIG=keep return q end
for _,n in ipairs(ref) do n.alloc=false sp.allocNodes[n.id]=nil end
local flex={} for _,n in ipairs(take) do n.alloc=true n.allocMode=0 sp.allocNodes[n.id]=n if n.isAttribute then flex[#flex+1]=n.id end end
local attr={} for _,id in ipairs(flex) do local bi,bo for i=1,3 do sp:SwitchAttributeNode(id,i) sp:BuildAllDependsAndPaths() best={} for _,n in pairs(sp.allocNodes) do if n~=START and not n.ascendancyName and #n.linked>0 and reach then best[n]=true end end
    local q=real() local v=val0(q)-(math.max(0,q.need-B.need-5*(#flex-#(function() local t={} for k in pairs(attr) do t[#t+1]=k end return t end)()-1)))*.1 if not bo or v>bo then bi,bo=i,v end end
  sp:SwitchAttributeNode(id,bi) attr[id]=({"Strength","Dexterity","Intelligence"})[bi] end
sp:BuildAllDependsAndPaths() best={} for _,n in pairs(sp.allocNodes) do if n~=START and not n.ascendancyName and #n.linked>0 then best[n]=true end end
local q=real() local d,s=parts(q)
local lost,nf=0,0 for n in pairs(best) do nf=nf+1 end if nf~=N0+#take-#ref+(size(all)-N0) then lost=N0+#take-#ref+(size(all)-N0)-nf end
pickskill(SKILLS[1].g,SKILLS[1].a) out()
local fin={} for id,n in pairs(sp.allocNodes) do if not ISROOT[n] and #n.linked>0 then fin[#fin+1]={id=id,mode=n.allocMode or 0} end end
local OUT=os.getenv("OUT") local f=assert(io.open(OUT..".xml","wb")) f:write((build:SaveDB("b"))) f:close()
-- plan file
local function js(v) if type(v)=="table" then if v[1]~=nil or next(v)==nil then local t={} for _,x in ipairs(v) do t[#t+1]=js(x) end return "["..table.concat(t,",").."]" end local t={} for k,x in pairs(v) do t[#t+1]=js(tostring(k))..":"..js(x) end return "{"..table.concat(t,",").."}" elseif type(v)=="number" then return string.format("%.6g",v) elseif type(v)=="boolean" then return tostring(v) end return '"'..tostring(v):gsub('[%c"\\]',function(c) return string.format("\\u%04x",c:byte()) end)..'"' end
local function info(n) local L={} for _,m in ipairs(n.linked) do L[#L+1]=m.id end return {id=n.id,name=attr[n.id] or n.dn,notable=n.type=="Notable",text=table.concat(n.sd or {}," / "),links=L,val=val[n] or 0,needs=(function() local t={} for _,id in ipairs(n.unlockConstraint and n.unlockConstraint.nodes or {}) do local x=sp.nodes[id] if x and not x.ascendancyName and (all[x] or not all[n]) then t[#t+1]=id end end return t end)()} end
local keep,T,Rf,lk={},{},{},{} for n in pairs(ORIG) do keep[#keep+1]=info(n) end for _,n in ipairs(take) do T[#T+1]=info(sp.nodes[n.id]) end for _,n in ipairs(ref) do Rf[#Rf+1]=info(n) end
for n,k in pairs(why) do if k=="unreadable" or k=="no effect seen" then lk[#lk+1]={name=n.dn,why=k,text=table.concat(n.sd or {}," / ")} end end
local sk={} for i,x in ipairs(SKILLS) do sk[i]={name=x.name,weight=x.w,before=B.dmg[i],after=q.dmg[i],limited=x.thr~=nil} end
f=assert(io.open(OUT..".json","wb")) f:write(js{final=fin,lost=lost,level=build.characterLevel,class=sp.curClassName,ascendancy=sp.curAscendClassName,starts=(function() local t={} for i,n in ipairs(ROOTS) do t[i]=n.id end return t end)(),orig=keep,take=T,refund=Rf,locked=lk,skills=sk,score=val0(q),legal=legal(q),search=bs,evals=evals,points=PTS,
  dmg=math.exp(d)-1,before={ehp=B.ehp,hit=B.hit,life=B.life,es=B.es,mana=B.mana,ms=B.ms,rec=B.rec,need=B.need,spirit=B.spirit},after={ehp=q.ehp,hit=q.hit,life=q.life,es=q.es,mana=q.mana,ms=q.ms,rec=q.rec,need=q.need,spirit=q.spirit}}) f:close()
print(string.format("RES lost=%d %s %s dmg%+.1f%% ehp%+.1f%% hit%+.1f%% search=%.4f real=%.4f legal=%s evals=%d take=%d refund=%d",lost,sp.curAscendClassName,SKILLS[1].name,(math.exp(d)-1)*100,(q.ehp/B.ehp-1)*100,(q.hit/B.hit-1)*100,bs,val0(q),tostring(legal(q)),evals,#take,#ref))
