-- Looks for a stronger combo made of skills this build already has. env: IN build, COMBO what you press now (may be empty)
-- With KIND=pack it looks for the one that clears packs fastest instead, out of skills you can use while walking. CLEAR is what you press now.
-- It never asks for more standing still, longer runs of it, or less dodging than the combo you typed. With nothing typed the limit is 4 hits in a row before you can move.
-- It also stays playable: no more different skills than you typed, or 4 on a boss and 3 on packs if that is more.
-- To go faster, several of these run side by side: PART n of OF gives its share of all sets of two and three skills a quick score, and works on from the best ones. CAP is when to stop, in seconds.
-- After the quick scores and after the longer look, the parts tell each other their best scores, so that only the best of all of them get more time.
-- Skills that change other skills, like Freezing Mark, make every answer different, so sets with the same ones of those go to the same process.
-- WITH: skills that have to be in it, split by "|" (for packs only the ones you can use while walking). EXTRA: skills the character does not have yet, which have to be worth 5% each.
-- LAST: with PART, the combo of the last plan. It gets a score of its own, and the look starts from it too. SHARE n of OF: with a typed combo, this process only tries its share of the first changes to it.
-- SETS: the sets that were good last time, split by "|". Then only those get a look, all with a skill in FRESH, and with ROUND every fifth of the others: which ones depends on that number. Without it every set gets one. SETS|score=set|... says which were good.
-- SAME: only look for a better order and better counts of the skills in the typed combo.
dofile((LIB:gsub('lib.lua','core.lua'))) local SAME=os.getenv("SAME")
local SHARE=tonumber(os.getenv("SHARE") or "") local PART,OF,CAP=tonumber(os.getenv("PART") or ""),tonumber(os.getenv("OF") or 1),tonumber(os.getenv("CAP") or 45) local WITH,EXTRA={},{} for n in (os.getenv("WITH") or ""):gmatch("[^|]+") do WITH[#WITH+1]=n end for n in (os.getenv("EXTRA") or ""):gmatch("[^|]+") do EXTRA[n]=true end
MEMO={} local T0=os.clock()-1 local kind=os.getenv("KIND")=="pack" and "pack" or "boss" local PACK=kind=="pack" local text=os.getenv(PACK and "CLEAR" or "COMBO") if text=="" then text=nil end local typed=text~=nil
-- skills you press: not the ones that are always on, that packs() lets go by itself, that go off by themselves, or that are the second half of another skill. A Trap's hit counts as pressing the Trap.
local can,seen={},{} for _,f in ipairs(ALL) do if not seen[f.name] then local k=G[f.g].displaySkillList[f.a] local t=k and k.skillTypes or {}
  local e=k and k.activeEffect local gd=e and e.srcInstance and e.srcInstance.gemData local half=gd and gd.grantedEffectId and gd.grantedEffectId~=e.grantedEffect.id and not t[SkillType.Trapped]
  if k and not half and not AIDS[e.grantedEffect.id] and not t[SkillType.Persistent] and not t[SkillType.HasReservation] and (not t[SkillType.Triggered] or t[SkillType.Trapped]) then local s=PACK and setcombo(f.name,kind) if not PACK or not s.parts[1].still then seen[f.name]=true can[#can+1]=f.name end end end end
if #can==0 and not typed then print("RES none") return end
local strong for _,f in ipairs(ALL) do if seen[f.name] and (not strong or f.d>strong.d) then strong=f end end
local base=setcombo(text or PACK and can[1] or strong.name.." x4",kind)
local names={} for _,p in ipairs(base.parts) do names[p.name]=true if not seen[p.name] then can[#can+1]=p.name seen[p.name]=true end end
-- a combo is a list of blocks {skill, times}. Skill 0 is half a second of dodging.
local function blocks(s) local b={} for _,i in ipairs(s.seq) do local n,k=0,1 if i<0 then k=math.ceil(-i*2) else n=s.parts[i].name end if b[#b] and b[#b][1]==n then b[#b][2]=b[#b][2]+k else b[#b+1]={n,k} end end return b end
local START,DODGE=blocks(base),typed and not PACK
local function getter() local m={} return function(g,a) local k=g*1e7+a+SHARDS*1e9+TALLY[1]*1e11+TALLY[2]*1e12 if not m[k] then m[k]=ask(g,a) end return m[k] end end
local function limits(s) local still,run,most=0,0,0 for _,p in ipairs(s.parts) do if p.still then still=still+p.t end end
  for _=1,2 do for _,i in ipairs(s.seq) do if i>0 and s.parts[i].still then run=run+1 most=math.max(most,math.min(run,#s.seq)) else run=0 end end end if not typed and run>=2*#s.seq then most=99 end return still/s.info.time,most,s.gap/s.info.time end
local function rate(s,get) if PACK then if not s.X then packread(s,get) end return (packs(s,get,{})) end return (loopdmg(s,get,{})) end
CARE=cares() base.B=impbonus({}) local now=rate(base,getter()) local STILL,RUN,GAP=1,4,0 if typed and not PACK then STILL,RUN,GAP=limits(base) end
local MANY=math.max(PACK and 3 or 4,#base.parts) local WIDE,LONG=math.max(PACK and 4 or 6,#START+2),PACK and 10 or 24 local evals,memo=0,{}
local function key(set) local t={} for n in pairs(set) do t[#t+1]=n end table.sort(t) return table.concat(t,", ") end
-- best order and counts for one set of skills. quick: only score a few obvious orders, these ones included
local function climb(set,from,quick,full) local cost=1 for n in pairs(set) do if EXTRA[n] then cost=cost-.05 end end local k=key(set) local r=memo[k] if r and not from and (r.full or not full) then return r end r=r or {d=0,o=-1e9,set=set} r.full=r.full or not from and not quick if not quick then memo[k]=r end local ok,s=pcall(setcombo,k,kind) if not ok then return r end s.B=impbonus({}) local get=getter() local at={} for i,p in ipairs(s.parts) do at[p.name]=i end
  local TRIED={} local try local function test(b) local k={} for i,x in ipairs(b) do k[i]=x[1]..x[2] end k=table.concat(k,",") local r=TRIED[k] if not r then r={try(b)} TRIED[k]=r end return r[1],r[2],r[3] end -- many changes lead to the same presses
  function try(b) evals=evals+1 if USES then s.tally=nil end for _,p in ipairs(s.parts) do p.n=0 end s.seq={} s.gap=0 local uses=0
    for _,x in ipairs(b) do if x[1]==0 then s.seq[#s.seq+1]=-x[2]/2 s.gap=s.gap+x[2]/2 else uses=uses+x[2] end for _=1,x[1]==0 and 0 or x[2] do local i=at[x[1]] s.seq[#s.seq+1]=i s.parts[i].n=s.parts[i].n+1 end end
    for _,p in ipairs(s.parts) do if p.n==0 then return -1e9 end end if uses>LONG or #b>WIDE then return -1e9 end
    if PACK then local d=rate(s,get) return d*cost-now*(.004*uses+.01*#b+.03*#s.parts),d,true end -- a pack is over in seconds: simple wins
    local top,main=-1 for _,p in ipairs(s.parts) do p.main=nil local x=p.mark and 0 or p.n*p.strikes*one(get(p.g,p.a)) if x>top then top,main=x,p end end main.main=true -- the same choice setcombo makes
    local d=loopdmg(s,get,{}) local still,run,gap=limits(s) local bad=math.max(0,still-STILL-1e-6)+math.max(0,GAP-gap-1e-6)+math.max(0,run-RUN)*.2
    -- every extra press and skill has to earn its place: nobody wants a longer combo for nothing
    return d*cost*(1-5*bad)-now*(.001*uses+.003*#b+.02*#s.parts)-(bad>0 and now*.02 or 0),d,bad==0 end
  local function tidy(b) local t={} for _,x in ipairs(b) do if x[2]>0 then if t[#t] and t[#t][1]==x[1] then t[#t]={x[1],t[#t][2]+x[2]} else t[#t+1]=x end end end return t end
  local kinds={} for n in pairs(set) do kinds[#kinds+1]=n end table.sort(kinds) local first={} for _,x in ipairs(START) do if x[1]==0 or set[x[1]] then first[#first+1]=x end end for _,n in ipairs(kinds) do local has for _,x in ipairs(first) do has=has or x[1]==n end if not has then table.insert(first,1,{n,1}) end end
  if DODGE then kinds[#kinds+1]=0 end local flat={} for i,n in ipairs(kinds) do flat[i]={n,1} end
  local more={} for i,n in ipairs(kinds) do more[i]={n,2} end local starts={tidy(first),flat,more} if from then local t={} for _,x in ipairs(from) do if x[1]==0 or set[x[1]] then t[#t+1]={x[1],x[2]} end end starts={tidy(t)} end for _,x in ipairs(quick or {}) do starts[#starts+1]=tidy(x) end
  -- every order of the skills, each pressed once and twice, gets a score, and the best ones are the starts. On a boss the combo goes round and round, so there the first one stays first
  if not quick and not from and #flat<6 then starts={starts[1]} local L={} local function order(i) if i>#flat then for n=1,2 do local b={} for j,x in ipairs(flat) do b[j]={x[1],n} end L[#L+1]={test(b),b} end return end for j=i,#flat do flat[i],flat[j]=flat[j],flat[i] order(i+1) flat[i],flat[j]=flat[j],flat[i] end end
    order(PACK and 1 or 2) for i,x in ipairs(L) do x[3]=i end table.sort(L,function(a,b) if a[1]~=b[1] then return a[1]>b[1] end return a[3]<b[3] end) for i=1,math.min(#L,full and not PACK and 8 or 4) do starts[#starts+1]=L[i][2] end end
  for _,b in ipairs(starts) do local o,d,good=test(b)
    while not quick do local bb,bo,bd,bg=nil,o+1e-6 local function see(c) c=tidy(c) local o,d,g=test(c) if o>bo then bb,bo,bd,bg=c,o,d,g end end
      local function with(f) local c={} for i,x in ipairs(b) do c[i]=x end f(c) see(c) end
      for i,x in ipairs(b) do for _,n in ipairs{-2,-1,1,2} do with(function(c) c[i]={x[1],x[2]+n} end) end
        for j=1,#b do if j~=i then with(function(c) table.remove(c,i) table.insert(c,j,x) end) with(function(c) c[i]={x[1],x[2]-1} c[j]={b[j][1],b[j][2]+1} end) end end end
      for j=1,#b+1 do for _,n in ipairs(kinds) do with(function(c) table.insert(c,j,{n,1}) end) end end
      for i,x in ipairs(b) do for m=1,x[2]-1 do for _,n in ipairs(kinds) do if n~=x[1] then with(function(c) c[i]={x[1],m} table.insert(c,i+1,{n,1}) table.insert(c,i+2,{x[1],x[2]-m}) end) end end end end
      if not bb then break end b,o,d,good=bb,bo,bd,bg end
    if good and o>r.o then r.o,r.d,r.b=o,d,b end end return r end
-- add, drop or swap one skill at a time until nothing helps. ponytail: a trio that only pays off together can be missed
local function whole(set) for _,n in ipairs(WITH) do if not set[n] then return false end end return true end if PACK then local t={} for _,n in ipairs(WITH) do if seen[n] then t[#t+1]=n end end WITH=t end for _,n in ipairs(WITH) do assert(seen[n],"USERMSG There is no skill called \""..n:sub(1,40).."\" that you can press.") names[n]=true end
if not typed and #WITH>0 then names={} for _,n in ipairs(WITH) do names[n]=true end end
local best=climb(names)
-- The k best sets of skills out of what all parts found. t: the best ones of this part. Says what the last of those k scores, and which ones this part should work on.
local function heard(k,t) local m={} for i=1,math.min(k,#t) do m[i]=t[i].o>-1e8 and string.format("%.17g=%s",t[i].o,key(t[i].set)) or nil end if OF<2 then local L={} for i=1,#m do L[i]=t[i].set end return -1e99,L end
  io.stdout:write("\nASK|",k,"|",table.concat(m,"|"),"\n") io.stdout:flush() local least,sets=io.read("*l"):match("^(.-)|(.*)$") local L={} for x in sets:gmatch("[^|]+") do local set={} for n in (x..", "):gmatch("(.-), ") do set[n]=true end L[#L+1]=set end return tonumber(least),L end
if PART then local list,i,mine,every,round={},0,nil,0,tonumber(os.getenv("ROUND") or "") table.sort(can) local room=MANY-#WITH local good=os.getenv("SETS") if good then local t={} for x in good:gmatch("[^|]+") do t[x]=true end good=t end local fresh={} for x in (os.getenv("FRESH") or ""):gmatch("[^|]+") do fresh[x]=true end
  local function seed(...) local set={} for _,n in ipairs(WITH) do set[n]=true end for _,n in ipairs{...} do set[n]=true end every=every+1 if good and not good[key(set)] then local new=round and every%5==round%5 for n in pairs(set) do new=new or fresh[n] end if not new then return end end i=i+1
    if i%OF==PART and os.clock()-T0<CAP*.6 then list[#list+1]=climb(set,nil,{}) end end
  if room>1 then for x=1,#can do for y=x+1,#can do seed(can[x],can[y]) if room>2 then for z=y+1,#can do seed(can[x],can[y],can[z]) end end end end elseif room>0 then for _,n in ipairs(can) do seed(n) end end
  local old=os.getenv("LAST") or "" local ok,s=pcall(setcombo,old,kind) if PART==0 and old~="" and ok then local b,set,fit=blocks(s),{},true for _,p in ipairs(s.parts) do set[p.name]=true fit=fit and seen[p.name] end
    local r=fit and whole(set) and climb(set,b,{}) if r and r.b then mine=climb(set,b) s.B=impbonus({}) rate(s,getter()) print(string.format("LAST|%.6g|%.6g|%s",r.o,r.d,PACK and s.pack.wait or not PACK and s.info.lasts or "")) list[#list+1]=mine end end
  table.sort(list,function(a,b) return a.o>b.o end) do local t={} for _,x in ipairs(list) do if x~=mine and x.o>0 then t[#t+1]=string.format("%.4g=%s",x.o,key(x.set)) end end print("SETS|"..table.concat(t,"|")) end
  if PART>0 or not typed then best={o=-1e9,set={}} end if mine and mine.o>best.o then best=mine end local _,sets=heard(PACK and 10 or 16,list)
  for _,set in ipairs(sets) do if os.clock()-T0>CAP*.8 then break end local r=climb(set) if r.o>best.o then best=r end end SAME=best.o<heard(1,{best}) if os.getenv("TIMES") then print(string.format("TIMES|%d|%d|%.1f",i,#list,os.clock()-T0-1)) end end
-- like a chess program: a quick look at every change, a longer one at the best few and at every added skill, since those need the counts to shift, and then every start for the best three
local turn=0 while not SAME do local list,top={},best local function but(add,rem) if SHARE then turn=turn+1 if turn%OF~=SHARE then return end end local t,n={},0 for k in pairs(best.set) do if k~=rem then t[k]=true n=n+1 end end if add then t[add]=true n=n+1 end if os.clock()-T0>CAP or n<1 or n>MANY or not whole(t) then return end
    local more={} if rem then local b={} for _,x in ipairs(best.b or {}) do if x[1]~=rem then b[#b+1]=x elseif add then b[#b+1]={add,x[2]} end end more[1]=b else for j=1,#(best.b or {})+1 do local b={unpack(best.b or {})} table.insert(b,j,{add,1}) more[j]=b end end
    local r=climb(t,nil,more) if r.b then r.first=add and not rem list[#list+1]=r end end
  for _,n in ipairs(can) do if best.set[n] then but(nil,n) else but(n) for m in pairs(best.set) do but(n,m) end end end table.sort(list,function(a,b) return a.o>b.o end)
  for n,x in ipairs(list) do if os.clock()-T0>CAP then break end if n<=8 or x.first then climb(x.set,x.b) end end
  for n,x in ipairs(list) do list[n]=memo[key(x.set)] or x end table.sort(list,function(a,b) return a.o>b.o end) local _,sets if SHARE then _,sets=heard(3,list) else sets={} for n=1,math.min(3,#list) do sets[n]=list[n].set end end
  for _,set in ipairs(sets) do local r=climb(set,nil,nil,true) if r.o>top.o+1e-6 then top=r end end if SHARE and top.o<heard(1,{top}) then SAME=true end SHARE=nil if top==best then break end best=top end
local function show(b) local t={} for _,x in ipairs(b) do if x[1]==0 then t[#t+1]=string.format("Dodge %gs",x[2]/2) else t[#t+1]=x[1]..(x[2]>1 and " x"..x[2] or "") end end return table.concat(t,", ") end
if not best.b then print("RES none") return end
KNOWN={} local out1=show(best.b) local s=setcombo(out1,kind) s.B=impbonus({}) local again=rate(s,getter()) assert(math.abs(again/best.d-1)<1e-3,"the combo does not score the same when typed: "..again.." and "..best.d) local st=PACK and 0 or limits(s)
print(string.format("COMBO|%s|%.6g|%.6g|%.3g|%.3g|%.3g|%.6g|%.6g",out1,typed and now or 0,best.d,PACK and s.pack.kill or s.info.time,st,STILL,PACK and best.d or replay(s,getter(),{}),PACK and now or replay(setcombo(text or can[1],kind),getter(),{})))
-- seconds until your mana is gone on a boss, or that you wait for it after each pack: what you press now, and this one. Nothing if it never runs out
do local function low(x) return PACK and x.pack.wait or not PACK and x.info.lasts or "" end print("MANA|"..low(base).."|"..low(s)) end
print(string.format("RANK|%.6g",best.o)) if PACK and s.pack.fill then print("FILL|"..s.pack.fill) end
if not PART and not SHARE and not SAME then for n in pairs(best.set) do local t={} for k in pairs(best.set) do if k~=n then t[k]=true end end local r=next(t) and climb(t) and climb(t,best.b) or {d=0} local d=r.d if d<best.d*.7 then for m in pairs(t) do local u={} for k in pairs(t) do if k~=m then u[k]=true end end if next(u) then d=math.max(d,climb(u).d) end end end print(string.format("ADDS|%s|%.3g",n,1-d/best.d)) end end
-- every other set of skills that got a proper look and comes close
do local t={} for _,r in pairs(memo) do if r.b and r.o>best.o*.7 then t[#t+1]=r end end table.sort(t,function(a,b) return a.o>b.o end) for i=1,math.min(#t,12) do print(string.format("LIST|%.6g|%.6g|%s",t[i].o,t[i].d,show(t[i].b))) end end
print("TRIED|"..evals.."|"..table.concat(can,", ")) if os.getenv("TIMES") then print("DONE|"..os.clock()-T0-1) end
