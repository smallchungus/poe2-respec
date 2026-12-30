-- Puts every different line of every passive on the build, one at a time, and scores both combos with it. Nothing may crash, and more damage or speed may never lower the damage.
-- env: IN build, COMBO, CLEAR, PART and OF to share the work, EVERY=1 to print each line. Only lines that are read whole count, the same as in Path of Building.
dofile((LIB:gsub('lib.lua','core.lua')))
local part,of=tonumber(os.getenv("PART") or 0),tonumber(os.getenv("OF") or 1) local L,seen,like={},{},nil
for _,n in pairs(sp.nodes) do if not n.ascendancyName and (n.type=="Normal" or n.type=="Notable" or n.type=="Keystone") then if n.type=="Normal" and not n.alloc and not n.isAttribute then like=n end for _,l in ipairs(n.sd or {}) do if l~="" and not seen[l] then seen[l]=true L[#L+1]=l end end end end table.sort(L)
local function score(ov) local r={} for i,s in ipairs(SKILLS) do local d,o=skilldmg(s,function(g,a,skip) pickskill(g,a) return CF(ov,false,nil,skip) end,i>1,ov) assert(d==d and d>=0,"not a number") r[i]=d if i==1 then r.life=safe(o,s) end end return r end
local B,lines,moves,out,bad=score({}),0,0,0,{}
for k,l in ipairs(L) do if k%of==part then lines=lines+1 local m,rest=modLib.parseMod(l) local mine=counted(l) local ml=new("ModList") if m and not rest then for _,x in ipairs(m) do ml:AddMod(x) end elseif mine==nil then out=out+1 end
  local ok,r=pcall(score,{addNodes={[setmetatable({modList=ml,finalModList=ml,id=900000+k,sd={l},dn=l,alloc=false},{__index=like})]=true}})
  if not ok then bad[#bad+1]=l.." -- "..tostring(r) else local a=r[1]/math.max(B[1],1e-9)-1 local b=r[2] and r[2]/math.max(B[2],1e-9)-1 or 0 if math.abs(a)+math.abs(b)+math.abs(r.life/B.life-1)>1e-6 then moves=moves+1 end
    if a<-.005 and l:match("^%d+%% increased [%a ]*Damage$") or a<-.005 and l:match("^%d+%% increased %a+ Speed$") or a<-.005 and l:match("^%d+%% increased Magnitude of %a+ you inflict$") then bad[#bad+1]=string.format("%s lowers the damage by %.1f%%",l,-a*100) end
    if os.getenv("EVERY") then print(string.format("LINE|%+.2f%%|%+.2f%%|%+.2f%%|%s|%s",a*100,b*100,(r.life/B.life-1)*100,(m and not rest or mine) and "" or "not counted",(l:gsub("[|\n]"," ")))) end end end end
for _,x in ipairs(bad) do print("BAD "..x) end print(string.format("TREE|%d|%d|%d|%d",lines,moves,out,#bad))
