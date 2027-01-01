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
-- A long line comes in two halves. They count as one, also after the item was saved, and each of two weapons only does it for its own Hits
do local IT=build.itemsTab local raw=IT.items[IT.slots["Weapon 1"].selItemId]:BuildRaw().."\nAmbushing Hits with this Weapon inflict Corrupted Blood on\nHit equal to 30% of Damage dealt" local function blood(r) local it=new("Item"):Item(r) return impbonus({repSlotName="Weapon 1",repItem=it}).blood,it:BuildRaw() end
  local once,saved=blood(raw) local again=blood(saved) assert(once==15 and again==15 and saved:find("Corrupted Blood on Hit equal"),"Corrupted Blood of one of two weapons: "..tostring(once).." and "..tostring(again)) end
-- A boss hits as hard after packs were scored as before. Armour looked three times as good against it once
do for k in pairs(FOES) do FOES[k]=nil end CUR=nil get() local p=setcombo("Dagger Stab x4").parts[1] local function by(pack) pickskill(p.g,p.a%1e6+(pack and 1e6 or 0)) return CF({}).PhysicalEnemyDamage end
  local before,pack,after=by(),by(true),by() assert(pack<before*.5 and same(before,after),"a hit of the boss: "..before..", of a monster in a pack "..pack..", of the boss after that "..after) end
print("RES ok")
