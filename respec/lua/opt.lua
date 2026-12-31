-- Passive tree search for any build. env: IN build, OUT prefix, POINTS spare points, W damage weight, SKILL, COMBO what you press on a boss, CLEAR what you press on packs, FLOOR, ALSO other combos, see core.lua: a tree is worth what the best one of each kind does with it
-- TAKE: a plan, as the numbers of the passives to take, split by commas, with a minus in front of the ones to refund. It is worked out and written to OUT.
-- SERVE: stay open and answer questions, one a line. search.py asks several of these at the same time. A plan is written like TAKE, and is always the difference with the build in IN.
--   VALUE|plan|share|shares|known|only   what taking or losing each passive does to every number the score looks at, seen from this plan. known: the passives that did something last time. only: just these
--   SET|plan|rows|only              search from this plan with those values. With only, the values of the others stay
--   SEARCH|seed|ms|points|refunds|hold|pair|near   pair: the two combos to do it for, as numbers. near: also that many of the trees that are one small change away.   thousands of trees, scored by adding those values up. The best ones, small changes and big ones, each with that score. With hold the plan itself stays as it is
--   TRY|plan|plan...                the real score of each, if it keeps the rules, the points it needs, and its refunds
--   GLANCE|plan|plan...             the same in half the time: how much a skill gains from Shroud and the like is taken from the plan the values belong to, if none of the passives between the two asks for that
--   LEARN|plan:numbers;...          what TRY said about these trees, to guess better from now on
--   PLAY|numbers|floor               only these combos count from now on, and how much one kind may lose
--   WORTH                           what each passive is worth, seen from the plan of the last SET
--   SWAP|number|combo                another combo in the place of this one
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
local function hole(n) local x=build.itemsTab.sockets[n.id] return n.type=="Socket" and not (x and (x.selItemId or 0)>0) end -- a socket without a jewel is a way through
local function free(n) return not n.ascendancyName and (n.type=="Normal" or n.type=="Notable" or hole(n)) and #n.linked>0 and not n.isMultipleChoiceOption and not n.containJewelSocket end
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
local FAST={requirementsItems=true,requirementsGems=true,skills=true} local fcf,WHO={},1 -- WHO: the mark of the combo that is being worked out, see MARK
local function calc(g,a,ov,skip,fast) pickskill(g,a) if not fast then return CF(ov,false,nil,skip) end
  local k=WHO..":"..g.."/"..a if not fcf[k] then local C=build.calcsTab local was=C.miscCalculator C.miscCalculator={C.calcs.getMiscCalculator(build)} fcf[k]=C:GetMiscCalculator() C.miscCalculator=was end FAST.skipEHP=skip FAST.whole=g==SKILLS[1].g and a==SKILLS[1].a return fcf[k](ov,false,FAST) end -- whole: it also says how many attributes you need
