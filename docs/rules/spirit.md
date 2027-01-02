# Every Spirit gem a dagger Shadow can use

What each one says in the game, and what the plan does with it. A ticked line is in the math. A line without a tick is not, and says why. Made by `python tools/rules.py`, so do not change it by hand.

## Nobody has looked (0)

## Missing (1)

### Herald of Thunder

Needs Shocked enemies. Matters only with Electrocution or Lightning damage. Gem level 4, 30 Spirit.

- While active, killing Shocked enemies with a non-Herald Attack Hit will cause subsequent Attack Hits to release lightning bolts which deal Attack damage to all surrounding enemies.
- [x] Lightning Bolts strike the targets of your next 2 Attack Hits / after killing a Shocked enemy with Attack damage
- [x] Can't be Evaded
- [x] Bolt impact radius is 1 metre
- [x] 100% of Bolt Physical Damage / Converted to Lightning Damage

## Counted (15)

### Attrition

The plan tries it with your Spirit. Gem level 4, 30 Spirit.

- While active, causes you to deal more Hit damage to Rare and Unique enemies the longer you've been fighting them, and gain Culling Strike against them once you've been fighting them for long enough.
- [x] You have Culling Strike against Rare and Unique enemies that have been in your Presence for a total of at least 36 seconds
- [x] You deal 1% more Hit damage to Rare and Unique enemies for every 2 seconds they have ever been in your Presence, up to 49%

### Blasphemy

The plan tries it with your Spirit, once with each of Despair, Vulnerability and Elemental Weakness in it, and only if that gem reaches the enemy's level. Enfeeble and Temporal Chains are left out, since they are for defence. Gem level 8.

- Turn socketed Curse skills into vile Auras, applying their effects to all nearby enemies.
- [x] Reserves 60 Spirit per socketed Curse
- [ ] Socketed Curse Skills apply in an Aura around you (left out: Only when something dies, and too small or too rare for the pack score)
- [x] Supported Curses have 46% less Magnitudes
- [x] Socketed Skills have +1 metre to base radius

### Cloak of Darkness

The plan tries it from gem level 14. The Darkness that an Ambush spends on a boss becomes Guard, which takes damage in place of your life. All of it is taken to be used up before it runs out. Gem level 14, 60 Spirit.

- Coalesce the shadows around you to protect you from harm. While active, any Darkness that you consume will be converted into Guard.
- [x] Gain 8 Guard per Darkness consumed
- [x] Guard duration is 4 seconds

### Grim Bargain

The plan tries it with your Spirit. You are taken to land a Critical Hit every 4 seconds. Gem level 8, 60 Spirit.

- You've made a dark deal with Prospero. While active, you gain Darkness regeneration when you Critically Hit and your Darkness is more powerful.
- [x] Regenerate 3 Darkness per second if you've / dealt a Critical Hit Recently
- [x] Skills that consume Darkness count as consuming 12% increased amount of Darkness

### Herald of Ash

The plan tries it with your Spirit. Only on packs. Gem level 4, 30 Spirit.

- While active, enemies you sufficiently Overkill with non-Herald Attacks will cause an explosion that Ignites nearby enemies based on the Overkill damage dealt.
- [x] Ignite surrounding enemies if Overkill damage is at least 20% of enemy's maximum Life
- [x] Always Ignites
- [x] Explosion radius is 1.2 metres
- [x] Ignites as though dealing 39% of / Overkill damage as unscalable Fire damage

### Herald of Ice

The plan tries it with your Spirit. Gem level 4, 30 Spirit.

- While active, Shattering an enemy with a non-Herald Attack Hit will cause an icy explosion that deals Attack damage to surrounding enemies.
- [x] Enemies you Shatter explode
- [x] Can't be Evaded
- [x] Explosion radius is 1.6 metres
- [x] 100% of Explosion Physical Damage / Converted to Cold Damage

### Herald of Plague

The plan tries it with your Spirit. Gem level 8, 30 Spirit.

