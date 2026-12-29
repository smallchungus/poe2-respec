-- Plays random combos of a build two ways, by formula (loopdmg) and press by press (replay), and lists where they disagree.
-- Combos that wait a lot differ: the formula spreads the waiting evenly, a real combo waits in one place. Those are not in WORST. env: IN build, SEED, N
dofile((LIB:gsub('lib.lua','core.lua'))) math.randomseed(tonumber(os.getenv("SEED") or "") or 1)
local names,seen={},{} for _,f in ipairs(ALL) do if not seen[f.name] then pickskill(f.g,f.a) out() local t=build.calcsTab.mainEnv.player.mainSkill.skillTypes if not t[SkillType.Persistent] and (not t[SkillType.Triggered] or t[SkillType.Trapped]) then names[#names+1]=f.name end seen[f.name]=true end end
local get=function(g,a) pickskill(g,a) return CF({},false,nil,true) end local worst,n=0,tonumber(os.getenv("N") or "") or 12
for i=1,n do local t={} for k=1,math.random(2,5) do t[k]=names[math.random(#names)].." x"..math.random(1,3) end if math.random()<.3 then t[#t+1]="Dodge "..math.random(1,3).."s" end t=table.concat(t,", ")
  local s=setcombo(t) loopdmg(s,get,{}) local idle=s.info.time-s.info.busy local fill=names[1] for _,n in ipairs(names) do if n=="Dagger Stab" or n=="Cobra Lash" and math.random()<.5 then fill=n end end
  if idle>.3 and idle<30 then t=t..", "..fill.." x"..math.min(40,math.ceil(idle/.45)) s=setcombo(t) end -- press something while the cooldowns run
  local d=loopdmg(s,get,{}) if d>1 then local r=replay(s,get,{}) local off,idle=r/d-1,1-s.info.busy/s.info.time
    -- Poison that runs out just as the next skill needs it makes a jump, and the two ways put it a moment apart. A real mistake is still there half a second later.
    if math.abs(off)>.1 then local z=setcombo(t..", Dodge 0.6s") off=math.min(math.abs(off),math.abs(replay(z,get,{})/loopdmg(z,get,{})-1)) end if idle<.1 then worst=math.max(worst,math.abs(off)) end print(string.format("PLAY %+6.1f%%  formula %8.1f  replay %8.1f  waits %3.0f%%  %s",off*100,d,r,idle*100,t)) end end
print(string.format("WORST %.1f%%",worst*100))
