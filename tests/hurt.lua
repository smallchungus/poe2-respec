-- Bonuses that ask whether you were hit lately: defences are for when you do get hit, damage keeps what the calculator says. IN=<full path>/tests/build.xml python -I respec/pob.py pob tests/hurt.lua
dofile((LIB:gsub('lib.lua','core.lua'))) setcombo("Dagger Stab x4")
local function get(line) build.configTab.input.customMods="+1000 to Evasion Rating\n"..(line or "") build.configTab:BuildModList() out() CF=build.calcsTab:GetMiscCalculator() return CF({},false,nil,true) end
local function same(a,b) return math.abs(num(a)-num(b))<1e-6 end local bare=get()
local yes=get("40% increased Evasion Rating if you have been Hit Recently") assert(yes.Evasion>bare.Evasion*1.2,"evasion after a hit counts: "..bare.Evasion.." and "..yes.Evasion)
local no=get("40% increased Evasion Rating if you haven't been Hit Recently") assert(same(no.Evasion,bare.Evasion),"evasion without a hit does not count")
local dmg=get("100% increased Damage if you have been Hit Recently") assert(same(dmg.Evasion,bare.Evasion) and same(dmg.AverageDamage,bare.AverageDamage),"damage after a hit is not counted")
-- Two weapons: each one leaves its own Poison. A better main hand has to help as much as a better off hand that is the same. The calculator reports the last hand only, and a much worse dagger once looked like a better one
do local IT=build.itemsTab get() local s=setcombo("Viper Strike x3") local function sick(slot) local ov={} if slot then local it=new("Item"):Item(IT.items[IT.slots[slot].selItemId]:BuildRaw().."\n200% increased Physical Damage") it:BuildModList() ov={repSlotName=slot,repItem=it} end
    local p,x=s.parts[1],{} pickskill(p.g,p.a) venom(x,CF(ov,false,nil,true)) return x.vd,x.keep end
  local none,main,off=sick(),sick("Weapon 1"),sick("Weapon 2") assert(none>0 and main>none*1.2 and math.abs(main/off-1)<.01,"Poison of two weapons: "..none..", better main hand "..main..", better off hand "..off) end
print("RES ok")