- While active, killing a Poisoned enemy spreads its Poison to other nearby enemies, and has a chance to also Hinder them.
- [ ] 19% chance to Hinder enemies on spreading Poison to them (left out: Slows or marks the ground, which this score does not count)
- [x] Each Poison affecting enemies you kill is Spread to / 4 enemies within 1.6 metres

### Jagged Edge

The plan tries it with your Spirit. Gem level 4, 30 Spirit.

- While active, extracting Impales coats your Melee Weapons in shards. Each shard grants base Physical damage to your Melee Hits.
- [x] Grants 1 to 3 added Physical Damage with / Melee Attacks per Shard
- [x] Shard duration is 8 seconds
- [x] Maximum 11 shards

### Overwhelming Presence

The plan tries it with your Spirit. Bosses Freeze, Shock and burn sooner. Being easier to Stun is left out. Gem level 8, 30 Spirit.

- While active, emits an Aura that makes enemies in your Presence easier to Stun and inflict Elemental Ailments upon.
- [x] Enemies in your Presence have 19% less / Elemental Ailment Threshold
- [ ] Enemies in your Presence have 20% less Stun Threshold (left out: Needs a Heavy Stun, which this score does not count)

### Plague Bearer

The plan tries it with your Spirit. Gem level 4, 30 Spirit.

- While active, stores a portion of the Damage your Poisons are applying to targets. Using this Skill unleashes the stored Poison to damage and apply Necrotic Poison to enemies around you.
- [x] Stores 6% of damage per second of Poisons, up to 1980 / Deals unscalable Physical damage equal to the stored Poison
- [x] 100% chance to Poison on Hit
- [x] Poison inflicted is Necrotic (Necrotic Poison has no limit)
- [x] 80% less Stun buildup
- [x] Nova radius is 1.8 metres
- [x] Stored Poison grants up to 600% more Area of Effect

### Ravenous Swarm

The plan tries it with your Spirit. Enemies within 4 metres are always Poisoned after 1 second, and once all Armour is broken they take 25% more Physical damage from Hits for 15 seconds. The damage of the swarms is left out. Gem level 4, 30 Spirit.

- While active and enemies are present, swarms of insects emerge from your body to pursue nearby enemies. The swarms are untargetable Minions that Attack enemies poisoning them and Breaking their Armour.
- [x] Swarms Attack enemies within 4 metre radius of you
- [x] Spawn a new Swarm once every 0.5 seconds
- [ ] Modifiers to Cooldown Recovery Rate also apply to / Swarm spawning frequency (left out: How fast the swarms come back. The math starts with all of them)
- [x] Summons 4 Swarms

### Scrap Collector

The plan tries it with your Spirit. You are taken to pick up every scrap. Gem level 4, 30 Spirit.

- Scavenge the battlefield for scrap parts to use as explosives. While active, your Traps and Grenades leave behind Scrap Remnants when they detonate. Collecting Scraps will let you gain Ordnance which allow extra uses of your Trap and Grenade cooldowns.
- [x] 65% Surpassing Chance to spawn a Scrap Part Remnant when one of your Grenades or Traps Detonates
- [ ] Scrap Remnants last for 8 seconds (left out: Things to pick up after a kill)
- [x] Gain an Ordnance after collecting 4 Scrap Parts

### War Banner

The plan tries it with your Spirit. A boss gives 10 Glory for a hit, at most every half second, and it fills again while it stands. It starts 60% full, which is a guess. Nothing on packs. Gem level 4, 30 Spirit.

- While active, Attacking enemies builds Glory. When you have maximum Glory, you can place an inspiring Banner for a duration with an Aura that grants you and nearby Allies Attack damage, Attack speed and Accuracy.
- [x] This skill generates 50% less Glory from Unique Monsters
- [x] Requires 100 Glory to use
- [x] This skill generates 100% of Monster Power as Glory when you Hit with an Attack
- [x] Banner Aura radius is 5.1 metres
- [x] Aura grants 25% more Attack damage
- [x] Aura grants 50% increased Accuracy Rating
- [x] Aura grants 25% increased Attack Speed
- [x] Banner duration is 10 seconds

### Wind Dancer

