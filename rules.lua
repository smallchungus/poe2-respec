-- Every game rule the combo math uses. The numbers are read out of the game's own popup texts, which come with Path of Building.
-- When a patch changes a text, the pattern stops fitting and the calculator names the rule, instead of scoring with an old number.
local TEXT=LoadModule("Data/KeywordPopups")
local function text(id) return ((TEXT[id] and TEXT[id].description or ""):gsub("%[[^%]|]*|([^%]]*)%]","%1"):gsub("[%[%]]",""):gsub("%s+"," ")) end
local function read(id,pattern) local v=text(id):match(pattern) return v and (tonumber(v) or true) or error("USERMSG The game's text about "..id.." has changed, so a combo rule has to be checked: "..pattern,0) end
RULE={
  impale=read("Impale","stores (%d+)%% of the Pre%-mitigation Physical")/100, -- share of the hit an Impale stores
  impales=read("Impale","maximum of (%d+) Impale"), -- most on one enemy
  burst=read("Impale","equal to (%d+)%% of the stored damage")/100, spectral=read("SpectralImpale","equal to (%d+)%% of the stored damage")/100, burstradius=read("Impale","within ([%d.]+) metres"), -- taking one out of a Poisoned enemy
  wound=read("FesteringWounds","(%d+)%% more")/100, wounds=read("FesteringWounds","up to (%d+)"), woundtime=read("FesteringWounds","lasts for (%d+) seconds"),
  darkness=read("Darkness","deal (%d+)%% more damage per")/100, darkmax=read("Darkness","have (%d+) maximum Darkness"),
  shades=read("Shade","Limit of (%d+)"), shadetime=read("Shade","duration of (%d+) seconds"),
  freeze=read("Freeze","lasts (%d+) seconds on non%-players"), bosspops=1+read("Freeze","or (%d+) additional times from Unique"),
  power=read("Power","Unique monsters always have (%d+) Power"), -- what a boss counts as for warcries
  intimidate=read("Intimidate","inflicts (%d+)%% increased damage taken")/100,
  wither=read("Withered","applies (%d+)%% increased Damage Over Time Taken")/100, withers=read("Withered","up to (%d+) times"), haunted=read("Haunted","deal (%d+)%% more damage over time")/100,
  echo=1-read("Echo","deals (%d+)%% less damage")/100, -- a Shade repeats a melee Ambush
  marked=read("PrimedFreeze","and Unique at (%d+)%%"), -- Freezing Mark: freeze buildup a boss needs
  sight=read("StolenSight","(%d+)%% increased Critical Hit Chance"),
  arm=read("Trap","arm ([%d.]+) seconds after landing"), chain=read("Chain","chaining distance of (%d+) metres"),
  -- rules without a number: the sentence has to be there
  read("Stealth","(Cooldowns do not recover while in Stealth)"), read("Stealth","(regain one cooldown use upon entering Stealth)"), read("Stealth","(exceptions which do not break Stealth)"), read("Stealth","(will not be Triggered by enemies while you are in Stealth)"),
  read("Ambushing","(causes you to break Stealth)"), read("Impale","(Each Extracting Hit Extracts a single Impale)"), read("Impale","(that can inflict Impale cannot Extract Impale)"), read("Shatter","(Shatter when killed)"),
  -- out of the game's tables, which come with Path of Building too
  frozenrest=data.gameConstants.FreezeModifierDuration, -- seconds in which a boss that was frozen hardly builds up again
  rearm=4, -- seconds until a rearmed trap can go off again. The game's tables: TrapImplicitRearmAfterTime1
  relapse=data.gameConstants.AssasinNecroticPoisonDurationOverrideMs/1000, -- Lethal Venom: seconds that a Poison lasts when it comes back as a Necrotic one
  -- typed by hand, because the game's files do not say. Only a recording of a fight can prove these
  knives=4, clouds=1, -- Pestilent Volley on a boss: knives of the 6 that hit it, clouds they leave (the text does not say if it is one per knife)
  whirl=4, fan=4, fanhidden=8, -- knives of one use that hit the same boss: Whirling Blades, Ethereal Knives, and Ethereal Knives out of Stealth, which spread less
  fight=60, -- seconds a boss fight takes. Your mana has to last that long, without a flask
  slip=.4, -- a guess: how often a stab out of Stealth does not count as one, because the enemy moved or you were already seen. A combo that only works with it is worth less
  bars=3, -- a guess: how often a boss empties your life in that time, with flasks filling it again. Mana that takes hits for you is spent every time
  eclipse=5, -- seconds in which Eclipse has hardly drained your Darkness: the drain starts after 3 and speeds up
}
-- Pestilent Volley: seconds a cloud stays
for _,s in ipairs(data.skills.PestilentVolleyPlayer.statSets) do if s.label=="Gas Cloud" then for _,c in ipairs(s.constantStats) do if c[1]=="base_skill_effect_duration" then RULE.cloudtime=c[2]/1000 end end end end assert(RULE.cloudtime,"USERMSG The game's data about Pestilent Volley has changed, so a combo rule has to be checked: cloudtime")