local B,BF -- the starting build, scored in full and in fast mode
-- from: only for a guess, see value(). The numbers of the tree that this one is a small change of (from.had). A calculation that only says how much better a skill is while something holds
-- is taken from there, unless the change has to do with that (from.minds). With from.light the change does nothing for damage, so only the full look at the main skill is needed.
-- TEAM: which kind each combo belongs to, as the number of the first one of that kind. LIVE: the ones that count.
-- MARK: combos that switch the same skills and the same conditions on share their answers. Only conditions that a skill, an item or any passive asks for matter there.
local MINDS={} local function minds(n) if not MINDS[n] then local c={} MINDS[n]=c local function see(m) for _,t in ipairs(m) do if t.var then c[t.var]=true end for _,v in ipairs(t.varList or {}) do c[v]=true end end if type(m.value)=="table" and m.value.mod then see(m.value.mod) end end for _,m in ipairs(n.modList or {}) do see(m) c.freeze=c.freeze or m.name:find("Freeze")~=nil end end return MINDS[n] end -- the conditions its lines ask for
local TEAM,LIVE,MARK,IDS,CAN={},{},{},{} local function sign(i) local s=SKILLS[i] if not s.parts then return i end
  if not CAN then CAN=cares() for _,n in pairs(sp.nodes) do for k in pairs(minds(n)) do CAN[k]=true end end end
  local t={s.kind} for k in pairs(s.on) do if CAN[k] then t[#t+1]=k end end table.sort(t) for _,g in ipairs(G) do for _,x in ipairs(g.gemList) do local f=s.flags[x] or {} t[#t+1]=(f[1] and 1 or 0)+(f[2] and 2 or 0) end end t=table.concat(t," ") if not IDS[t] then IDS[t]=t IDS[#IDS+1]=t IDS[t]=#IDS end return IDS[t] end
local function enlist(i) MARK[i]=sign(i) TEAM[i]=i if LIVE[i]==nil then LIVE[i]=true end for j=1,i-1 do if SKILLS[i].parts and SKILLS[j].kind==SKILLS[i].kind then TEAM[i]=j break end end end for i in ipairs(SKILLS) do enlist(i) end
local function tops(dmg) local t={} for i,d in ipairs(dmg) do if LIVE[i] then local k=TEAM[i] t[k]=math.max(t[k] or 0,d) end end return t end
local TWICE={Shade="Ambushing",Whispers="Empowered",StaleVenom="Stale"}
-- What a skill does while something holds, guessed from what it did before (v) and how the plain skill changed since then (was, now). Every number goes that way, whichever one somebody reads.
local function like(v,now,was) return setmetatable({},{__index=function(_,k) local a,b,c=v[k],now[k],was[k] local t=type(a) if t=="table" and type(b)=="table" and type(c)=="table" then return like(a,b,c) end return t=="number" and type(b)=="number" and type(c)=="number" and c~=0 and a*(b/c) or a end}) end
local function key(g,a,fast) return WHO..":"..g.."/"..a.."/"..SHARDS..tostring(fast) end
local function known(from,g,a,skip,fast,get) if not from or not skip then return end local v=from.had[key(g,a,fast)] if not v then return end if from.light then return v end
  local c=math.floor(a%1e6/1e4) local n=CONDS[c] if not n or n=="Venom" or from.minds[n] or from.minds[TWICE[n]] then return end
  local was=from.had[key(g,a-c*1e4,fast)] if not was then return end local now=get(g,a-c*1e4,true) return {like(v[1],now,was[1]),nil,true} end -- for Venom everything about the Poison is read, so that one is always worked out
local function score(set,fast,from,had) evals=evals+1
  local add,rem,flex,own={},{},0,{}
  for n in pairs(set) do if not ORIG[n] then add[n]=true if n.isAttribute then flex=flex+1 end elseif n.isAttribute then own[n.dn]=(own[n.dn] or 0)+1 end end
  for n in pairs(ORIG) do if not set[n] then rem[n]=true end end
  local ov,r={addNodes=add,removeNodes=rem},{dmg={}} had=had or {} -- had: the boss fight and the pack fight ask for some of the same numbers
  for i,s in ipairs(SKILLS) do if LIVE[i] or i==1 then local fast=fast and not s.slow WHO=MARK[i]
    local function get(g,a,skip) local k=key(g,a,fast) local h=had[k] if not h or h[3] and not skip then h=known(from,g,a,skip,fast,get) if not h then h={calc(g,a,ov,skip,fast)} h[3]=skip end had[k]=h end return h[1],h[2] end
    local d,o=skilldmg(s,get,i>1,ov) r.dmg[i]=LIVE[i] and d or 0 s.near=s.shards
    if i==1 then r.ehp,r.hit=safe(o,s)
      r.need=5*math.max(0,lacks(o,own)-flex) r.miss=0 for _,k in ipairs{"Str","Dex","Int"} do r.miss=r.miss+math.max(0,num(o["Req"..k])-num(o[k])) end -- need: after changing the attribute passives you can spare. miss: as they are
      r.life,r.es,r.mana,r.ms,r.rec,r.spirit,r.manafree=num(o.Life),num(o.EnergyShield),num(o.Mana),num(o.EffectiveMovementSpeedMod),regen(o),num(o.SpiritUnreserved),num(o.ManaUnreserved) r.stun,r.ail=num(o.StunThreshold),num(o.AilmentThreshold) end else r.dmg[i]=0 end end
  -- fast mode can be off by a fixed amount (it may count Spirit from granted skills twice), so measure from its own start
  if fast and BF then for k,v in pairs(r) do if k=="dmg" then for i,d in ipairs(v) do if BF.dmg[i]>0 then v[i]=d*B.dmg[i]/BF.dmg[i] end end
    elseif (k=="ehp" or k=="hit") and BF[k]>0 then r[k]=v*B[k]/BF[k] else r[k]=v+B[k]-BF[k] end end end
  return r end
local BT -- the damage of the best combo of each kind
B=score(ORIG) BT=tops(B.dmg) score(ORIG,true) BF=score(ORIG,true) -- the first fast call builds its state in full, only the second shows the offset
for i,d in ipairs(B.dmg) do if math.abs(BF.dmg[i]-d)>d*.001 then SKILLS[i].slow=true end end BF=nil BF=score(ORIG,true) -- fast mode cannot do some triggered skills
local function ln(a,b) return math.log(math.max(a,1)/math.max(b,1)) end
local function parts(r) local d=0 for k,x in ipairs(tops(r.dmg)) do d=d+SKILLS[k].w*ln(x,BT[k]) end return d,.5*ln(r.ehp,B.ehp)+.5*ln(r.hit,B.hit) end
-- The numbers next to damage and defence, and how low each may go: LOW[i] is the floor, LOW[-i] what a miss is measured against.
local ADDS={"need","mana","ms","rec","spirit","manafree","stun","ail"}
local SPARE=spare() -- the numbers are for the weapon set of the first skill, and that is not always the one that is short of Spirit
local LOW={-B.need,B.mana*.9,B.ms-.001,B.rec-math.abs(B.rec)*.1,B.spirit-math.max(0,SPARE),math.min(B.manafree,B.manafree*.85),B.stun*.9,B.ail*.9,[-1]=50,[-5]=50,[-6]=B.mana}
-- Floors: things the score ignores must not quietly get worse. FLOOR is how much one of the two combos may lose.
-- LEAN: how many times more damage counts than life. The more it does, the more life may go, and the more it costs to go lower still. Else the best tree is one that is not allowed.
local LEAN=math.max(1,math.min(4,W/math.max(1-W,.01))) local LIFE,STEEP=.03*LEAN,3*LEAN
local FLOOR=E("FLOOR",.03) local function short(r) local d,s=parts(r) local t=0 if #SKILLS>1 and SKILLS[1].parts then for k,x in ipairs(tops(r.dmg)) do x=ln(x,BT[k]) if x<-FLOOR then t=t-FLOOR-x end end end local function need(v,floor,scale) if v<floor-1e-9 then t=t+(floor-v)/math.max(math.abs(scale or floor),1) end end
  if d<-.03 then t=t-.03-d end if s<-LIFE then t=t-LIFE-s end for i,k in ipairs(ADDS) do need(k=="need" and -r.need or r[k],LOW[i],LOW[-i]) end return t end
local function legal(r) return short(r)==0 end
local function val0(r) local d,s=parts(r) return W*d+(1-W)*s end
local function obj(r) return val0(r)-STEEP*short(r) end -- the search may pass through a plan that breaks a floor, but never keeps one
local function unread(n) for _,l in ipairs(n.sd or {}) do local c,m,e=counted(l) if c==nil then m,e=modLib.parseMod(l) c=m and not e end if not c then return true end end end
local function extra(n) return (n.extra or n.unknown) and (not SKILLS[1].parts or unread(n)) end -- text Path of Building could not read
-- it sometimes drops a line without saying so: such a node is worth more than its score, so never refund it
local dropped=unread
assert(N0>=size(all)*.5,"could not find where this tree starts")
local val,why,TAKE={},{},os.getenv("TAKE") local OUT=os.getenv("OUT")
local function refunds(s) local c=0 for n in pairs(ORIG) do if not s[n] then c=c+1 end end return c end
local PAY=E("PAY",.004) -- what a refund has to bring: about 1% more damage in one of the two fights. With nearly nothing here a plan refunded 8 passives for 1% in total
local BRIDGE=conn(ORIG) and E("BRIDGE",.05) or 0 -- the game refunds nothing that other passives hang on. So a plan where something new has to be taken before the last refund costs this much, and all refunds can come first
local function split(s) local t={} for n in pairs(ORIG) do t[n]=s[n] end return not conn(t) end
-- TOLD: what the last plans said and you did, "5" for a passive you took and "-5" for one you refunded. Another tree that is about as good is not worth going back on that, so it costs three refunds
local TOLD={} for sign,id in (os.getenv("TOLD") or ""):gmatch("(%-?)(%d+)") do local n=sp.nodes[tonumber(id)] if n and (ORIG[n]~=nil)==(sign=="") then TOLD[n]=sign=="" end end
local function undone(s) local c=0 for n,has in pairs(TOLD) do if (s[n]~=nil)~=has then c=c+2 end end return c end
local function pay(s) return PAY*(refunds(s)+undone(s))+(BRIDGE>0 and split(s) and BRIDGE or 0) end
local function plan(s) local k={} for n in pairs(s) do if not ORIG[n] then k[#k+1]=n.id end end for n in pairs(ORIG) do if not s[n] then k[#k+1]=-n.id end end table.sort(k) return table.concat(k,",") end
local function parse(t) local s=copy(ORIG) for sign,id in t:gmatch("(%-?)(%d+)") do local n=sp.nodes[tonumber(id)] if n then s[n]=sign=="" or nil end end return s end
-- a passive with a line that nobody reads may be taken for its other lines, but not if that line sounds like a price you pay
local function price(n) for _,l in ipairs(n.sd or {}) do local x=l:lower() if (x:find("^lose ") or x:find("reflected back") or x:find("applied to you") or x:find("slower") or x:find("less effect")) and unread({sd={l}}) then return true end end end
local OK={} local function ok(n) if OK[n]==nil then OK[n]=free(n) and not price(n) and (n.allocMode or 0)==0 and not n.isOnlyWeaponSet end return OK[n] end
local REACH=10 -- how many points away a passive may be. With 7, a passive 8 points away that was worth 42% more damage was missed. ponytail: anything further is found once the plan has grown towards it
-- how far every passive is from this tree
local function bfs(set,maxd) local d,q,h={},{},1 for _,n in ipairs(ROOTS) do d[n]=0 q[#q+1]=n end for n in pairs(set) do if (n.allocMode or 0)==0 then d[n]=0 q[#q+1]=n end end
  while h<=#q do local n=q[h] h=h+1 if d[n]<maxd then for _,m in ipairs(n.linked) do if d[m]==nil and not set[m] and ok(m) then d[m]=d[n]+1 q[#q+1]=m end end end end return d end
local function sorted(t) local l={} for n in pairs(t) do l[#l+1]=n end table.sort(l,function(a,b) return a.id<b.id end) return l end
-- Every number the score looks at, in a form where the effects of passives add up well: damage and defence as logarithms, the rest as it is.
local ND=#SKILLS+2
local function flat(r) local t={} for i,d in ipairs(r.dmg) do t[i]=math.log(math.max(d,1e-9)) end t[ND-1],t[ND]=math.log(math.max(r.ehp,1)),math.log(math.max(r.hit,1)) for i,k in ipairs(ADDS) do t[ND+i]=r[k] end return t end
local PSEUDO={dmg={}} local function unflat(t) local r=PSEUDO for i=1,ND-2 do r.dmg[i]=math.exp(t[i]) end r.ehp,r.hit=math.exp(t[ND-1]),math.exp(t[ND]) for i,k in ipairs(ADDS) do r[k]=t[ND+i] end r.need=math.max(0,r.need) return r end
-- Passives with the same text do the same, so each text is worked out once. ponytail: a jewel that changes passives around it breaks that
local function text(n,sign) return sign..(n.isAttribute and "attribute" or table.concat(n.sd or {},"/")) end
local function texts(l) if not l or l=="" then return end local t={} for sign,id in l:gmatch("(%-?)(%d+)") do local n=sp.nodes[tonumber(id)] if n then local k=text(n,"") t[k]=sign=="" or t[k] or "safe" end end return t end -- a list of numbers
local function near(x) local t={} for _,n in ipairs(sorted(x)) do t[#t+1]={n,"-"} end local far=bfs(x,REACH) for _,n in ipairs(sorted(far)) do if far[n]>0 and #(n.sd or {})>0 then t[#t+1]={n,"+"} end end return t end
-- Most passives do nothing for a build: minions, bows, warcries. known: the ones that did something last time. All others are tried twelve at once, and one by one only if that moves a number. With a minus in known it only did something for your defences. skip: what already has a value for this plan.
local function moods(l) local c={} for _,n in ipairs(l) do for k in pairs(minds(n)) do c[k]=true end end return c end
-- A passive that already has a value, from the last plan or the last round, is only looked at again if it does something else now. Up to eight small ones are tried at once, and if together they do about what they did before, each keeps its value.
local X,XF,D,LAST,HX -- the plan the values belong to, its numbers, the values, and what the calculator said about that plan
local function value(x,share,shares,known,only,skip) local seen,out,s,jobs,open,HAD={},{},copy(x),{},{},{} local b=flat(score(x,true,nil,HAD))
  for _,e in ipairs(near(x)) do local k=text(e[1],e[2]) if not seen[k] and (not only or only[text(e[1],"")]) and not (skip and skip[text(e[1],"")]) then seen[k]=true local d=D and D[k] if d then local size,most=math.abs(d[ND-1])+math.abs(d[ND]),{} for i=1,ND-2 do if LIVE[i] then local k=TEAM[i] most[k]=math.max(most[k] or 0,math.abs(d[i])) end end for _,v in pairs(most) do size=size+v end local g=open.old if not g or #g==8 or g.size+size>.15 then g={size=0,old=true} open.old=g jobs[#jobs+1]=g end g[#g+1]=e g.size=g.size+size else local kind=not known or known[text(e[1],"")] or "none" if kind==true then jobs[#jobs+1]={e} else local g=open[kind] if not g or #g==12 then g={} open[kind]=g jobs[#jobs+1]=g end g[#g+1]=e end end end end
  local function with(g,light) local l={} for i,e in ipairs(g) do s[e[1]]=e[2]=="+" or nil l[i]=e[1] end local c=moods(l) local f=flat(score(s,true,{had=HAD,minds=c,light=light and not c.freeze})) local any,safe=nil,true for _,e in ipairs(g) do s[e[1]]=x[e[1]] end for i=1,#f do f[i]=f[i]-b[i] if math.abs(f[i])>1e-7 then any=true safe=safe and i>ND-2 end end return any and f,safe,f end
  local function same(g,f) for i=1,#f do local sum,all=0,LIVE[i]==false and 1e9 or 0 for _,e in ipairs(g) do local v=D[text(e[1],e[2])][i] sum=sum+v all=all+math.abs(v) end if math.abs(f[i]-sum)>.25*all+(i<=ND and .004 or .02*LOW[ND-i]) then return false end end return true end
  for i,g in ipairs(jobs) do if i%shares==share then local any,safe=true,false local f if g.old or #g>1 then any,safe,f=with(g) end if g.old and same(g,f) then for _,e in ipairs(g) do out[#out+1]=e[2]..e[1].id..":"..table.concat(D[text(e[1],e[2])],",") end any=nil elseif g.old then any=true end for _,e in ipairs(any and g or {}) do local f=with({e},safe) if f then for i=1,#f do f[i]=string.format("%.7g",f[i]) end out[#out+1]=e[2]..e[1].id..":"..table.concat(f,",") end end end end return out end
local function set(x,rows,only) X=x if only then for k in pairs(only) do D["+"..k],D["-"..k]=nil,nil end else D={} end HX={} XF=flat(score(x,true,nil,HX)) for sign,id,v in rows:gmatch("([+-])(%d+):([^;]+)") do local t={} for d in v:gmatch("[^,]+") do t[#t+1]=tonumber(d) end local n=sp.nodes[tonumber(id)] if n and #t==#XF then D[text(n,sign)]=t end end
  local function with(d) local t={} for i=1,#XF do t[i]=XF[i]+d[i] end return unflat(t) end local r=unflat(XF) local v0,o0=val0(r),obj(r) val={}
  local first=not LAST LAST=true
  for _,e in ipairs(near(x)) do local n,sign=e[1],e[2] local d=D[text(n,sign)] local v,o=0,0 if d then local r=with(d) v,o=val0(r)-v0,obj(r)-o0 end
    if sign=="-" and first then local k=not free(n) and "fixed" or (n.allocMode or 0)~=0 and "weapon set" or (extra(n) or dropped(n)) and "unreadable" or (os.getenv("FREE")==nil and not n.isAttribute and -v<5e-4) and "no effect seen" or nil if k then LOCK[n]=true why[n]=k end end
    val[n]=math.max(0,sign=="-" and -o or o) end end -- losing a passive that breaks a floor costs more than its damage and defence
local BUDGET,R,BASE=0,0,ORIG
-- From here to search() everything is a number in a plain list, not one of Path of Building's tables. That makes a try about a hundred times as fast, like in a chess program.
local ffi=require("ffi") local NODES,IX,ADJ,NEED,RT,NN={},{},{},{},{},0
for _,n in pairs(sp.nodes) do if ISROOT[n] or ORIG[n] or ok(n) then NODES[#NODES+1]=n end end table.sort(NODES,function(a,b) return a.id<b.id end) for i,n in ipairs(NODES) do IX[n]=i if ISROOT[n] then RT[#RT+1]=i end end NN=#NODES
for i,n in ipairs(NODES) do local a,k={},{} for _,m in ipairs(n.linked) do if IX[m] and not ISROOT[m] and ((n.allocMode or 0)==0 or n.allocMode==m.allocMode) then a[#a+1]=IX[m] end end ADJ[i]=a
  for _,id in ipairs(n.unlockConstraint and n.unlockConstraint.nodes or {}) do local x=sp.nodes[id] if x and not (x.ascendancyName and x.alloc) and (all[x] or not all[n]) then k[#k+1]=IX[x] or 0 end end NEED[i]=#k>0 and k or false end
local function ints() return ffi.new("int32_t[?]",NN+2) end local function nums() return ffi.new("double[?]",NN+2) end local function flags() return ffi.new("uint8_t[?]",NN+2) end
local NUM=ND+#ADDS local ORD,PAR,SEEN,DIST,PREV,Q,SZ,SB,SF,KEEP=ints(),ints(),ints(),ints(),ints(),ints(),ints(),ints(),ints(),ints() local SV,GAIN,H,TRUE=nums(),nums(),nums(),nums() local INX,INB,FIX=flags(),flags(),flags()
local C,ZERO,SUM,stamp,NX,NB=ffi.new("double[?]",(NN+2)*NUM),ffi.new("double[?]",NUM),ffi.new("double[?]",NUM),0,0,0 local rand,max,min=math.random,math.max,math.min
-- the same as obj(unflat(t)), without making tables
local SW,LB,PAIR={},{},{} local function base() for i,x in ipairs(SKILLS) do SW[i],LB[i]=x.w,math.log(max(BT[TEAM[i]],1)) end end base() for i in ipairs(SKILLS) do if TEAM[i]==i then PAIR[i]=i end end LB[ND-1],LB[ND]=math.log(max(B.ehp,1)),math.log(max(B.hit,1)) local TWO=#SKILLS>1 and SKILLS[1].parts and true or false for i=1,#ADDS do LOW[-i]=max(math.abs(LOW[-i] or LOW[i]),1) end
local function worth(t) local d,miss=0,0 for k=1,#PAIR do local i=PAIR[k] local x=max(t[i-1],0)-LB[i] d=d+SW[i]*x if TWO and x<-FLOOR then miss=miss-FLOOR-x end end
  local s=.5*(max(t[ND-2],0)-LB[ND-1])+.5*(max(t[ND-1],0)-LB[ND]) if d<-.03 then miss=miss-.03-d end if s<-LIFE then miss=miss-LIFE-s end
  for i=1,#ADDS do local v=t[ND+i-1] if i==1 then v=-max(0,v) end if v<LOW[i]-1e-9 then miss=miss+(LOW[i]-v)/LOW[-i] end end return W*d+(1-W)*s-STEEP*miss end
-- Walks through tree s from the start: ORD is the order, PAR where each came from. The order is a bit different each time. Returns how many passives it reaches.
local function walk(s) stamp=stamp+1 local q,h=0,0 for i=1,#RT do local r=RT[i] SEEN[r]=stamp PAR[r]=0 ORD[q]=r q=q+1 end
  while h<q do local i=ORD[h] h=h+1 local a=ADJ[i] local k=#a local o=k>1 and rand(k) or 0 for x=1,k do local j=a[(x+o)%k+1] if s[j]==1 and SEEN[j]~=stamp then SEEN[j]=stamp PAR[j]=i ORD[q]=j q=q+1 end end end return q-#RT end
-- Does what is left of your tree hold together by itself, before anything new is taken? n: how many passives that are
local function whole(s,n) stamp=stamp+1 local q,h=0,0 for i=1,#RT do SEEN[RT[i]]=stamp Q[q]=RT[i] q=q+1 end while h<q do local a=ADJ[Q[h]] h=h+1 for x=1,#a do local j=a[x] if s[j]==1 and INB[j]==1 and SEEN[j]~=stamp then SEEN[j]=stamp Q[q]=j q=q+1 end end end return q-#RT==n end
local ODD,LIKE,COST={},{},{} -- passives that cost something extra when they are not like this. For the next levels those are the ones that the plan refunds: to take one back costs as much as a refund did, or half of a plan would come back later for next to nothing
-- What a tree of c passives is worth: for real, and with the shaken values. Then how many passives it changes. Nothing if it does not hold together.
local function guess(s,c) if walk(s)~=c then return end for k=0,NUM-1 do SUM[k]=ZERO[k] end local shook,inx,inb=0,0,0
  for x=#RT,c+#RT-1 do local i=ORD[x] local at=i*NUM for k=0,NUM-1 do SUM[k]=SUM[k]+C[at+k] end shook=shook+H[i]-TRUE[i] inx=inx+INX[i] inb=inb+INB[i] local d=NEED[i] if d then for y=1,#d do if s[d[y]]~=1 then return end end end end
  local o=worth(SUM)-(BASE==ORIG and PAY*(NB-inb)+(BRIDGE>0 and inb<NB and not whole(s,inb) and BRIDGE or 0) or 0) for y=1,#ODD do if s[ODD[y]]~=LIKE[y] then o=o-COST[y] end end return o,o+shook,c-inx+NX-inx end
-- Takes branches off until the tree fits: those that lose the least for every point that has to go. KEEP: what was only just added.
local function trim(s,c,keep) local r0=#RT local have=0 for i=1,NN do if s[i]==1 then have=have+INB[i] end end
  while c>BUDGET do if walk(s)~=c then return end for x=0,c+r0-1 do local i=ORD[x] SZ[i],SV[i],SB[i],SF[i]=1,H[i],INB[i],(FIX[i]==1 or KEEP[i]==keep) and 1 or 0 end
    for x=c+r0-1,r0,-1 do local i=ORD[x] local p=PAR[i] SZ[p],SV[p],SB[p]=SZ[p]+SZ[i],SV[p]+SV[i],SB[p]+SB[i] if SF[i]==1 then SF[p]=1 end end
    local bi,bv for x=r0,c+r0-1 do local i=ORD[x] if SF[i]==0 and NB-have+SB[i]<=R then local v=(SV[i]+1e-5)/min(SZ[i],c-BUDGET)*(.8+.4*rand()) if not bv or v<bv then bi,bv=i,v end end end
    if not bi then return end SF[bi]=9 s[bi]=0 local n=1 for x=r0,c+r0-1 do local i=ORD[x] if SF[PAR[i]]==9 and i~=bi then SF[i]=9 s[i]=0 n=n+1 end end c=c-n have=have-SB[bi] end return c end
-- How far every passive is from the part of the tree that walk() just reached, and the best of the shortest ways. to: stops at the first passive of the tree that is still cut off.
local function ways(s,from,to) stamp=stamp+1 local q=0 for x=0,from+#RT-1 do local i=ORD[x] SEEN[i]=stamp DIST[i]=0 GAIN[i]=0 Q[q]=i q=q+1 end local h=0
  while h<q do local i=Q[h] h=h+1 local d=DIST[i]+1 if to and d>1 and s[i]==1 then return i end if d<=REACH then local a,g=ADJ[i],GAIN[i] for x=1,#a do local j=a[x] if SEEN[j]~=stamp then if to or s[j]==0 then local ready=true if NEED[j] and s[j]==0 then for _,y in ipairs(NEED[j]) do if s[y]~=1 then ready=false end end end
      if ready then SEEN[j]=stamp DIST[j]=d PREV[j]=i GAIN[j]=g+H[j]*(.7+.6*rand()) Q[q]=j q=q+1 end end elseif DIST[j]==d then local v=g+H[j]*(.7+.6*rand()) if v>GAIN[j] then GAIN[j]=v PREV[j]=i end end end end end return not to and q or nil end
-- joins a tree in pieces up again, along the shortest ways
local function join(s) for _=1,60 do local c=0 for i=1,NN do c=c+s[i] end local n=walk(s) if n==c then return c end local m=ways(s,n,true) if not m then return end m=PREV[m] while s[m]==0 and DIST[m]>0 do s[m]=1 m=PREV[m] end end end
local function dup(s) local t=flags() ffi.copy(t,s,NN+2) return t end
-- keeps taking the best of the most promising ways until none helps. kick: first take one even if it makes the tree worse
local kept=0 local function fill(s,c,late,kick) local o,v,d=guess(s,c) if not o then return end local miss=0
  while miss<2 and os.clock()<late do walk(s) local q=ways(s,c) local top,tv,n={},{},0
    for x=c+#RT,q-1 do local i=Q[x] local g=GAIN[i] if g>0 then local w=g/DIST[i]*(.6+.8*rand()) if n<8 or w>tv[n] then local y=min(n+1,8) n=y while y>1 and tv[y-1]<w do top[y],tv[y]=top[y-1],tv[y-1] y=y-1 end top[y],tv[y]=i,w end end end
    for _=1,n>0 and 5 or 0 do local i=Q[rand(c+#RT,q-1)] if GAIN[i]>0 then n=n+1 top[n]=i end end -- some passives only pay off together
    if kick and n>0 then top[1]=top[rand(n)] n=1 end
    local routes={} for x=1,n do local r,m={},top[x] while DIST[m]>0 do r[#r+1]=m m=PREV[m] end routes[x]=r end
    local bt,bc,bo,bv,bd for x=1,n do local t,r=dup(s),routes[x] kept=kept+1 for y=1,#r do t[r[y]]=1 KEEP[r[y]]=kept end local k=trim(t,c+#r,kept) if k then local a,b,e=guess(t,k) if a and (not bv or b>bv) then bt,bc,bo,bv,bd=t,k,a,b,e end end end
    if bt and (kick or bv>v+1e-6) then s,c,o,v,d,miss=bt,bc,bo,bv,bd,0 else miss=miss+1 end kick=false end
  return s,c,o,d end
-- Effects do not always add up: packs die in 3 hits or in 4. So every real score so far corrects the values of the passives that tree changed, the ones close to X the most.
local OBS={} local function learn() local L={} for _,b in ipairs(OBS) do local e,t={},{} for k=0,ND-1 do e[k]=b.f[k+1]-ZERO[k] end for i=1,NN do if b.s[i]==1 then for k=0,ND-1 do e[k]=e[k]-C[i*NUM+k] end end if b.s[i]~=INX[i] then t[#t+1]=i end end if #t>0 and #t<=30 then L[#L+1]={s=b.s,e=e,t=t} end end
  local fix={} for k=0,ND-1 do for _=1,25 do for _,b in ipairs(L) do local t,e=b.t,b.e[k] for x=1,#t do local f=fix[t[x]] if f then e=e-(b.s[t[x]]==1 and f[k] or -f[k]) end end e=.5*e/(#t+3) for x=1,#t do local i=t[x] local f=fix[i] if not f then f={} for y=0,ND-1 do f[y]=0 end fix[i]=f end f[k]=f[k]+(b.s[i]==1 and e or -e) end end end end
  for i,f in pairs(fix) do local v=0 for k=0,ND-1 do C[i*NUM+k]=C[i*NUM+k]+f[k] if INX[i]==1 then ZERO[k]=ZERO[k]-f[k] end v=v+f[k]*(k>=ND-2 and (1-W)*.5 or PAIR[TEAM[k+1]]==k+1 and W*SW[k+1] or 0) end TRUE[i]=max(0,TRUE[i]+v) H[i]=TRUE[i] end end
-- Many tries from everywhere, after Pajor, Uchoa and Werneck, "A robust and scalable algorithm for the Steiner problem in graphs": change the last tree a bit, grow one from nothing with shaken values that calm down, or merge two good ones.
local MANY=40
-- Every small change of a tree: the way to one more passive, at most 4 long, for any 3 passives or fewer that can go. The sum of what passives do is wrong when two do the same job, like both giving enough mana,
-- or when a bit more speed changes nothing until there is enough of it. So the best of these get a real score even when the tree itself looks better. Changes with the same sum are the same kind, and one of them is enough.
local function moves(x0,most) local late=os.clock()+.5 local c=walk(x0) local v0,free,lost,L,seen=guess(x0,c),BUDGET-c,NB,{},{} if not v0 then return L end local off={[0]={{}}}
  for i=1,NN do if x0[i]==1 then lost=lost-INB[i] end end
  for k=1,3 do off[k]={} for _,r in ipairs(off[k-1]) do local s=dup(x0) for _,i in ipairs(r) do s[i]=0 end
    for i=1,NN do if s[i]==1 and FIX[i]==0 and not ISROOT[NODES[i]] and #ADJ[i]>0 then local t={i,unpack(r)} table.sort(t) local id=table.concat(t,",") if not seen[id] then seen[id]=true s[i]=0 if walk(s)==c-k then off[k][#off[k]+1]=t end s[i]=1 end end end if os.clock()>late then break end end end
  walk(x0) local W={{},{},{},{}} for x=c+#RT,ways(x0,c)-1 do local r,m={},Q[x] while DIST[m]>0 do r[#r+1]=m m=PREV[m] end if W[#r] then table.insert(W[#r],r) end end late=late+.5
  for n=1,4 do for _,r in ipairs(W[n]) do if os.clock()>late then break end for _,o in ipairs(off[max(0,n-free)] or {}) do local s,l=dup(x0),lost for _,i in ipairs(o) do s[i]=0 l=l+INB[i] end for _,i in ipairs(r) do s[i]=1 l=l-INB[i] end
    if l<=R then local v=guess(s,c+n-#o) local id=v and string.format("%.9f",v) if v and v>v0-.05 and not seen[id] then seen[id]=true L[#L+1]={v,s} end end end end end
  table.sort(L,function(a,b) return a[1]>b[1] end) for i=#L,most+1,-1 do L[i]=nil end return L end
local function search(seed,ms,hold,pair,near) math.randomseed(seed) if pair then PAIR={} for i in pair:gmatch("%d+") do PAIR[#PAIR+1]=tonumber(i) end end BASE=hold and X or ORIG local late,rounds=os.clock()+ms/1000,0
  ffi.fill(C,ffi.sizeof(C)) for k=0,NUM-1 do ZERO[k]=XF[k+1] end NX,NB=0,0 local x0,w0=flags(),worth(ZERO) ODD,LIKE,COST={},{},{} local function odd(i,like,cost) ODD[#ODD+1],LIKE[#LIKE+1],COST[#COST+1]=i,like,cost end
  for i,n in ipairs(NODES) do local inx,d=X[n],nil INX[i]=inx and 1 or 0 INB[i]=BASE[n] and 1 or 0 FIX[i]=(LOCK[n] or R==0 and BASE[n]) and 1 or 0 x0[i]=INX[i] if hold and ORIG[n] and not X[n] then odd(i,0,PAY) end if TOLD[n]~=nil then odd(i,TOLD[n] and 1 or 0,2*PAY) end NX=NX+INX[i] NB=NB+INB[i] TRUE[i]=0
    d=D[text(n,inx and "-" or "+")] if d and not ISROOT[n] then for k=1,NUM do SUM[k-1]=XF[k]+d[k] end TRUE[i]=max(0,(worth(SUM)-w0)*(inx and -1 or 1)) for k=1,NUM do if inx then ZERO[k-1]=ZERO[k-1]+d[k] C[i*NUM+k-1]=-d[k] else C[i*NUM+k-1]=d[k] end end end H[i]=TRUE[i] end
  local w=near and moves(x0,near) or {} learn() local pool,by={},{} local best,bo -- by: the best tree for every number of changes, because a small change is guessed better than a big one
  local function keep(s,c,o,d) if not s then return end if not bo or o>bo+1e-9 then best,bo=s,o end local k=d<=4 and d or math.floor(math.log(d)*3+.5) if d>0 and (not by[k] or o>by[k][1]) then by[k]={o,s} end
    for i=1,#pool do if math.abs(pool[i][1]-o)<1e-9 then return end end if #pool<MANY then pool[#pool+1]={o,s,c} else local w=1 for i=2,MANY do if pool[i][1]<pool[w][1] then w=i end end if o>pool[w][1] then pool[w]={o,s,c} end end end
  local s,c,o,d=fill(x0,NX,late) if not s then s,c=x0,NX o,_,d=guess(s,c) end assert(o,"the tree does not hold together") keep(s,c,o,d) local cs,cc,co=s,c,o
  while os.clock()<late do rounds=rounds+1 local dice,t,n=rand(),nil,nil
    if dice<.12 and not hold then t=flags() for i=1,NN do t[i]=FIX[i] end local q=.5+1.5*rand() for i=1,NN do local u=rand() H[i]=TRUE[i]*(u<.005 and 4 or 1+q*(u-.5)) end n=join(t) if n and n<=BUDGET and NB<=R then
        for _=1,3 do t,n=fill(t,n,late) if not t then break end for i=1,NN do H[i]=.5*(H[i]+TRUE[i]) end end else t=nil end for i=1,NN do H[i]=TRUE[i] end
    elseif dice<.35 and #pool>1 then local a,b=pool[rand(#pool)],pool[rand(#pool)] t,n=dup(a[2]),0 for i=1,NN do if b[2][i]==1 then t[i]=1 end n=n+t[i] end n=trim(t,n,-1)
    else t=dup(cs) local got={} for x=1,NN do if t[x]==1 and FIX[x]==0 then got[#got+1]=x end end -- cut one to a few pieces out, and join what is left up again
      for _=1,#got>0 and rand(4) or 0 do local i=got[rand(#got)] for _=1,rand(5) do if t[i]==1 and FIX[i]==0 then t[i]=0 end local a=ADJ[i] if #a==0 then break end i=a[rand(#a)] end end n=join(t) if n and n>BUDGET then n=trim(t,n,-1) end end
    if t and n then local lost=NB for i=1,NN do if t[i]==1 then lost=lost-INB[i] end end if lost<=R then local s,c,o,d=fill(t,n,late,rand()<.3) if s then keep(s,c,o,d) if o>co or rand()<math.exp((o-co)/.004) then cs,cc,co=s,c,o end end end end
    if rand()<.05 then cs,co=best,bo cc=0 for i=1,NN do cc=cc+best[i] end end end
  local function said(s,o) local t={} for i,n in ipairs(NODES) do if s[i]==1 and not ISROOT[n] then t[n]=true end end return plan(t)..string.format(":%.7g",o) end
  local t={said(best,bo)} for _,x in pairs(by) do t[#t+1]=said(x[2],x[1]) end for _,x in ipairs(pool) do t[#t+1]=said(x[2],x[1]) end for i,x in ipairs(w) do w[i]=said(x[2],x[1]) end return t,bo,rounds,w end
local best=copy(ORIG) local bs=0
if os.getenv("SERVE") then local function say(...) io.stdout:write("\nSRV|",table.concat({...},"|"),"\n") io.stdout:flush() end say("READY",N0,#SKILLS,PAY)
  while true do local l=io.read("*l") if not l then os.exit(0) elseif l=="QUIT" then return end local c={} for x in (l.."|"):gmatch("(.-)|") do c[#c+1]=x end
    if c[1]=="VALUE" then say("VAL",table.concat(value(parse(c[2]),tonumber(c[3]),tonumber(c[4]),texts(c[5]),texts(c[6]),texts(c[7])),";"),evals)
    elseif c[1]=="SET" then set(parse(c[2]),c[3],texts(c[4])) say("SET")
    elseif c[1]=="SEARCH" then BUDGET,R=N0+tonumber(c[4]),c[6]=="1" and 0 or tonumber(c[5]) local t,o,n,w=search(tonumber(c[2]),tonumber(c[3]),c[6]=="1",c[7],tonumber(c[8])) say("PLANS",table.concat(t,";"),o,n,table.concat(w,";"))
    elseif c[1]=="TRY" or c[1]=="GLANCE" then local t={} for i=2,#c do local s=parse(c[i]) local l=c[1]=="GLANCE" and HX and {} if l then for n in pairs(s) do if not X[n] then l[#l+1]=n end end for n in pairs(X) do if not s[n] then l[#l+1]=n end end end local r=score(s,true,l and {had=HX,minds=moods(l)}) t[#t+1]=string.format("%.9g,%d,%d,%d",obj(r)-pay(s),conn(s) and legal(r) and 1 or 0,size(s)-N0,refunds(s)) local f=flat(r) for k=1,ND do t[#t]=t[#t]..string.format(",%.7g",f[k]) end end say("TRIED",table.concat(t,";"))
    elseif c[1]=="PLAY" then for i in ipairs(SKILLS) do LIVE[i]=false end for i in c[2]:gmatch("%d+") do LIVE[tonumber(i)]=true end FLOOR=tonumber(c[3]) BT=tops(B.dmg) base() say("PLAY")
    elseif c[1]=="KEEP" then for i in c[2]:gmatch("%d+") do local n=sp.nodes[tonumber(i)] LOCK[n]=true why[n]="wanted again soon" end say("KEEP")
    elseif c[1]=="WORTH" then local t={} for n,v in pairs(val) do if v>0 then t[#t+1]=n.id..":"..string.format("%.4g",v) end end say("WORTH",table.concat(t,";"))
    elseif c[1]=="SWAP" then local i=tonumber(c[2]) local s=setcombo(c[3],SKILLS[i].kind) s.w=SKILLS[i].w SKILLS[i],SET[i],LIVE[i]=s,s,true enlist(i) B.dmg[i],BF.dmg[i]=score(ORIG).dmg[i],0 score(ORIG,true) BF.dmg[i]=score(ORIG,true).dmg[i]
      if math.abs(BF.dmg[i]-B.dmg[i])>B.dmg[i]*.001 then s.slow=true BF.dmg[i]=B.dmg[i] end BT=tops(B.dmg) base() say("SWAP")
    elseif c[1]=="LEARN" then for x,f in c[2]:gmatch("([^:;]*):([^;]+)") do local b={s=flags(),f={}} for v in f:gmatch("[^,]+") do b.f[#b.f+1]=tonumber(v) end for n in pairs(parse(x)) do if IX[n] then b.s[IX[n]]=1 end end OBS[#OBS+1]=b end say("LEARN")
    elseif c[1]=="DONE" then best=parse(c[2]) OUT=c[3] break end end end
if TAKE then best=parse(TAKE) end assert(conn(best),"that plan does not hold together") bs=obj(score(best))-pay(best)
-- drop swaps that do not earn their refund: try undoing each added leaf for a refunded node
local r=score(best) local take,ref={},{}
for n in pairs(best) do if not ORIG[n] then take[#take+1]=n end end for n in pairs(ORIG) do if not best[n] then ref[#ref+1]=n end end
-- With nothing to refund the plan can be taken in any order, so head for what gives the most for each point, with the passives on the way to it included.
local TURN,TO={},{} if os.getenv("TURN") and #ref==0 and #take>1 then local cur,at,k=copy(ORIG),0,0 while k<#take do local bv,bs,bp local HAD={} score(cur,true,nil,HAD)
    for _,n in ipairs(take) do if not cur[n] then local from,q,h,hit={[n]=n},{n},1,nil -- the shortest way back to the tree so far
      while q[h] and not hit do for _,m in ipairs(q[h].linked) do if cur[m] or ISROOT[m] then hit=q[h] break elseif best[m] and not from[m] then from[m]=q[h] q[#q+1]=m end end h=h+1 end
      if hit then local path,s={hit},copy(cur) while path[#path]~=n do path[#path+1]=from[path[#path]] end for _,x in ipairs(path) do s[x]=true end
        if conn(s) then local v=val0(score(s,true,{had=HAD,minds=moods(path)})) local per=(v-at)/#path-1e-5*#path if not bv or per>bv then bv,bs,bp=per,{s,v},path end end end end end
    if not bp then TURN={} break end for _,x in ipairs(bp) do k=k+1 TURN[x]=k if x~=bp[#bp] then TO[x]=bp[#bp].dn end end cur,at=bs[1],bs[2] end end
-- apply for real, choosing attributes for +5 nodes, then rescore from the changed build itself
local function real() out() CF=build.calcsTab:GetMiscCalculator() local keep=ORIG ORIG=best local q=score(best) ORIG=keep return q end
for _,n in ipairs(ref) do n.alloc=false sp.allocNodes[n.id]=nil end
local flex={} for _,n in ipairs(take) do n.alloc=true n.allocMode=0 sp.allocNodes[n.id]=n if n.isAttribute then flex[#flex+1]=n.id end end
-- Intelligence is for what asks for it, or for damage: the mana it brings goes into your skills, so it does not count as life here (low: what the attribute that does the least for your life leaves you)
-- was: how many points of an attribute you lack for your gear and gems before each choice. asked: the ones that make up for that
local function fresh() rebuild() best={} for _,n in pairs(sp.allocNodes) do if n~=START and not n.ascendancyName and #n.linked>0 and reach then best[n]=true end end return real() end
local attr,asked,same,was={},{},nil,#flex>0 and fresh().miss or 0 for _,id in ipairs(flex) do local bi,bo,bn,low=same for i=1,same and 0 or 3 do sp:SwitchAttributeNode(id,i) local q=fresh() local d,s=parts(q) if i==3 then s=math.min(s,low) else low=math.min(low or s,s) end local v=W*d+(1-W)*s-(math.max(0,q.miss-5*(#flex-#(function() local t={} for k in pairs(attr) do t[#t+1]=k end return t end)()-1)))*.1 if not bo or v>bo then bi,bo,bn=i,v,q.miss end end if was==0 then same=bi elseif bn<was then asked[id]=true end was=bn or 0 -- the first one that is chosen with nothing short has the answer for the rest. The one that ends a shortage does not: more of the same would be wasted
  sp:SwitchAttributeNode(id,bi) attr[id]=ATTR[bi] end
-- The ones you have already. One at a time, and the same change again for as long as it helps. It costs gold, and points to spare are what your next armour asks for, so only for damage or for what your gear and gems ask
local turned={} if not os.getenv("TURN") then rebuild() best={} for _,n in pairs(sp.allocNodes) do if n~=START and not n.ascendancyName and #n.linked>0 then best[n]=true end end
  local mine={{},{},{}} for n in pairs(best) do if n.isAttribute and not attr[n.id] and (n.allocMode or 0)==0 then for i,a in ipairs(ATTR) do if n.dn==a then table.insert(mine[i],n) end end end end for _,l in ipairs(mine) do table.sort(l,function(a,b) return a.id<b.id end) end
  local worth=function(q) return W*parts(q)-.1*q.miss end local cur,q=best,real() local at,keep=worth(q),ORIG ORIG=best
  local function try(i,j) local n=mine[i][#mine[i]] if not n or i==j then return end local o=sp.tree.nodes[n.id].options[j] local s=copy(cur) s[n]=nil s[setmetatable({isAttribute=false,dn=o.dn,sd=o.sd,modList=o.modList,finalModList=o.modList},{__index=n})]=true local v=worth(score(s)) return v>at+.003 and v or nil,s end
  local i,j while true do local v,s if i then v,s=try(i,j) end if not v then i=nil for a=1,3 do for b=1,3 do local x,y=try(a,b) if x and (not v or x>v) then v,s,i,j=x,y,a,b end end end end if not v then break end
    local n=table.remove(mine[i]) turned[#turned+1]={n.id,ATTR[i],j} cur,at=s,v end ORIG=keep for _,x in ipairs(turned) do sp:SwitchAttributeNode(x[1],x[3]) attr[x[1]]=ATTR[x[3]] end end
rebuild() best={} for _,n in pairs(sp.allocNodes) do if n~=START and not n.ascendancyName and #n.linked>0 then best[n]=true end end
local q=real() local d,s=parts(q)
-- the finished plan played press by press: the pack fight to read along, the boss fight as a second opinion on the formula
local A,PK,TWO for i,x in ipairs(SKILLS) do local get=function(g,a) return calc(g,a,{},true) end if x.kind=="pack" then PK={name=x.name,before=B.dmg[i],after=q.dmg[i],log={}} packs(x,get,{},function(t,m) PK.log[#PK.log+1]=string.format("%.1f s: %s",t,m) end) PK.kill=x.pack.kill elseif x.info then A=x TWO=replay(x,get,{})/math.max(q.dmg[i],1) end end
local lost,nf=0,0 for n in pairs(best) do nf=nf+1 end if nf~=N0+#take-#ref+(size(all)-N0) then lost=N0+#take-#ref+(size(all)-N0)-nf end
pickskill(SKILLS[1].g,SKILLS[1].a) out()
local fin={} for id,n in pairs(sp.allocNodes) do if not ISROOT[n] and #n.linked>0 then fin[#fin+1]={id=id,mode=n.allocMode or 0} end end
if unmute then unmute() end local f=assert(io.open(OUT..".xml","wb")) f:write((build:SaveDB("b"))) f:close()
-- plan file
local function js(v) if type(v)=="table" then if v[1]~=nil or next(v)==nil then local t={} for _,x in ipairs(v) do t[#t+1]=js(x) end return "["..table.concat(t,",").."]" end local t={} for k,x in pairs(v) do t[#t+1]=js(tostring(k))..":"..js(x) end return "{"..table.concat(t,",").."}" elseif type(v)=="number" then return string.format("%.6g",v) elseif type(v)=="boolean" then return tostring(v) end return '"'..tostring(v):gsub('[%c"\\]',function(c) return string.format("\\u%04x",c:byte()) end)..'"' end
local function info(n) local L={} for _,m in ipairs(n.linked) do L[#L+1]=m.id end return {id=n.id,turn=TURN[n] or false,to=TO[n] or false,name=attr[n.id] or n.dn,notable=n.type=="Notable",text=hole(n) and "Empty, on the way to other passives. Any jewel you put in is extra." or table.concat(n.sd or {}," / ")..(asked[n.id] and ", which your gear and gems ask for" or ""),links=L,val=val[n] or 0,needs=(function() local t={} for _,id in ipairs(n.unlockConstraint and n.unlockConstraint.nodes or {}) do local x=sp.nodes[id] if x and not x.ascendancyName and (all[x] or not all[n]) then t[#t+1]=id end end return t end)()} end
local keep,T,Rf,lk={},{},{},{} for n in pairs(ORIG) do keep[#keep+1]=info(n) end for _,n in ipairs(take) do T[#T+1]=info(sp.nodes[n.id]) end for _,n in ipairs(ref) do Rf[#Rf+1]=info(n) end
local Ch={} for _,x in ipairs(turned) do local t=info(sp.nodes[x[1]]) t.name=x[2].." to "..t.name Ch[#Ch+1]=t end
for n,k in pairs(why) do if k=="unreadable" or k=="no effect seen" then lk[#lk+1]={name=n.dn,why=k,text=table.concat(n.sd or {}," / ")} end end
local sk={} for i,x in ipairs(SKILLS) do sk[i]={name=x.name,weight=x.w,before=B.dmg[i],after=q.dmg[i],limited=x.thr~=nil,kind=x.kind or ""} end
f=assert(io.open(OUT..".json","wb")) f:write(js{final=fin,lost=lost,level=build.characterLevel,class=sp.curClassName,ascendancy=sp.curAscendClassName,clear=PK or false,loop=A and {check=TWO,time=A.info.time,busy=A.info.busy,gap=A.info.gap,imp=A.info.imp*(1-A.info.dot),dot=A.info.dot,put=A.info.put,want=A.info.want,after=A.info.after,sick=A.info.sick,parts=(function() local t={} for i,p in ipairs(A.parts) do t[i]={name=p.name,n=p.n,pops=p.pops,shatters=p.shatters or 0,amb=p.amb or 0,boost=p.boost or 0,frags=p.frags or 0,share=p.use/math.max(A.info.dmg,1)*(1-A.info.dot),time=p.t} end return t end)()} or false,thaw=A and A.info.thaw or 0,impale=not IMPALE and (function() for _,k in ipairs(build.calcsTab.mainEnv.player.activeSkillList) do if (k.activeEffect.grantedEffect.description or ""):find("Impal") then return true end end return false end)(),starts=(function() local t={} for i,n in ipairs(ROOTS) do t[i]=n.id end return t end)(),orig=keep,take=T,refund=Rf,change=Ch,locked=lk,skills=sk,score=val0(q),legal=legal(q),over=short(q),search=bs+pay(best),evals=evals,points=PTS,
  dmg=math.exp(d)-1,before={ehp=B.ehp,hit=B.hit,life=B.life,es=B.es,mana=B.mana,ms=B.ms,rec=B.rec,need=B.need,spirit=SPARE},after={ehp=q.ehp,hit=q.hit,life=q.life,es=q.es,mana=q.mana,ms=q.ms,rec=q.rec,need=q.need,spirit=SPARE+q.spirit-B.spirit}}) f:close()
print(string.format("RES lost=%d %s %s dmg%+.1f%% ehp%+.1f%% hit%+.1f%% search=%.4f real=%.4f legal=%s evals=%d take=%d refund=%d",lost,sp.curAscendClassName,SKILLS[1].name,(math.exp(d)-1)*100,(q.ehp/B.ehp-1)*100,(q.hit/B.hit-1)*100,bs+pay(best),val0(q),tostring(legal(q)),evals,#take,#ref))
