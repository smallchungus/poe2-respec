-- Bonuses that ask whether you were hit lately: defences are for when you do get hit, damage keeps what the calculator says. IN=<full path>/tests/build.xml python -I respec/pob.py pob tests/hurt.lua
dofile((LIB:gsub('lib.lua','core.lua'))) setcombo("Dagger Stab x4")
local function get(line) build.configTab.input.customMods="+1000 to Evasion Rating\n"..(line or "") build.configTab:BuildModList() out() CF=build.calcsTab:GetMiscCalculator() return CF({},false,nil,true) end
local function same(a,b) return math.abs(num(a)-num(b))<1e-6 end local bare=get()
local yes=get("40% increased Evasion Rating if you have been Hit Recently") assert(yes.Evasion>bare.Evasion*1.2,"evasion after a hit counts: "..bare.Evasion.." and "..yes.Evasion)
local no=get("40% increased Evasion Rating if you haven't been Hit Recently") assert(same(no.Evasion,bare.Evasion),"evasion without a hit does not count")
local dmg=get("100% increased Damage if you have been Hit Recently") assert(same(dmg.Evasion,bare.Evasion) and same(dmg.AverageDamage,bare.AverageDamage),"damage after a hit is not counted")
print("RES ok")
