-- Checks combo rules on a made-up build. IN=test_build.xml COMBO="..." python -I pob.py pob test_combo.lua
dofile((LIB:gsub('lib.lua','core.lua')))
local s=SKILLS[1] local function get(g,a) pickskill(g,a) return CF({},false,nil,true) end
local fight,slip=RULE.fight,RULE.slip RULE.fight,FREEMANA,RULE.slip=3600,true,0 -- first the rules, on a fight so long that how it starts does not matter
local d=skilldmg(s,get,true,{}) local P={} for _,p in ipairs(s.parts) do P[p.name]=p end local function near(a,b,w) assert(math.abs(a-b)<=math.abs(b)*.002+.01,w..": "..a.." is not "..b) end
local function hit(n,part) local o=get(P[n].g,P[n].a+100*(part or 0)) return num(o.AverageDamage),o end
for n,p in pairs(P) do if n:find("Trap") then pickskill(p.g,p.a) out() assert(build.calcsTab.mainEnv.weaponSet==2,n.." must use the trap weapon") end end
local C,F,Z=P["Concussive Trap"],P["Fire Trap"],P["Freezing Trap"]
if C and F then local a,b=hit("Concussive Trap"),hit("Concussive Trap",3) assert(b~=a,"parts look the same") assert(C.pops>F.fire-.001 and C.pops<F.fire*(1+C.refire)+.001,"one burn, two traps: the second can only pop what the first lit again") near(C.use,2*a+C.pops*b,"Concussive damage") end
if C and Z then local a,b,x,o=hit("Concussive Trap"),hit("Concussive Trap",2) x,o=hit("Freezing Trap") local y,q=hit("Freezing Trap",2) near(Z.use,Z.n*(x+6*y),"Freezing damage")
  assert(P["Freezing Mark"].use==0,"a mark deals no damage") local ice=Z.n*(num(o.FreezeBuildupAvg)+6*num(q.FreezeBuildupAvg))*(1+P["Freezing Mark"].mark/100)/s.info.time
  near(s.info.thaw,70/ice+14,"time per freeze") assert(C.shatters>0 and C.shatters<=C.n,"shatters") -- a pop always lands while the buffs that the Freeze started are up. Measured in a recording of a boss fight, where averaging them over the fight was far too low
  local up=1+((impbonus({}).intim or 0)>0 and RULE.intimidate or 0) for _,k in ipairs(s.after) do up=up+num(get(C.g,C.a+200+1e4*k[1]).AverageDamage)/b-1 end assert(up>1,"no buff starts with the Freeze") near(C.use,C.n*a+C.shatters*b*up/(1+s.info.after),"shatter damage") end
