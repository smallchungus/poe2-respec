-- Bonuses that come and go during a fight, and what happens when the enemy hits you. The formula in core.lua and the play with dice in packs.lua each keep
-- their own H and call these functions at the same moments, so every rule stands here once.
-- H.shade: until when each Shade lasts. H.blind, H.hush: until when the enemy is Blinded, and Darkness you spent counts. H.weak: Critical Weakness as {how many, until}.
-- H.inc: critical hit chance that grows until you crit. H.tox: Neurotoxin in percent. H.numbt: seconds of the fight that it cannot act. H.hit: when the enemy hits you next.
-- What each condition gives while it holds. perks() in core.lua measures them for every skill.
MOODS={Omen="40% increased Critical Hit Chance",Hush="30% increased Chaos Damage",Boost=RULE.vamp.."% more Physical Damage",Rot="10% increased Magnitude of Poison you inflict",Primed="25% increased Critical Damage Bonus",Fed="30% increased Damage"}
function mood(boss,now) return {boss=boss,shade={},weak={},blind=-1,blinded=0,broke=-99,hush=-1,spent=0,inc=0,at=now,tox=0,toxat=-99,numb=-1,rest=-1,numbs=0,numbt=0,gloom=-1,gulps=0,boost=now,hit=now+RULE.hurt,goat=-99,slink=now,made=0,totem=-1,zap=0,zapd=0,zapt=-1,dread=boss and RULE.dread or 0,dreadat=now,reign=-1,fed=0,fedtill=-1} end
local function count(t,now) local n=0 for i=#t,1,-1 do if t[i][2]>now then n=n+t[i][1] else table.remove(t,i) end end return n end
function ghosts(H,now) return count(H.shade,now) end
function weaken(H,n,now) H.weak[#H.weak+1]={n,now+RULE.weaktime} end
-- You make a Shade. ponytail: it stands within 3 metres of the enemy
function conjure(H,B,now) count(H.shade,now) local t=H.shade H.made=H.made+1 t[#t+1]={1,now+RULE.shadetime*(1+(B.shadetime or 0)/100)} if #t>RULE.shades+(B.shades or 0) then table.remove(t,1) end if B.weakshade then weaken(H,B.weakshade,now) end if now>=H.reign then H.dread,H.dreadat=math.min(RULE.dread,dread(H,now)+RULE.dreadgain),now end end
-- Nightmare: every Shade you make fills its Glory, which goes down again after a while without one, and there is none while its demons are out. H.reign: until when they are. dread(): how much there is now.
-- ponytail: a boss fight starts with all of it. A Shade needs no enemy, so you can fill it at the door
function dread(H,now) return math.max(0,H.dread-RULE.dreadloss*math.max(0,now-H.dreadat-RULE.dreadrest)) end
-- It makes one more Shade and turns all of them into demons, which do not copy you any more. Gives how many. ponytail: they are taken to leave the Shade Limit to new Shades, since the text does not say
function unleash(H,B,p,now) conjure(H,B,now) local n=ghosts(H,now) H.shade,H.dread,H.reign={},0,now+p.whip.lasts return n end
-- how much stronger the demons are from Darkness you spent in the past 5 seconds. y.fed: what 30% more damage, from 10 Darkness, is worth to them
function fed(H,y,now) return now<H.fedtill and 1+y.fed*H.fed*RULE.fed/30 or 1 end
-- Shroud Blinds a boss, but not one on High Alert, so not within 8 seconds after you came out of Stealth. Other enemies it always Blinds.
function dazzle(H,B,now) if H.boss and now-H.broke<RULE.alert then return end local till=now+RULE.blind*(1+(B.blindtime or 0)/100) H.blinded=H.blinded+till-math.max(now,H.blind) H.blind=till end
-- Engulfed in Darkness: Z, which is H or one enemy of a pack, is Blinded for as long, and every Impale you leave in it gives 1 Darkness
-- ponytail: the blast at the end and the 3 Darkness it drops are left out
function engulf(H,Z,now) Z.gloom,Z.gulps=now+RULE.engulf,H.boss and RULE.gulps or 1 if H.boss and now-H.broke<RULE.alert then return end H.blinded=H.blinded+math.max(0,Z.gloom-math.max(now,H.blind)) H.blind=math.max(H.blind,Z.gloom) end
-- Shadow Assault: three strikes, and the third makes a Shade that dashes, and all your other Shades dash along. Out of Stealth the third comes at once. With two weapons the first and third hit with both.
-- Shadow Extraction: a hit on an enemy that is Engulfed in Darkness uses that up and makes a Shade that stabs. combo() says if this press can make one, and how many hits it has.
-- ponytail: another skill in between starts the three strikes over, Shadow Extraction uses up one per press, and what a Shade does by itself gets nothing from your Darkness
function combo(p,amb,again) if not p.three then return true,1 end p.step=amb and 3 or (again and p.step or 0)%(p.encore and 4 or 3)+1 return p.step>=3,p.dual and p.step~=2 and 2 or 1 end
-- Crescendo: the last strike comes twice, and the others are faster. The calculator gives every strike that speed, so the last ones take a bit longer than it says.
function rush(p,amb,again) return p.rush and (amb or (again and p.step or 0)%4>=2) and p.rush or 1 end
-- Z: H or one enemy of a pack. Gives how many Shades hit now.
function copies(H,B,p,Z,now) if p.three then conjure(H,B,now) return ghosts(H,now) end if now>=Z.gloom or Z.gulps<1 then return 0 end Z.gulps=Z.gulps-1 if Z.gulps<1 then Z.gloom=now end conjure(H,B,now) return 1 end
-- Cadence: every use in the past 4 seconds makes the next one faster, and too many of them make the skill rest. past: when it was used, past.rest: until when it rests. Gives the share of the time a use still takes
function brisk(p,past,now) if not p.beat then return 1 end for k=#past,1,-1 do if past[k]<=now-RULE.recent then table.remove(past,k) end end local n=#past past[n+1]=now if n+1>=p.beat[2] and not FREEMANA then past.rest=now+p.beat[3] end return 1/(1+p.beat[1]*math.min(n,p.beat[2])) end
-- Darkness that an Ambush spends, for passives that count it for 8 seconds
function spend(H,dark,now) if dark>0 then H.gone=(H.gone or 0)+dark H.spent,H.hush=math.min(30,dark),now+8 if now<H.reign then H.fed,H.fedtill=dark,now+RULE.fedtime end end end
-- The enemy hits you every RULE.hurt seconds. That can leave a Shade next to you (Scapegoat), or hide you (Into the Shadows): then it returns true.
function struck(H,B,now,hid) local out=false while H.hit<=now do local t=H.hit H.hit=t+RULE.hurt if not hid and not out then if B.goat and t-H.goat>=RULE.goat then H.goat=t conjure(H,B,t) end
    if B.slink and t>=H.slink then H.slink=t+RULE.slink/(1+(B.cdr or 0)/100) out=true conjure(H,B,t) end end end return out end
-- How much stronger the next hits of a skill are. w: what the conditions are worth to it, from perks(). emp: the hit is Empowered
function lift(H,B,w,now,hits,emp) local k=1 if w.sees and now<H.blind then k=1+w.sees end if w.weak and #H.weak>0 then k=k*(1+w.weak*math.min(RULE.weaks,count(H.weak,now))/RULE.weaks) end if w.hush and now<H.hush then k=k*(1+w.hush*H.spent/30) end if H.cow and now<H.cow then k=k*(1+H.cowed) end
  -- Sniper's Mark: the next critical hit takes it. H.snipe is how likely it is still there
  if w.snipe and (H.snipe or 0)>0 and w.crit>0 and hits>0 then local left=(1-w.crit)^hits k=k*(1+w.snipe*H.snipe*(1-left)/(w.crit*hits)) H.snipe=H.snipe*left end
  if w.boost and now>=H.boost then H.boost,emp=now+6,true k=k*(1+w.boost) end if emp and w.emp then k=k*(1+w.emp) end
  if w.omen then H.inc=math.min(40,H.inc+B.omen*(now-H.at)) k=k*(1+w.omen*H.inc/40) H.inc,H.at=H.inc*(1-w.crit)^hits,now end return k,emp end
-- Shock on Z, which is H or one enemy of a pack: zap is the chance that it has it, zapd how strong, zapt until when. jolt: n hits that Shock with chance c each. shocked: how much more damage it takes in the next dt seconds
function jolt(Z,c,d,n,now) if c>0 and n>0 then Z.zap,Z.zapd,Z.zapt=kindle(Z.zap,Z.zapd,Z.zapt,now,1-(1-math.min(1,c))^n,d,RULE.shocktime) end end
function shocked(Z,now,dt) if Z.zapt<=now then return 1 end return 1+RULE.shock*Z.zap*Z.zapd*(dt and dt>0 and math.min(dt,Z.zapt-now)/dt or 1) end
-- Neurotoxin: n explosions of d damage each. At 100% the enemy cannot act for 5 seconds and takes more Chaos damage, and after that it is immune for a while.
function sting(H,d,n,tough,now) if now<H.rest or n<=0 then return end if now-H.toxat>RULE.toxgone then H.tox=0 end H.toxat=now H.tox=H.tox+n*math.max(1,math.min(H.boss and RULE.toxmost or 100,d/tough/RULE.tox))
  if H.tox>=100 then H.tox,H.numb,H.numbs,H.numbt=0,now+RULE.numb,H.numbs+1,H.numbt+span(now+RULE.numb)-span(now) H.rest=H.numb+RULE.numbrest end end
function numbed(H,B,now,dt) return B.numb and 1+RULE.numbed*math.max(0,math.min(now+dt,H.numb)-now)/math.max(dt,1e-9) or 1 end
-- Izaro's Prototype holds your Traps, and every pulse sets all of them off again for 30% less. How many pulses a Trap thrown now still gets
function pulses(H,now) return now<H.totem and math.floor((H.totem-now)/H.pulse+1e-9) or 0 end
-- how often a Freeze can be popped
function mostpops(B,boss) return (boss and RULE.bosspops or 1)+(B.sapper and 1 or 0)+math.floor((B.rhythm or 0)/100*(boss and RULE.power or 1)*1000+.5)/1000 end