The plan tries it with your Spirit. Gem level 4, 30 Spirit.

- While active, periodically grants stages of a buff that gives you more Evasion per stage. Being Hit by an Enemy while you have this buff consumes all stages to Trigger Gale Force, damaging and Knocking Back enemies around you.
- [x] 3 maximum stages
- [x] Gain a stage every 1.32 seconds (As many stages as you have on average between two hits on you)
- [x] 10% more Evasion Rating per stage / Lose all stages when Hit by an Enemy to Trigger Gale Force
- [x] Knocks Back Enemies
- [ ] Explosion radius is 1.6 metres (left out: Goes off when something hits you, and that damage is left out)
- [x] 100% more area of effect per stage lost
- [x] 50% more damage per stage lost
- [x] 25% more Knockback distance per stage lost

### Withering Presence

The plan tries it with your Spirit. Gem level 4, 30 Spirit.

- While active, emits an Aura that periodically Withers enemies in your Presence.
- [x] Withered duration is 6 seconds
- [x] Withers enemies in your Presence every 1.62 seconds

## Left out (46)

### Alchemist's Boon

Flask charges, and the score plays without flasks. Gem level 4, 30 Spirit.

- While active, grants you Flask charges passively and causes Life and Mana recovery from your Flasks to also apply to Allies in your Presence.
- 24% of recovery from your Flasks is also / granted to Allies in your Presence
- [x] Grants you 0.5 Flask charges per second

### Arcane Parry

Needs a Buckler to Parry. Gem level 4, 30 Spirit.

- While active, imbues your Parry with Arcane Force over time. When fully imbued, your next successful Parry will Trigger Arcane Wave, applying the Parried Debuff to all enemies Hit and enhancing your weapons with Mana Leech for a short duration.
- [x] Fully imbues your Parry in 4 seconds
- Modifiers to Cooldown Recovery Rate also apply to / Imbuement rate
- +4 metres to Parry Range while fully Imbued
- [x] 36 to 55 base Physical Damage
- [x] Inflicts Parried on Hit
- [x] Wave radius is 4 metres
- Grants the Arcane Enhancement Buff, causing you to Leech 7% of Physical Attack damage as Mana
- [x] Arcane Enhancement duration is 4 seconds

### Archmage

Needs Spells. Gem level 14, 100 Spirit.

- While active, causes your Non-Channelling Spells to cost additional mana and deal extra Lightning damage, both based on your maximum Mana.
- [x] Non-Channelling Spells Gain 4% of Damage as extra Lightning damage for each 100 maximum Mana you have
- [x] Non-Channelling Spells cost an additional 7.1% of your maximum Mana

### Arctic Armour

Only hurts enemies that hit you. Gem level 4, 30 Spirit.

- While active, conjures an icy barrier that gains stages over time. While the barrier has stages, Melee Attacks that hit you will remove a stage to cause a burst of ice that deals Cold Spell damage to the attacker.
- [x] Deals 34 to 52 Cold Damage
- [x] 300% more Magnitude of Chill inflicted
- [x] 200% more Freeze Buildup
- Gains a Stage every 0.98 seconds, up to a maximum of 3 Stages

### Barkskin

Armour from lost Energy Shield. The life score is about the first big hit. Gem level 8, 30 Spirit.

- While active, taking Hit damage from enemies to your Energy Shield causes you to gain Armour for a short duration. Armour gained from multiple Hits can stack. The total Armour gained from this Skill cannot exceed the Item Armour on your Equipped Armour Items.
- When Hit by an enemy, gain Armour equal to 52% of / Energy Shield lost
- [x] Buff duration is 6 seconds

### Barrier Invocation

Casts Spells for you, and these combos have none. Gem level 8, 30 Spirit.

- While active, gains Energy when your Energy Shield is damaged by Enemy Hits. Using the Invocation once sufficient Energy is gathered will consume the Energy to trigger socketed Spells, and can trigger them multiple times if it has enough Energy.
- When Hit by an Enemy, gain 1 Energy for each 10 Energy Shield lost to damage taken
- [x] 27% increased Energy gained
- [x] Maximum Energy is 500
- [x] Socketed Spells consume 10 Energy per 0.1 seconds of base cast time when Triggered

