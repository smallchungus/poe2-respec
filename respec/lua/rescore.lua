-- Scores a saved build. env: IN, RES (optional: enemy elemental resist to assume)
dofile((LIB:gsub('lib.lua','core.lua')))
local r=os.getenv("RES") if r then for _,t in ipairs{"Fire","Cold","Lightning"} do build.configTab.input["enemy"..t.."Resist"]=tonumber(r) end build.configTab:BuildModList() out() CF=build.calcsTab:GetMiscCalculator() end
local s=SKILLS[1] local d,o=skilldmg(s,function(g,a,skip) pickskill(g,a) return CF({},false,nil,skip) end,false,{})
print(string.format("SCORE %s|%.6g|%.6g|%.6g",s.name,d,safe(o,s)))