if (s.gap or 0)>0 then local seq,gap,i,D=s.seq,s.gap,s.info,P["Dagger Stab"] local t=gap for _,p in ipairs(s.parts) do t=t+p.t end near(i.busy,t,"loop time with dodging")
  s.seq={} for _,x in ipairs(seq) do if x>0 then s.seq[#s.seq+1]=x end end s.gap=0 local still=skilldmg(s,get,true,{}) local j=s.info s.seq,s.gap=seq,gap s.info=i
  print(string.format("RES dodge %.2fs loop %.3f damage %.1f, without %.3f damage %.1f",gap,i.time,d,j.time,still)) assert(d<=still*1.001 and (i.time<=j.time*1.002 or d<still),"dodging longer than the cooldowns must cost damage") near(i.dmg,j.dmg,"dodging adds no hits") assert(d>=still*j.time/i.time-1e-6 or j.dot==0 or i.time<=j.time+1e-6,"burns must keep ticking while you dodge") end
local D,H=P["Dagger Stab"],P["Shroud"] if D then local a,o=hit("Dagger Stab") local q=get(D.g,D.a+1e4) local m=q.MainHand -- a strike out of Stealth: lucky damage, both knives for 30% less, 2% more per Darkness, and a Shade repeats it for half
  near(m.PhysicalHitAverage,(m.PhysicalMin+2*m.PhysicalMax)/3,"lucky") near(o.MainHand.PhysicalHitAverage,(o.MainHand.PhysicalMin+o.MainHand.PhysicalMax)/2,"not lucky")
  if H then assert(H.dark==10,"Conceal gives 10 Darkness") assert(D.amb>.99 and D.amb<=1,"one Shroud, one strike out of Stealth: "..D.amb) near(D.use,(D.n-D.amb)*a+D.amb*num(q.AverageDamage)*1.4*1.2*1.5,"Ambush damage") local t=0 if F then t=F.t end near(s.info.hidden,t,"only the trap is thrown while hidden")
    assert(s.info.time>=(H.cool+t)*.99,"the cooldown stands still while hidden") if F and F.n==2 then assert(s.info.time<F.cool*2,"Stealth gives a trap one use back") end
  else assert((D.amb or 0)==0) near(D.use,D.n*a,"no Stealth, no Ambush") end end
for _,x in ipairs{{"30% increased Damage with Ambushing Skills","Ambushing",30},{"16% increased Damage if you've inflicted a Damaging Ailment in the past 8 seconds","Ailment",16},{"Damage of Ambushing Hits with this weapon is Lucky","Ambushing",100},{"You have Stolen Sight while a Blinded enemy is in your Presence","Sees",30}} do local l,v=condline(x[1]) assert(l and l[4]==x[2] and v==x[3],x[1]) end
assert(not condline("30% increased Damage") and counted("30% increased Damage")==nil and counted("+10 to maximum Darkness")==(H~=nil))
-- Pestilent Volley: a cloud needs a Poisoned enemy, and a Detonator pressed after it
local V=P["Pestilent Volley"] if V then local I,C=build.configTab.input,build.configTab
  local function with(text,m) I.customMods=m C:BuildModList() for k in pairs(FOES) do FOES[k]=nil end CUR=nil out() CF=build.calcsTab:GetMiscCalculator() local c=setcombo(text) local v=skilldmg(c,get,true,{}) return v,c end
  local m="100% chance to Poison on Hit" local a,x=with("Pestilent Volley, Fire Trap, Dagger Stab x4",m) assert(x.booms>.9*RULE.clouds and x.booms<=RULE.clouds,"one cloud per loop: "..x.booms) assert(x.blast>0,"the cloud must deal damage")
  local r=replay(x,get,{}) assert(math.abs(r/a-1)<.08,"clouds: formula "..a.." and replay "..r.." disagree")
  local _,y=with("Pestilent Volley, Dagger Stab x4",m) assert(y.booms==0,"nothing sets the cloud off") with(os.getenv("COMBO"),nil) end
-- Poison: Viper Strike leaves one with each knife, Viper's Bite makes them Necrotic, and an Impale that is taken out makes the hit and its Poison bigger
if P["Viper Strike"] then local function play(text) local c=setcombo(text) local v=skilldmg(c,get,true,{}) local r=replay(c,get,{}) assert(math.abs(r/v-1)<.08,text..": formula "..v.." and replay "..r.." disagree") return c.info.poison*v,c end
  local one,a=play("Viper Strike") local p=a.parts[1] assert(p.hands==2 and a.most==2,"two knives, two Poisons") assert(one>0 and one<=2*p.vd*1.001,"two regular Poisons at most") assert(play("Viper Strike x4")<one*1.02,"more of them do not stack")
  assert(play("Viper Strike, Viper's Bite")>one*2,"Necrotic Poison has no limit") local x,c=play("Whirling Blades, Viper Strike x2") assert(c.info.imp>0 and c.info.wound>0,"Viper Strike takes Impales out")
  local v={} infect(v,2,1,10,0,4) infect(v,2,1,30,0,4) infect(v,2,1,20,0,4) near(bane(v,0,1,true),50,"the two strongest count") near(turn(v,1,1),200,"four seconds of both again") infect(v,2,1,10,1,4) near(bane(v,1,1,true),60,"room for regular ones again") near(ill(v,1),1,"Poisoned") near(bane(v,1,9),240,"until they run out") assert(#v==0)
  -- Withered: each one makes damage over time 5% stronger, 10 at most, for 4 seconds. The chance here grows with the Necrotic Poisons on the enemy
  local w,rot={},{{3,10,99,4,"necrotic"},{2,10,99,4}} wither(w,rot,0,2,{rotwither=10}) near(wilt(w,0,1,{}),1+.05*.6,"two hits, 30% each") near(wilt(w,0,8,{withermag=100}),1+.1*.3,"half of the time, twice as strong") near(wilt(w,5,1,{}),1,"gone") wither(w,rot,5,50,{rotwither=99}) near(wilt(w,5,1,{}),1.5,"10 at most") wither({},rot,0,1,{}) 
  -- Lethal Venom: one regular Poison at a time, and half of them come back as Necrotic for 16 seconds when they run out
  v={one=true} infect(v,2,1,10,0,4) infect(v,2,1,30,0,4) near(bane(v,0,1,true),10,"only one at a time, a stronger one too") infect(v,2,1,5,0,4,"necrotic") near(bane(v,0,1,true),15,"Necrotic ones still get in") bane(v,0,4) infect(v,2,1,30,4,4) near(bane(v,4,1,true),30,"room again")
  v={re=.5} infect(v,2,1,10,0,4) near(bane(v,0,6,true),50,"seen ahead") near(bane(v,0,6),50,"four seconds, then two at half") near(ill(v,6),.5,"half of the time") near(bane(v,6,99),70,"the other 14 seconds") assert(#v==0)
  v={re=.5} infect(v,2,1,10,0,4) turn(v,1,1) near(bane(v,1,99),40,"one that was made Necrotic does not come back")
  local function more(text,k,n,all,also) local c=setcombo(text) c.B=impbonus({}) if also then c.B[also]=1 end local a=skilldmg(c,get,true,{})*(all and 1 or c.info.poison) c.B[k]=n local v=skilldmg(c,get,true,{}) local r=replay(c,get,{}) assert(math.abs(r/v-1)<.08,k..": formula "..v.." and replay "..r.." disagree") return v*(all and 1 or c.info.poison)/a end
  do local x=more("Viper Strike x4","relapse",50,nil,"onepoison") assert(x>1.5 and x<4,"Poisons that come back: "..x) x=more("Viper Strike x4","onepoison",1) assert(x>.4 and x<.6,"one Poison instead of two: "..x)
    x=more("Shroud, Dagger Stab","darkregen",3,true) assert(x>1.02 and x<1.5,"more Darkness: "..x) x=more("Shroud, Dagger Stab","darkeff",100,true) assert(x>1.02 and x<1.5,"Darkness that counts for more: "..x) end
  local x=more("Viper Strike, Viper's Bite","rotwither",10) assert(x>1.2 and x<=1.501,"Withered: "..x) x=more("Shroud, Viper Strike, Viper's Bite","haunted",1) assert(x>1.02 and x<=1.101,"Haunted: "..x) x=more("Shroud, Viper Strike, Viper's Bite","ambwither",50) assert(x>1.005 and x<1.1,"Ambush: "..x) end
RULE.fight,FREEMANA,RULE.slip=fight,nil,slip d=skilldmg(s,get,true,{}) -- from here on a real fight, and mana counts
-- a whole fight: attacking faster never lowers the damage, and the play with dice says the same
do local I,C=build.configTab.input,build.configTab local function with(m) I.customMods=m C:BuildModList() for k in pairs(FOES) do FOES[k]=nil end CUR=nil out() CF=build.calcsTab:GetMiscCalculator() local c=setcombo(os.getenv("COMBO")) return skilldmg(c,get,true,{}),c end FREEMANA=true local rich=skilldmg(s,get,true,{}) FREEMANA=nil
  for _,m in ipairs{"15% increased Attack Speed","40% increased Attack Speed","20% increased Cooldown Recovery Rate"} do local v,c=with(m) assert(v>=d*.96,m.." lowers the damage from "..d.." to "..v) -- with too little mana you would press slower, so there it may be a bit lower
    local r=replay(c,get,{}) assert(math.abs(r/v-1)<.08,m..": formula "..v.." and replay "..r.." disagree") FREEMANA=true local free=skilldmg(c,get,true,{}) FREEMANA=nil assert(free>=rich*.995,m.." lowers the damage from "..rich.." to "..free.." with all the mana you want") end with(nil) end
-- A trap weapon that grants Release Toxins: a trap that goes off leaves gas, and a Detonator blows it up
if os.getenv("GAS") then local function play(text) local c=setcombo(text) local v=skilldmg(c,get,true,{}) local r=replay(c,get,{}) assert(math.abs(r/v-1)<.08,text..": formula "..v.." and replay "..r.." disagree") return v,c end
  local v,c=play("Fire Trap x3") assert(c.tox and c.tox.x and c.toxes>0,"the gas must blow up") local n,b=play("Dagger Stab x4") assert(not b.tox or (b.toxes or 0)==0,"no trap, no gas") end
-- openers that fail: strike and bite in turn must hold up better than one strike and many bites, and only fresh Poison calls a serpent
if P["Viper Strike"] then local I,C=build.configTab.input,build.configTab local function strong(m) I.customMods=m C:BuildModList() for k in pairs(FOES) do FOES[k]=nil end CUR=nil out() CF=build.calcsTab:GetMiscCalculator() end strong("2000% increased Magnitude of Poison you inflict")
  local function play(text) local c=setcombo(text) local v=skilldmg(c,get,true,{}) local n=0 for _,p in ipairs(c.parts) do n=n+(p.snakes or 0) end return v,n end local _,n=play("Viper Strike, Viper's Bite x4") near(n,1,"one strike, one serpent") _,n=play("Viper Strike, Viper's Bite, Viper Strike, Viper's Bite") near(n,2,"two strikes, two serpents") strong(nil) end
-- Mana: what you cannot pay for does not count
do FREEMANA=true local free=skilldmg(s,get,true,{}) FREEMANA=nil local paid=skilldmg(s,get,true,{}) local i=s.info local own=math.min(1,(i.back+num(CF({},false,nil,true).ManaUnreserved)*i.time/RULE.fight)/math.max(i.cost,1e-9)) near(paid,free*own,"damage you can pay for") local was=RULE.fight RULE.fight=1e5 local long=skilldmg(s,get,true,{}) local j=s.info FREEMANA=true local rich=skilldmg(s,get,true,{}) FREEMANA=nil RULE.fight=was assert(long/rich<=own+1e-6 and (j.lasts~=nil)==(long<rich-1e-6),"a longer fight needs more mana") skilldmg(s,get,true,{}) end
-- the formula and the play with real dice must agree
local two=replay(s,get,{}) assert(math.abs(two/d-1)<.08,"formula "..d.." and replay "..two.." disagree")
-- taking an Impale out of a poisoned enemy deals 20% of it again, not all of it
assert(RULE.burst==.2 and RULE.impale==.3 and RULE.arm==.4 and RULE.echo==.5 and RULE.marked==70 and RULE.cloudtime==8 and RULE.frozenrest==14 and RULE.wither==.05 and RULE.withers==10 and RULE.haunted==.1 and RULE.relapse==16,"a rule was read wrong")
if F then local a=hit("Fire Trap") build.configTab.input.customMods="50% increased Hazard Damage" build.configTab:BuildModList() local b=hit("Fire Trap") assert(b>a*1.05,"Hazard bonuses must reach the blast of a trap: "..a.." and "..b) build.configTab.input.customMods=nil build.configTab:BuildModList() near(hit("Fire Trap"),a,"put back")
  -- packs: more life takes longer, walking faster is faster, and it always gives the same answer
  local p=setcombo("Fire Trap, Dagger Stab","pack") local n=packs(p,get,{}) local k=p.pack.kill assert(n>0 and n==packs(p,get,{}),"packs must not roll dice") local L=data.monsterLifeTable local i=math.min(100,build.characterLevel) local was=L[i] L[i]=was/20 local easy=packs(p,get,{}) assert(easy>n and p.pack.kill<k,"weaker packs must be faster") L[i]=was
  -- one projectile, one pierce at 20% less, then chains at half: full, pierced, both
  local x={shots=1,pierce=1,p={pierced=.8,chained=.5}} assert(share(1,x)==.8 and share(2,x)==.4 and share(1,{shots=2,pierce=0,p=x.p})==1 and share(2,{shots=2,pierce=0,p=x.p})==.5,"pierced and chained hits lose damage")
  PACK.gap=PACK.gap*2 assert(packs(p,get,{})<n,"more walking must take longer") PACK.gap=PACK.gap/2 end
unmute() for _,g in ipairs(G) do for _,x in ipairs(g.gemList) do assert(x.enableGlobal1~=false,"left a buff switched off") end end
print("RES ok "..s.name.." "..math.floor(d))
