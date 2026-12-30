-- Plays a combo press by press, enemy by enemy. It has two jobs:
-- packs(): how many packs per minute you clear while you walk. Each pack: press the combo once, then repeat its last skill without a cooldown until they are dead.
-- replay(): the boss combo again, one enemy that never dies, with real dice for every chance. It is a second opinion on loopdmg, which gets the same answer with a formula.
-- These are guesses about a normal area. The score is for comparing combos and passives, the real number depends on the map.
PACK={n={6,10,16},spread={1.5,2.5,4},gap=15,reach=8,leave=2,packs=11} -- monsters and metres from the middle (every mix is played once), metres between packs, metres you walk while fighting before you have passed them, seconds of burning you leave them to, packs played (the first 2 only warm up)
local WALK=3.7 -- metres per second without boots
-- what one use of each skill does, from the calculator
local function read(s,get,B) local X,main={},nil
  local function hit(p,a) local o=get(p.g,a,false) return {d=one(o)/math.max(.05,num(o.HitChance or 100)/100), -- the calculator's damage already counts misses, and here every hit rolls for that
    r=num(o.AreaOfEffectRadiusMetres),ice=num(o.FreezeBuildupAvg),ig=math.min(1,num(o.IgniteChance)/100),igd=num(o.IgniteDPS),igt=num(o.IgniteDuration),chance=num(o.HitChance or 100)/100,o=o} end
  -- the Poison of one hit, see venom() in core.lua. s.most: how many regular ones count
  local function sicken(x,o) s.most=math.max(s.most,venom(x,o)) if x.kind then s.most=math.min(s.most,99) end return x end s.most=1
  for _,p in ipairs(s.parts) do if p.main then main=get(p.g,p.a,true) end end
  for i,p in ipairs(s.parts) do local x=p.mark and {d=0,r=0,ice=0,ig=0,igd=0,igt=0,chance=1,o=get(p.g,p.a,false)} or hit(p,p.a) X[i]=x local o=x.o x.p=p perks(p,x,get,B,s) sicken(x,o) if p.turns=="own" then sicken(x,get(p.g,p.a+4e4,false)) x.vk=0 end s.tough=num(o.EnemyAilmentThreshold)>0 and o.EnemyAilmentThreshold or s.tough or 1
    x.hands=p.hands x.d=x.d/p.hands if SNAKE[p.id] then local o=get(p.g,p.a+100*SNAKE[p.id],false) x.snake=sicken(hit(p,p.a+100*SNAKE[p.id]),o) x.snake.d=x.snake.d/p.hands x.snake.kind="necrotic" x.snake.name="the serpent" end
    if p.nova then x.nova=sicken(hit(p,p.nova),get(p.g,p.nova,false)) x.nova.name="Virulent Burst" end
    if s.emp and p.attack and not p.trap and not p.later then x.emp=one(get(p.g,p.a+5e4,false))/math.max(one(o),1) end
    x.t=usetime(o,p,main)*p.strikes
    x.cool=cooltime(o,p,B) x.uses=x.cool>0 and p.uses+(p.trap and B.trapuse or 0)+(B.use or 0) or 1
    x.store=num(o.PhysicalStoredCombinedAvg)*RULE.impale*(1+(p.inc+(B.mag or 0)+(p.spell and B.spell or 0))/100)*p.more x.takes=p.takes>0 and p.takes+(B.more or 0)/100 or 0
    x.reach=1+(p.proj and num(o.ChainMax)+num(o.PierceCount) or 0) x.shots=math.max(1,p.proj and num(o.ProjectileCount) or 1) x.pierce=num(o.PierceCount) x.reach=x.reach*x.shots x.again=p.trap and ((B.rearm or 0)+p.rearm)/100 or 0
    x.cost=p.cost or num(o.ManaCost) x.delay=p.trap and RULE.arm+.2 or p.later and math.max(num(o.Duration),num(o.DetonationTime)) or 0 -- .2: the flight of a trap
    if p.cloud then x.blast=hit(p,p.a+100*p.cloud) x.knives=num(o.ProjectileCount) end
    if p.extra then x.small=hit(p,p.a+100*p.extra.part) end if p.pop then x.ice2,x.fire2=hit(p,p.a+100*p.pop.freeze),hit(p,p.a+100*p.pop.ignite) end if p.frag then x.frag=hit(p,p.frag) end
    if s.stealth and p.attack and not p.trap and not p.stealth then local y=hit(p,p.a+1e4) local two=p.both and num(o.OffHand and o.OffHand.AverageDamage)>0 x.amb=y.d/p.hands/math.max(x.d,1)*(two and p.both or 1) x.two=two end end
  X.main=main X.buff={} for _,y in ipairs(s.after or {}) do for _,p in ipairs(s.parts) do if p.main then X.buff[#X.buff+1]={y[2],one(get(p.g,p.a+1e4*y[1],false))/math.max(one(main),1)-1,0} end end end
  if s.kind=="pack" and HERALD then local h=hit({g=HERALD.g},HERALD.a+1e5+200) if h.d>0 then X.herald=h end end
  if s.tox then local p=s.tox local o=get(p.g,p.a,false) X.tox=sicken(hit(p,p.a),o) X.tox.cool,X.tox.time,X.tox.blast=num(o.Cooldown),num(o.Duration)>0 and o.Duration or 4,hit(p,p.a+100*CLOUD.ReleaseToxinsPlayer) end
  return X end
-- damage left for the k-th further enemy: first a direct hit of each projectile, then pierced ones, then chained ones. Support gems can make the last two weaker.
function share(k,x) if k<x.shots then return 1 end return (x.pierce>0 and x.p.pierced or 1)*(k<x.shots*(1+x.pierce) and 1 or x.p.chained) end
local function play(s,X,B,boss,log) local from,who=log and {},"" s.from=from
  local now,mobs,later,main={},0 now=0 local mob,hid,dark,shades,entered,total,power,nova,novas,fought={},false,0,{},false,0,0,nil,0,false local charge,mark={},nil for i,x in ipairs(X) do charge[i]=x.uses if x.p.mark then mark=x.p.mark end end local wait,gas={},{} -- traps and gas clouds on the ground
  local tc=1e9 local nth,pulls,full,went,sicked=0,{},RULE.impales+(B.impales or 0),0,0 -- traps thrown since you hid, Impales taken out, the most an enemy can have, traps that went off, Poisons you left
  if B.darkregen then dark=RULE.darkmax+(B.dark or 0) end
  for _,b in ipairs(X.buff) do b[3]=0 end -- X is used again for the next combo
  local begin=0 local function say(...) if log then log(now-begin,string.format(...)) end end
  local function dist(a,b) return math.sqrt((a.x-b.x)^2+(a.y-b.y)^2) end local function near(c,r) local t={} for _,m in ipairs(mob) do if m.life>0 and dist(m,c)<=r+1e-9 then t[#t+1]=m end end return t end
  local function alive() local n=0 for _,m in ipairs(mob) do if m.life>0 then n=n+1 end end return n end
  -- packs count a 30% chance as 0.3 of a hit, so that two passives always compare the same way. A boss fight is long enough to roll it.
  local seed=1 local function odds(k) if not boss or k<=0 or k>=1 then return math.min(1,k) end seed=seed*16807%2147483647 return seed/2147483647<k and 1 or 0 end
  local hurt local spook,amb=-1,false -- until when a Shade haunts the boss, and if this press is an Ambush
  local function die(m,byhit,herald) if boss then return end local ail=ill(m.v,now)+m.ig+(now<m.ice_until and 1 or 0) if B.catalyst then local low for i,x in ipairs(X) do if x.p.trap then local d=low and charge[i]/x.uses-charge[low]/X[low].uses or -1 if d<-1e-9 or d<1e-9 and x.p.name<X[low].p.name then low=i end end end if low then charge[low]=math.min(X[low].uses,charge[low]+B.catalyst/100*ail) end end
    if not hid then for i,x in ipairs(X) do if x.p.resets and charge[i]<1 then charge[i]=1 end end end
    if X.herald and byhit and not herald and now<m.ice_until then for _,y in ipairs(near(m,X.herald.r)) do hurt(y,X.herald.d,true,true) end end end -- a frozen enemy killed by a hit shatters
  function hurt(m,d,byhit,herald) if m.life<=0 then return end total=total+math.min(d,m.life) if from then from[who]=(from[who] or 0)+math.min(d,m.life) end m.life=m.life-d if m.life<=0 then die(m,byhit,herald) end end
  local function strike(m,x,w,times,src) who=x.p and x.p.name or x.name or "blast" if m.life<=0 then return end w=w*odds(x.chance) if w<=0 then return end src=src or x local up=1 for _,b in ipairs(X.buff) do if now<b[3] then up=up+b[2] end end if now<m.weak then up=up+RULE.intimidate end local d=x.d*w*(times or 1)*up local n=0
    wither(m.wet,m.v,now,odds(w),B,amb) local haunt=B.haunted and boss and now<spook and 1+RULE.haunted or 1 -- ponytail: nothing on packs, where a Shade stands next to few of them
    -- Spectral Impales come out first. What is taken out adds to the hit, and so to its Poison.
    local sick,extra=ill(m.v,now),0 if src.takes and src.takes>0 and m.imp+m.ghost>0 then local g=math.min(m.ghost,src.takes*w) n=math.min(m.imp,src.takes*w-g) extra=g*m.gstore+n*m.store d=d+extra*src.keep m.imp=m.imp-n m.ghost=m.ghost-g pulls[#pulls+1]={now,n+g}
      if g>0 then for _,y in ipairs(near(m,RULE.burstradius)) do hurt(y,g*m.gstore*RULE.spectral*src.keep) if sick>0 then y.wound=math.min(RULE.wounds,y.wound+g*sick) end end end end
    if x.vd and x.vd>0 then local much=x.vd*haunt*((times or 1)*up+extra/w/x.pre)*(1+(x.fest or 0)*(m.imp+m.ghost)) sicked=sicked+x.vk*w local turns=src.p and src.p.turns
      if turns then local before=0 for _,v in ipairs(m.v) do if not v[5] and v[3]>now then before=before+v[1]*w end end local own=turns=="own" local left=turn(m.v,now,math.min(1,w),own and much or nil,own and x.vt or nil) m.turned={before,much,x.vt}
        if x.snake and left>=(x.p and x.p.lure or .1)*s.tough*(boss and 1 or .1) then for _=1,2*x.hands do for _,y in ipairs(boss and {m} or near(m,x.snake.r)) do strike(y,x.snake,1,1,{takes=src.takes,keep=src.keep}) end end end end
      if x.vk>0 then infect(m.v,s.most,odds(x.vk*w),much,now,x.vt,x.kind) end
    elseif x.snake then local left=turn(m.v,now,math.min(1,w)) if left>=(x.p and x.p.lure or .1)*s.tough*(boss and 1 or .1) then for _=1,2*x.hands do for _,y in ipairs(boss and {m} or near(m,x.snake.r)) do strike(y,x.snake,1,1,{takes=src.takes,keep=src.keep}) end end end end
    if x.ig>0 then m.ig,m.igd,m.igt=kindle(m.ig,m.igd,m.igt,now,odds(x.ig*w),x.igd,x.igt) end
    if src.p and src.p.puts>0 then local k,store=src.p.put*w,src.store*swell(src.p,B,m.v,now,pulls) if B.ghost then m.gstore=(m.gstore*m.ghost+store*k)/(m.ghost+k) m.ghost=math.min(full,m.ghost+k) else m.store=(m.store*m.imp+store*k)/(m.imp+k) m.imp=math.min(full,m.imp+k) end end
    if now>=m.ice_until and now>=m.rest then m.ice=m.ice+x.ice*w*(1+(mark or 0)/100) if m.ice>=(boss and mark and RULE.marked or 100) then m.ice=0 m.ice_until=now+RULE.freeze m.rest=now+(boss and RULE.frozenrest or 0) m.pops=boss and RULE.bosspops or 1 say("frozen")
      for _,b in ipairs(X.buff) do b[3]=now+b[1] end if B.intim then m.weak=now+B.intim end end end
    hurt(m,d,true) if n>0 and sick>0 then for _,y in ipairs(near(m,RULE.burstradius)) do hurt(y,n*m.store*sick*RULE.burst*src.keep) y.wound=math.min(RULE.wounds,y.wound+n*sick) end end return n end
  local function middle(r) local best,c=0,nil for _,m in ipairs(mob) do if m.life>0 then local n=#near(m,r) if n>best then best,c=n,m end end end return c end
  local function area(x,c,w,times) local taken=0 for _,m in ipairs(near(c,x.r)) do local frozen,lit=now<m.ice_until and m.pops>0,m.ig
      taken=taken+(strike(m,x,w,times) or 0)
      if x.small then strike(m,x.small,w*x.p.extra.n*(boss and 1 or (x.small.r/x.r)^2),1,{}) end
      if x.ice2 and frozen then m.pops=m.pops-w if m.pops<=0 then m.ice_until=0 end for _,y in ipairs(near(m,x.ice2.r)) do strike(y,x.ice2,w,1,{}) end end
      if x.fire2 and lit>0 then m.ig=lit*(1-w) for _,y in ipairs(boss and {m} or near(m,x.fire2.r)) do strike(y,x.fire2,w*lit,1,{}) end end end
    if x.frag and taken>0 then local y=middle(x.frag.r) if y then for _,z in ipairs(near(y,x.frag.r)) do strike(z,x.frag,math.min(boss and w or 99,taken),1,{}) end end end end
  -- Pestilent Volley: a knife for each of the enemies closest to the thick of the pack. One in a Poisoned enemy makes a bigger blast and leaves a cloud, which spreads the Poison.
  -- ponytail: the cloud poisons who stands in it when it appears, and an enemy holds one cloud at a time
  local function volley(x) local c=middle(2) if not c then return end local t=near(c,99) table.sort(t,function(a,b) return dist(a,c)<dist(b,c) end)
    for k=1,boss and RULE.knives or math.min(#t,x.knives) do local m=t[boss and 1 or k] local sick,best,at=ill(m.v,now),nil,{x=m.x,y=m.y} for _,v in ipairs(m.v) do if v[3]>now and (not best or v[2]>best[2]) then best=v end end best=best and {best[2],best[4]}
      for _,y in ipairs(near(at,x.r+x.p.wide)) do strike(y,x,dist(y,at)<=x.r and 1 or sick,1) end
      if sick>0 and k<=(boss and RULE.clouds or 99) then for _,y in ipairs(near(at,x.r+x.p.wide)) do infect(y.v,s.most,sick,best[1],now,best[2],"gas") end
        for j=#gas,1,-1 do if gas[j].m==m then table.remove(gas,j) end end gas[#gas+1]={x=at.x,y=at.y,m=boss and k or m,sick=sick,r=x.r+x.p.wide,born=now,b=x.blast} end end end
  -- a Detonator sets off the clouds it touches. They grow by 20% a second, up to 80%.
  local function boom(c,r) for j=#gas,1,-1 do local q=gas[j] local big=q.r*(1+math.min(.8,.2*(now-q.born))) if now-q.born>(q.time or RULE.cloudtime) then table.remove(gas,j) elseif dist(q,c)<=r+big then table.remove(gas,j) for _,y in ipairs(near(q,big)) do strike(y,{d=q.b.d,ig=q.b.ig,igd=q.b.igd,igt=q.b.igt,ice=0,chance=q.b.chance,name="gas blast"},q.sick,1,{}) end end end end
  local function land(i,w,k) local x=X[i] if x.p.trap then went=went+w end if x.p.cloud then local n=alive() volley(x) say("%s goes off: %d of %d dead, %d clouds",x.p.name,#mob-alive(),#mob,#gas) return end local c=middle(math.max(x.r,.1)) local q=X.tox if c and q and x.p.trap and tc>=q.cool-1e-9 then tc=0 for _,y in ipairs(near(c,q.r)) do infect(y.v,s.most,q.vk,q.vd,now,q.vt,"gas") end gas[#gas+1]={x=c.x,y=c.y,sick=1,r=q.r,born=now,b=q.blast,time=q.time} end
    if c then if x.p.boom then boom(c,x.r) end local n=alive() area(x,c,w,k and (k==1 and x.first or 1)*(1+(B["lk"..k] or 0)/100*(x.luck-1))) say("%s goes off: %d of %d dead",x.p.name,#mob-alive(),#mob) end end
  local function tick(dt) dark=math.min(RULE.darkmax+(B.dark or 0),dark+(B.darkregen or 0)*dt) for _,m in ipairs(mob) do if m.life>0 then local d=#m.v>0 and bane(m.v,now,dt)*(1+m.wound*RULE.wound) or 0 if m.ig>0 then d=d+m.ig*m.igd*math.max(0,math.min(dt,m.igt-now)) end d=d*wilt(m.wet,now,dt,B)
        now=now+dt if m.igt<=now then m.ig,m.igd=0,0 end m.wound=math.max(0,m.wound*(1-dt/RULE.woundtime)) if d>0 then who="burn and poison" hurt(m,d) end now=now-dt end end
    if not hid then tc=tc+dt for i,x in ipairs(X) do if x.cool>0 then charge[i]=math.min(x.uses,charge[i]+dt/x.cool) end end end now=now+dt end
  -- time passes, and traps go off on the way
  local function pass(dt) local till=now+dt while true do local k for i,q in ipairs(wait) do if not hid and q[1]<=till and (not k or q[1]<wait[k][1]) then k=i end end if not k then break end local q=table.remove(wait,k) tick(math.max(0,q[1]-now)) land(q[2],q[3],q[5]) local k=q[3]==1 and odds(X[q[2]].again+(q[5] and B["re"..q[5]] or 0)/100) or 0 if k>0 then wait[#wait+1]={now+RULE.rearm,q[2],k,true} end end tick(math.max(0,till-now)) end
  local spent=0 local function press(i) local x=X[i] local p=x.p spent=spent+x.cost if x.cool>0 then charge[i]=charge[i]-1 end local quiet=hid and p.quiet local out=hid and not (p.stealth or p.trap or p.mark or p.ismark or p.quiet) if out then hid=false end local miss=boss and out and odds(RULE.slip)>0 pass(x.t)
    amb=out and p.attack and not miss if p.stealth then local first=not hid if first then nth=0 end spook=now+RULE.shadetime*(1+(B.shadetime or 0)/100) hid=true dark=math.min(RULE.darkmax+(B.dark or 0),dark+(first and p.dark or 0)) shades[#shades+1]=now+RULE.shadetime*(1+(B.shadetime or 0)/100) if #shades>RULE.shades+(B.shades or 0) then table.remove(shades,1) end for j,y in ipairs(X) do if y.p.trap and first then charge[j]=math.min(y.uses,charge[j]+1) end end if boss then strike(mob[1],x,1) end say("%s: hidden, %d Darkness",p.name,dark) return end
    if x.delay>0 then if out then dark=0 shades={} end if hid and p.trap then nth=nth+1 end wait[#wait+1]={now+x.delay,i,1,false,hid and p.trap and nth or nil} say(p.trap and "%s thrown" or "%s placed",p.name) return end if p.mark or p.ismark then return end
    if p.emp then power=p.emp say("%s: %d stronger attacks",p.name,power) return end
    if quiet then if p.puts>0 then local t=near(mob[1],99) for k=1,math.min(#t,boss and 1 or x.shots) do local m,n=t[k],(boss and RULE.fanhidden or 1)*p.put m.gstore=(m.gstore*m.ghost+x.store/p.more*swell(p,B,m.v,now,pulls)*n)/(m.ghost+n) m.ghost=math.min(full,m.ghost+n) end end say("%s from Stealth",p.name) return end
    -- Virulent Burst: with the next melee attacks after Viper Strike came out of Stealth, and when Viper Strike dashes to a new pack
    local boom2=novas>0 and p.melee and p.attack and nova or x.nova and not boss and not fought and x.nova if novas>0 and p.melee and p.attack then novas=novas-1 end if out and not miss and x.nova then nova,novas=x.nova,p.novas end fought=true
    local function ring(m) if boom2 then for _,y in ipairs(near(m,boom2.r)) do strike(y,boom2,1,1,{takes=x.takes,keep=x.keep}) end end end
    local times,many=1,p.hands*(boss and p.fan or 1) if miss then dark=0 shades={} elseif out then if p.attack then times=x.amb*(1+dark*RULE.darkness*(1+(B.darkeff or 0)/100)) if p.melee then local n=0 for _,e in ipairs(shades) do if boss or e>now then n=n+1 end end times=times*(1+n*RULE.echo*x.shader) end if not boss then times=1+(times-1)*(1-RULE.slip) end say("%s out of Stealth: %.1f times the damage",p.name,times) dark=0 end shades={} end if power>0 and x.emp then power=power-1 times=times*x.emp end
    if x.r>0 then local c=middle(x.r) or mob[1] for _=1,many do area(x,c,1,times) end ring(c) elseif alive()>0 then local m for _,y in ipairs(mob) do if y.life>0 and (not m or ill(y.v,now)>ill(m.v,now)+1e-9) then m=y end end
      local left={} for _,y in ipairs(near(m,RULE.chain)) do if y~=m then left[#left+1]=y end end table.sort(left,function(a,b) return dist(a,m)<dist(b,m) end)
      local sick=ill(m.v,now) m.turned=nil for _=1,many do strike(m,x,1,times) end local turned=m.turned ring(m) if x.two and times>1 and x.takes>0 and m.imp>0 then local n=math.min(m.imp,x.takes) hurt(m,n*m.store*x.keep*(1+RULE.burst*sick),true) m.imp=m.imp-n end -- the second weapon's hit
      local function part(k) return times*share(k,x) end
      local more,odd=math.floor(x.reach-1+1e-9),(x.reach-1)%1 for k=1,math.min(#left,more) do strike(left[k],x,1,part(k)) end if odd>1e-6 and left[more+1] then strike(left[more+1],x,odd,part(more)) end
      for k=more+1,math.min(#left,more+p.chains) do local y=left[k] if y.life>0 and sick>0 then strike(y,x,sick,part(k)) end end
      -- Cobra Lash leaves as many Necrotic Poisons on everyone it hits after that
      if turned and p.turns=="own" then for k=1,math.min(#left,more+p.chains) do infect(left[k].v,s.most,turned[1]*(k<=more and 1 or sick),turned[2],now,turned[3],"necrotic") end end end
    say("%s: %d of %d dead",p.name,#mob-alive(),#mob) end
  local function fresh(life,k) mob={} local n,far=boss and 1 or PACK.n[math.floor(k/3)%3+1],PACK.spread[k%3+1] for i=1,n do local r,a=far*math.sqrt((i-.5)/n),i*2.4 mob[i]={x=r*math.cos(a),y=r*math.sin(a),life=life*(boss and 1 or (.7+.8*((i*.618+k*.37)%1))),imp=0,store=0,ghost=0,gstore=0,v={},ig=0,igd=0,igt=0,ice=0,ice_until=-1,rest=0,pops=1,weak=-1,wound=0,wet={}} mob[i].v.one,mob[i].v.re=B.onepoison,B.relapse and B.relapse/100 end end
  if boss then local time=0 for _=1,60 do fresh(1e18,0) wait,gas,shades,pulls,hid,dark,power,novas,nth={},{},{},{},false,B.darkregen and RULE.darkmax+(B.dark or 0) or 0,0,0,0 tc=1e9 for i,x in ipairs(X) do charge[i]=x.uses end for _,b in ipairs(X.buff) do b[3]=0 end begin=now repeat for at,i in ipairs(s.seq) do if i<0 then pass(-i) else local tries,need=0,1 if X[i].p.stealth and not hid then for j=at+1,#s.seq do local y=s.seq[j]>0 and X[s.seq[j]].p if y and y.stealth then need=need+1 elseif y and not y.trap and not y.ismark then break end end need=math.min(need,X[i].uses) end
        while X[i].cool>0 and charge[i]<need-1e-9 and tries<4e3 do pass(.01) tries=tries+1 end press(i) end end until now-begin>=RULE.fight time=time+now-begin end return total/time end -- the same fight 60 times over
  local speed=WALK*math.max(.3,num(X.main.EffectiveMovementSpeedMod)) local sum,kill,cnt,paid,dead=0,0,0,0,0 local fill for _,i in ipairs(s.seq) do if i>0 and X[i].cool==0 then fill=i end end
  local LIFE=data.monsterLifeTable[math.min(100,build.characterLevel)]
  for k=1,PACK.packs do fought=false fresh(LIFE,k) wait,gas={},{} local start,had,walked,step,seen=now,spent,0,0,k==PACK.packs-1 and log local keep=log log=seen begin=now
    local function over() for _,m in ipairs(mob) do if m.life>0 and bane(m.v,now,PACK.leave,true)+m.ig*m.igd*math.min(PACK.leave,math.max(0,m.igt-now))<m.life then return false end end return true end
    while not over() and now-start<30 do step=step+1 local i=s.seq[step] if step>#s.seq then i=fill if not i then i=s.seq[(step-1)%#s.seq+1] end end local t0,f=now,1
      if i<0 then pass(-i) elseif X[i].cool==0 or charge[i]>=1-1e-9 then f=X[i].p.move press(i) walked=walked+X[i].p.dash elseif step>#s.seq then pass(.1) end walked=walked+(now-t0)*f*speed end
    local fight=now-start hid=false if alive()>0 then say("walk on, the last %d burn to death",alive()) end local rest=(PACK.gap-math.min(walked,PACK.reach))/speed pass(rest) log=keep if k>2 then sum,kill,cnt,paid,dead=sum+fight+rest,kill+fight,cnt+1,paid+spent-had,dead+#mob end end
  -- with no mana left you walk until you can pay for the next pack
  local o=X.main local need=paid-dead*num(o.ManaOnKill) local wait=FREEMANA and 0 or need/math.max(.1,num(o.ManaRegenRecovery)) s.count={math.min(5,math.floor(went/now*8+.5)),math.min(10,math.floor(sicked/now*4+.5))} return 60*cnt/math.max(sum,wait),kill/cnt,fill and X[fill].p.name,paid/cnt,wait>sum and (wait-sum)/cnt or nil end
function packs(s,get,ov,log) local B=s.B or impbonus(ov) return counting(s,function() local X=not(USES and s.tally) and s.X or read(s,get,B) local n,kill,fill,cost,wait=play(s,X,B,false,log) s.pack={perminute=n,kill=kill,fill=fill,cost=cost,wait=wait} return n,X.main,s.count end) end
function replay(s,get,ov,log) local B=s.B or impbonus(ov) if not s.shards then loopdmg(s,get,ov) end SHARDS,TALLY=s.shards,s.tally local X=read(s,get,B) SHARDS=0 TALLY={0,0} return play(s,X,B,true,log)*s.pay end
function packread(s,get) s.X=nil s.X=read(s,get,s.B or impbonus({})) end