### Berserk

Needs Rage. Rage and Darkness push each other out. Gem level 14, 30 Spirit.

- While active, strengthens your Rage, but causes you to lose Life while not losing Rage.
- [x] Lose 0.1% of maximum Life per Rage per second while not losing Rage
- [x] Grants 49% increased Rage effect

### Blink

Replaces the dodge roll. No damage. Gem level 8, 60 Spirit.

- While active, replaces your dodge roll with a short-cooldown Spell that allows you to tunnel through space, instantly reappearing a medium distance away.
- [x] Must be active in both Weapon Sets
- Teleports 4.4 metres

### Briarpatch

Needs Spells. Gem level 4, 30 Spirit.

- While active, a portion of the Physical Attack damage you deal is stored. Casting a Spell uses the stored damage to create a patch of Thorny Ground that deals Spell damage to moving enemies.
- Modifiers to Thorns damage apply to this Skill's Spell damage
- Stores 1% of Physical Attack damage dealt, up to 64
- [x] Thorny Ground radius is 3 metres
- Limit 1 patch of Thorny Ground
- [x] Thorny Ground duration is 6 seconds
- Cannot create more than one patch of / Thorny Ground every 8 seconds
- Overgrown Thorny Ground deals damage 50% more / frequently and expires 50% slower

### Cast on Critical

Casts Spells for you, and these combos have none. Gem level 14, 100 Spirit.

- While active, gains Energy when you Critically Hit enemies and triggers socketed Spells on reaching maximum Energy.
- [x] Gains 1 Energy per Power of enemies you / Critically Hit with Skills, modified by the percentage of the enemy's Ailment Threshold the Critical Hit will deal
- [x] 27% increased Energy gained
- [x] Triggers all Socketed Spells and loses all Energy on reaching maximum Energy
- [x] Has 10 maximum Energy per 0.1 seconds of base cast time of Socketed Spells
- [x] Socketed Skills deal 20% less Damage

### Cast on Dodge

Casts Spells for you, and these combos have none. Gem level 14, 100 Spirit.

- While active, gains Energy when you dodge roll and triggers socketed spells on reaching maximum Energy.
- [x] Gain 2 Energy per metre travelled while dodge rolling
- [x] 27% increased Energy gained
- [x] Triggers all Socketed Spells and loses all Energy on reaching maximum Energy
- [x] Has 10 maximum Energy per 0.1 seconds of base cast time of Socketed Spells

### Cast on Elemental Ailment

Casts Spells for you, and these combos have none. Gem level 14, 100 Spirit.

- While active, gains Energy when you Freeze, Shock, or Ignite enemies, and triggers socketed spells on reaching maximum Energy.
- [x] Gains 10 Energy per Power of enemies you Freeze with / Hits from Skills
- [x] Gains 1 Energy per Power of enemies you Ignite with Hits from Skills, modified by the percentage of the enemy's Ailment Threshold the Ignite will deal
- [x] Gains 1 Energy per Power of enemies you Shock with / Hits from Skills
- [x] 27% increased Energy gained
- [x] Triggers all Socketed Spells and loses all Energy on reaching maximum Energy
- [x] Has 10 maximum Energy per 0.1 seconds of base cast time of Socketed Spells

### Cast on Minion Death

Casts Spells for you, and these combos have none. Gem level 8, 30 Spirit.

- While active, gains Energy when one of your Persistent Minions is Killed, and triggers socketed Spells upon reaching maximum Energy. Very underlevelled Minions will incur an Energy generation penalty. Cannot socket Spells which create Minions.
- Gains 50 base Energy when a Minion is killed, modified by the Minion's Power
- [x] 27% increased Energy gained
- [x] Triggers all Socketed Spells and loses all Energy on reaching maximum Energy
- [x] Has 10 maximum Energy per 0.1 seconds of base cast time of Socketed Spells

### Charge Regulation

Needs Power, Endurance or Frenzy Charges, which these combos do not make. Gem level 14, 30 Spirit.

