-- Scores a saved build. env: IN, RES (optional: enemy elemental resist to assume)
dofile((LIB:gsub('lib.lua','core.lua')))
local r=os.getenv("RES") if r then for _,t in ipairs{"Fire","Cold","Lightning"} do build.configTab.input["enemy"..t.."Resist"]=tonumber(r) end build.configTab:BuildModList() out() CF=build.calcsTab:GetMiscCalculator() end
local s=SKILLS[1] local d,o=skilldmg(s,function(g,a,skip) pickskill(g,a) return CF({},false,nil,skip) end,false,{})
print(string.format("SCORE %s|%.1f|%.1f|%.1f",s.name,d,num(o.TotalEHP),math.min(num(o.PhysicalMaximumHitTaken),num(o.FireMaximumHitTaken),num(o.ColdMaximumHitTaken),num(o.LightningMaximumHitTaken))))
