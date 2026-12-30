-- Spirit gems that the calculator does not play by itself. IN=<full path>/tests/build.xml python -I respec/pob.py pob tests/spirit.lua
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
print("RES ok")
