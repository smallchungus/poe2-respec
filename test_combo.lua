-- Checks combo rules on a made-up build. IN=test_build.xml COMBO="..." python -I pob.py pob test_combo.lua
dofile((LIB:gsub('lib.lua','core.lua')))
local s=SKILLS[1] local function get(g,a) pickskill(g,a) return CF({},false,nil,true) end
local d=skilldmg(s,get,true,{}) local P={} for _,p in ipairs(s.parts) do P[p.name]=p end local function near(a,b,w) assert(math.abs(a-b)<=math.abs(b)*.002+.01,w..": "..a.." is not "..b) end
local function hit(n,part) local o=get(P[n].g,P[n].a+100*(part or 0)) return num(o.AverageDamage),o end
for n,p in pairs(P) do if n:find("Trap") then pickskill(p.g,p.a) out() assert(build.calcsTab.mainEnv.weaponSet==2,n.." must use the trap weapon") end end
local C,F,Z=P["Concussive Trap"],P["Fire Trap"],P["Freezing Trap"]
if C and F then local a,b=hit("Concussive Trap"),hit("Concussive Trap",3) assert(b~=a,"parts look the same") assert(C.pops==1,"one burn, two traps: pops "..C.pops) near(C.use,2*a+b,"Concussive damage") end
if C and Z then local a,b,x,o=hit("Concussive Trap"),hit("Concussive Trap",2) x,o=hit("Freezing Trap") local y,q=hit("Freezing Trap",2) near(Z.use,Z.n*(x+6*y),"Freezing damage")
  assert(P["Freezing Mark"].use==0,"a mark deals no damage") local ice=Z.n*(num(o.FreezeBuildupAvg)+6*num(q.FreezeBuildupAvg))*(1+P["Freezing Mark"].mark/100)/s.info.time
  near(s.info.thaw,70/ice+14,"time per freeze") assert(C.shatters>0 and C.shatters<=C.n,"shatters") near(C.use,C.n*a+C.shatters*b,"shatter damage") end
if (s.gap or 0)>0 then local seq,gap,i,D=s.seq,s.gap,s.info,P["Dagger Stab"] local t=gap for _,p in ipairs(s.parts) do t=t+p.t end near(i.busy,t,"loop time with dodging")
  s.seq={} for _,x in ipairs(seq) do if x>0 then s.seq[#s.seq+1]=x end end s.gap=0 local still=skilldmg(s,get,true,{}) local j=s.info s.seq,s.gap=seq,gap s.info=i
  print(string.format("RES dodge %.2fs loop %.3f damage %.1f, without %.3f damage %.1f",gap,i.time,d,j.time,still)) assert(d<=still+1e-6 and (i.time<=j.time+1e-6 or d<still),"dodging longer than the cooldowns must cost damage") near(i.dmg,j.dmg,"dodging adds no hits") assert(d>still*j.time/i.time or j.dot==0 or i.time<=j.time+1e-6,"burns must keep ticking while you dodge") end
unmute() for _,g in ipairs(G) do for _,x in ipairs(g.gemList) do assert(x.enableGlobal1~=false,"left a buff switched off") end end
print("RES ok "..s.name.." "..math.floor(d))
