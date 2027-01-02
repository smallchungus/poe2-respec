-- Spirit gems that the calculator does not play by itself. IN=<full path>/tests/build.xml python -I respec/pob.py pob tests/spirit.lua, with NEW="Infernal Cry|Intimidate|Sniper's Mark|Blade Vortex"
dofile((LIB:gsub('lib.lua','core.lua')))
local N=#G local function with(name,lv) for i=#G,N+1,-1 do G[i]=nil end if name then for id,d in pairs(data.gems) do if d.name==name then G[N+1]={label="",enabled=true,gemList={{nameSpec=d.name,level=lv or 9,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemId=id,skillId=d.grantedEffectId}}} build.skillsTab:ProcessSocketGroup(G[N+1]) end end end out() edge() CF=build.calcsTab:GetMiscCalculator() end
local function clear(text) local s=setcombo(text,"pack") return (packs(s,function(g,a) pickskill(g,a) return CF({},false,nil,true) end,{})) end
local function gain(name,text,lv) with() local was=clear(text) with(name,lv) return clear(text)/was end
-- packs that die of Poison: a regular one goes on to the next enemy, and Plague Bearer saves some up for the next pack. The made-up character is weak, so its enemies are too
local L,at=data.monsterLifeTable,math.min(100,build.characterLevel) local life=L[at] L[at]=life/10
local stab="Viper Strike x3" assert(gain("Herald of Plague",stab)>1.05,"Herald of Plague spreads Poison") assert(gain("Plague Bearer",stab,1)>1.01,"Plague Bearer lets go of what it saved")
-- packs that burn to death: nothing to spread or save
for _,n in ipairs{"Herald of Plague","Plague Bearer"} do assert(math.abs(gain(n,"Fire Trap")-1)<1e-9,n.." does nothing without Poison") end
L[at]=life
-- the same Poison never gets on the same enemy twice, and Necrotic Poison does not spread at all
local v,had={},{} infect(v,2,1,10,0,4,nil,had) assert(v[1][6]==had,"a Poison remembers where it has been")
-- Wind Dancer: stages come back between two hits
setcombo("Dagger Stab") build.configTab.input.customMods="+1000 to Evasion Rating" build.configTab:BuildModList() for k in pairs(FOES) do FOES[k]=nil end CUR=nil local function evasion(name) with(name) return num(CF({},false,nil,true).Evasion) end local bare,e=evasion(),evasion("Wind Dancer") assert(e>bare*1.05 and e<bare*1.3,"Wind Dancer is up some of the time: "..bare.." and "..e)
-- Attrition grows with the fight
local function boss() local s=setcombo("Dagger Stab x4") return (skilldmg(s,function(g,a) pickskill(g,a) return CF({},false,nil,true) end,true,{})) end
local fight=RULE.fight with() local a=boss() with("Attrition") local b=boss() assert(math.abs(b/a-(1+.01*math.floor(fight/4+.5)))<.02,"half of a usual fight: "..b/a)
-- What changes a boss fight in steps: each effect on its own, by formula and with dice, and the gain has to be about right. sup: a support on the skill it belongs to
local function get(g,a) pickskill(g,a) return CF({},false,nil,true) end
local function both(gem,text,sup,lv) with(gem,lv) local x,y for on,_ in pairs(sup and {[sup[1]]=1} or {}) do for _,g in ipairs(G) do if g.gemList[1] and g.gemList[1].nameSpec==on then x,y=g,g.gemList local t={} for i,k in ipairs(y) do t[i]=k end for id,d in pairs(data.gems) do if d.name==sup[2] then t[#t+1]={nameSpec=d.name,level=1,quality=0,enabled=true,enableGlobal1=true,enableGlobal2=true,count=1,gemId=id,skillId=d.grantedEffectId} end end g.gemList=t build.skillsTab:ProcessSocketGroup(g) end end end
  if sup then assert(x,sup[1].." is not in this build") out() CF=build.calcsTab:GetMiscCalculator() end KNOWN={} FREEMANA=true local s=setcombo(text) local v=loopdmg(s,get,{}) local r=replay(s,get,{}) FREEMANA=nil assert(math.abs(r/v-1)<.1,(gem or sup and sup[2] or "nothing").." with "..text..": formula "..v.." and dice "..r)
  if x then x.gemList=y build.skillsTab:ProcessSocketGroup(x) end return v end
local T="Viper Strike x3" local plain=both(nil,T)
for _,x in ipairs{{"War Banner",T,1.15,1.6},{nil,"Infernal Cry, "..T,.9,1.4},{nil,"Intimidate, "..T,.85,1.3},{nil,"Sniper's Mark, "..T,.85,1.2},{"Ravenous Swarm",T,1.05,3.5,20}} do local k=both(x[1],x[2],nil,x[5])/plain print("RES",x[1] or x[2],k) assert(k>x[3] and k<x[4],(x[1] or x[2])..": "..k) end
-- Plague Bearer on a boss: what the Poison does fills it, and you let it go where that beats another second of stabbing. The made-up character fills a small one a few times in a long fight. It never makes a fight worse, since then you leave it alone
do local ten=RULE.fight RULE.fight=60 local bare=both(nil,T) local k,burn=both("Plague Bearer",T,nil,3)/bare,both("Plague Bearer","Fire Trap",nil,3)/both(nil,"Fire Trap") print("RES Plague Bearer",k,burn) assert(k>1.02 and k<1.3,"Plague Bearer on a boss: "..k) assert(math.abs(burn-1)<1e-9,"without Poison it stays empty: "..burn)
  with("Plague Bearer",3) FREEMANA=true KNOWN={} local s=setcombo(T) loopdmg(s,get,{}) assert(s.bear,"it is let go") usetime,s.old=function(o,p,m) return p==s.aids.bearer and 60 or s.old(o,p,m) end,usetime KNOWN={} local v=loopdmg(s,get,{}) usetime=s.old FREEMANA=nil RULE.fight=ten assert(s.unborne and math.abs(v/bare-1)<1e-6,"a minute to let go is not worth it: "..v.." and "..bare) end
-- "on targets that are not Poisoned" is for the first Poison only: Low Tolerance does little for someone who keeps stabbing or has the swarm, and more when the Poison runs out in between
do local n=sp.nodes[42959] local function worth(gem,text) local a=both(gem,text,nil,20) n.alloc=true sp.allocNodes[n.id]=n local b=both(gem,text,nil,20) n.alloc=false sp.allocNodes[n.id]=nil print("RES Low Tolerance",gem,text,b/a) return b/a end
  local often,rare,swarm,both=worth(nil,T),worth(nil,"Viper Strike, dodge 6"),worth("Ravenous Swarm",T),worth("Ravenous Swarm","Viper Strike, dodge 6") assert(often>1 and often<1.1,"stabbing on: "..often) assert(rare>often+.05,"after a break: "..rare) assert(swarm>=1 and swarm<1.1 and both<rare-.03,"with the swarm: "..swarm.." and "..both)
  -- the Poison of Viper's Bite comes from its serpent and that of Blade Vortex from its blades, and those lose the bonus too
  with() n.alloc=true sp.allocNodes[n.id]=n out() CF=build.calcsTab:GetMiscCalculator() KNOWN={} local s=setcombo("Whirling Blades, Viper Strike, Viper's Bite, Blade Vortex") loopdmg(s,get,{}) for _,p in ipairs(s.parts) do print("RES stale",p.name,p.stale) assert(p.name=="Whirling Blades" or p.stale>.4 and p.stale<.95,p.name..": "..p.stale) end n.alloc=false sp.allocNodes[n.id]=nil end
plain=both(nil,"Fire Trap") for _,x in ipairs{{"Second Wind I",.9,1.5},{"Multitrap",.6,1.7}} do local k=both(nil,"Fire Trap",{"Fire Trap",x[1]})/plain print("RES",x[1],k) assert(k>x[2] and k<x[3],x[1]..": "..k) end
do local ten=RULE.fight RULE.fight=60 plain=both(nil,"Fire Trap",nil,20) local k=both("Scrap Collector","Fire Trap",nil,20)/plain RULE.fight=ten print("RES Scrap Collector",k) assert(k>1.02 and k<1.6,"free Traps: "..k) end
plain=both(nil,"Shroud, Viper Strike") do local k=both("Grim Bargain","Shroud, Viper Strike")/plain print("RES Grim Bargain",k) assert(k>1.005 and k<1.3,"more Darkness: "..k) end
-- A buff that is on with the daggers only takes its Spirit, also when the skill that was chosen last is a Trap and so of the other weapon set
with() local free=spare() with("Jagged Edge") G[N+1].set2=false build.skillsTab:ProcessSocketGroup(G[N+1]) out() for i,g in ipairs(G) do if g.gemList[1] and g.gemList[1].nameSpec=="Fire Trap" then pickskill(i,1) end end look() assert(spare()<=free-30,"a buff on one weapon set is free: "..free.." and "..spare())
-- Cloak of Darkness: the Darkness of an Ambush on a boss becomes Guard. Without an Ambush there is none
local function lives(name,text) with(name,14) local s=setcombo(text,"boss") s.B=impbonus({}) loopdmg(s,get,{}) pickskill(1,1) local e,h=safe(CF({},false,nil,false),s) return e*h end
do local a,b=lives("Cloak of Darkness","Shroud, Viper Strike")/lives(nil,"Shroud, Viper Strike"),lives("Cloak of Darkness","Fire Trap")/lives(nil,"Fire Trap") print("RES Cloak of Darkness",a,b) assert(a>1.02 and a<3 and math.abs(b-1)<1e-9,"Guard: "..a.." and "..b) end
print("RES ok")
