-- Shades that act by themselves, and the blades of Blade Vortex. Each part of the fight is counted by hand here.
dofile((LIB:gsub('lib.lua','core.lua'))) RULE.slip=0 local get=function(g,a) pickskill(g,a) return CF({},false,nil,true) end
local function v(text,near) local c=setcombo(text) c.B=impbonus({}) local a=skilldmg(c,get,true,{}) local b=replay(c,get,{}) assert(math.abs(b/a-1)<(near or .1),text..": formula "..a.." and replay "..b.." disagree") local P={} for _,p in ipairs(c.parts) do P[p.name]=p end return a,c,P end
-- three strikes make one Shade that dashes, and each Shade that still stands dashes along: 1, 2, 3, 3... of them. Another skill in between starts over
local a,c,P=v("Shadow Assault x3") local p=P["Shadow Assault"] local dashes=p.novad/p.copy.d assert(dashes>2 and dashes<=RULE.shades+1e-6,"Shades that dash: "..dashes) local two=p.dual and 5 or 3 assert(math.abs(p.sum-two)<.05*two,"strikes of a full round: "..p.sum)
c=select(2,v("Shadow Assault x2, Dagger Stab")) for _,q in ipairs(c.parts) do assert(q.novad==0,"a Shade without the third strike") end
_,c,P=v("Shroud, Shadow Assault, Fire Trap") assert(P["Shadow Assault"].novad>P["Shadow Assault"].copy.d,"out of Stealth the third strike comes at once, and the Shade of Shroud dashes along")
-- one Engulfed boss gives three backstabs, and nothing without it
_,c,P=v("Shadow Extraction x2") assert(P["Shadow Extraction"].novad==0,"a backstab without Darkness") _,c,P=v("Blade of Night, Shadow Extraction x5",.12) local stabs=P["Shadow Extraction"].novad/P["Shadow Extraction"].copy.d assert(stabs>1.5 and stabs<=RULE.gulps*1.1,"backstabs: "..stabs)
-- no blades without Impales, and never more than there were Impales
_,c,P=v("Blade Vortex x2",.12) p=P["Blade Vortex"] assert(p.got==0,"Impales out of nowhere") local arms=p.novad _,c,P=v("Shrapnel Trap x2, Blade Vortex x2",.15) p=P["Blade Vortex"] assert(p.got>0 and p.novad>arms and p.novad<arms*1.5+p.got*p.blade.last*p.blade.d*1.01,"blades: "..p.novad) print("SHADES",dashes,stabs,p.got)
