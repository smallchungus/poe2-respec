-- Every game rule the combo math uses. The numbers are read out of the game's own popup texts, which come with Path of Building.
-- When a patch changes a text, the pattern stops fitting and the calculator names the rule, instead of scoring with an old number.
local TEXT=LoadModule("Data/KeywordPopups")
local function text(id) return ((TEXT[id] and TEXT[id].description or ""):gsub("%[[^%]|]*|([^%]]*)%]","%1"):gsub("[%[%]]",""):gsub("%s+"," ")) end
function constant(skill,name) for _,s in ipairs(data.skills[skill].statSets) do for _,c in ipairs(s.constantStats or {}) do if c[1]==name then return c[2] end end end error("USERMSG The game's data about "..skill.." has changed, so a combo rule has to be checked: "..name,0) end
local function read(id,pattern) local v=text(id):match(pattern) return v and (tonumber(v) or true) or error("USERMSG The game's text about "..id.." has changed, so a combo rule has to be checked: "..pattern,0) end
RULE={
  impale=read("Impale","stores (%d+)%% of the Pre%-mitigation Physical")/100, -- share of the hit an Impale stores
  impales=read("Impale","maximum of (%d+) Impale"), -- most on one enemy
  burst=read("Impale","equal to (%d+)%% of the stored damage")/100, spectral=read("SpectralImpale","equal to (%d+)%% of the stored damage")/100, burstradius=read("Impale","within ([%d.]+) metres"), electric=read("ElectrifiedImpale","equal to (%d+)%% of the stored damage")/100, beam=read("ElectrifiedImpale","enemy within ([%d.]+) metres"), -- taking one out of a Poisoned enemy
  wound=read("FesteringWounds","(%d+)%% more")/100, wounds=read("FesteringWounds","up to (%d+)"), woundtime=read("FesteringWounds","lasts for (%d+) seconds"),
  darkness=read("Darkness","deal (%d+)%% more damage per")/100, darkmax=read("Darkness","have (%d+) maximum Darkness"),
  recent=read("Recently","past (%d+) seconds"), engulf=constant("EngulfedInDarknessPlayer","base_skill_effect_duration")/1000, gulps=1+read("EngulfedInDarkness","or (%d+) additional times from Unique"), -- how often it can be used up on a boss
  spin=2, read("Shade","(will cause your Shades to Echo that Attack)"), -- Shadow Extraction: "Hitting targets around you twice"
  shades=read("Shade","Limit of (%d+)"), shadetime=read("Shade","duration of (%d+) seconds"),
  freeze=read("Freeze","lasts (%d+) seconds on non%-players"), bosspops=1+read("Freeze","or (%d+) additional times from Unique"),
  shock=read("Shock","take (%d+)%% increased damage")/100, shocktime=read("Shock","or (%d+) seconds on non%-players"),
  power=read("Power","Unique monsters always have (%d+) Power"), -- what a boss counts as for warcries
  intimidate=read("Intimidate","inflicts (%d+)%% increased damage taken")/100, cowed=read("Intimidate","and (%d+)%% reduced damage dealt")/100, cowedtime=read("Intimidate","default duration of (%d+) seconds"),
  hulk={read("HulkingForm","(%d+)%% increased Maximum Life").."%% increased maximum Life","Gain "..read("HulkingForm","Gain (%d+)%% of Damage as Extra Physical").."%% of Damage as Extra Physical Damage",read("HulkingForm","(%d+)%% increased Area of Effect for Attacks").."%% increased Area of Effect for Attacks"},
  wither=read("Withered","applies (%d+)%% increased Damage Over Time Taken")/100, withers=read("Withered","up to (%d+) times"), haunted=read("Haunted","deal (%d+)%% more damage over time")/100,
  echo=1-read("Echo","deals (%d+)%% less damage")/100, -- a Shade repeats a melee Ambush
  marked=read("PrimedFreeze","and Unique at (%d+)%%"), -- Freezing Mark: freeze buildup a boss needs
  sight=read("StolenSight","(%d+)%% increased Critical Hit Chance"),
  traps=read("Trap","Your Trap Limit is (%d+)"), broken=read("ArmourBreak","take (%d+)%% increased Physical damage from Hits")/100, brokentime=read("ArmourBreak","Fully Broken for (%d+) seconds"),
  glorytime=read("Glory","once every ([%d.]+) seconds per monster"), -- a skill gets Glory for a hit, as much as the Power of the enemy
  -- Nightmare, see moods.lua
  dread=constant("NightmarePlayer","active_skill_requires_X_glory"), dreadgain=constant("NightmarePlayer","gain_X_glory_when_a_shade_is_created"), dreadloss=read("Glory","lose (%d+) Glory per second"), dreadrest=read("Glory","gained Glory in the past (%d+) seconds"), read("Glory","(cannot gain Glory for a Skill while any instance of that Skill is active)"), fed=constant("NightmarePlayer","demon_shade_buff_damage_+%_per_darkness_consumed"), fedtime=constant("NightmarePlayer","demon_shade_infusion_duration_ms")/1000,
  arm=read("Trap","arm ([%d.]+) seconds after landing"), chain=read("Chain","chaining distance of (%d+) metres"),
  -- Blade Vortex. hold: Impales it takes out before you can let go, and that is one press. spinup: how long it takes to start and stop, in uses. turns: how often a blade comes round in a second. tough: how much of a hit a blade spends on an enemy of a pack
  hold=constant("BladeVortexPlayer","channel_start_lock_cancelling_of_attack_time_%")/100, spinup=(constant("BladeVortexPlayer","channel_start_duration_as_%_of_use_time")+constant("BladeVortexPlayer","channel_end_duration_as_%_of_use_time"))/100, turns=constant("BladeVortexPlayer","blade_vortex_blade_rotation_degrees_per_second")/360, orbit=constant("BladeVortexPlayer","active_skill_base_secondary_area_of_effect_radius")/10,
  vortexdual=1+constant("BladeVortexPlayer","active_skill_attack_speed_+%_final_while_dual_wielding")/100, vortexmore=constant("BladeVortexPlayer","blade_vortex_damage_+%_final_per_additional_impale_extracted")/100, vortexghost=constant("BladeVortexPlayer","blade_vortex_spectral_blades_gain_damage_%_as_chaos")/100, vortexrot=1+constant("BladeVortexPlayer","blade_vortex_poisoned_blades_have_poison_effect_+%_final")/100,
  vortexmost=constant("BladeVortexPlayer","blade_vortex_number_of_segments"), vortexwalk=1+constant("BladeVortexPlayer","movement_speed_+%_final_while_performing_action")/100, plague=constant("PlagueBurstPlayer","active_skill_base_area_of_effect_radius")/10, plagued=constant("SupportBurstingPlaguePlayer","support_bursting_plague_max_value_%_of_max_life")/100, tough=1+constant("BladeVortexPlayer","blade_vortex_blade_hits_vs_normal_and_magic_monsters_use_+%_durability")/100,
  -- rules without a number: the sentence has to be there
  read("Stealth","(Cooldowns do not recover while in Stealth)"), read("Stealth","(regain one cooldown use upon entering Stealth)"), read("Stealth","(exceptions which do not break Stealth)"), read("Stealth","(will not be Triggered by enemies while you are in Stealth)"),
  read("Ambushing","(causes you to break Stealth)"), read("Impale","(Each Extracting Hit Extracts a single Impale)"), read("Impale","(that can inflict Impale cannot Extract Impale)"), read("Shatter","(Shatter when killed)"),
  -- out of the game's tables, which come with Path of Building too
  frozenrest=data.gameConstants.FreezeModifierDuration, -- seconds in which a boss that was frozen hardly builds up again
  rearm=4, -- seconds until a rearmed trap can go off again. The game's tables: TrapImplicitRearmAfterTime1
  relapse=data.gameConstants.AssasinNecroticPoisonDurationOverrideMs/1000, -- Lethal Venom: seconds that a Poison lasts when it comes back as a Necrotic one
  -- bonuses that come and go, see moods.lua
  blind=read("Blind","lasts for (%d+) seconds"), alert=data.gameConstants.HighAlertOnStealthBrokenDuration, weaks=read("CriticalWeakness","stack up to (%d+) times"), weaktime=read("CriticalWeakness","each stack lasts for (%d+) seconds"),
  tox=read("Neurotoxin","1%% for every (%d+)%% of the target")/100, toxmost=data.gameConstants.MaxNeurotoxinPercentAppliedPerHitVsUnique, toxgone=read("Neurotoxin","do not gain any for (%d+) seconds"), numb=read("Neurotoxin","Immobilises the target for (%d+) seconds"), numbed=read("Neurotoxin","takes (%d+)%% increased Chaos damage")/100, numbrest=read("Neurotoxin","immune to Neurotoxin for (%d+) seconds"),
  grown=1.5^.5, -- the serpent of Viper's Bite: 5% more area for each enemy it killed in this area, up to 50%. ponytail: it always has all of that on packs, which is true after the first 10 kills
  vamp=read("VampiricBoost","deal (%d+)%% more Physical"), splash=read("MeleeSplash","radius of Splash damage is ([%d.]+) metres"), deflect=read("Deflect","preventing (%d+)%%")/100,
  held=1+constant("IzarosPrototypePulsePlayer","izaros_prototype_triggered_hazards_damage_+%_final")/100, -- Izaro's Prototype: what a held Trap still deals when a pulse sets it off
  vent=constant("FragmentsOfThePastPlayer","ice_volcano_fires_projectiles_every_x_ms")/1000, ventfor=constant("FragmentsOfThePastPlayer","base_skill_effect_duration")/1000, -- Fragments of the Past: the volcano throws Ice Fragments this often, for this long
  goat=data.skills.CreateShadeScapegoatPlayer.levels[1].cooldown, slink=data.skills.IntoTheShadowsPlayer.levels[1].cooldown, -- seconds between two Shades of Scapegoat, and two times that Into the Shadows hides you
  read("HighAlert","(Unique monsters cannot be Blinded while on High Alert)"), read("CorruptedBlood","(equal amount of Corrupted Blood to double the amount of Life lost)"), read("ReapersTouch","(when Hitting a Normal or Magic target to give that Hit Culling Strike and infinite)"), read("VampiricBoost","(can Empower skills)"),
  streaks={{25,read("Killstreak","25: (%d+)%% More Evasion and Energy Shield"),"%d%% more Evasion Rating"},{25,read("Killstreak","25: (%d+)%% More"),"%d%% more maximum Energy Shield"},{150,read("Killstreak","150: (%d+)%% increased Damage"),"%d%% increased Damage"},{250,read("Killstreak","250: (%d+)%% increased Skill Speed"),"%d%% increased Skill Speed"},{450,read("Killstreak","450: (%d+)%% increased Movement Speed"),"%d%% increased Movement Speed"}}, -- what a Killstreak gives, and from how many
  streakcrit={600,read("Killstreak","600: Gain (%d+)%% increased Critical Hit chance per second up to 40%%")}, streakscare=350, read("Killstreak","350: (Intimidate enemies in your Presence on kill)"),
  -- counted in the game's files (gamedata/monsters.txt): how many of the 231 bosses are of a kind
  demons=19/231, undead=39/231, beasts=44/231, constructs=37/231, vary=.2, -- vary: hits of nearly every monster differ by 20% up or down
  -- what bosses throw at you, counted by tools/bosses.py: how much of their damage is of each type, how hard they hit next to a plain monster, and how much of it comes with a red flash. Every attack of a boss counts the same, since nothing says how often it uses which
  throws={{"Physical",.734},{"Fire",.106},{"Cold",.075},{"Lightning",.065},{"Chaos",.02}}, throw=3.77, flash=.154,
  -- typed by hand, because the game's files do not say. Only a recording of a fight can prove these
  hurt=5, -- a guess: seconds between two hits you take, for what happens when you are hit
  streak={300,700}, -- a guess: Killstreak at the end of an area in the campaign, and of a map from level 65. Packs get half, since they come before that
  vents=.5, -- a guess: how many of those throws hit the boss
  lava=.5, -- a guess: how many of the projectiles of Volcanic Eruption hit the one they come from. They land .5 to 1.5 metres away and reach 1 metre
  reaps=1, -- a guess: Reaper's Touch you have for each pack. A rare monster gives 5, and there is one in about five packs
  prowl=.7, -- a guess: how much of the time a demon of Nightmare has someone in reach. They run to the next enemy by themselves
  glory=.6, -- a guess: how full a Banner is when a boss fight starts. Packs fill it, and after 15 seconds without a hit it loses 2% a second
  stand=.5, -- a guess: how much of the time you can fight on a Leyline while there is one
  arc=.5, -- a guess: how many of the extra Traps of one throw reach the same boss. Since patch 1.0.1 they land far apart, so that they do not all hit one enemy
  knives=4, clouds=1, -- Pestilent Volley on a boss: knives of the 6 that hit it, clouds they leave (the text does not say if it is one per knife)
  whirl=4, fan=4, fanhidden=8, -- knives of one use that hit the same boss: Whirling Blades, Ethereal Knives, and Ethereal Knives out of Stealth, which spread less
  fight=10, -- seconds a usual boss fight takes. The damage is the average of it. 30 is a long one, 60 a really hard one
  plays=60, -- how many fights a check with real dice plays
  fade=.2, -- a guess: a boss dies up to this much sooner or later, so what you do then counts for less and less. Else a combo looks better for one last hit that just fits in
  long=60, -- seconds a long one takes. Your mana and your life have to last that long, without a flask
  pace={1,1.02,1.04,1.06}, -- a guess: how much longer your presses take than they could. One pace alone says that 1% more speed can be worth 8% more damage, when it is only luck that one more press fits in
  slip=.4, -- a guess: how often a stab out of Stealth does not count as one, because the enemy moved or you were already seen. A combo that only works with it is worth less
  full=.5, -- a guess: how much of the time you are on full life
  bars=3, -- a guess: how often a boss empties your life in that time, with flasks filling it again. Mana that takes hits for you is spent every time
  eclipse=5, -- seconds in which Eclipse has hardly drained your Darkness: the drain starts after 3 and speeds up
}
-- Pestilent Volley: seconds a cloud stays
for _,s in ipairs(data.skills.PestilentVolleyPlayer.statSets) do if s.label=="Gas Cloud" then for _,c in ipairs(s.constantStats) do if c[1]=="base_skill_effect_duration" then RULE.cloudtime=c[2]/1000 end end end end assert(RULE.cloudtime,"USERMSG The game's data about Pestilent Volley has changed, so a combo rule has to be checked: cloudtime")