- While active, you gain powerful Buffs based on your active Charges. However, maintaining the Buff Consumes Charges every few seconds.
- 25% increased Critical Hit Chance while / you have a Power Charge
- [x] 17% more Armour, Evasion and Energy Shield while you have an Endurance Charge
- [x] 17% increased Skill Speed while you have a Frenzy Charge
- Consumes one of each Charge every 10 seconds

### Combat Frenzy

Frenzy Charges do nothing by themselves, and no skill here spends them. Gem level 8, 30 Spirit.

- While active, grants you a Frenzy Charge when you Freeze, Electrocute or Pin an enemy. This can only occur once every few seconds.
- [x] Gain a Frenzy Charge when you Freeze, Electrocute or Pin an enemy, no more than once every 7.1 seconds

### Convalescence

A button for Energy Shield. Life you get back is not in the score. Gem level 4, 30 Spirit.

- While active, grants a skill that you can use to instantly begin Recharging Energy Shield and gain a Buff for a duration that prevents that Recharge being interrupted. The Buff is removed at maximum Energy Shield and the skill cannot be used while Energy Shield is full.
- [x] Must be active in both Weapon Sets
- [x] Cooldown does not recover during Buff effect
- Cooldown is 30 seconds
- Buff duration is 3.45 seconds

### Defiance Banner

Evasion and movement speed for 10 seconds, after 100 Glory. Same rules as War Banner, but defence. Gem level 8, 30 Spirit.

- While active, Attacking enemies builds Glory. When you have maximum Glory, you can place an inspiring Banner for a duration with an Aura that grants you and nearby Allies Armour, Evasion and movement speed.
- [x] This skill generates 50% less Glory from Unique Monsters
- [x] Requires 100 Glory to use
- [x] This skill generates 100% of Monster Power as Glory when you Hit with an Attack
- [x] Banner Aura radius is 5.1 metres
- [x] Aura grants 30% more Armour and Evasion Rating
- [x] Aura grants 30% increased movement speed
- [x] Banner duration is 10 seconds

### Dread Banner

Resistances for 10 seconds, after 100 Glory. Gem level 14, 30 Spirit.

- While active, Attacking enemies builds Glory. When you have maximum Glory, you can place an inspiring Banner for a duration with an Aura that grants you and nearby Allies Elemental Ailment Threshold, Maximum Elemental Resistances and Flask charges.
- [x] This skill generates 50% less Glory from Unique Monsters
- [x] Requires 100 Glory to use
- [x] This skill generates 100% of Monster Power as Glory when you Hit with an Attack
- [x] Banner Aura radius is 5.1 metres
- [x] Aura grants +4% to all Maximum Elemental Resistances
- [x] Aura grants 60% more Elemental Ailment Threshold
- [x] Aura grants 0.5 Flask charges per second
- [x] Banner duration is 10 seconds

### Elemental Conflux

Needs one main element. Gem level 14, 60 Spirit.

- Tap into a current of raw and unpredictable Elemental power, causing you to deal greatly more damage of a randomly chosen Element. The Element affected changes frequently, though the same Element can be affected multiple times in succession.
- [x] 8 second duration between Element randomisations
- [x] Buff grants 49% more damage with the affected Element

### Elemental Invocation

Casts Spells for you, and these combos have none. Gem level 8, 60 Spirit.

- While active, gains Energy when you Freeze, Shock or Ignite an enemy. Using the Invocation once sufficient Energy is gathered will consume the Energy to trigger socketed Spells, and can trigger them multiple times if it has enough Energy.
- [x] Gains 10 Energy per Power of enemies you Freeze with / Hits from Skills
- [x] Gains 1 Energy per Power of enemies you Ignite with Hits from Skills, modified by the percentage of the enemy's Ailment Threshold the Ignite will deal
- [x] Gains 1 Energy per Power of enemies you Shock with / Hits from Skills
- [x] 32% increased Energy gained
- [x] Maximum Energy is 500
- [x] Socketed Spells consume 10 Energy per 0.1 seconds of base cast time when Triggered

### Eternal Rage

