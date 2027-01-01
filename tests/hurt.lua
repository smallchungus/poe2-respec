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
local function fresh(l) pickskill(1,1) for k in pairs(FOES) do FOES[k]=nil end CUR=nil get(l) end -- back to the boss first, whose settings the next ones are made from
-- Bleeding: one stab and then nothing leaves 8 seconds of it, however small its chance, a second one is not added up, and the fight played press by press says the same
do
  RULE.fight=600 local function all(t,l) fresh(l) local s=setcombo(t) local f=function(g,a) pickskill(g,a) return CF({},false,nil,true) end local d=loopdmg(s,f,{}) local i=s.info.time return d*i,s.parts[1],replay(s,f,{})*i,s.info.time-12,num(f(s.parts[1].g,s.parts[1].a).HitChance)/100 end local yes,few="100% chance to inflict Bleeding on Hit","25% chance to inflict Bleeding on Hit"
  for _,t in ipairs{"Dagger Stab, Dodge 12s","Dagger Stab x4, Dodge 12s"} do local a,_,ra=all(t) local b,p,rb,busy,lands=all(t,yes) local c,q=all(t,few) local more=t:find" x" local one=p.bd*(more and p.bt+busy*3/4 or p.bt*lands) -- four stabs start the same one again
    assert(one>0 and math.abs(q.bd/p.bd-1)<.02,"one Bleeding is as strong at a small chance: "..p.bd.." and "..q.bd) assert(math.abs((b-a)/one-1)<.05,t..": Bleeding adds "..(b-a)..", one is "..one) assert(math.abs((rb-ra)/(b-a)-1)<.05,t..": press by press "..(rb-ra)..", formula "..(b-a)) local part=more and 1-.75^4 or .25 assert((c-a)/(b-a)<part*1.05 and (c-a)/(b-a)>part*.8,"a small chance adds "..(c-a)/(b-a).." of a sure one, by hand at most "..part) print("BLEED "..t,one,b-a,rb-ra,c-a) end end
-- A weak burn on top of a strong one that is about to run out takes nothing away
do local S={1,100,10.3} local was=drip(S,10,.6)+0 local d=gush(S,10,1e-9,1,5,.6) assert(math.abs(was-d-drip(S,10,.6))<1e-4 and math.abs(d)<1e-4,"a burn that is not there took "..d) end
-- Culling Strike skips the last 5% of a boss, by formula and press by press, and a hit that cannot cull does not
do RULE.fight=10 local function all(l) fresh(l) local s=setcombo("Dagger Stab x4") local f=function(g,a) pickskill(g,a) return CF({},false,nil,true) end return loopdmg(s,f,{}),replay(s,f,{}),packs(setcombo("Dagger Stab x4","pack"),function(g,a) pickskill(g,a) return CF({},false,nil,true) end,{}) end
  local a,b,c=all() local x,y,z=all("Culling Strike") local u,v=all("Culling Strike\n100% increased Culling Strike Threshold") assert(math.abs(x/a*.95-1)<1e-6 and math.abs(y/b*.95-1)<1e-6 and math.abs(u/a*.9-1)<1e-6 and math.abs(v/b*.9-1)<1e-6,"culling a boss: "..x/a.." and "..y/b..", twice the threshold "..u/a.." and "..v/b) assert(z>c,"culling in packs: "..c.." and "..z) print("CULL",x/a,y/b,z/c) end
-- A boss's hit, counted by hand: armour meets all of it, 5 more armour is never worth nothing, and a red flash cannot be evaded
do local function of(l) fresh(l) local s=setcombo("Dagger Stab x4") local p=s.parts[1] pickskill(p.g,p.a) local o=CF({}) return o,safe(o,s) end
  local o,life=of("+600 to Armour") local sum=0 for _,x in ipairs(RULE.throws) do sum=sum+num(o[x[1].."EnemyDamage"]) end assert(math.abs(num(o.PhysicalEnemyDamage)/sum/RULE.throws[1][2]-1)<.08,"physical share of a boss's hit: "..num(o.PhysicalEnemyDamage)/sum)
  local left,want=o.PhysicalTakenHit/o.PhysicalEnemyDamage,1-o.Armour/(o.Armour+10*sum) assert(math.abs(left-want)<.004,"armour leaves "..left.." of a hit, by hand "..want)
  local _,more=of("+605 to Armour") assert(more>life,"5 more armour is worth something: "..life.." and "..more)
  local a,x=of() local b,y=of("+4000 to Evasion Rating") local e,f=a.EvadeChance/100,b.EvadeChance/100 local hand=(1-e*(1-RULE.flash))/(1-f*(1-RULE.flash)) assert(f>e and math.abs(y/x/hand-1)<.02,"evasion makes you last "..y/x.." times as long, by hand "..hand) print("HIT",left,want,y/x,hand) end
print("RES ok")
