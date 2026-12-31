-- Looks for a stronger combo made of skills this build already has. env: IN build, COMBO what you press now (may be empty)
-- With KIND=pack it looks for the one that clears packs fastest instead, with at most one skill that you have to stop walking for. CLEAR is what you press now.
-- It never asks for more standing still, longer runs of it, or less dodging than the combo you typed. With nothing typed the limit is 4 hits in a row before you can move.
-- It also stays playable: no more different skills than you typed, or 4 on a boss and 3 on packs if that is more. Skills in WITH leave room for others: 3 on a boss and 2 on packs.
-- To go faster, several of these run side by side: PART n of OF gives its share of all pairs of skills, and of the best pairs with a third one, a quick score, and works on from the best ones. CAP is when to stop, in seconds.
-- After the quick scores and after the longer look, the parts tell each other their best scores, so that only the best of all of them get more time.
-- Skills that change other skills, like Freezing Mark, make every answer different, so sets with the same ones of those go to the same process.
-- WITH: skills that have to be in it, split by "|" (for packs only the ones you can use while walking). EXTRA: skills the character does not have yet, which have to be worth 5% each.
-- LAST: with PART, the combo of the last plan. It gets a score of its own, and the look starts from it too. SHARE n of OF: with a typed combo, this process only tries its share of the first changes to it.
-- SETS: the sets that were good last time, split by "|". Then only those get a look, all with a skill in FRESH, and with ROUND every fifth of the others: which ones depends on that number. Without it every set gets one. SETS|score=set|... says which were good.
-- LOOSE: nobody typed the combo, so it sets no limits.
-- SAME: only look for a better order and better counts of the skills in the typed combo.
dofile((LIB:gsub('lib.lua','core.lua'))) local SAME=os.getenv("SAME")
local SHARE=tonumber(os.getenv("SHARE") or "") local PART,OF,CAP=tonumber(os.getenv("PART") or ""),tonumber(os.getenv("OF") or 1),tonumber(os.getenv("CAP") or 45) local WITH,EXTRA={},{} for n in (os.getenv("WITH") or ""):gmatch("[^|]+") do WITH[#WITH+1]=n end for n in (os.getenv("EXTRA") or ""):gmatch("[^|]+") do EXTRA[n]=true end
MEMO={} local T0=os.clock()-1 local kind=os.getenv("KIND")=="pack" and "pack" or "boss" local PACK=kind=="pack" local text=os.getenv(PACK and "CLEAR" or "COMBO") if text=="" then text=nil end local typed=text~=nil
dofile(HERE.."/climb.lua") local can,seen,stands=pressable(kind) local function stops(set) local n=0 for k in pairs(set) do n=n+(stands[k] and 1 or 0) end return n>1 end
if #can==0 and not typed then print("RES none") return end
local strong for _,f in ipairs(ALL) do if seen[f.name] and (not strong or f.d>strong.d) then strong=f end end
local C=climber(text or PACK and can[1] or strong.name.." x4",kind,typed and not os.getenv("LOOSE"),EXTRA) local base,now,memo,MANY=C.base,C.now,C.memo,C.many local blocks,limits,rate,key,getter,show=C.blocks,C.limits,C.rate,C.key,C.getter,C.show
-- Some combos are only good with a certain buff, and the buffs are picked for the combo, so neither would come first. Ravenous Swarm Poisons by itself, which changes what every other skill can do. So the first look plays the best sets with it too.
-- What another buff gives for the same 30 Spirit comes off (TAX). ponytail: only this one, since the others add to a combo but do not make another one possible
local TAX,D,aided=.92 local function climb(...) return (aided and D or C).climb(...) end local function with(on) aided,SWARM=on or nil,on and WISH or nil if on and not D then D=climber(text or PACK and can[1] or strong.name.." x4",kind,typed and not os.getenv("LOOSE"),EXTRA) end memo=(on and D or C).memo end
do local d for _,x in pairs(data.gems) do if x.name=="Ravenous Swarm" then d=x end end if d and PART and not base.aids.swarm then local _,all,x=spare() if x and all>=30 then pickskill(x.g,x.a) look() local lv=gemtop(d,tonumber(os.getenv("GEM") or "") or 20,build.characterLevel) if lv>=d.Tier then WISH={e=d.grantedEffect,lv=lv} end end end end
local names={} for _,p in ipairs(base.parts) do names[p.name]=not p.dart or nil if not p.dart and not seen[p.name] then can[#can+1]=p.name seen[p.name]=true end end
-- add, drop or swap one skill at a time until nothing helps. ponytail: a trio that only pays off together can be missed
local function whole(set) for _,n in ipairs(WITH) do if not set[n] then return false end end return true end if PACK then local t={} for _,n in ipairs(WITH) do if seen[n] and not stands[n] then t[#t+1]=n end end WITH=t end MANY=math.max(MANY,#WITH+(PACK and 2 or 3)) for _,n in ipairs(WITH) do assert(seen[n],"USERMSG There is no skill called \""..n:sub(1,40).."\" that you can press.") names[n]=true end
if not typed and #WITH>0 then names={} for _,n in ipairs(WITH) do names[n]=true end end
local best=climb(names)
-- The k best sets of skills out of what all parts found. t: the best ones of this part. Says what the last of those k scores, and which ones this part should work on.
local function val(r) return r.o*(r.aid and TAX or 1) end
local function heard(k,t) local m={} for i=1,math.min(k,#t) do m[i]=t[i].o>-1e8 and string.format("%.17g=%s",val(t[i]),key(t[i].set)) or nil end if OF<2 then local L={} for i=1,#m do L[i]=t[i].set end return -1e99,L end
  io.stdout:write("\nASK|",k,"|",table.concat(m,"|"),"\n") io.stdout:flush() local least,sets=io.read("*l"):match("^(.-)|(.*)$") local L={} for x in sets:gmatch("[^|]+") do local set={} for n in (x..", "):gmatch("(.-), ") do set[n]=true end L[#L+1]=set end return tonumber(least),L end
local todo,top={},{0,{o=-1e9,set={}}} if PART then local list,i,mine,every,round={},0,nil,0,tonumber(os.getenv("ROUND") or "") table.sort(can) local room=MANY-#WITH local good=os.getenv("SETS") if good then local t={} for x in good:gmatch("[^|]+") do t[x]=true end good=t end local fresh={} for x in (os.getenv("FRESH") or ""):gmatch("[^|]+") do fresh[x]=true end
  local had={} local function seed(add,to,all) local set={} for _,n in ipairs(WITH) do set[n]=true end for n in pairs(to or {}) do set[n]=true end for _,n in ipairs(add) do set[n]=true end local k=key(set) if had[k] or stops(set) then return end had[k]=true every=every+1 if good and not good[k] then local new=round and every%5==round%5 for n in pairs(set) do new=new or fresh[n] end if not new then return end end i=i+1
    if (all or i%OF==PART) and os.clock()-T0<CAP*.6 then list[#list+1]=climb(set,nil,{}) end end
  local function sorted() table.sort(list,function(a,b) return a.o>b.o end) return list end
  if room>1 then for x=1,#can do for y=x+1,#can do seed{can[x],can[y]} end end elseif room>0 then for _,n in ipairs(can) do seed{n} end end
  -- three together are only tried on top of the best pairs, and of the threes that were good last time. All of them would take five times as long
  if room>2 then local t={} for k in pairs(good or {}) do t[#t+1]=k end table.sort(t) for _,k in ipairs(t) do local s={} for n in (k..", "):gmatch("(.-), ") do s[#s+1]=n end if #s==#WITH+3 then seed(s) end end
    local _,L=heard(24,sorted()) for _,set in ipairs(L) do for _,n in ipairs(can) do if not set[n] then seed({n},set,true) end end end end
  local old=os.getenv("LAST") or "" local ok,s=pcall(setcombo,old,kind) if PART==0 and old~="" and ok then local b,set,fit=blocks(s),{},true for _,p in ipairs(s.parts) do if not p.dart then set[p.name]=true fit=fit and seen[p.name] end end
    local r=fit and whole(set) and climb(set,b,{}) if r and r.b then mine=climb(set,b) s.B=impbonus({}) rate(s,getter()) print(string.format("LAST|%.6g|%.6g|%s",r.o,r.d,PACK and s.pack.wait or not PACK and s.info.lasts or "")) list[#list+1]=mine end end
  sorted() do local t={} for _,x in ipairs(list) do if x~=mine and x.o>0 then t[#t+1]=string.format("%.4g=%s",x.o,key(x.set)) end end print("SETS|"..table.concat(t,"|")) end
  local too={} if WISH then with(true) for i=1,math.min(#list,24) do local r=climb(list[i].set,nil,{}) if r.b then too[#too+1]={o=r.o,set=r.set} end end with() table.sort(too,function(a,b) return a.o>b.o end) end
  if PART>0 or not typed then best={o=-1e9,set={}} end if mine and mine.o>best.o then best=mine end top[1]=best
  for k=1,WISH and 2 or 1 do with(k>1) local _,sets=heard((PACK and 10 or 16)/k,k>1 and too or list) for _,set in ipairs(sets) do if os.clock()-T0>CAP*.8 then break end local r=climb(set) r.aid=aided if val(r)>val(top[k]) then top[k]=r end end end
  -- the best one of all parts gets the long look below, and so does the best one of the other kind, with or without the swarm, if it comes close
  local h,most={},-1e99 for k=1,WISH and 2 or 1 do h[k]=math.max(val(top[k]),(heard(1,{top[k]}))) most=math.max(most,h[k]) end for k in ipairs(h) do if val(top[k])>=h[k] and h[k]>most*.85 then todo[#todo+1]=top[k] end end best=val(top[2])>val(top[1]) and top[2] or top[1] if os.getenv("TIMES") then print(string.format("TIMES|%d|%d|%.1f",i,#list,os.clock()-T0-1)) end end
-- like a chess program: a quick look at every change, a longer one at the best few and at every added skill, since those need the counts to shift, and then every start for the best three
local function deepen() local turn=0 while not SAME do local list,top={},best local function but(add,rem) if SHARE then turn=turn+1 if turn%OF~=SHARE then return end end local t,n={},0 for k in pairs(best.set) do if k~=rem then t[k]=true n=n+1 end end if add then t[add]=true n=n+1 end if os.clock()-T0>CAP or n<1 or n>MANY or not whole(t) or stops(t) then return end
    local more={} if rem then local b={} for _,x in ipairs(best.b or {}) do if x[1]~=rem then b[#b+1]=x elseif add then b[#b+1]={add,x[2]} end end more[1]=b else for j=1,#(best.b or {})+1 do local b={unpack(best.b or {})} table.insert(b,j,{add,1}) more[j]=b end end
    local r=climb(t,nil,more) if r.b then r.first=add and not rem list[#list+1]=r end end
  for _,n in ipairs(can) do if best.set[n] then but(nil,n) else but(n) for m in pairs(best.set) do but(n,m) end end end table.sort(list,function(a,b) return a.o>b.o end)
  for n,x in ipairs(list) do if os.clock()-T0>CAP then break end if n<=8 or x.first then climb(x.set,x.b) end end
  for n,x in ipairs(list) do list[n]=memo[key(x.set)] or x end table.sort(list,function(a,b) return a.o>b.o end) local _,sets if SHARE then _,sets=heard(3,list) else sets={} for n=1,math.min(3,#list) do sets[n]=list[n].set end end
  for _,set in ipairs(sets) do local r=climb(set,nil,nil,true) if r.o>top.o+1e-6 then top=r end end if SHARE and top.o<heard(1,{top}) then SAME=true end SHARE=nil if top==best then break end best=top end end
if not PART then deepen() end SAME=SAME or PART and #todo==0 for _,x in ipairs(todo) do local was=x~=todo[1] and best with(x.aid) best=x deepen() best.aid=aided if was and val(was)>val(best) then best=was end end with(best.aid)
if not best.b then print("RES none") return end
KNOWN={} local out1=show(best.b) local s=setcombo(out1,kind) s.B=impbonus({}) local again=rate(s,getter()) assert(math.abs(again/best.d-1)<1e-3,"the combo does not score the same when typed: "..again.." and "..best.d) local st=PACK and 0 or limits(s)
print(string.format("COMBO|%s|%.6g|%.6g|%.3g|%.3g|%.3g|%.6g|%.6g",out1,typed and now or 0,best.d,PACK and s.pack.kill or s.info.time,st,C.STILL,PACK and best.d or replay(s,getter(),{}),PACK and now or replay(setcombo(text or can[1],kind),getter(),{})))
-- seconds until your mana is gone on a boss, or that you wait for it after each pack: what you press now, and this one. Nothing if it never runs out
do local function low(x) return PACK and x.pack.wait or not PACK and x.info.lasts or "" end print("MANA|"..low(base).."|"..low(s)) end
print(string.format("RANK|%.6g",val(best))) if PACK and s.pack.fill then print("FILL|"..s.pack.fill) end
if not PART and not SHARE and not SAME then for n in pairs(best.set) do local t={} for k in pairs(best.set) do if k~=n then t[k]=true end end local r=next(t) and climb(t) and climb(t,best.b) or {d=0} local d=r.d if d<best.d*.7 then for m in pairs(t) do local u={} for k in pairs(t) do if k~=m then u[k]=true end end if next(u) then d=math.max(d,climb(u).d) end end end print(string.format("ADDS|%s|%.3g",n,1-d/best.d)) end end
-- every other set of skills that got a proper look and comes close
do local t={} for _,r in pairs(memo) do if r.b and r.o>best.o*.7 then t[#t+1]=r end end table.sort(t,function(a,b) return a.o>b.o end) for i=1,math.min(#t,12) do print(string.format("LIST|%.6g|%.6g|%s",t[i].o*(aided and TAX or 1),t[i].d,show(t[i].b))) end end
print("TRIED|"..C.evals.."|"..table.concat(can,", ")) if os.getenv("TIMES") then print("DONE|"..os.clock()-T0-1) end