Rage and Darkness push each other out. Gem level 14, 100 Spirit.

- While active, you constantly regenerate Rage.
- [x] Must be active in both Weapon Sets
- [x] Regenerate 2.5 Rage per second

### Ghost Dance

Measured with 1,150 Evasion: 23 Energy Shield a second, for 4 seconds out of every 11. That is worth as much as about 10 more life. Gem level 4, 30 Spirit.

- While active, causes you to periodically gain Ghost Shrouds. If you are Hit while you have a Ghost Shroud, it is immediately consumed to recover Energy Shield based on your Evasion.
- [x] Gain a Ghost Shroud every 11.1 seconds
- Modifiers to Cooldown Recovery Rate also apply to / Ghost Shroud gain frequency
- Maximum 3 Ghost Shrouds
- When Hit, lose a Ghost Shroud / Regenerate Energy Shield equal to 2% of your Evasion Rating per second if you have lost a Ghost Shroud Recently

### Grim Feast

Needs Minions. Gem level 4, 30 Spirit.

- While active, your Reviving Minions store a percentage of their maximum Life in a collectible Grim Remnant on death. Using Grim Resurrection Consumes the Life you've collected to Revive up to that much total Life of dead Minions.
- Remnants last for 8 seconds
- Remnants store 35% of Minion maximum Life
- You can store up to 10643 collected Minion Life

### Herald of Blood

Needs Blood Loss, which is Physical damage over time. Nothing here makes enemies Bleed. Poison is Chaos damage, and the game counts Corrupted Blood of an Ambush as a debuff of its own. Gem level 4, 30 Spirit.

- While active, Bleeding deals increased damage and killing an enemy with Blood Loss will cause a bloody explosion that deals Physical Attack damage to surrounding enemies. This damage is not based on your Weapon, but is partially based on their accumulated Blood Loss.
- Buff grants 16% increased Magnitude of Bleeding you inflict
- [x] Enemies with Blood Loss you kill explode
- [x] 41 to 62 base Physical Damage
- [x] Can't be Evaded
- [x] Explosion radius is 1.5 metres
- Deals 15% of exploded enemy's Blood Loss / as unscalable Physical Attack Damage

### Iron Ward

Works on Armour. Gem level 4, 30 Spirit.

- While active, stores a percentage of the Physical damage that is prevented by your Armour or other sources of damage reduction. Using this Skill releases the stored damage as a nova of spikes.
- Stores 280% of mitigated Physical damage, up to 1980
- [x] 200% more Stun buildup
- [x] Nova radius is 6 metres
- Stored damage grants up to 200% more Area of Effect

### Lingering Illusion

Power Charges, which no skill here spends. Gem level 8, 30 Spirit.

- While active, creates a short-lived illusory copy of yourself whenever you dodge roll. The copy can be damaged by enemies, and copies that are destroyed by an enemy will drop a Remnant that grants you a Power Charge on pickup.
- Illusions have 1% of your maximum Life
- Remnants last for 5 seconds
- [x] Illusion duration is 3 seconds
- 36% chance to create an additional Remnant

### Mana Remnants

Mana for picking up what Elemental Ailments drop. The combo already has to last on your own mana. Gem level 4, 30 Spirit.

- Conjure surging arcane energy to restore your Mana. While active, enemies you kill affected by Elemental Ailments have a chance to spawn a Mana Remnant, and Critically Hitting a target with Elemental Ailments spawns a Mana Remnant every few seconds. Picking up a Mana Remnant grants you Mana which can Overflow maximum Mana.
- Remnants last for 8 seconds
- 25% chance to spawn a Remnant on killing an enemy affected by an Elemental Ailment
- Spawn a Remnant on Critically Hitting a target affected by an Elemental Ailment, no more than once every 2 seconds
- [x] Each Remnant grants 120 Mana

### Raging Spirits

Needs Fire Spells. Gem level 4, 30 Spirit.

