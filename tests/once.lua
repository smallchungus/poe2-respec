-- An opened build has every bonus of its passives once. env: IN, a build with an ascendancy that has a bonus the tool reads itself
dofile((LIB:gsub("lib.lua","core.lua"))) local had=0
for _,n in pairs(sp.nodes) do local L=n.modList or {} if n.alloc and n.ascendancyName then had=had+#L end for i=1,#L do for j=i+1,#L do assert(L[i].value~=L[j].value or L[i].source==L[j].source or not modLib.compareModParams(L[i],L[j]),n.dn.." counts twice: "..L[i].name) end end end
assert(had>5,"no ascendancy") print("ONCE",had)
