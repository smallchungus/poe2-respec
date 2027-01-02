-- Looks for the best order and the best counts of a set of skills. For combos.lua, and for buffs.lua, where every ascendancy gets the order that is best for it.
-- text: the combo to start from. typed: you gave it, so another one may not make you stand still longer or dodge less. extra: how much more some skills have to bring, like those that you do not have yet.
-- stands: the ones you have to stop for, of which a pack is worth one at most. skills you press: not the ones that are always on, that packs() lets go by itself, that go off by themselves, or that are the second half of another skill. A Trap's hit counts as pressing the Trap.
function pressable(kind) local PACK=kind=="pack" local can,seen,stands={},{},{} for _,f in ipairs(ALL) do if not seen[f.name] then local k=G[f.g].displaySkillList[f.a] local t=k and k.skillTypes or {}
  local e=k and k.activeEffect local gd=e and e.srcInstance and e.srcInstance.gemData local half=gd and gd.grantedEffectId and gd.grantedEffectId~=e.grantedEffect.id and not t[SkillType.Trapped] and not t[SkillType.CrossbowSkill] -- of the two halves of a crossbow skill you press the shot. Loading it is part of its speed
  if k and not half and not t[SkillType.CrossbowAmmoSkill] and not (PACK and t[SkillType.AppliesCurse] and not t[SkillType.Mark]) and not AIDS[e.grantedEffect.id] and not t[SkillType.Persistent] and not t[SkillType.HasReservation] and (not t[SkillType.Triggered] or t[SkillType.Trapped]) then seen[f.name]=true can[#can+1]=f.name stands[f.name]=PACK and setcombo(f.name,kind).parts[1].still or nil end end end return can,seen,stands end
-- A rough score of a boss fight takes two paces. That is half the work, and enough to tell which changes deserve a full one.
-- A quick look at packs gives up on each after 10 seconds, since most sets of skills never kill one, and those took most of the time
local PACES,MOST=RULE.pace,PACK.most local function rough(on,hasty) RULE.pace,PACK.most=on and {1.01,1.05} or PACES,hasty and 10 or MOST end
-- C: what it gives back, see its end
function climber(text,kind,typed,extra) local C,PACK,EXTRA={},kind=="pack",extra or {} local base=setcombo(text,kind) C.base=base local function size(s) local n=0 for _,p in ipairs(s.parts) do n=n+(p.dart and 0 or 1) end return n end
  -- a combo is a list of blocks {skill, times}. Skill 0 is half a second of dodging.
  function C.blocks(s) local b={} for _,i in ipairs(s.seq) do local n,k=0,1 if i<0 then k=math.ceil(-i*2) else n=not s.parts[i].dart and s.parts[i].name end if not n then elseif b[#b] and b[#b][1]==n then b[#b][2]=b[#b][2]+k else b[#b+1]={n,k} end end return b end
  local START,DODGE=C.blocks(base),typed and not PACK
  function C.getter() local m={} return function(g,a) local k=g*1e7+a+SHARDS*1e9+TALLY[1]*1e11+TALLY[2]*1e12 if not m[k] then m[k]=ask(g,a) end return m[k] end end
  function C.limits(s) local still,run,most=0,0,0 for _,p in ipairs(s.parts) do if p.still then still=still+p.t end end
    for _=1,2 do for _,i in ipairs(s.seq) do if i>0 and s.parts[i].still then run=run+1 most=math.max(most,math.min(run,#s.seq)) elseif i<0 or not s.parts[i].dart then run=0 end end end if not typed and run>=2*#s.seq then most=99 end return still/s.info.time,most,s.gap/s.info.time end
  function C.rate(s,get) if PACK then if not s.X then packread(s,get) end return (packs(s,get,{})) end return (loopdmg(s,get,{})) end
  CARE=cares() base.B=impbonus({}) C.now=C.rate(base,C.getter()) local now=C.now local STILL,RUN,GAP=1,4,0 if typed and not PACK then STILL,RUN,GAP=C.limits(base) end
  local MANY=math.max(PACK and 3 or 4,size(base)) local WIDE,LONG=math.max(PACK and 4 or 6,#START,math.min(8,#START+2)),PACK and 10 or 24 -- WIDE: how often you may switch to another skill. More than 8 times in one round is too much to remember
  C.many,C.evals,C.memo=MANY,0,{}
  function C.key(set) local t={} for n in pairs(set) do t[#t+1]=n end table.sort(t) return table.concat(t,", ") end
  local limits,rate,key,getter,memo=C.limits,C.rate,C.key,C.getter,C.memo
  -- best order and counts for one set of skills. quick: only score a few obvious orders, these ones included
  function C.climb(set,from,quick,full) local cost=1 for n in pairs(set) do cost=cost-(EXTRA[n] or 0) end local k=key(set) local r=memo[k] if r and not from and (r.full or not full) then return r end r=r or {d=0,o=-1e9,set=set} r.full=r.full or not from and not quick if not quick then memo[k]=r end local ok,s=pcall(setcombo,k,kind) if not ok then return r end s.B=impbonus({}) local get=getter() local at={} local dart for i,p in ipairs(s.parts) do at[p.name]=i dart=p.dart and i or dart end
    local FULL,ROUGH={},{} local try local function test(b,quickly) quickly=quickly and not PACK local TRIED=quickly and ROUGH or FULL local k={} for i,x in ipairs(b) do k[i]=x[1]..x[2] end k=table.concat(k,",") local r=TRIED[k] if not r then rough(quickly,quick) r={try(b)} rough() TRIED[k]=r end return r[1],r[2],r[3],k end -- many changes lead to the same presses
    function try(b) C.evals=C.evals+1 if USES then s.tally=nil end for _,p in ipairs(s.parts) do p.n=0 end s.seq={} s.gap=0 local uses=0
      for _,x in ipairs(b) do if x[1]==0 then s.seq[#s.seq+1]=-x[2]/2 s.gap=s.gap+x[2]/2 else uses=uses+x[2] end for _=1,x[1]==0 and 0 or x[2] do local i=at[x[1]] s.seq[#s.seq+1]=i s.parts[i].n=s.parts[i].n+1 if dart and x[1]:find("Trap$") then s.seq[#s.seq+1]=dart s.parts[dart].n=s.parts[dart].n+1 end end end
      for _,p in ipairs(s.parts) do if p.n==0 then return -1e9 end end if uses>LONG or #b>WIDE then return -1e9 end
      if PACK then local d=rate(s,get) return d*cost-now*(.004*uses+.01*#b+.03*size(s)),d,true end -- a pack is over in seconds: simple wins
      local top,main=-1 for _,p in ipairs(s.parts) do p.main=nil local x=p.n*p.big if x>top then top,main=x,p end end main.main=true -- the same choice setcombo makes, from the same numbers. With newer ones a close race could end the other way, and then the combo did not score the same when typed
      local d=loopdmg(s,get,{}) local still,run,gap=limits(s) local bad=math.max(0,still-STILL-1e-6)+math.max(0,GAP-gap-1e-6)+math.max(0,run-RUN)*.2
      -- every extra press and skill has to earn its place: nobody wants a longer combo for nothing
      return d*cost*(1-5*bad)-now*(.001*uses+.003*#b+.02*size(s))-(bad>0 and now*.02 or 0),d,bad==0 end
    local function tidy(b) local t={} for _,x in ipairs(b) do if x[2]>0 then if t[#t] and t[#t][1]==x[1] then t[#t]={x[1],t[#t][2]+x[2]} else t[#t+1]=x end end end return t end
    local kinds={} for n in pairs(set) do kinds[#kinds+1]=n end table.sort(kinds) local first={} for _,x in ipairs(START) do if x[1]==0 or set[x[1]] then first[#first+1]=x end end for _,n in ipairs(kinds) do local has for _,x in ipairs(first) do has=has or x[1]==n end if not has then table.insert(first,1,{n,1}) end end
    if DODGE then kinds[#kinds+1]=0 end local flat={} for i,n in ipairs(kinds) do flat[i]={n,1} end
    local more={} for i,n in ipairs(kinds) do more[i]={n,2} end local starts={tidy(first),flat,more} if from then local t={} for _,x in ipairs(from) do if x[1]==0 or set[x[1]] then t[#t+1]={x[1],x[2]} end end starts={tidy(t)} end for _,x in ipairs(quick or {}) do starts[#starts+1]=tidy(x) end
    -- every order of the skills, each pressed once and twice, gets a score, and the best ones are the starts. On a boss the combo goes round and round, so there the first one stays first
    if not quick and not from and #flat<6 then starts={starts[1]} local L={} local function order(i) if i>#flat then for n=1,2 do local b={} for j,x in ipairs(flat) do b[j]={x[1],n} end L[#L+1]={(test(b,true)),b} end return end for j=i,#flat do flat[i],flat[j]=flat[j],flat[i] order(i+1) flat[i],flat[j]=flat[j],flat[i] end end
      order(PACK and 1 or 2) for i,x in ipairs(L) do x[3]=i end table.sort(L,function(a,b) if a[1]~=b[1] then return a[1]>b[1] end return a[3]<b[3] end) for i=1,math.min(#L,full and not PACK and 8 or 4) do starts[#starts+1]=L[i][2] end end
    for _,b in ipairs(starts) do local o,d,good=test(b)
      while not quick do local bb,bo,bd,bg=nil,o+1e-6 local L,had={},{} local function see(c) c=tidy(c) local o,_,_,k=test(c,true) if not had[k] then had[k]=true L[#L+1]={o,c,#L} end end
        local function with(f) local c={} for i,x in ipairs(b) do c[i]=x end f(c) see(c) end
        for i,x in ipairs(b) do for _,n in ipairs{-2,-1,1,2} do with(function(c) c[i]={x[1],x[2]+n} end) end
          for j=1,#b do if j~=i then with(function(c) table.remove(c,i) table.insert(c,j,x) end) with(function(c) c[i]={x[1],x[2]-1} c[j]={b[j][1],b[j][2]+1} end) end end end
        for j=1,#b+1 do for _,n in ipairs(kinds) do with(function(c) table.insert(c,j,{n,1}) end) end end
        for i,x in ipairs(b) do for m=1,x[2]-1 do for _,n in ipairs(kinds) do if n~=x[1] then with(function(c) c[i]={x[1],m} table.insert(c,i+1,{n,1}) table.insert(c,i+2,{x[1],x[2]-m}) end) end end end end
        table.sort(L,function(a,b) if a[1]~=b[1] then return a[1]>b[1] end return a[3]<b[3] end) for i=1,math.min(#L,PACK and 1 or 6) do local o,d,g=test(L[i][2]) if o>bo then bb,bo,bd,bg=L[i][2],o,d,g end end
        if not bb then break end b,o,d,good=bb,bo,bd,bg end
      if good and o>r.o then r.o,r.d,r.b=o,d,b end end return r end
  function C.show(b) local t={} for _,x in ipairs(b) do if x[1]==0 then t[#t+1]=string.format("Dodge %gs",x[2]/2) else t[#t+1]=x[1]..(x[2]>1 and " x"..x[2] or "") end end return table.concat(t,", ") end
  C.STILL=STILL return C end