- While active, Fire Spells you or your Meta Minions use will also summon Raging Spirits, which are short-lived flaming skulls that rush at nearby enemies and rapidly Attack them, ignoring commands. Enemies will not directly engage these Minions, and can pass through them.
- [x] Minions from this skill convert 70% of Physical Damage to Fire Damage
- [x] Limit 10 Summoned Raging Spirits
- Fire Area Spells summon a Spirit per 1.5 metres of radius / Projectiles from Fire Spells summon a Spirit on hit
- Maximum 2 Spirits summoned per Spell cast
- [x] Spirit duration is 5 seconds

### Reaper's Invocation

Casts Spells for you, and these combos have none. Gem level 14, 30 Spirit.

- While active, gains Energy when you kill an enemy with a Melee Attack. Using the Invocation once sufficient Energy is gathered will consume the Energy to trigger socketed Spells, and can trigger them multiple times if it has enough Energy.
- [x] 27% increased Energy gained
- [x] Maximum Energy is 500
- Gains 30 Energy per Power of enemies you / kill with Melee Attacks
- [x] Socketed Spells consume 10 Energy per 0.1 seconds of base cast time when Triggered

### Rhoa Mount

Needs a Bow or a Spear. Gem level 14, 100 Spirit.

- Harnesses a Companion Rhoa you can mount while you're wielding a Bow or Spear. While mounted you can use Bow, thrown Spear, and Mark Skills, and are much less slowed while using Skills, but being Hit will cause Heavy Stun buildup. While you aren't mounted, the Rhoa will attack your enemies alongside you with its beak, but can be damaged.
- 100% reduced Movement Speed Penalty from / using Skills while mounted

### Sacrifice

Needs Minions. Gem level 14, 60 Spirit.

- While active, your Undead Reviving Minions can be used in place of Corpses by your skills, but your Minions Revive more slowly.
- [x] Must be active in both Weapon Sets
- [x] Skills can use your Undead Reviving Minions in / place of Corpses / Minions Revive 50% more slowly

### Savage Fury

You turn into an animal, so no dagger skill works. Gem level 4, 30 Spirit.

- While active, your Fury builds from Attacking enemies. Using this Skill releases your Fury to send you into a bestial frenzy, gaining damage and Onslaught but constantly losing life and forcing you into animal form. The frenzy ends immediately if you return to human form. You cannot gain Fury while in a frenzy.
- Gain 1 Fury on Attack Hit, no / more than once per Skill use
- 20 maximum Fury
- [x] Buff duration is 0.5 seconds per Fury
- [x] Buff grants Onslaught and 24% more damage
- [x] Buff causes you to lose 3% of maximum Life per second

### Scavenged Plating

Works on Armour. Gem level 4, 30 Spirit.

- While active, uses fragments of armour scavenged from enemies to bolster your own. Fully Breaking an enemy's Armour grants you stacks of Scavenged Plating for a duration based on the enemy's Rarity, and you gain Armour and Thorns per stack. Normal enemies grant 1 stack, Magic enemies grant 2 stacks, Rare enemies grant 5 stacks and Unique enemies grant 10 stacks.
- [x] Scavenged Plating duration is 8 seconds
- [x] 4% more Armour per Scavenged Plating
- [x] Maximum 10 Scavenged Plating
- [x] 17 to 25 Thorns per Scavenged Plating

### Siphon Elements

Infusions, which only Spells use up. Gem level 8, 30 Spirit.

- While active, has a chance to create an Infusion Remnant when you Freeze, Shock or Ignite a target.
- Remnants can be collected from 18% further away
- 5% chance per Power to spawn a Cold Remnant on / Freezing a target
- 5% chance to spawn a Fire Remnant on / Igniting a non-Ignited target
- 5% chance to spawn a Lightning Remnant on / Shocking a non-Shocked target

### Skeletal Arsonist

Minions. Your passives and dagger do not make them stronger. Measured at gem level 11: one deals 14 to 66 damage a second. Gem level 3, 42 Spirit.

- Activate to summon bomb-throwing, Reviving Skeletal Arsonists that can detonate other Minions on Command.

### Skeletal Brute

Minions. Your passives and dagger do not make them stronger. Measured at gem level 11: one deals 14 to 66 damage a second. Gem level 13, 54 Spirit.

