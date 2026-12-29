-- Looks for a stronger combo made of skills this build already has. env: IN build, COMBO what you press now (may be empty)
-- It never asks for more standing still, longer runs of it, or less dodging than the combo you typed. With nothing typed there is no such limit.
dofile((LIB:gsub('lib.lua','core.lua')))
local text=os.getenv("COMBO") if text=="" then text=nil end local typed=text~=nil if not typed then text=SKILLS[1].name.." x4" end
local base=typed and SKILLS[1] or setcombo(text)
-- skills you press: not the ones that are always on or that go off by themselves. A Trap's hit counts as pressing the Trap.
local can,seen={},{} for _,f in ipairs(ALL) do if not seen[f.name] then pickskill(f.g,f.a) out() local k=build.calcsTab.mainEnv.player.mainSkill local t=k and k.skillTypes or {}
  if k and not t[SkillType.Persistent] and not t[SkillType.HasReservation] and (not t[SkillType.Triggered] or t[SkillType.Trapped]) then seen[f.name]=true can[#can+1]=f.name end end end
local names={} for _,p in ipairs(base.parts) do names[p.name]=true if not seen[p.name] then can[#can+1]=p.name seen[p.name]=true end end
-- a combo is a list of blocks {skill, times}. Skill 0 is half a second of dodging.
local function blocks(s) local b={} for _,i in ipairs(s.seq) do local n,k=0,1 if i<0 then k=math.ceil(-i*2) else n=s.parts[i].name end if b[#b] and b[#b][1]==n then b[#b][2]=b[#b][2]+k else b[#b+1]={n,k} end end return b end
local START,DODGE=blocks(base),typed
local function getter() local m={} return function(g,a) local k=g*1e6+a if not m[k] then pickskill(g,a) m[k]=CF({},false,nil,true) end return m[k] end end
local function limits(s) local still,run,most=0,0,0 for _,p in ipairs(s.parts) do if p.still then still=still+p.t end end
  for _=1,2 do for _,i in ipairs(s.seq) do if i>0 and s.parts[i].still then run=run+1 most=math.max(most,math.min(run,#s.seq)) else run=0 end end end return still/s.info.time,most,s.gap/s.info.time end
base.B=impbonus({}) local now=loopdmg(base,getter(),{}) local STILL,RUN,GAP=limits(base) if not typed then STILL,RUN=1,99 end
local WIDE=math.max(6,#START+2) local evals,memo=0,{}
local function key(set) local t={} for n in pairs(set) do t[#t+1]=n end table.sort(t) return table.concat(t,", ") end
-- best order and counts for one set of skills
local function climb(set) local k=key(set) if memo[k] then return memo[k] end local r={d=0,o=-1e9,set=set} memo[k]=r local ok,s=pcall(setcombo,k) if not ok then return r end s.B=impbonus({}) local get=getter() local at={} for i,p in ipairs(s.parts) do at[p.name]=i end
  local function try(b) evals=evals+1 for _,p in ipairs(s.parts) do p.n=0 end s.seq={} s.gap=0 local uses=0
    for _,x in ipairs(b) do if x[1]==0 then s.seq[#s.seq+1]=-x[2]/2 s.gap=s.gap+x[2]/2 else uses=uses+x[2] end for _=1,x[1]==0 and 0 or x[2] do local i=at[x[1]] s.seq[#s.seq+1]=i s.parts[i].n=s.parts[i].n+1 end end
    for _,p in ipairs(s.parts) do if p.n==0 then return -1e9 end end if uses>24 or #b>WIDE then return -1e9 end
    local top,main=-1 for _,p in ipairs(s.parts) do p.main=nil local x=p.n*p.strikes*one(get(p.g,p.a)) if x>top then top,main=x,p end end main.main=true -- the same choice setcombo makes
    local d=loopdmg(s,get,{}) local still,run,gap=limits(s) local bad=math.max(0,still-STILL-1e-6)+math.max(0,GAP-gap-1e-6)+math.max(0,run-RUN)*.2
    -- every extra press and skill has to earn its place: nobody wants a longer combo for nothing
    return d*(1-5*bad)-now*(.001*uses+.003*#b+.02*#s.parts)-(bad>0 and now*.02 or 0),d,bad==0 end
  local function tidy(b) local t={} for _,x in ipairs(b) do if x[2]>0 then if t[#t] and t[#t][1]==x[1] then t[#t]={x[1],t[#t][2]+x[2]} else t[#t+1]=x end end end return t end
  local first={} for _,x in ipairs(START) do if x[1]==0 or set[x[1]] then first[#first+1]=x end end for n in pairs(set) do local has for _,x in ipairs(first) do has=has or x[1]==n end if not has then table.insert(first,1,{n,1}) end end
  local kinds={} for n in pairs(set) do kinds[#kinds+1]=n end table.sort(kinds) if DODGE then kinds[#kinds+1]=0 end local flat={} for i,n in ipairs(kinds) do flat[i]={n,1} end
  for _,b in ipairs{tidy(first),flat} do local o,d,good=try(b)
    while true do local bb,bo,bd,bg=nil,o+1e-6 local function see(c) c=tidy(c) local o,d,g=try(c) if o>bo then bb,bo,bd,bg=c,o,d,g end end
      local function with(f) local c={} for i,x in ipairs(b) do c[i]=x end f(c) see(c) end
      for i,x in ipairs(b) do for _,n in ipairs{-2,-1,1,2} do with(function(c) c[i]={x[1],x[2]+n} end) end
        for j=1,#b do if j~=i then with(function(c) table.remove(c,i) table.insert(c,j,x) end) with(function(c) c[i]={x[1],x[2]-1} c[j]={b[j][1],b[j][2]+1} end) end end end
      for j=1,#b+1 do for _,n in ipairs(kinds) do with(function(c) table.insert(c,j,{n,1}) end) end end
      for i,x in ipairs(b) do for m=1,x[2]-1 do for _,n in ipairs(kinds) do if n~=x[1] then with(function(c) c[i]={x[1],m} table.insert(c,i+1,{n,1}) table.insert(c,i+2,{x[1],x[2]-m}) end) end end end end
      if not bb then break end b,o,d,good=bb,bo,bd,bg end
    if good and o>r.o then r.o,r.d,r.b=o,d,b end end return r end
-- add, drop or swap one skill at a time until nothing helps. ponytail: a trio that only pays off together can be missed
local best=climb(names) while true do local top=best local function look(set) if os.clock()>45 then return end local n=0 for _ in pairs(set) do n=n+1 end if n>0 and n<=8 then local r=climb(set) if r.o>top.o+1e-6 then top=r end end end
  local function but(add,rem) local t={} for k in pairs(best.set) do if k~=rem then t[k]=true end end if add then t[add]=true end look(t) end
  for _,n in ipairs(can) do if best.set[n] then but(nil,n) else but(n) for m in pairs(best.set) do but(n,m) end end end if top==best then break end best=top end
local function show(b) local t={} for _,x in ipairs(b) do if x[1]==0 then t[#t+1]=string.format("Dodge %gs",x[2]/2) else t[#t+1]=x[1]..(x[2]>1 and " x"..x[2] or "") end end return table.concat(t,", ") end
if not best.b then print("RES none") return end
KNOWN={} local out1=show(best.b) local s=setcombo(out1) s.B=impbonus({}) local again=loopdmg(s,getter(),{}) assert(math.abs(again/best.d-1)<1e-3,"the combo does not score the same when typed: "..again.." and "..best.d) local st=limits(s)
print(string.format("COMBO|%s|%.6g|%.6g|%.3g|%.3g|%.3g",out1,typed and now or 0,best.d,s.info.time,st,STILL))
for n in pairs(best.set) do local t={} for k in pairs(best.set) do if k~=n then t[k]=true end end local r=next(t) and climb(t) or {d=0} print(string.format("ADDS|%s|%.3g",n,1-r.d/best.d)) end
print("TRIED|"..evals.."|"..table.concat(can,", "))