- Activate to summon hard-hitting, Reviving Skeletal Brutes that can Stun Primed enemies and Warcry on Command. This Warcry Intimidates nearby enemies and Consumes Freeze on enemies and allies to deal damage in an Area around them.

### Skeletal Cleric

Minions. Your passives and dagger do not make them stronger. Measured at gem level 11: one deals 14 to 66 damage a second. Gem level 13, 22 Spirit.

- Activate to summon Reviving Skeletal Clerics that heal other minions and revive fallen Skeletons.

### Skeletal Frost Mage

Minions. Your passives and dagger do not make them stronger. Measured at gem level 11: one deals 14 to 66 damage a second. Gem level 5, 43 Spirit.

- Activate to summon Reviving Skeletal Frost Mages that can envelop your Minions in an icy shield on Command.

### Skeletal Reaver

Minions. Your passives and dagger do not make them stronger. Measured at gem level 11: one deals 14 to 66 damage a second. Gem level 9, 33 Spirit.

- Activate to summon aggressive, Reviving Skeletal Reavers that can enrage on Command. Skeletal Reavers do more Attack Damage and gain increased Attack speed based on their Rage

### Skeletal Sniper

Minions. Your passives and dagger do not make them stronger. Measured at gem level 11: one deals 14 to 66 damage a second. Gem level 1, 33 Spirit.

- Activate to summon long-ranged, Reviving Skeletal Snipers that can fire a gas arrow on Command.

### Skeletal Storm Mage

Minions. Your passives and dagger do not make them stronger. Measured at gem level 11: one deals 14 to 66 damage a second. Gem level 11, 42 Spirit.

- Activate to summon Reviving Skeletal Storm Mages that can call down a lightning strike on dead Skeletons on Command.

### Spirits of Solerai

Needs Fire Spells. Gem level 4, 30 Spirit.

- While active, Fire Spells you or your Meta Minions use will also manifest a Spirit of Solerai for a short time. These invulnerable Spirits seek out enemies and cast your Spiritfire Spell.
- Limit 7 Spirits
- [x] Spirit duration is 12 seconds
- Fire Area Spells summon a Spirit on use / Fire Projectile Spells summon a Spirit on first target Hit
- [x] Deals 11 to 17 Fire Damage
- [x] Inflicts 60% more Flammability Magnitude
- [x] Cone length is 1.8 metres

### Time of Need

Life you get back is not in the score. Gem level 8, 30 Spirit.

- While active, periodically invokes divine blessings to heal you and remove Curses and Elemental Ailments from you.
- [x] 9.1 seconds between Blessings
- Modifiers to Cooldown Recovery Rate also apply to / Blessing frequency
- Blessing recovers 166 Life and removes Curses and Elemental Ailments

### Trail of Caltrops

3 caltrops with each dodge. They Hit with their own damage, 62 to 92 each at gem level 11, not the weapon's, so all three together do about a sixth of the life of one normal enemy of that level. Gem level 8, 30 Spirit.

- While active, scatters caltrops in your wake when you dodge or use a Travel Skill.
- Scatters 3 caltrops when you dodge or use a Travel Skill
- [x] 62 to 92 base Physical Damage
- [x] Increases and reductions to Thorns Damage apply to Hit Damage with this skill
- Maim on Hit
- [x] Caltrop radius is 0.5 metres
- [x] Caltrop duration is 8 seconds

### Trinity

Needs Fire, Cold and Lightning damage. Gem level 14, 100 Spirit.

- Become attuned to all Elements building up Fire, Cold and Lightning Affinity based off the highest Elemental Damage type dealt by your Hits. Your Elemental Damage is enhanced the more Affinity of any type you have.
- 3% more Elemental Damage per 30 Affinity of any type
- On dealing Elemental Damage with a Hit, gain 9 Affinity of the highest Elemental Damage type and lose 3 Affinity of the other types

### Wolf Pack

Minions. The score is only about your own hits. Gem level 8, 60 Spirit.

- Activate to summon a Pack of Wolf Companions.
- Summons 4 Wolves
