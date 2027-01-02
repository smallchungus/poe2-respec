# Every skill that needs another weapon

A Shadow can hold any weapon. These are the skills that come out of an uncut gem and do not work with a dagger. Counted means that the plan tries the skill with the damage, speed, supports and ailments that Path of Building gives it. What is special about a skill, like its stages, is mostly not read: those are the lines without a tick. [What the other weapons can do](../how-it-works.md#other-weapons) has the numbers. A ticked line is in the math. A line without a tick is not, and says why. Made by `python tools/rules.py`, so do not change it by hand.

## Nobody has looked (0)

## Missing (15)

### Artillery Ballista

Totems are not in the math. Crossbow. Gem level 7.

- Deploy a Ballista Totem that rains down a salvo of Pinning, Maiming bolts.
- [x] Totem duration is 12 seconds
- [x] Limit 1 Totem
- [x] Hits are Pinning
- Pins Enemies as though dealing 600% more Damage
- Maim on Hit
- [x] Bolt impact radius is 2.5 metres
- [x] Hits 4 times per salvo / Modifiers to number of Projectiles fired instead apply / to number of Hits per salvo

### Hammer of the Gods

The strongest single hit of all weapons, but it needs full Glory from Heavy Stunning enemies. How often a boss is Heavy Stunned is not in the math. One Hand Mace, Two Hand Mace. Gem level 13.

- Build Glory by Heavy Stunning enemies. When you have maximum Glory you may entreat the Ancestors to crush your enemies, manifesting a massive hammer that falls from the sky onto your target, Slamming into the ground after a short delay and dealing immense damage based on your weapon.
- [x] Requires 20 Glory to use
- This skill generates 100% of Monster Power as Glory when you Heavy Stun a target
- [x] Can't be Evaded
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- Impact radius is 2.4 metres
- Hammerfall delay is 2.5 seconds

### Hand of Chayula

Carries a Mark or a Curse to who it hits. Quarterstaff. Gem level 9.

- Dash to an enemy and Strike them, triggering socketed Marks with increased effect and applying socketed Curses with increased duration.
- [x] Converts 73% of Physical damage to Chaos damage
- [x] Can't be Evaded
- [x] 100% increased duration of socketed Curses
- [x] 24% increased Effect of Socketed Marks

### Mantra of Destruction

Needs Combo from other Strikes, and then makes the next Attack stronger. Quarterstaff. Gem level 9.

- Build Combo by successfully Striking Enemies with other skills. After reaching maximum Combo, use this skill to Empower your next Quarterstaff Attack, causing it to deal additional Chaos damage. Each kill with the Empowered Attack grants Purple Flames of Chayula for a duration.
- Requires 8 Combo to use
- Empowered Attack gains 59% of Damage as Chaos
- [x] Purple Flames of Chayula Duration is 20 seconds

### Mortar Cannon

Totems are not in the math. Crossbow. Gem level 11.

- Raise a cannon Ballista Totem which uses socketed Grenade Skills, with significantly improved Cooldown Recovery Rate.
- [x] Totem duration is 12 seconds
- [x] Limit 1 Totem
- [x] Socketed Skills have 200% increased Cooldown Recovery Rate
- Socketed Skills have 50% less Mana Cost
- Socketed Skills' base Cooldown times are / added to Mortar Cannon's Cooldown
- [x] Socketed Skills have 50% less Attack speed
- [x] Socketed Skills deal 50% less damage

### Pounce

Carries a Mark to who it hits. Talisman. Gem level 3.

- Shapeshift into a Werewolf and leap to a target location, damaging enemies in an area around where you land. Predator's Mark will be Triggered targeting the highest Rarity enemy Hit, or if a Mark gem is socketed into this Skill, that Mark will be Triggered instead. Using this Skill allows any Wolf Minions you have to leap immediately.
- Minimum Use Time is 0.5 seconds
- [x] Impact radius is 2 metres
- Limit 1 Marked target
- [x] Mark duration is 8 seconds
- [x] Marked target takes 3% increased damage for each of its enemies within 6 metres of it, up to 45%
- [x] Limit 5 Summoned Wolves
- Summons +1 Wolf if Marked target is Unique

### Projected Mirage

A Mirage attacks when you dodge. How often you dodge is not in the math. Bow, Crossbow, Spear. Gem level 8, 60 Spirit.

- While active, dodge rolling will Trigger a Mirage that uses Socketed Projectile Attacks for a short duration, then vanishes.
- [x] Socketed Skills cannot consume Charges
- [x] Mirage duration is 5.5 seconds

### Rain of Steel

Needs full Glory from Heavy Stunning enemies. How often a boss is Heavy Stunned is not in the math. One Hand Sword, Two Hand Sword. Gem level 13.

- Build Glory by Heavy Stunning enemies. When you have maximum Glory, you can call forth a hail of swords at the target location. Each sword damages enemies as it lands and leaves behind a Buried Blade.
- [x] Requires 40 Glory to use
- This skill generates 200% of Monster Power as Glory when you Heavy Stun a target
- [x] Fires 15 Projectiles which Trigger Buried Blade on impact
- +5 to Limit for Buried Blade Triggered this way
- [x] Storm length is 9 metres
- [x] Storm width is 3 metres
- [x] Impact radius is 0.8 metres
- [x] Eruption radius is 1 metre
- [x] Blade duration is 8 seconds
- Limit 17 active Blades
- [x] Blades charge for 4 seconds when Hit by Lightning beams
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Zaps every 0.8 seconds
- [x] Zaps targets within 3.5 metre radius
- Zaps 3 targets

### Sandblast

Needs full Glory, from hits with Attacks. One Hand Sword, Two Hand Sword. Gem level 13.

- Build Glory by Hitting enemies with Attacks. When you have maximum Glory, whip up a deadly Sand Disk that remains centred on you for a duration, dealing damage to nearby enemies at an interval. Creating additional Sand Disks while the disk is attached to you extends its duration, up to a maximum extension.
- [x] This skill generates 50% less Glory from Unique Monsters
- [x] Requires 100 Glory to use
- [x] This skill generates 100% of Monster Power as Glory when you Hit with an Attack
- [x] Both weapons Hit separately while Dual Wielding
- [x] Disk radius is 3 metres
- [x] Disk duration is 10 seconds
- [x] Disk Hits every 0.15 seconds
- Disk gains 10% more duration per 1.0 metre radius of Sand Disks created during effect, up to 100% more

### Seething Metal

Swords that stuck in the ground come along and fly at enemies. One Hand Sword, Two Hand Sword. Gem level 4, 30 Spirit.

- While active, Buried Blades in your Presence liquefy and reform as floating swords that travel with you. Using a Skill from Ready Stance fires the accumulated swords at targets in front of you.
- Liquefies a Buried Blade every 2 seconds
- Modifiers to Cooldown Recovery Rate also apply to / Buried Blade Liquefying frequency
- Modifiers to the number of Projectiles instead grant 50% Surpassing chance to gain an additional Floating Sword
- Can have up to 7 floating swords
- [x] Impact radius is 1 metre
- [x] Seething Sword duration is 14 seconds

### Shard Scavenger

Reloads a Crossbow when you use up a Freeze, Shock, Ignite or Broken Armour. Crossbow. Gem level 8, 30 Spirit.

- While active, Consuming Freeze, Shock, Ignite, or Fully Broken Armour on an enemy Reloads your Crossbow, restores one cooldown use for your Grenades and grants a Buff causing Crossbow Attacks to not consume bolts for a duration. This can only occur once every few seconds.
- [x] Instantly Reloads your Crossbow and restores one cooldown use for your Grenades upon Consuming / Freeze, Shock, Ignite, or Fully Broken Armour / Minimum duration between consumptions is 6.55 seconds
- [x] Buff duration is 3 seconds

### Shock and Awe

Needs full Glory, from Shocking enemies. One Hand Sword, Two Hand Sword. Gem level 13.

- Build Glory by applying Shock. When at maximum Glory, Buff your weapons with Lightning for a duration, Triggering Charged Bolts on Melee Hit and gaining added Lightning damage with Attacks.
- [x] Requires 50 Glory to use
- This Skill generates 5 Glory when you Shock a target
- Buff grants 1 to 22 added Attack Lightning damage
- [x] Buff duration is 10 seconds
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Cannot Shock
- [x] Chains 3 times

### Siege Ballista

Totems are not in the math. Crossbow. Gem level 9.

- Deploy a Ballista Totem that fires bolts skyward, to explode a short time after landing.
- [x] Totem duration is 12 seconds
- [x] Limit 1 Totem
- [x] Converts 60% of Physical damage to Fire damage
- [x] Fires 3 Projectiles
- [x] Bolt explosion radius is 0.5 metres
- [x] Converts 100% of Physical damage to Fire damage
- [x] Bolt explosion radius is 1.4 metres

### Spear of Solaris

Needs full Glory, from Freezing, Shocking or Igniting enemies. Spear. Gem level 13.

- Build Glory by inflicting Freeze, Shock or Ignite on enemies. When you have maximum Glory you may call forth the Azmeri goddess Solaris, jumping backwards and throwing your Spear in the air. On landing the spear deals heavy damage in an area, then calls a divine skybeam that pulses periodically and creates expanding Ignited Ground. Modifiers to number of Projectiles fired do not apply to this skill.
- [x] Requires 20 Glory to use
- [x] Converts 75% of Physical damage to Fire damage
- [x] Can't be Evaded
- [x] Impact radius is 2 metres
- This Skill generates 1 Glory when you Shock or Ignite a target
- [x] Ground spear pulses every 0.2 seconds, up to 20 times
- [x] Pulse radius is 2 metres
- [x] Converts 100% of Physical damage to Fire damage
- [x] Ignited Ground radius is 2 metres
- Gains Radius over the Ground Spear's lifetime, up to 100% more at the end of the Spear's lifetime

### Tempest Bell

Needs Combo from other Strikes, and then the Bell sends out a wave for each hit on it. Quarterstaff. Gem level 3.

- Build Combo by successfully Striking Enemies with other skills. After reaching maximum Combo, use this skill to cause the Bell on your staff to grow to massive size as you drop it on the ground. The Bell damages enemies on impact and can be Hit by your skills, creating a damaging shockwave. Elemental Ailments applied to the Bell cause its shockwaves to deal extra damage of the corresponding type, and Hits which would have caused Knockback increase the area of effect of the shockwaves.
- Requires 4 Combo to use
- Limit 2 Bells
- [x] Bell duration is 6 seconds
- Bell is destroyed after 10 Hits
- Can be Ancestrally Boosted as though a Strike
- [x] Impact radius is 2.1 metres
- 30% more Area of Effect per 0.1 metres of / Knockback the triggering Hit would have caused
- Gains 30% of Physical Damage as Extra Damage of each Type matching an Elemental Ailment on the Bell
- [x] Shockwave radius is 2.6 metres
- Shockwave can be triggered once every 0.3 seconds

## Counted (115)

### Armour Breaker

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 3.

- Strike with a forceful blow, knocking enemies back and weakening their Armour.
- [x] Hits Break 266 Armour
- [x] 30% more attack speed while Dual Wielding
- [x] Knocks Back Enemies

### Armour Piercing Rounds

The plan tries it when you wear one of these. Crossbow. Gem level 1.

- Load your Crossbow with a clip of bolts that can be fired rapidly and Break enemy Armour. Using this Skill again Reloads the clip.
- [x] Hits Break 50 Armour
- [x] +16 Bolts loaded per clip

### Blade Conduit

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 9.

- Use your Sword as a conduit for Lightning, calling down a surging Nova around you, leaving behind Shocked Ground.
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Both weapons Hit separately while Dual Wielding
- [x] Explosion and Shocked Ground radius are 3 metres
- [x] Shocked Ground duration is 4 seconds

### Blade Plunge

The plan tries it when you wear one of these. Two Hand Sword. Gem level 5.

- Plunge your blade into the ground, damaging nearby targets and sending out multiple fissures that Trigger Buried Blade when they end. All Buried Blades explode after you finish Channelling. Channelling for an additional attack time primes the Buried Blades, causing their explosions to deal more damage in a larger area. Using this Skill from Blood Stance or Sand Stance creates Blood Pools or sand disks around the Buried Blades, damaging nearby enemies for as long as you hold the Skill.
- [ ] Creates 3 fissures (MISSING: not read, since this tool was made for daggers)
- [ ] Maximum Channelling time is 4 seconds (MISSING: not read, since this tool was made for daggers)
- [x] While Dual Wielding, both weapons Hit separately with 30% less damage / Modifiers to Attack speed also affect this Skill's cost
- [x] Plunge damage radius is 1.1 metres
- [ ] Fissure branches do not create a Blade (MISSING: not read, since this tool was made for daggers)
- [ ] Triggers Buried Blade at fissure end location (left out: Blade Eruption: 5% of your hits bring a blade that hits once for about half as much, so 2 or 3% more damage)
- [x] Explosion radius is 1.4 metres
- [ ] Primed blade explosions deal 150% more damage (MISSING: not read, since this tool was made for daggers)
- [ ] Primed blade explosions have +0.4 metres to radius (MISSING: not read, since this tool was made for daggers)
- [ ] Inflicts Bleeding on Hit if used from Blood Stance (left out: Needs Bleeding, and nothing here makes enemies Bleed)
- [ ] Charged Blade explosions Convert 60% of Physical damage to Lightning damage and fire lightning bolts at nearby enemies (left out: No skill in these combos spends Charges)
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Zaps targets within 3.5 metre radius
- [ ] Zaps 5 targets (left out: Blade Eruption: 5% of your hits bring a blade that hits once for about half as much, so 2 or 3% more damage)
- [x] Deals 99.9 Physical damage per second
- [x] Blood Ground radius is 2 metres
- [x] Blood Ground duration after Channelling ends is 4 seconds
- [x] Disks Hit every 0.15 seconds
- [x] Disk radius is 1.8 metres
- [x] Disk duration is 0.15 seconds
- [ ] Disks gain up to 100% more area of effect over their base duration (MISSING: not read, since this tool was made for daggers)
- [x] Eruption radius is 1 metre
- [x] Blade duration is 8 seconds
- [ ] Limit 12 active Blades (left out: Blade Eruption: 5% of your hits bring a blade that hits once for about half as much, so 2 or 3% more damage)
- [x] Blades charge for 4 seconds when Hit by Lightning beams
- [x] Zaps every 0.8 seconds
- [ ] Zaps 3 targets (left out: Blade Eruption: 5% of your hits bring a blade that hits once for about half as much, so 2 or 3% more damage)

### Blood Hunt

The plan tries it when you wear one of these. Spear. Gem level 7.

- Lunge at a target and skewer them. Hitting an enemy that has suffered Blood Loss will cause a blood explosion and also Consume Bleeding. This skill cannot be Ancestrally Boosted.
- [ ] Explosion radius is 1.3 metres (left out: Goes off when something hits you, and that damage is left out)
- [ ] Enemies lose Life equal to 25% of Consumed Blood Loss (left out: Needs Bleeding, and nothing here makes enemies Bleed)
- [ ] 10% more area of effect per 54 Blood Loss Consumed, up to 500% (left out: Needs Bleeding, and nothing here makes enemies Bleed)

### Bloodied Blade

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 1.

- Whirl forward and perform two slashing Strikes. Hitting a Parried target Consumes the Debuff to cause an explosion of gore that inflicts Bleeding, and expending a Frenzy Charge to use this Skill causes the explosion from every target Hit. Holding down the Skill places you in Ready Stance, or Blood Stance if it Consumed Parried or expended a Frenzy Charge.
- [ ] 1% increased Stun Threshold while Channelling (MISSING: not read, since this tool was made for daggers)
- [x] +0.8 metres to Melee Strike Range
- [x] Performs an additional main hand Hit while Dual Wielding
- [x] Inflicts Bleeding
- [x] Explosion radius is 1.5 metres

### Boneshatter

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 1.

- Attack enemies with a melee Strike. The Strike will cause a Heavy Stun on enemies that are Primed for Stun. Heavy Stunning enemies creates a Shockwave, dealing a large amount of damage in an area and granting an Endurance Charge, with higher Rarity monsters granting additional Charges.
- [ ] Cannot cause Stun Buildup (left out: Needs a Heavy Stun, which this score does not count)
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [ ] Normal and Magic monsters grant 1 Endurance Charge / Rare monsters grant 2 Endurance Charges / Unique monsters grant 3 Endurance Charges (left out: No skill in these combos spends Charges)
- [x] Shockwave radius is 2 metres
- [x] 50% more damage with Hits for Shockwaves originating / from a Unique enemy

### Charged Slash

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 1.

- Slash in front of you, dealing Shocking Hits. If used from Ready Stance, instead perform a spinning slash that creates Chaining Projectiles of electricity. Charges Buried Blades on Hit.
- [x] 15% more Attack Speed
- [x] Converts 75% of Physical damage to Lightning damage
- [x] +0.5 metres to Melee Strike Range
- [x] 325% more chance to Shock
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [x] 40% less Attack Speed
- [x] +1 metre to Melee Strike Range
- [x] Performs 2 additional Hits while Dual Wielding
- [x] 20% less damage while Dual Wielding
- [x] Cannot Shock
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Fires 5 Projectiles
- [x] Chains 3 times

### Cluster Grenade

The plan tries it when you wear one of these. Crossbow. Gem level 13.

- Fire a bouncing Grenade that explodes when its fuse expires, throwing out a ring of mini Grenades that explode when they come to a stop.
- [x] Detonation Time is 2 seconds
- [x] Converts 20% of Physical damage to Fire damage
- [ ] Consumes 5 Heat if possible to / Gain 50% of damage as Fire damage (MISSING: not read, since this tool was made for daggers)
- [ ] Spends a Cooldown use per Projectile fired (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Projectiles cannot Fork
- [x] Explosion radius is 2.5 metres
- [x] Detonation Time is 3 seconds
- [x] Number of Projectiles cannot be modified
- [x] Converts 40% of Physical damage to Fire damage
- [x] Fires 18 Projectiles
- [x] Explosion radius is 1.4 metres

### Cross Slash

The plan tries it when you wear one of these. Talisman. Gem level 7.

- Shapeshift into a Werewolf and leap backwards as you gouge the ground with both claws. Enemies can be Hit separately by both gouges. Hitting a Marked enemy with both gouges will Activate the Mark and cause an additional shockwave. Fragments will be pulled into the location where the gouges cross and explode immediately. This skill can be used while using other skills to interrupt them.
- [x] Gouge length is 4.7 metres
- [x] Gouge width is 1.6 metres
- [ ] Flings Fragments within 7 metres (MISSING: not read, since this tool was made for daggers)
- [x] Gouge length is 2.4 metres

### Cull The Weak

The plan tries it when you wear one of these. Spear. Gem level 3.

- Dash to an enemy and run them through, Culling enemies if their life is low enough and performing additional dashing Strikes to other Cullable targets in range if your target was Culled. Each enemy killed by this strike grants a Frenzy Charge, with higher Rarity monsters granting additional Charges. Enemies around you that can be Culled will be highlighted.
- [x] Culling Strike
- [x] Can't be Evaded
- [ ] Normal and Magic monsters grant 1 Frenzy Charge / Rare monsters grant 2 Frenzy Charges / Unique monsters grant 3 Frenzy Charges (left out: No skill in these combos spends Charges)
- [ ] Dashes and Strikes 4 additional Cullable targets (left out: Only when something dies, and too small or too rare for the pack score)

### Cyclone

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 7.

- Channel to spin rapidly, damaging targets around you and moving forward. Overlapping an Elemental Ground Surface takes on that Element, applying the Elemental Ground Surface's Debuff to enemies Hit. Using this Skill from Blood or Sand Stances causes blood waves or sand disks to fly out for the first few seconds of Channelling, and spinning over Blood Ground causes it to become Blood-Enhanced.
- [x] While Dual Wielding, 35% less attack speed and both weapons Hit separately / Other modifiers to Attack speed also affect this Skill's cost
- [ ] Blood and Sand enhancements last 6 seconds (left out: Needs Bleeding, and nothing here makes enemies Bleed)
- [ ] Cannot be Knocked Back while Channelling (MISSING: not read, since this tool was made for daggers)
- [x] Elemental cyclones Gain 50% of damage as damage of the corresponding Type
- [x] While Dual Wielding, 35% less attack speed and both weapons Hit separately
- [x] Sends out 1 Disk every 0.33 seconds
- [x] Disks Hit every 0.15 seconds
- [x] Disk radius is 0.9 metres
- [x] Disk duration is 1.2 seconds
- [ ] Disks gain up to 150% more area of effect over their base duration (MISSING: not read, since this tool was made for daggers)
- [x] Inflicts Bleeding
- [x] Wave radius is 2.5 metres
- [x] Sends out 1 wave every 0.62 seconds in a spiral
- [ ] Modifiers to Attack Speed also apply to wave creation rate (MISSING: not read, since this tool was made for daggers)

### Detonating Arrow

The plan tries it when you wear one of these. Bow. Gem level 9.

- Channel to charge up before firing off a burning arrow. At maximum stages, the arrow will create a Detonating explosion at the end of its flight.
- [x] Gain 120% of Damage as extra Fire Damage per Stage / Maximum 4 Stages
- [x] Modifiers to Attack speed also affect this Skill's cost
- [x] Explosion radius is 2.4 metres

### Devour

The plan tries it when you wear one of these. Talisman. Gem level 5.

- Shapeshift into a Wyvern and devour a Corpse or Cullable enemy, and additional nearby Corpses. For each enemy or corpse devoured, you regenerate life and gain a Power Charge. If the target is far enough away, you will leap to them and damage nearby enemies where you land. Targeting nearby enemies or corpses will not perform a leap or a Slam.
- [ ] Up to +0.5 seconds to Attack Time based on distance travelled (MISSING: not read, since this tool was made for daggers)
- [x] Impact radius is 1.8 metres
- [ ] Regenerates 116 life per enemy or / Corpse consumed over 1 second (left out: Needs corpses)
- [ ] Consumes up to 2 additional Corpses near the target (left out: Needs corpses)

### Disengage

The plan tries it when you wear one of these. Spear. Gem level 1.

- Jump back as you rupture the earth in front of you with spearpoints, damaging enemies. Consumes the Parried Debuff on Hitting enemies to release a shockwave and grant you a Frenzy Charge. This skill can be used while using other skills, and causes Strikes and Projectiles to miss you while jumping. This skill cannot be Ancestrally Boosted.
- [x] +2.5 metres to Melee Strike Range
- [ ] Grants 2 Frenzy Charges on Parried Consumption (left out: Needs hits that you take or block)
- [x] Shockwave radius is 2 metres

### Earthquake

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 1.

- Smash the ground, dealing damage in an area and leaving behind Jagged Ground that slows enemies. The Jagged Ground erupts in a powerful Aftershock after its Detonation Time. Cannot create Jagged Ground if you already have the maximum number of active patches.
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [x] Impact radius is 1.8 metres
- [x] Jagged Ground radius is 1.8 metres
- [ ] Limit 3 Jagged Ground patches (left out: Slows or marks the ground, which this score does not count)
- [x] Creates Jagged Ground with 4 seconds Detonation Time
- [x] Detonation Time is 4 seconds
- [x] Aftershock radius is 2.7 metres

### Earthrend

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 3.

- Gouge the ground with your sword, creating a damaging fissure that causes a blade to erupt at its terminus. If used from Ready Stance, instead create a series of blades along the length of the fissure.
- [x] 10% more Attack Speed
- [ ] Triggers Buried Blade at fissure end location (left out: Blade Eruption: 5% of your hits bring a blade that hits once for about half as much, so 2 or 3% more damage)
- [x] Eruption radius is 1 metre
- [x] Blade duration is 8 seconds
- [ ] Limit 12 active Blades (left out: Blade Eruption: 5% of your hits bring a blade that hits once for about half as much, so 2 or 3% more damage)
- [x] Blades charge for 4 seconds when Hit by Lightning beams
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Zaps every 0.8 seconds
- [x] Zaps targets within 3.5 metre radius
- [ ] Zaps 3 targets (left out: Blade Eruption: 5% of your hits bring a blade that hits once for about half as much, so 2 or 3% more damage)

### Earthshatter

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 7.

- Slam the ground, sending out a fissure that deals area damage to enemies it passes under and thrusts an Earthen pillar from the ground when it ends. Warcries performed near the Earthen pillar will cause it to shatter, damaging surrounding enemies.
- [x] While Dual Wielding, 30% less attack speed and both weapons Hit separately
- [x] Deals damage along the fissure's path and in a / 1 metre radius around the emerging spike
- [x] Earthen Pillar duration is 8 seconds
- [ ] Limit 7 Earthen Pillars (MISSING: not read, since this tool was made for daggers)
- [x] Explosion radius is 2 metres

### Electrocuting Arrow

The plan tries it when you wear one of these. Bow. Gem level 5.

- Fire an electrifying arrow that explodes in an Area on Hit. Hitting an enemy will attach an Electrocuting Rod to them, causing all incoming Lightning damage to build up Electrocution. This rod is removed when the enemy is next Electrocuted.
- [x] Converts 80% of Physical damage to Lightning damage
- [x] Cannot Chain
- [x] Cannot Pierce
- [x] Hits against targets with attached Rods Gain 20% of Damage as extra Lightning Damage
- [ ] Arrow duration is 25 seconds (MISSING: not read, since this tool was made for daggers)

### Elemental Sundering

The plan tries it when you wear one of these. Spear. Gem level 11.

- Plunge your Spear into the ground to emit a pulse that Consumes Freeze, Shock and Ignite on a number of nearby enemies, Allies and Corpses. The pulse itself deals no damage, but each Ailment Consumed causes an explosion of the corresponding elemental damage type.
- [ ] Pulse radius is 5 metres (MISSING: not read, since this tool was made for daggers)
- [ ] Consumes up to 20 Ailments (MISSING: not read, since this tool was made for daggers)
- [x] Converts 100% of Physical damage to Cold damage
- [x] Cannot inflict Freeze, Shock or Ignite
- [ ] Explosion radius is 1.6 metres (left out: Goes off when something hits you, and that damage is left out)
- [x] Converts 100% of Physical damage to Fire damage
- [x] Converts 100% of Physical damage to Lightning damage

### Emergency Reload

The plan tries it when you wear one of these. Crossbow. Gem level 11.

- Instantly Reload all your Crossbow Ammunition clips and Empower each clip's Ammunition to deal more damage for a duration.
- [ ] Buff Empowers bolts with 21% more damage (MISSING: not read, since this tool was made for daggers)
- [ ] Number of each clip's Empowered bolts is equal to the maximum Ammunition of the clip (MISSING: not read, since this tool was made for daggers)

### Engage

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 1.

- Stab forward with your weapon, causing Knockback and Stun buildup. Hitting an enemy that has been Parried Consumes the Debuff to cause an explosion around them and grant you a Frenzy Charge. This Skill can be used while using other Skills to interrupt them.
- [x] +0.8 metres to Melee Strike Range
- [x] 100% more Stun buildup
- [ ] 200% more Knockback Distance (MISSING: not read, since this tool was made for daggers)
- [ ] Consumes Parried on Hit to grant 2 Frenzy Charges (left out: Needs hits that you take or block)
- [x] While Dual Wielding, both weapons Hit separately with 35% / less damage
- [x] Knocks Back Enemies
- [x] Explosion radius is 2 metres

### Escape Shot

The plan tries it when you wear one of these. Bow. Gem level 1.

- Leap backwards, firing an icy arrow which can Chill or Freeze enemies around the location from which you escaped. This arrow will Trigger Ice Fragments on impact.
- [x] Number of Projectiles cannot be modified
- [x] Converts 80% of Physical damage to Cold damage
- [ ] Minimum Use Time is 0.5 seconds (MISSING: not read, since this tool was made for daggers)
- [x] 435% more Magnitude of Chill inflicted
- [x] 435% more Freeze Buildup
- [x] Impact radius is 2.4 metres
- [x] Detonation Time is 2.5 seconds
- [x] Converts 100% of Physical damage to Cold damage
- [x] Fires 9 Projectiles
- [x] 80% more Projectile Speed
- [x] Explosion radius is 2 metres

### Explosive Grenade

The plan tries it when you wear one of these. Crossbow. Gem level 1.

- Fire a bouncing Grenade that unleashes a devastating fiery blast when its fuse expires.
- [x] Detonation Time is 3 seconds
- [x] Converts 80% of Physical damage to Fire damage
- [ ] Consumes 5 Heat if possible to / Gain 50% of damage as Fire damage (MISSING: not read, since this tool was made for daggers)
- [ ] Spends a Cooldown use per Projectile fired (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Projectiles cannot Fork
- [x] Explosion radius is 2.2 metres

### Explosive Shot

The plan tries it when you wear one of these. Crossbow. Gem level 7.

- Load your Crossbow with flaming bolts that explode on impact. The explosion will cause any Grenades in its area of effect to also explode.
- [x] Converts 30% of Physical damage to Fire damage
- [x] Cannot Ignite
- [x] Converts 80% of Physical damage to Fire damage
- [x] Explosion radius is 2.7 metres
- [ ] Causes Secondary Explosion on hitting an Ignited target (MISSING: not read, since this tool was made for daggers)
- [x] 30% less Reload speed
- [x] +1 Bolt loaded per clip

### Explosive Spear

The plan tries it when you wear one of these. Spear. Gem level 1.

- Hurl a single payload Spear that pierces through enemies and lodges in terrain where it lands. The Spear will explode at the end of its Detonation Time or if Detonated. Consumes a Frenzy Charge if you have one to explode immediately, dealing more damage in a cross-shaped area and creating Ignited Ground.
- [x] Detonation Time is 2.5 seconds
- [x] Number of Projectiles cannot be modified
- [x] Converts 60% of Physical damage to Fire damage
- [x] Pierces all Targets
- [ ] Limit 2 lodged Spears (MISSING: not read, since this tool was made for daggers)
- [x] Converts 100% of Physical damage to Fire damage
- [x] Explosion radius is 2.8 metres
- [x] 100% more Ignite Magnitude
- [x] Explosion length is 4.9 metres
- [x] Explosion width is 1.5 metres
- [x] Ignited Ground radius is 2 metres
- [x] Ignited Ground duration is 8 seconds
- [x] Ignited Ground Ignites targets as though dealing the explosion's damage

### Falling Thunder

The plan tries it when you wear one of these. Quarterstaff. Gem level 1.

- Suffuse your Quarterstaff with electrical energy, then Slam the ground to deal damage in a large cone in front of you. Consumes your Power Charges to fire Lightning Projectiles forwards from the impact.
- [x] Converts 60% of Physical damage to Lightning damage
- [x] Cone length is 4 metres
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Pierces all Targets
- [x] 50% more Damage per Power Charge Consumed
- [x] 100% more Damage if a Power Charge was Consumed
- [x] Fires 3 Projectiles per Power Charge Consumed

### Fangs of Frost

The plan tries it when you wear one of these. Spear. Gem level 3.

- Perform an icy stab that exploits enemies who are already off balance. Hitting a Parried target Consumes the Debuff to cause an explosion of frost and leave Chilled Ground.
- [x] Converts 80% of Physical damage to Cold damage
- [x] 127% more Magnitude of Chill inflicted
- [x] +0.4 metres to Melee Strike Range
- [x] 127% more Freeze Buildup
- [x] Converts 100% of Physical damage to Cold damage
- [x] 254% more Magnitude of Chill inflicted
- [x] 254% more Freeze Buildup
- [x] Explosion and Chilled Ground radius are 2.2 metres

### Flame Breath

The plan tries it when you wear one of these. Talisman. Gem level 13.

- Shapeshift into a Wyvern and take to the skies, immolating enemies with a jet of fire. Channelling ends after a short amount of time but can be prolonged by spending Rage. Consumes a Power Charge if possible to Empower the Skill, Gaining extra Lightning damage and spending Rage more slowly.
- [x] Converts 100% of Physical damage to Fire damage
- [ ] Ignites from a single use of this Skill Compound (left out: Only when something dies, and too small or too rare for the pack score)
- [x] Inflicts 200% more Flammability Magnitude
- [x] 60% less Ignite Magnitude
- [ ] Rage cost is ignored for first 4 seconds of Channelling (left out: Rage and Darkness push each other out)
- [ ] Cannot gain Rage while using this Skill (left out: Rage and Darkness push each other out)
- [x] Immolation radius is 2 metres
- [ ] Empowered Flame Breath Gains 50% of / damage as Lightning damage (MISSING: not read, since this tool was made for daggers)
- [ ] Empowered Flame Breath costs 50% less Rage per second (left out: Rage and Darkness push each other out)

### Flash Grenade

The plan tries it when you wear one of these. Crossbow. Gem level 3.

- Fire a bouncing Grenade that unleashes a Blinding, Stunning explosion when its fuse expires.
- [x] Detonation Time is 0.85 seconds
- [ ] Blinds targets Hit (left out: Slows or marks the ground, which this score does not count)
- [x] 500% more Stun buildup
- [ ] Spends a Cooldown use per Projectile fired (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Projectiles cannot Fork
- [x] Explosion radius is 2.9 metres

### Flicker Strike

The plan tries it when you wear one of these. Quarterstaff. Gem level 13.

- Teleport to an enemy and Strike them. Consumes Power Charges to perform additional teleporting Strikes on nearby enemies.
- [x] Teleports and Strikes 2 additional times per Power Charge, with 185% more Attack Speed
- [ ] You cannot gain Power Charges while using this Skill (left out: No skill in these combos spends Charges)

### Forge Hammer

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 9.

- Hurl a fiery hammer that Slams into the ground and lodges there. While the hammer is lodged in the ground, reusing this Skill recalls the hammer and resets the Skill's cooldown. Alternatively, using a Warcry near the lodged hammer causes it to shatter, releasing a number of Molten Fissures in a spiral.
- [ ] Creates 5 fissures (MISSING: not read, since this tool was made for daggers)
- [x] Converts 30% of Physical damage to Fire damage
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [x] Impact radius is 1.8 metres
- [x] Hammer duration is 12 seconds
- [x] Cooldown does not recover while the hammer is lodged
- [x] Converts 100% of Physical damage to Fire damage
- [ ] Aftershocks deal 40% less damage (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Cooldown does not recover during Buff effect
- [x] Fissure duration is 8 seconds
- [ ] Limit 10 Fissures (MISSING: not read, since this tool was made for daggers)

### Fragmentation Rounds

The plan tries it when you wear one of these. Crossbow. Gem level 1.

- Load your Crossbow with Piercing bolts that fragment in flight. Bolts that hit a Frozen enemy Consume the Freeze and cause an explosion of shrapnel. Bolts that hit an Ice Crystal cause it to explode. These fragments can Merge.
- [x] Fires 10 fragments per shot
- [x] Bolts Pierce 3 Targets
- [x] Converts 100% of Physical damage to Cold damage
- [x] Explosion radius is 2 metres
- [ ] Consumes Freeze on enemies Hit to / trigger a secondary explosion at their location / Secondary explosions cannot Consume Freeze (MISSING: not read, since this tool was made for daggers)
- [x] +1 Bolt loaded per clip

### Freezing Salvo

The plan tries it when you wear one of these. Bow. Gem level 3.

- Passively gains Seals over time. Using the skill fires a projectile, and breaks the Seals, Repeating for each of them, and for each additional projectile the skill is given. For each time it Repeats normally, it will also Repeat an additional time targeting a different Ice Fragment in its area of effect if able, Detonating those Ice Fragments immediately.
- [ ] Modifiers to number of Projectiles instead apply to the number of times this skill Repeats (left out: Only when something dies, and too small or too rare for the pack score)
- [x] Converts 80% of Physical damage to Cold damage
- [x] 48% more Magnitude of Chill inflicted
- [x] 48% more Freeze Buildup
- [x] Maximum 10 Seals
- [ ] Gains a Seal every 0.75 seconds (MISSING: not read, since this tool was made for daggers)
- [x] Impact radius is 1.2 metres

### Frozen Locus

The plan tries it when you wear one of these. Quarterstaff. Gem level 1.

- Leap backward and crack the ground with your staff to call forth an Ice Crystal which can be damaged by you and enemies. If the Crystal is destroyed it causes an icy explosion. This skill can be used while using other skills.
- [ ] Limit 1 Ice Crystal (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Ice Crystal duration is 10 seconds
- [ ] Ice Crystal has 825 maximum Life (left out: Life or mana you get back)
- [x] Converts 100% of Physical damage to Cold damage
- [x] 50% more Freeze Buildup
- [x] Explosion radius is 3.4 metres

### Furious Slam

The plan tries it when you wear one of these. Talisman. Gem level 1.

- Shapeshift into a Bear and Slam the ground with great force, causing a pair of shockwaves. Can spend Rage to create larger shockwaves that leave behind Jagged Ground.
- [x] 60% more Stun buildup
- [ ] +0.4 seconds to base attack time if not standing (MISSING: not read, since this tool was made for daggers)
- [ ] +0.4 seconds to base use time when Shapeshifting (MISSING: not read, since this tool was made for daggers)
- [x] Shockwave radius is 2 metres
- [ ] Spends 10 Rage to perform enraged slam if possible (left out: Rage and Darkness push each other out)
- [x] Shockwave radius is 3 metres
- [x] Jagged Ground duration is 4 seconds

### Fury of the Mountain

The plan tries it when you wear one of these. Talisman. Gem level 5.

- Shapeshift into a Bear and repeatedly pound the ground, creating Molten Fissures that travel randomly in a wide arc in front of you.
- [x] Converts 80% of Physical damage to Fire damage
- [ ] Aftershocks deal 40% less damage (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Modifiers to Attack speed also affect this Skill's cost
- [x] Gain 3 Rage on Hit
- [x] Fissure duration is 12 seconds
- [ ] Limit 12 Fissures (MISSING: not read, since this tool was made for daggers)

### Galvanic Rounds

The plan tries it when you wear one of these. Crossbow. Gem level 5.

- Load your Crossbow with a clip of charged bolts which emit Chaining Lightning beams when they Hit enemies. Using this Skill again Reloads the clip.
- [x] Converts 70% of Physical damage to Lightning damage
- [x] 400% more chance to Shock
- [x] Cannot Chain
- [x] Converts 100% of Physical damage to Lightning damage
- [x] 280% more chance to Shock
- [x] Beam Chains to 2 enemies
- [x] 20% less Reload speed
- [ ] 14 Bolts loaded per clip (MISSING: not read, since this tool was made for daggers)

### Gas Arrow

The plan tries it when you wear one of these. Bow. Gem level 7.

- Fire a noxious arrow at the ground, creating a cloud of flammable gas that inflicts Necrotic Poison on enemies within it. The cloud will detonate if hit by a Detonator Skill, creating a fiery blast.
- [ ] Impact radius is 1.8 metres (MISSING: not read, since this tool was made for daggers)
- [x] Inflicts Necrotic Poison on targets within the cloud as though Hitting them
- [x] Gains +20% more Radius per second, up to a maximum of +80% (Clouds of Pestilent Volley grow until a Trap sets them off. Poison Trap grows too, but one enemy gets hit the same way)
- [ ] Cloud radius is 1.8 metres (MISSING: not read, since this tool was made for daggers)
- [x] Cloud duration is 4 seconds
- [x] Converts 100% of Physical damage to Fire damage

### Gas Grenade

The plan tries it when you wear one of these. Crossbow. Gem level 5.

- Fire a bouncing Grenade that causes a burst of Poison gas when its fuse expires, damaging enemies and leaving behind a growing gas cloud that inflicts Necrotic Poison on enemies within it. Detonator skills will cause the cloud to explode in a fiery blast.
- [x] Detonation Time is 2 seconds
- [ ] Spends a Cooldown use per Projectile fired (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Projectiles cannot Fork
- [x] Impact radius is 1.8 metres
- [x] Inflicts Necrotic Poison on targets within the cloud as though Hitting them
- [x] Gains 25% more Radius per second, up to a maximum of 100% (Clouds of Pestilent Volley grow until a Trap sets them off. Poison Trap grows too, but one enemy gets hit the same way)
- [x] Cloud radius is 1.8 metres
- [x] Cloud Duration is 6 seconds
- [x] Converts 100% of Physical damage to Fire damage

### Gathering Storm

The plan tries it when you wear one of these. Quarterstaff. Gem level 13.

- Flip backward and Channel to charge your Quarterstaff with Lightning. Releasing causes you to dash towards the target location, damaging enemies along the way. Releasing with Perfect Timing performs a Lightning-assisted dash that releases shockwaves from enemies you dash through. Perfectly Timed dash also explodes Tempest Bells on hit creating a shockwave that deals more damage and has a larger area, leaving Shocked Ground in its wake. This skill cannot be Ancestrally Boosted.
- [x] Converts 20% of Physical damage to Lightning damage
- [x] +1 metre to Melee Strike Range
- [x] Modifiers to Attack speed also affect this Skill's cost
- [x] Converts 70% of Physical damage to Lightning damage
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Shockwave radius is 2.2 metres
- [x] Shockwave radius is 3.2 metres / Shocked Ground radius is 3.2 metres

### Glacial Bolt

The plan tries it when you wear one of these. Crossbow. Gem level 7.

- Load your Crossbow with icy bolts that create two walls of Ice Crystals at the end of their flight.
- [x] Converts 60% of Physical damage to Cold damage
- [x] Converts 100% of Physical damage to Cold damage
- [ ] 50% more area of effect if Shattered (MISSING: not read, since this tool was made for daggers)
- [ ] 80% less damage if destroyed within 0.5 seconds by something other than you (MISSING: not read, since this tool was made for daggers)
- [x] Explosion radius is 1.8 metres
- [x] Wall lasts 8 seconds
- [x] Ice Crystals have 1100 maximum Life
- [x] +1 Bolt loaded per clip

### Glacial Cascade

The plan tries it when you wear one of these. Quarterstaff. Gem level 1.

- Sweep your Quarterstaff upwards, releasing an icy fissure which deals damage in a series of bursts culminating in a large spike. Frozen enemies hit by the final spike are dealt heavy damage but the Freeze is Consumed. Ice Crystals hit by the final spike explode.
- [x] Converts 80% of Physical damage to Cold damage
- [x] Burst radius is 0.6 metres
- [ ] Wave length is 4.8 metres (MISSING: not read, since this tool was made for daggers)
- [ ] Causes 8 Bursts (MISSING: not read, since this tool was made for daggers)
- [x] Converts 100% of Physical damage to Cold damage
- [x] Consumes Freeze on enemies to deal 295% more Damage
- [ ] Cannot Knock Enemies Back (MISSING: not read, since this tool was made for daggers)
- [x] Burst radius is 0.9 metres

### Glacial Lance

The plan tries it when you wear one of these. Spear. Gem level 7.

- Throw a single Piercing lance that leaves icy fragments in its wake. The fragments Chill nearby enemies. Consumes a Frenzy Charge if possible to cause the glacial fragments created by the first Projectile to explode outwards after a short duration, peppering enemies with shrapnel.
- [x] Number of Projectiles cannot be modified
- [x] Converts 80% of Physical damage to Cold damage
- [x] 127% more Magnitude of Chill inflicted
- [x] 127% more Freeze Buildup
- [x] Pierces all Targets
- [x] Projectiles cannot Fork
- [x] Projectiles cannot Split
- [ ] Chilling radius is 1.2 metres (left out: Slows or marks the ground, which this score does not count)
- [x] Frenzy-Charged fragment duration is 1 second
- [x] Fragment duration is 6 seconds
- [x] Converts 100% of Physical damage to Cold damage
- [x] 177% more Magnitude of Chill inflicted
- [x] 177% more Freeze Buildup
- [ ] Explosion length is 2.6 metres (MISSING: not read, since this tool was made for daggers)

### Gladiator's Prowess

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 9.

- Whirl around you, Striking with both of your Swords. Hitting a Parried target Consumes the Debuff to cause an explosion of gore that inflicts Bleeding, and Hitting an enemy that is Primed for Stun will Heavy Stun them. Holding down the Skill places you in a Ready Stance. This Skill can place you in both Blood and Sand Stances. Gain Blood Stance if you caused a blood explosion and Sand Stance if you Heavy Stunned an enemy with this Skill. Consumes a Frenzy Charge if possible to cause Blood explosions on Hit, send out Sand Disks on use, and automatically enter Blood and Sand Stance.
- [x] +0.5 metres to Melee Strike Range
- [x] Both weapons Hit separately while Dual Wielding
- [x] Inflicts Bleeding
- [x] Explosion radius is 1.5 metres
- [ ] Sends out 3 Disks (MISSING: not read, since this tool was made for daggers)
- [x] Disks Hit every 0.15 seconds
- [x] Disk radius is 0.7 metres
- [x] Disk duration is 1.4 seconds
- [ ] Disks gain up to 150% more area of / effect over their base duration (MISSING: not read, since this tool was made for daggers)

### Haemorrhage

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 3.

- Perform a series of three extended slashes that open wounds in your target. Bleeding targets Hit have their Bleeding Ruptured, causing the Bleeding damage to be dealt more quickly. The Final Strike has a longer range, Ruptures more Bleeding, and is performed immediately if you use this Skill from Ready Stance. Hitting a Bleeding target causes its blood to erupt in an explosion of gore.
- [ ] Hitting a Bleeding target Ruptures Bleeding equal to 200% of Physical Hit damage dealt (left out: Needs Bleeding, and nothing here makes enemies Bleed)
- [x] +2.5 metres to Melee Strike Range
- [ ] First Attack Hits separately with / both weapons while Dual Wielding (MISSING: not read, since this tool was made for daggers)
- [x] 20% less damage while Dual Wielding
- [ ] Hitting a Bleeding target Ruptures Bleeding equal to 400% of Physical Hit damage dealt (left out: Needs Bleeding, and nothing here makes enemies Bleed)
- [x] 25% less Attack Speed
- [x] +4.8 metres to Melee Strike Range
- [x] While Dual Wielding, both weapons Hit separately with 20% / less damage
- [x] Explosion radius is 1.4 metres

### Hailstorm Rounds

The plan tries it when you wear one of these. Crossbow. Gem level 11.

- Passively generate bolts of ice at a frequency equal to Reload time, up to a cap. Activate to Load the accumulated bolts into your Crossbow. All loaded bolts are fired at once, causing them to rain down over the target area.
- [x] Converts 80% of Physical damage to Cold damage
- [x] 127% more Magnitude of Chill inflicted
- [x] 127% more Freeze Buildup
- [ ] Can Hit each enemy only once every 0.2 seconds (MISSING: not read, since this tool was made for daggers)
- [x] Impact radius is 1 metre
- [x] Rain radius is 4 metres
- [x] 150% more Reload speed
- [ ] Can store up to 40 Bolts (MISSING: not read, since this tool was made for daggers)

### High Velocity Rounds

The plan tries it when you wear one of these. Crossbow. Gem level 3.

- Load your Crossbow with Piercing bolts that apply Riven Armour to enemies with Fully Broken Armour, causing any Hits against those enemies to deal extra damage.
- [x] Bolts Pierce 6 Targets
- [x] Applies Riven Armour on Hit / Riven Armour lasts until Fully Broken Armour is removed
- [x] +1 Bolt loaded per clip

### Ice Shards

The plan tries it when you wear one of these. Crossbow. Gem level 5.

- Load your Crossbow with a clip of icy bolts that rapidly fire at the ground, leaving a shard of ice at the impact location that arms after a duration. After arming, the ice shards explode when enemies step on them, dealing more damage the longer they have been armed, up to a maximum. Using this Skill again Reloads the clip.
- [x] Converts 60% of Physical damage to Cold damage
- [x] Cannot Chain
- [x] Converts 100% of Physical damage to Cold damage
- [x] Chills Enemies as though dealing 290% more damage
- [x] Explosion radius is 2.5 metres
- [x] Shard duration is 10 seconds
- [ ] Shards arm after 1.5 seconds (MISSING: not read, since this tool was made for daggers)
- [ ] Shards deal up to 400% more damage 2 seconds after arming (MISSING: not read, since this tool was made for daggers)
- [ ] Maximum 16 active shards (MISSING: not read, since this tool was made for daggers)
- [x] +16 Bolts loaded per clip

### Ice Shot

The plan tries it when you wear one of these. Bow. Gem level 5.

- Fire an icy arrow that sprays a cone of ice shards when it hits a target.
- [x] Converts 80% of Physical damage to Cold damage
- [x] 50% more Magnitude of Chill inflicted
- [x] 25% more Freeze Buildup
- [x] Number of Projectiles cannot be modified
- [x] Converts 100% of Physical damage to Cold damage
- [x] Fires 7 Projectiles

### Ice Strike

The plan tries it when you wear one of these. Quarterstaff. Gem level 5.

- Perform a fast icy Strike. Using this Attack three times in quick succession causes a final strike that is slower and more powerful.
- [x] Converts 80% of Physical damage to Cold damage
- [x] 50% less Attack Speed
- [x] +0.7 metres to Melee Strike Range

### Incendiary Shot

The plan tries it when you wear one of these. Crossbow. Gem level 3.

- Load your Crossbow with flaming bolts that fragment in flight, damaging and Igniting enemies on hit and in a small cone behind their final target. These fragments can Merge.
- [ ] Ignites you inflict with this skill deal Damage 200% more rapidly (left out: Only when something dies, and too small or too rare for the pack score)
- [x] Converts 80% of Physical damage to Fire damage
- [x] Inflicts 300% more Flammability Magnitude
- [ ] Consumes 5 Heat if possible to / gain 100% more Ignite Magnitude (MISSING: not read, since this tool was made for daggers)
- [x] Bolts shatter on impact, dealing Damage in a 2 metre cone
- [x] Fires 10 fragments per shot
- [ ] 30% more Ignite duration for each Fragment in a single hit (MISSING: not read, since this tool was made for daggers)
- [x] +1 Bolt loaded per clip

### Killing Palm

The plan tries it when you wear one of these. Quarterstaff. Gem level 1.

- Dash to an enemy and Strike them, Culling enemies if their life is low enough and performing additional dashing Strikes to other Cullable targets in range if your target was Culled. Each enemy killed by this strike grants a Power Charge, with higher Rarity monsters granting additional Charges. Enemies around you that can be Culled will be highlighted.
- [x] Culling Strike
- [x] Can't be Evaded
- [ ] Dashes and Strikes 4 additional Cullable targets (left out: Only when something dies, and too small or too rare for the pack score)
- [ ] Normal and Magic monsters grant 1 Power Charge / Rare monsters grant 2 Power Charges / Unique monsters grant 3 Power Charges (left out: No skill in these combos spends Charges)

### Leap Slam

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 7.

- Jump into the air, damaging and Knocking Back enemies with your mace where you land. Enemies you would land on are ; pushed out of the way.
- [ ] Up to +0.5 seconds to Attack Time based on distance travelled (MISSING: not read, since this tool was made for daggers)
- [ ] Minimum Use Time is 0.65 seconds (MISSING: not read, since this tool was made for daggers)
- [x] 68% more Stun buildup
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [x] Impact radius is 2.5 metres
- [x] Consumes Fully Broken Armour on enemies to cause 500% more Stun buildup

### Lightning Arrow

The plan tries it when you wear one of these. Bow. Gem level 1.

- Fire a charged arrow at the target. On hitting an enemy or wall, the arrow will fire Chaining Lightning beams at nearby enemies.
- [x] Converts 80% of Physical damage to Lightning damage
- [x] Cannot Chain
- [x] Beam targeting radius is 3.2 metres
- [ ] Fires beams at up to 3 additional Enemies near the target (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Chains 2 times

### Lightning Rod

The plan tries it when you wear one of these. Bow. Gem level 1.

- Fire an arrow that drops from above, creating a Lightning burst. The arrow remains in the ground, and any Chaining Lightning beams can Chain to it. When Chained to, the arrows charge up for a brief period before releasing another Lightning burst. The Lightning Arrow Skill reduces this delay, causing bursts to happen more quickly.
- [x] Converts 100% of Physical damage to Lightning damage
- [ ] Burst radius is 2 metres (MISSING: not read, since this tool was made for daggers)
- [x] Maximum Arrow duration is 20 seconds
- [ ] Arrow disappears after being Chained to 8 times (MISSING: not read, since this tool was made for daggers)
- [ ] Maximum 10 active Arrows (MISSING: not read, since this tool was made for daggers)

### Lightning Spear

The plan tries it when you wear one of these. Spear. Gem level 3.

- Throw a single copy of your spear. When it hits an enemy it bursts, firing secondary lightning bolt Projectiles at multiple other enemies within a large area around it. Consumes a Frenzy Charge if possible to cause the main spear to split into multiple copies on impact, each of which then bursts.
- [x] Converts 80% of Physical damage to Lightning damage
- [x] 100% more chance to Shock
- [ ] Projectiles can Split from hitting terrain (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Projectiles cannot Fork
- [ ] Spear cannot Pierce, Fork, Chain or Return / Modifiers to the number of Projectiles fired only affect / the maximum number of lightning bolt Projectiles (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Splits towards 3 targets when Consuming a Frenzy Charge
- [x] Converts 100% of Physical damage to Lightning damage
- [x] 200% more chance to Shock
- [x] Fires lightning bolts at targets within 5 metre radius
- [ ] Fires 5 bolts (left out: Belongs to a weapon or a skill that these combos do not use)

### Lunar Assault

The plan tries it when you wear one of these. Talisman. Gem level 1.

- Shapeshift into a Werewolf and swipe with your claws, projecting an arc of moonlight and ice forward in a crescent.
- [x] Converts 80% of Physical damage to Cold damage
- [x] 366% more Magnitude of Chill inflicted
- [x] 366% more Freeze Buildup

### Magnetic Salvo

The plan tries it when you wear one of these. Bow. Gem level 13.

- Aim skyward and fire energy missiles at lingering bolts or arrows created by other Lightning Attacks in front of you. The missiles explode if they land close to a lingering bolt or arrow, dealing more damage in a larger area but destroying that bolt or arrow in the process.
- [x] Converts 80% of Physical damage to Lightning damage
- [x] Impact radius is 1 metre
- [ ] Fires up to 8 missiles (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Converts 100% of Physical damage to Lightning damage
- [ ] Fires 8 Arrows (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Explosion radius is 2.4 metres

### Molten Blast

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 5.

- Gouge molten rock from the ground and fling it at the target. The Projectile explodes on collision, damaging enemies and scattering shrapnel in a cone behind it.
- [x] Converts 60% of Physical damage to Fire damage
- [x] Inflicts 200% more Flammability Magnitude
- [x] 100% more Ignite duration
- [ ] Ignite inflicted also Breaks Armour equal / to 50% of Ignite damage (MISSING: Fully Broken Armour is 25% more Physical damage from Hits, and takes the Armour away. Only Ravenous Swarm plays it so far)
- [x] While Dual Wielding, fires twice as many Projectiles distributed between your weapons, with 15% less attack speed
- [x] Explosion radius is 1.6 metres
- [x] Number of Projectiles cannot be modified
- [x] Converts 100% of Physical damage to Fire damage
- [x] Fires 8 Projectiles

### Molten Forge

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 1.

- Call down an Anvil from the sky, Slamming into the ground after a delay. Striking the Anvil creates a damaging shockwave, and builds up Forged in Flame on your Weapon, causing your Slam Skills to deal bonus Fire damage. When Ignited, the shockwaves deal extra Fire Damage.
- [x] While Dual Wielding, both weapons Hit separately with 35% / less damage
- [x] Impact radius is 2.4 metres
- [ ] Anvil fall delay is 1 second (MISSING: not read, since this tool was made for daggers)
- [ ] Limit 1 Anvil (MISSING: not read, since this tool was made for daggers)
- [ ] Anvil is destroyed after 6 Hits (MISSING: not read, since this tool was made for daggers)
- [x] Anvil duration is 10 seconds
- [ ] Gain 1 Forged in Flame when you Hit the Anvil with a Strike (left out: Needs a Heavy Stun, which this score does not count)
- [x] Converts 30% of Physical damage to Fire damage
- [x] Shockwave radius is 2.4 metres
- [ ] 30% more Area of Effect per 0.1 metres of / Knockback the triggering Hit would have caused (MISSING: not read, since this tool was made for daggers)
- [ ] Shockwave can be triggered once every 0.3 seconds (left out: Needs Shock, which is rare with these skills)
- [ ] Gains 50% of Physical Damage as Extra Fire Damage while the Anvil is Ignited (MISSING: not read, since this tool was made for daggers)

### Oil Barrage

The plan tries it when you wear one of these. Talisman. Gem level 9.

- Shapeshift into a Wyvern and spit Oil at enemies, creating Oil Ground where the Projectiles land. Consumes Power Charges if possible to instead Channel a sustained barrage of electrified Oil that does not create Oil Ground. Projectiles are fired in sequence, allowing multiple Projectiles to Hit the same target.
- [x] Fires 3 Projectiles
- [x] Modifiers to Attack speed also affect this Skill's cost
- [ ] Oil Slows enemy movement speed by 20% (left out: Slows or marks the ground, which this score does not count)
- [x] Oil applies Exposure, lowering Total / Elemental Resistances by 30%
- [x] Oil spray radius is 2.1 metres
- [x] Oil Duration is 6 seconds
- [ ] Channelling ends after one group of Projectiles (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Converts 100% of Physical damage to Fire damage
- [ ] Once Ignited, Oil Ground adds 100% of this Attack's Fire Damage as unscalable Damage to the Ignite (left out: Slows or marks the ground, which this score does not count)
- [x] Oil Ground radius is 2.1 metres
- [x] Oil Ground Duration is 6 seconds
- [x] Converts 40% of Physical damage to Lightning damage
- [x] Cannot Chain
- [x] Impact radius is 2.1 metres
- [x] Oil duration is 6 seconds
- [ ] Consumes a Power Charge every 1.5 seconds to / continue Channelling (left out: No skill in these combos spends Charges)
- [ ] You cannot gain Power Charges while using this Skill (left out: No skill in these combos spends Charges)

### Oil Grenade

The plan tries it when you wear one of these. Crossbow. Gem level 9.

- Fire a bouncing Grenade that bursts in a spray of Oil when the fuse expires or when it impacts an Enemy, dealing minimal damage but covering the ground and nearby enemies in Oil. Oil created this way can be Ignited by Detonator Skills or Ignited Ground.
- [x] Detonation Time is 1.6 seconds
- [ ] Spends a Cooldown use per Projectile fired (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Projectiles cannot Fork
- [ ] Oil Slows enemy movement speed by 40% (left out: Slows or marks the ground, which this score does not count)
- [x] Oil applies Exposure, lowering Total / Elemental Resistances by 30%
- [x] Damage and Oil spray radius is 2.3 metres
- [x] Oil Duration is 6 seconds
- [x] Converts 100% of Physical damage to Fire damage
- [ ] Once Ignited, Oil Ground adds 150% of this Attack's Fire Damage as unscalable Damage to the Ignite (left out: Slows or marks the ground, which this score does not count)
- [x] Oil Ground is 2.3 metres
- [x] Oil Ground Duration is 6 seconds

### Perfect Strike

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 5.

- Channel to charge up your weapon with Fire. Releasing with Perfect Timing will create a damaging wave of intense Fire.
- [x] Converts 40% of Physical damage to Fire damage
- [x] While Dual Wielding, both weapons Hit separately with 30% less damage / Modifiers to Attack speed also affect this Skill's cost
- [x] Converts 80% of Physical damage to Fire damage
- [x] +3.5 metres to Melee Strike Range

### Perforate

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 5.

- Stab forward three times in rapid succession. The Final Strike in the sequence drills forward, causing rapid additional Hits that inflict Bleeding. Using this Skill from Ready Stance immediately performs the Final Strike, and additionally causes the drill's first Hit against each enemy to release a Blood Nova if you are in Blood Stance or Sand Disks if you are in Sand Stance.
- [x] +0.5 metres to Melee Strike Range
- [ ] Second and third Attack Hit separately with / both weapons while Dual Wielding (MISSING: not read, since this tool was made for daggers)
- [x] 20% less damage while Dual Wielding
- [x] 400% more Magnitude of Bleeding inflicted
- [x] Inflicts Bleeding
- [x] Drill Length is 3.2 metres
- [x] 100% more Area of Effect with Two-Handed Weapons
- [x] Drill Hits every 0.15 seconds
- [x] While Dual Wielding, both weapons Hit separately with 20% / less damage
- [x] Wave radius is 1 metre
- [ ] Sends out 5 waves in a nova (MISSING: not read, since this tool was made for daggers)
- [x] Disks Hit every 0.15 seconds
- [x] Disk radius is 0.5 metres
- [x] Disk duration is 0.4 seconds
- [ ] Sends out 1 Disk per side (MISSING: not read, since this tool was made for daggers)
- [ ] Disks gain up to 150% more area of effect over their base duration (MISSING: not read, since this tool was made for daggers)

### Permafrost Bolts

The plan tries it when you wear one of these. Crossbow. Gem level 1.

- Load your Crossbow with icy bolts that fragment in flight, damaging enemies on hit and in a small cone behind their final target. The icy coating on the bolts makes them extremely potent at Freezing enemies. These fragments can Merge.
- [x] Pierces 3 targets
- [x] Converts 80% of Physical damage to Cold damage
- [x] 344% more Magnitude of Chill inflicted
- [x] 344% more Freeze Buildup
- [x] Bolts shatter on impact, dealing Damage in a 2.7 metre cone
- [x] Fires 10 fragments per shot
- [x] +1 Bolt loaded per clip

### Plasma Blast

The plan tries it when you wear one of these. Crossbow. Gem level 13.

- Load your Crossbow with unstable bolts that require a lengthy charging period to fire but deal devastating damage, Pierce through enemies, and explode upon hitting terrain. Additional Projectiles are fired in a spread, unlike other Crossbow Skills.
- [x] Converts 80% of Physical damage to Lightning damage
- [x] Pierces all Targets
- [x] 50% increased Magnitude of Shock inflicted
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Explosion radius is 3.2 metres
- [ ] 1 Bolt loaded per clip (MISSING: not read, since this tool was made for daggers)

### Poisonburst Arrow

The plan tries it when you wear one of these. Bow. Gem level 1.

- Fire a virulent arrow that creates a burst of Poison on hit, affecting all enemies in an area.
- [x] Poison inflicted by this Skill is affected by Modifiers to Skill Effect Duration
- [x] Does not Hit, but Poisons targets as though Hitting them
- [x] Burst radius is 1.9 metres
- [x] Poison duration is 4 seconds

### Primal Strikes

The plan tries it when you wear one of these. Spear. Gem level 9.

- Perform a Lightning-charged stab that can be chained into a combination of up to three attacks. The first two attacks conjure a charging Wildwood spirit if they Hit a Shocked enemy and refresh Shock duration. The third attack is a large swipe that inflicts Elemental Exposure, and can Consume Shock to conjure a stampede of spirits.
- [x] Converts 40% of Physical damage to Lightning damage
- [x] +0.5 metres to Melee Strike Range
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Charge length is 8.6 metres
- [x] Charge width is 1.8 metres
- [x] Inflict Elemental Exposure on Hit, lowering Total Elemental Resistances by 50%
- [x] 35% less Attack Speed
- [x] Converts 60% of Physical damage to Lightning damage
- [x] +1.7 metres to Melee Strike Range
- [ ] Consume Shock on Hit (left out: Needs Shock, which is rare with these skills)

### Rain of Arrows

The plan tries it when you wear one of these. Bow. Gem level 9.

- Fire a hail of arrows into the air, causing them to rain from above. Consumes a Frenzy Charge to fire more arrows.
- [ ] Fires 34 Arrows (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Can Hit each enemy only once every 0.12 seconds
- [x] Rain radius is 3.6 metres
- [x] Arrow impact radius is 0.7 metres
- [ ] Maximum 1 arrow rain (MISSING: not read, since this tool was made for daggers)
- [x] One arrow lands every 0.08 seconds
- [x] Fires 150% more Arrows if a Frenzy Charge was consumed
- [ ] Modifiers to Projectile speed apply to arrow landing frequency (left out: Where projectiles fly. One enemy gets hit the same way)

### Rake

The plan tries it when you wear one of these. Spear. Gem level 3.

- Dash towards an enemy and perform a lacerating slash, inflicting Bleeding on all enemies struck.
- [x] +0.2 metres to Melee Strike Range
- [ ] Deals up to 100% more Damage, based on the distance travelled (MISSING: not read, since this tool was made for daggers)
- [x] Inflicts Bleeding

### Rampage

The plan tries it when you wear one of these. Talisman. Gem level 11.

- Shapeshift into a Bear and charge forward, Slamming the ground as you run. Channelling ends after a short amount of time but can be prolonged by spending Rage.
- [ ] +0.5 seconds to base attack time if not standing (MISSING: not read, since this tool was made for daggers)
- [ ] Rage cost is ignored for first 2.5 seconds of Channelling (left out: Rage and Darkness push each other out)
- [ ] Run speed is affected by movement speed modifiers instead of Attack speed modifiers (MISSING: not read, since this tool was made for daggers)
- [ ] Cannot gain Rage while using this Skill (left out: Rage and Darkness push each other out)
- [x] Impact radius is 2.2 metres

### Rapid Assault

The plan tries it when you wear one of these. Spear. Gem level 5.

- Perform a series of six rapid stabs. The final stab inflicts Bleeding and leaves a spearhead stuck in the target, Maiming them for a duration. Detonator Skills will cause the stuck spearheads to explode, dealing further damage to the target and other nearby enemies.
- [x] +0.6 metres to Melee Strike Range
- [ ] Limit 5 Spearheads stuck in each Target (MISSING: not read, since this tool was made for daggers)
- [x] +1.2 metres to Melee Strike Range
- [x] Inflicts Bleeding
- [x] Knocks Back Enemies
- [x] Spearhead duration is 30 seconds
- [x] Explosion radius is 2.4 metres

### Rapid Shot

The plan tries it when you wear one of these. Crossbow. Gem level 5.

- Load your Crossbow with a large clip of heated bolts. Heat builds up on your Crossbow as you fire them. Other Skills can Consume Heat for extra benefits. Using this Skill again Reloads the clip.
- [x] Converts 60% of Physical damage to Fire damage
- [ ] Maximum 35 Heat (MISSING: not read, since this tool was made for daggers)
- [ ] 100 Bolts loaded per clip (MISSING: not read, since this tool was made for daggers)

### Rending Dash

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 5.

- Dash through an enemy or target location, dealing damage as you travel and Culling enemies with low enough Life. Wind Blades on enemies you Hit are activated immediately and deal extra damage, and enemies suffering from Blood Loss lose extra life. Can be used in Ready Stance without breaking the stance. Each enemy killed by this dash grants a Frenzy Charge, with higher Rarity monsters granting additional Charges. Enemies around you that can be Culled will be highlighted.
- [x] Culling Strike
- [ ] Hits immediately activate Wind Blades on targets, as though they stored 325% more damage (left out: Belongs to a weapon or a skill that these combos do not use)
- [ ] Killing Blows Dismember targets (left out: Only when something dies, and too small or too rare for the pack score)
- [ ] Normal and Magic monsters grant 1 Frenzy Charge / Rare monsters grant 2 Frenzy Charges / Unique monsters grant 3 Frenzy Charges (left out: No skill in these combos spends Charges)
- [ ] Consumes the target's Blood Loss to cause it to Lose Life equal to 40% of consumed Blood Loss at a rate of 10% of maximum Life per second (left out: Needs Bleeding, and nothing here makes enemies Bleed)
- [x] Dash width is 1.2 metres

### Resonating Shield

The plan tries it when you wear one of these. Targe. Gem level 5.

- Repeatedly hammer your Shield with your weapon causing damaging shockwaves in an area around you. Enemies hit by the shockwave lose Armour for a duration. While Channelling Resonating Shield, your Shield is raised and you will Block all incoming Blockable hits.
- [x] Hits Break 91 Armour
- [x] 40 to 60 Base Off Hand Physical Damage
- [x] 5 to 7 Added Physical Damage per 15 Armour on Shield
- [ ] Cannot be Empowered by Warcries (MISSING: not read, since this tool was made for daggers)
- [x] Modifiers to Attack speed also affect this Skill's cost
- [x] Shockwave radius is 2.3 metres

### Rolling Magma

The plan tries it when you wear one of these. Talisman. Gem level 3.

- Shapeshift into a Wyvern and lob a ball of magma that deals area damage as it hits the ground. The skill Chains, bouncing forward to deal damage multiple times. Impacts on Molten Fissures or Volcanos will activate them as though they were Slammed.
- [x] Converts 100% of Physical damage to Fire damage
- [x] Inflicts 100% more Flammability Magnitude
- [x] 100% more Ignite Magnitude
- [x] Chains 4 times
- [x] Impact radius is 1.6 metres

### Rolling Slam

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 1.

- Slam the ground to Stun enemies and knock them away, then continue forward and perform a devastating second Slam.
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [x] 50% more Stun buildup
- [x] Impact radius is 1.4 metres
- [x] 50% more Damage against Heavy Stunned Enemies
- [x] Impact radius is 1.8 metres

### Sand Scour

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 1.

- Step backwards and slash forward while flinging sand, Blinding enemies and Heavy Stunning enemies that are Primed for Stun. Consumes a Frenzy Charge if possible to additionally fire Sand Disks. This Skill can be used while using other Skills to interrupt them, and can be held to enter Ready Stance after use, or Sand Stance instead if an enemy was Heavy Stunned or a Frenzy Charge was Consumed.
- [x] Blind enemies on Hit
- [x] +1.9 metres to Melee Strike Range
- [x] While Dual Wielding, both weapons Hit separately with 35% / less damage
- [ ] Sends out 3 Disks (MISSING: not read, since this tool was made for daggers)
- [x] Disks Hit every 0.15 seconds
- [x] Disk radius is 0.7 metres
- [x] Disk duration is 1.4 seconds
- [ ] Disks gain up to 150% more area of / effect over their base duration (MISSING: not read, since this tool was made for daggers)

### Shattering Palm

The plan tries it when you wear one of these. Quarterstaff. Gem level 11.

- Dash to an enemy and Strike them with an Attack that manifests a wave of cold, coating nearby enemies in shards of ice. Dealing enough damage to these enemies will shatter the shards, causing an icy explosion that deals Attack damage.
- [x] Converts 60% of Physical damage to Cold damage
- [x] Can't be Evaded
- [x] Attaches Shards to enemies within a 3.8 metre radius
- [x] Converts 100% of Physical damage to Cold damage
- [x] Explosion radius is 1.6 metres

### Shield Charge

The plan tries it when you wear one of these. Targe. Gem level 3.

- Channel to charge in the target direction. You will crash into enemies on your path, stopping your charge and dealing damage to enemies in an area, and extra damage to the enemies you collided with. While charging, your Shield is raised and you will Block all incoming Blockable hits.
- [x] 33 to 50 Base Off Hand Physical Damage
- [x] 3 to 5 Added Physical Damage per 15 Armour on Shield
- [ ] Deals up to an additional +100% more Damage, based on the distance travelled (MISSING: not read, since this tool was made for daggers)
- [ ] Run speed is affected by movement speed modifiers instead of Attack speed modifiers (MISSING: not read, since this tool was made for daggers)
- [x] Modifiers to Attack speed also affect this Skill's cost
- [x] Impact radius is 2.4 metres
- [ ] Knocks Back Enemies (MISSING: not read, since this tool was made for daggers)
- [x] 6 to 8 Added Physical Damage per 15 Armour on Shield
- [x] 50% more Stun buildup

### Shield Wall

The plan tries it when you wear one of these. Targe. Gem level 7.

- Ram your Shield into the ground, throwing up an Earthen wall. Enemies can attack your wall segments, and your Slams, Warcries, and Shield Charge will instantly shatter them all. The segments explode when shattered, damaging enemies in front of and around them.
- [x] 40 to 60 Base Off Hand Physical Damage
- [x] 5 to 7 Added Physical Damage per 15 Armour on Shield
- [ ] 80% less damage if destroyed within 0.5 seconds by something other than you (MISSING: not read, since this tool was made for daggers)
- [ ] 100% more Damage if destroyed by your Skills (left out: Only when something dies, and too small or too rare for the pack score)
- [x] Explosion length is 4 metres
- [ ] Limit 2 active Earthen Shield Walls (MISSING: not read, since this tool was made for daggers)
- [x] Wall duration is 6 seconds
- [ ] Wall Segments have 1100 maximum Life (left out: Life or mana you get back)

### Shockburst Shards

The plan tries it when you wear one of these. Crossbow. Gem level 9.

- Load your Crossbow with charged bolts that fragment in flight, releasing damaging pulses upon Hitting an enemy affected by a Lightning Ailment. These fragments can Merge.
- [x] Converts 60% of Physical damage to Lightning damage
- [x] Fires 8 Projectiles
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Pulse radius is 1.5 metres
- [ ] 10% more Area of Effect per Merged fragment that generated the pulse (MISSING: not read, since this tool was made for daggers)
- [ ] 1 Bolt loaded per clip (MISSING: not read, since this tool was made for daggers)

### Shockchain Arrow

The plan tries it when you wear one of these. Bow. Gem level 11.

- Fire a Lightning-charged arrow that homes in on enemies afflicted by Lightning Ailments. Hitting such an enemy will cause your arrow to release a damaging shockwave and Chain towards nearby targets, with those Chaining Hits also releasing a shockwave. After the final Chain, the arrow lodges into the ground as a Lightning Rod. Consumes Shock from enemies it Hits, but not Electrocution.
- [x] Converts 80% of Physical damage to Lightning damage
- [x] Cannot Shock
- [ ] Projectile Chains 3 additional times on first hitting a Shocked or Electrocuted enemy, releasing a Shockwave on each Hit (left out: Measured: one Electrocution Trap fills about 2% of what it takes to Electrocute a boss. The rest of what it does is counted)
- [x] Arrow duration is 20 seconds
- [ ] Arrow disappears after being Chained to 8 times (MISSING: not read, since this tool was made for daggers)
- [ ] Maximum 10 active Arrows (MISSING: not read, since this tool was made for daggers)
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Shockwave radius is 2.5 metres

### Siege Cascade

The plan tries it when you wear one of these. Crossbow. Gem level 13.

- Load your Crossbow with enemy-seeking payloads which are fired into the air, dropping a bolt near every enemy in the target area. These bolts lodge in the ground and explode after a short delay.
- [ ] 100% more damage against Immobilised enemies (MISSING: not read, since this tool was made for daggers)
- [x] Fires Bolts at every Enemy within a 4 metre radius
- [x] Bolt explosion radius is 0.4 metres
- [x] Bolt explosion radius is 0.8 metres
- [x] 30% less Reload speed
- [x] +1 Bolt loaded per clip

### Siphoning Strike

The plan tries it when you wear one of these. Quarterstaff. Gem level 7.

- Dash to a target and Strike them with your Quarterstaff. If the target is Shocked, Consume their Shock to release a Lightning shockwave around the target and grant you a Power Charge. This skill cannot be Ancestrally Boosted.
- [x] +0.6 metres to Melee Strike Range
- [x] 50% more Stun buildup
- [x] Knocks Back Enemies
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Shockwave radius is 3 metres

### Skewer

The plan tries it when you wear one of these. One Hand Sword, Two Hand Sword. Gem level 7.

- Dash to your target and gut them to Inflict a Weakness, with Heavy Stunned targets having more of their Life affected. Enemies which have had a Weakness applied this way are immune to additional Inflicted Weaknesses until they are Heavy Stunned. Apply an additional Weakness if used while dual-wielding.
- [x] While Dual Wielding, both weapons Hit separately with 30% / more damage
- [ ] Inflicts a Weakness equal to 8% of the target's maximum Life, or 16% if they are Heavy Stunned (left out: Needs a Heavy Stun, which this score does not count)
- [ ] Applies Immune to Weakness on Hit / Immune to Weakness is removed when the target is Heavy Stunned (left out: Needs a Heavy Stun, which this score does not count)

### Snipe

The plan tries it when you wear one of these. Bow. Gem level 3.

- Channel to charge up your bow before releasing a powerful shot. Releasing with Perfect Timing causes the arrow to explode on impact and Consume Freeze on directly Hitting. Consuming Freeze enhances the explosion.
- [ ] Does not break Stealth until released (MISSING: not read, since this tool was made for daggers)
- [x] Modifiers to Attack speed also affect this Skill's cost
- [x] Explosion radius is 2.5 metres
- [x] Converts 100% of Physical damage to Cold damage
- [x] Explosion radius is 3 metres

### Spearfield

The plan tries it when you wear one of these. Spear. Gem level 5.

- Stab the ground causing multiple spears to burst out of the ground in front of you in a large area. The spears remain for a duration, or explode when enemies touch them, damaging and Maiming them.
- [ ] Creates 1 Spear per 0.2 metres of Radius (MISSING: not read, since this tool was made for daggers)
- [ ] 80% less damage if destroyed within 0.5 seconds by something other than you (MISSING: not read, since this tool was made for daggers)
- [x] Spears emerge within a 5.4 metre length cone
- [x] Spear duration is 10 seconds
- [ ] Maximum 70 active spears (MISSING: not read, since this tool was made for daggers)
- [ ] Maim on Hit (left out: Slows or marks the ground, which this score does not count)
- [ ] Maims from this Skill Slow an additional 10% (left out: Only when something dies, and too small or too rare for the pack score)
- [x] Explosion radius is 0.6 metres

### Spiral Volley

The plan tries it when you wear one of these. Bow. Gem level 13.

- Load your Bow with a volley of enchanted arrows and fire them in a circle as you spin forward, firing directly at targets if possible. Consumes Frenzy Charges to cause the arrows to deal more damage and Chain to other targets. Each target can only be Hit once.
- [ ] Fires 25 Arrows (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Chains 2 times per Frenzy Charge Consumed
- [x] 60% more Damage per Frenzy Charge Consumed
- [x] 100% more Damage if a Frenzy Charge was Consumed

### Staggering Palm

The plan tries it when you wear one of these. Quarterstaff. Gem level 3.

- Dash to an enemy and Strike them, instantly Heavily Stunning enemies which are Primed for Stun and performing additional dashing Strikes to other Primed targets in range if your first target was Stunned. Heavy Stunning an enemy with this Skill grants you a Buff that causes your Quarterstaff Attacks to also fire Projectiles for a short duration. Heavy Stunning additional enemies adds to the Buff's duration.
- [x] Can't be Evaded
- [x] Buff duration is 7.5 seconds
- [ ] Dashes and Strikes additional valid targets (MISSING: not read, since this tool was made for daggers)
- [ ] Maximum Buff duration is 30 seconds (MISSING: not read, since this tool was made for daggers)
- [x] Pierces all Targets

### Stampede

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 11.

- Charge forward, cracking the earth and leaving a patch of Jagged Ground with every footstep. At the end of your charge, a massive leaping Slam damages enemies and causes all nearby patches of Jagged Ground to explode, damaging enemies standing on them. The speed of this Skill is affected by movement speed instead of Attack speed.
- [ ] Run speed is affected by movement speed modifiers instead of Attack speed modifiers (MISSING: not read, since this tool was made for daggers)
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [ ] Creates Jagged Ground with base 6 seconds duration (left out: Slows or marks the ground, which this score does not count)
- [x] Impact and Jagged Ground radius are 1.2 metres
- [x] Impact radius is 3.2 metres
- [x] Explodes Jagged Ground within 3.2 metre radius of Slam and each patch of Jagged Ground exploded

### Storm Lance

The plan tries it when you wear one of these. Spear. Gem level 5.

- Throw an electrified Spear that lodges in the ground and periodically zaps nearby enemies with Lightning bolts. If the Spear is Detonated by another Skill, it immediately unleashes a volley of bolts and expires. Consumes a Frenzy Charge if possible to fire bolts more frequently for a shorter duration, automatically Detonate at the end of its duration, and create Shocked Ground on Detonation.
- [x] Converts 30% of Physical damage to Lightning damage
- [x] Pierces all Targets
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Fires bolts at enemies within a 3 metre radius
- [x] Shocked Ground duration is 8 seconds
- [x] Lodged spear duration is 1.5 seconds
- [x] Fires a bolt every 0.2 seconds
- [x] Fires bolts at enemies within a 2 metre radius
- [ ] Limit 3 lodged spears (MISSING: not read, since this tool was made for daggers)
- [x] Lodged spear duration is 6 seconds
- [x] Bolts Chain to 5 enemies
- [x] Fires a bolt every 0.8 seconds
- [ ] Fires 16 bolts (left out: Belongs to a weapon or a skill that these combos do not use)

### Storm Wave

The plan tries it when you wear one of these. Quarterstaff. Gem level 7.

- Sweep your Quarterstaff, projecting a bolt of Lightning through the ground in a long fissure ahead of you.
- [x] Converts 80% of Physical damage to Lightning damage
- [x] 100% more chance to Shock
- [x] Wave length is 8 metres
- [ ] Wave width is 1 metre (MISSING: not read, since this tool was made for daggers)

### Stormblast Bolts

The plan tries it when you wear one of these. Crossbow. Gem level 11.

- Load your Crossbow with charged bolts that land around the target location and explode if hit by a Detonator Skill or if a Lightning beam has chained to it. Using this Skill again Reloads the clip.
- [x] Converts 60% of Physical damage to Lightning damage
- [ ] Maximum of 30 active Bolts (MISSING: not read, since this tool was made for daggers)
- [x] Impact radius is 0.8 metres
- [x] Fires 3 Bolts
- [x] Charged Bolt duration is 10 seconds
- [x] Converts 100% of Physical damage to Lightning damage
- [ ] 30% more damage when detonated by a Detonator (MISSING: not read, since this tool was made for daggers)
- [x] Explosion radius is 1.6 metres
- [ ] 5 Bolts loaded per clip (MISSING: not read, since this tool was made for daggers)

### Stormcaller Arrow

The plan tries it when you wear one of these. Bow. Gem level 3.

- Fire an arrow that embeds where it lands for a short duration. At the end of the duration, a Lightning Bolt strikes the arrow, disintegrating it and damaging enemies, with a high chance to Shock. Shocking any enemy with the Bolt also applies Shock to all enemies near the impact.
- [x] Converts 80% of Physical damage to Lightning damage
- [x] Arrow duration is 1.5 seconds
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Shocks Enemies as though dealing 50% more Damage
- [x] 500% more chance to Shock
- [x] Impact radius is 1.9 metres
- [x] If any target Hit by Bolt is Shocked, also Shocks all Enemies within a 2.2 metre radius

### Sunder

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 9.

- Slam the ground, creating a roiling fissure that damages enemies in a sequence of areas in front of you. A number of enemies hit by the wave will release a shockwave, damaging other enemies. Hitting an enemy with Fully Broken Armour applies Sundered Armour, making it take additional increased Physical damage.
- [ ] +0.2 metres to wave length for each wave in the Sequence (MISSING: not read, since this tool was made for daggers)
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [x] Wave length is 0.9 metres
- [ ] Wave causes Shockwaves from up to 7 Enemies in each Area (left out: Needs Shock, which is rare with these skills)
- [ ] Inflicts Sundered Armour on hitting / Fully Armour Broken targets, causing 25% additional / increased Physical damage taken (MISSING: not read, since this tool was made for daggers)
- [x] Shockwave radius is 1.2 metres

### Supercharged Slam

The plan tries it when you wear one of these. Two Hand Mace. Gem level 11.

- Channel to charge up a heavy swing, drawing earth from the ground to enlarge your mace. Release to Slam the ground, dealing damage in an area around the impact, followed by Aftershocks dealing damage in a larger area. This Skill has its own Attack time, which is not affected by your weapon's attack speed and cannot be modified.
- [ ] This Skill's Attack Speed cannot be modified (left out: Only when something dies, and too small or too rare for the pack score)
- [x] Impact radius is 1.6 metres
- [x] 40% more Damage with Hits for each stage
- [ ] Maximum 3 Stages / Channelling ends 1 second after reaching maximum Stages / Releases 1 Aftershock per Stage (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] Aftershock radius is 2.8 metres
- [x] Each successive aftershock gains +0.4 metres to radius, up to 3 metres
- [x] 40% more damage with Hits for each stage

### Tempest Flurry

The plan tries it when you wear one of these. Quarterstaff. Gem level 5.

- Perform a series of aggressive Strikes. When used in quick succession, the third use Strikes three times, and the fourth use performs a Final Strike that calls down a powerful Shocking bolt.
- [x] Converts 60% of Physical damage to Lightning damage
- [x] +0.4 metres to Melee Strike Range
- [x] 35% less Attack Speed
- [x] 45% less Attack Speed
- [x] Converts 100% of Physical damage to Lightning damage
- [x] +0.6 metres to Melee Strike Range
- [x] 100% more chance to Shock
- [x] 100% increased Magnitude of Shock inflicted

### Thunderous Leap

The plan tries it when you wear one of these. Spear. Gem level 9.

- Leap into the air and plunge your Spear into the ground at the target location, emitting a Lightning-charged shockwave.
- [x] Converts 70% of Physical damage to Lightning damage
- [ ] Minimum Use Time is 0.7 seconds (MISSING: not read, since this tool was made for daggers)
- [x] 100% more chance to Shock
- [ ] Shockwave radius is 2.5 metres (left out: Needs Shock, which is rare with these skills)

### Tornado Shot

The plan tries it when you wear one of these. Bow. Gem level 11.

- Fire a skyward shot that whips up a Tornado where it lands, dealing Physical damage over time and Hindering enemies standing in it. Arrows, thrown Spears and Crossbow bolts fired at the Tornado are sucked into it, causing the Tornado to spit out a ring of copied Projectiles. Copied Projectiles cannot be copied again, even by further Tornados. Returning Projectiles cannot be copied.
- [x] Impact radius is 1 metre
- [x] Deals 43.8 Physical damage per second
- [x] Modifiers to Projectile Damage apply to this Skill's Damage Over Time effect
- [x] Tornado spits out 3 copies of Projectiles fired into it
- [ ] Limit 1 Tornado (MISSING: not read, since this tool was made for daggers)
- [x] Maximum Tornado duration is 15 seconds
- [ ] Tornado disappears after being Hit 6 times (MISSING: not read, since this tool was made for daggers)
- [ ] Copied Projectiles deal 51% less damage (left out: Where projectiles fly. One enemy gets hit the same way)
- [ ] Copied Projectiles have a maximum travel distance of 6 metres (left out: Where projectiles fly. One enemy gets hit the same way)

### Toxic Domain

The plan tries it when you wear one of these. Bow, Crossbow, Spear. Gem level 13.

- Create an area of Toxic Bloom on the ground around you. While in the Bloom, you have increased Skill costs, Regenerate Life, and your Projectile Attacks Trigger Toxic Pustule on Hit.
- [x] Toxic Bloom Radius is 3 metres / Plant skills used within the domain are Overgrown
- [x] Toxic Bloom duration is 8 seconds
- [ ] Each enemy can have up to 1 Pustule attached (MISSING: not read, since this tool was made for daggers)
- [ ] Regenerate 42.07 life per second (left out: Life or mana you get back)
- [ ] Skill costs are increased by 25% (left out: Only when something dies, and too small or too rare for the pack score)
- [ ] Projectile Hits attach a Pustule (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] 100% chance to Poison on Hit
- [x] Pustule Detonation radius is 1.6 metres
- [x] Pustule Detonates after 15 seconds
- [ ] Overgrown Pustules gain bonuses as though target is taking 13.8 additional Poison damage per second (MISSING: not read, since this tool was made for daggers)
- [ ] Pustules Detonate 1% faster per 1.46 damage target has taken from Poison (MISSING: not read, since this tool was made for daggers)
- [x] Poison damage taken adds up to 1.5 metres to explosion radius
- [x] Poison damage taken grants up to 300% more damage
- [ ] Pustules have maximum bonus to damage and radius once target has taken 855 total damage from Poison (MISSING: not read, since this tool was made for daggers)

### Toxic Growth

The plan tries it when you wear one of these. Bow. Gem level 5.

- Fire a rain of Toxic Pustules into the air. The Pustules deal damage on impact, then Detonate after a delay. They can also be Poisoned, causing them to Detonate faster and more violently.
- [x] Detonation Time is 15 seconds
- [ ] Fires 4 Pustules (left out: Belongs to a weapon or a skill that these combos do not use)
- [ ] Limit 12 pustules (MISSING: not read, since this tool was made for daggers)
- [x] 100% chance to Poison on Hit
- [x] Explosion radius is 0.8 metres
- [ ] Overgrown Pustules count as taking 13.8 additional Poison damage per second (MISSING: not read, since this tool was made for daggers)
- [ ] Pustules Detonate 1% faster per 0.29 damage taken from Poison (MISSING: not read, since this tool was made for daggers)
- [x] Poison damage taken adds up to 1.5 metres to explosion radius
- [x] Poison damage taken grants up to 300% more damage
- [ ] Pustules have maximum bonus to damage and radius after taking 171 total damage from Poison (MISSING: not read, since this tool was made for daggers)

### Twister

The plan tries it when you wear one of these. Spear. Gem level 1.

- Whip up a twister with a flick of your Spear. The twister moves forward erratically, Blinding and repeatedly Hitting enemies within. If a twister touches a Whirlwind from your other skills, it Consumes the Whirlwind to create additional twisters that deal more damage. Passing over Elemental Ground Surfaces or Consuming an elemental Whirlwind will grant twisters extra damage of that element.
- [ ] Blinds targets Hit (left out: Slows or marks the ground, which this score does not count)
- [x] Pierces all Targets
- [x] Twister radius is 0.5 metres
- [x] Twister duration is 3 seconds
- [x] Consumes Whirlwinds to create an additional twister and deal 80% more damage per Whirlwind stage
- [x] Elemental twisters Gain 50% of damage as damage of the corresponding Type
- [x] Twisters fired at the same time can Hit the same / target no more than once per second

### Vaulting Impact

The plan tries it when you wear one of these. Quarterstaff. Gem level 5.

- Leap forward and Slam the ground, sending out a shockwave. The shockwave applies Broken Stance to Dazed enemies, causing any Hits against those enemies to deal extra damage.
- [ ] Minimum Use Time is 0.6 seconds (MISSING: not read, since this tool was made for daggers)
- [ ] Cannot inflict Daze (left out: Needs a Heavy Stun, which this score does not count)
- [x] Impact radius is 2.4 metres
- [ ] Applies Broken Stance on Hit against Dazed enemies (left out: Needs a Heavy Stun, which this score does not count)
- [ ] Broken Stance is removed after the affected enemy takes 10 Hits (MISSING: not read, since this tool was made for daggers)

### Vine Arrow

The plan tries it when you wear one of these. Bow. Gem level 3.

- Fire an arrow into the air that lands after a short delay, damaging enemies and causing a plant to spring up at the impact location. The plant sprouts vines that latch onto nearby enemies, Slowing their movement speed and dealing Chaos damage over time. The plant can be Poisoned, causing it to deal more damage.
- [ ] Limit 1 Plant (MISSING: not read, since this tool was made for daggers)
- [x] Impact radius is 0.8 metres
- [x] Deals 57 Chaos damage per second
- [ ] 50% more damage when Overgrown (MISSING: not read, since this tool was made for daggers)
- [x] Vines attach to enemies within a 2.4 metre radius
- [x] Vines Slow enemy movement speed by 40%
- [x] Plant duration is 12 seconds
- [ ] Poisoning the plant causes it to deal additional Chaos Damage per second equal to 57% of Poison Damage per second (MISSING: not read, since this tool was made for daggers)
- [ ] 50% more area of effect when Overgrown (MISSING: not read, since this tool was made for daggers)

### Volcanic Fissure

The plan tries it when you wear one of these. One Hand Mace, Two Hand Mace. Gem level 7.

- Slam the ground, creating a branching Molten Fissure that deals damage as it travels and remains for a duration. Using a different Slam on a Molten Fissure creates a spreading Aftershock.
- [x] Converts 80% of Physical damage to Fire damage
- [ ] Aftershocks deal 40% less damage (left out: Belongs to a weapon or a skill that these combos do not use)
- [x] While Dual Wielding, 30% less attack speed and both weapons Hit separately
- [ ] Fissures branch 2 times (MISSING: not read, since this tool was made for daggers)
- [ ] Fissure duration is 12 seconds (MISSING: not read, since this tool was made for daggers)
- [ ] Limit 8 Fissures (MISSING: not read, since this tool was made for daggers)

### Voltaic Grenade

The plan tries it when you wear one of these. Crossbow. Gem level 7.

- Fire a bouncing Grenade that discharges an Electrocuting Lightning blast when its fuse expires, causing all Lightning Hits against enemies to contribute to Electrocution buildup for a duration.
- [x] Detonation Time is 2.5 seconds
- [ ] Spends a Cooldown use per Projectile fired (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Projectiles cannot Fork
- [x] Explosion radius is 2.2 metres
- [x] Converts 80% of Physical Damage to Lightning Damage
- [x] Lightning damage from Hits with this skill Contributes to Electrocution Buildup
- [x] 240% more Electrocution buildup from Hits with this skill
- [x] Electrocution buildup Debuff duration is 6 seconds

### Wave of Frost

The plan tries it when you wear one of these. Quarterstaff. Gem level 7.

- Flip backwards and send forth a Freezing wave in front of you, immediately Freezing enemies which are Primed for Freeze.
- [x] Converts 80% of Physical damage to Cold damage
- [x] 385% more Magnitude of Chill inflicted
- [x] 385% more Freeze Buildup
- [x] Wave length is 6 metres

### Whirling Assault

The plan tries it when you wear one of these. Quarterstaff. Gem level 11.

- Advance while hitting enemies around you with a series of spinning Strikes.
- [x] +1.4 metres to Melee Strike Range

### Whirling Slash

The plan tries it when you wear one of these. Spear. Gem level 1.

- Perform a circular slash that kicks up a Whirlwind around you, Slowing enemies and Blinding them in its area of effect. Leaving the area collapses the storm, dealing damage and causing Knockback.
- [x] Knocks Back Enemies
- [ ] Slows enemy movement speed by 30% (left out: Slows or marks the ground, which this score does not count)
- [ ] Maximum 3 stages (MISSING: not read, since this tool was made for daggers)
- [ ] Collapse deals 150% more damage per additional stage (MISSING: not read, since this tool was made for daggers)
- [ ] 10% more Knockback distance per stage (MISSING: not read, since this tool was made for daggers)
- [x] Whirlwind radius is 1.8 metres
- [x] +0.3m to Radius per additional stage
- [x] Elemental Whirlwinds Gain 50% of damage as damage of the corresponding Type

### Whirlwind Lance

The plan tries it when you wear one of these. Spear. Gem level 11.

- Throw a Spear with enough force to kick up a Whirlwind where it lands, Slowing enemies and Blinding them in its area of effect. Entering the Whirlwind collapses it, dealing damage and causing Knockback. Consumes a Frenzy Charge if possible to create the Whirlwind with one more than its normal maximum number of stages.
- [ ] Knocks Back Enemies (MISSING: not read, since this tool was made for daggers)
- [ ] Slows enemy movement speed by 30% (left out: Slows or marks the ground, which this score does not count)
- [ ] Maximum 3 stages (MISSING: not read, since this tool was made for daggers)
- [ ] Collapse deals 150% more damage per additional stage (MISSING: not read, since this tool was made for daggers)
- [ ] 10% more Knockback distance per stage (MISSING: not read, since this tool was made for daggers)
- [x] Whirlwind radius is 1.8 metres
- [x] Whirlwind duration is 15 seconds
- [x] +0.3m to Radius per additional stage
- [ ] Limit 6 Whirlwinds (MISSING: not read, since this tool was made for daggers)
- [x] Elemental Whirlwinds Gain 50% of damage as damage of the corresponding Type

### Wind Blast

The plan tries it when you wear one of these. Quarterstaff. Gem level 3.

- Batter enemies at range by generating a gust of wind as you swing. Enemies will be Dazed and Knocked Back based on how close they are to you.
- [x] 150% more Stun buildup
- [x] Knocks Back Enemies
- [x] Cone length is 6 metres
- [ ] Dazes on Hit (left out: Needs a Heavy Stun, which this score does not count)

### Wing Blast

The plan tries it when you wear one of these. Talisman. Gem level 3.

- Shapeshift into a Wyvern and launch yourself backwards with a powerful wingbeat that Knocks Back enemies. Enemies Primed for Heavy Stun will be stunned, release a shockwave, and have a chance to grant you a Power Charge. This skill can be used while using other skills to interrupt them.
- [ ] Cannot cause Stun Buildup (left out: Needs a Heavy Stun, which this score does not count)
- [x] Knocks Back Enemies
- [x] Blast length is 6 metres
- [ ] 15% Surpassing chance to grant a Power Charge on / Heavy Stun, modified by Monster Power (left out: Needs a Heavy Stun, which this score does not count)
- [x] Shockwave radius is 2 metres
- [ ] 50% more damage with Hits for Shockwaves originating / from a Unique enemy (left out: Needs Shock, which is rare with these skills)

### Worldcutter

The plan tries it when you wear one of these. Two Hand Sword. Gem level 11.

- Channel to encase your sword with power and release to cleave the world in twain. Using this Skill from Blood or Sand Stances creates Blood Ground or a damaging wall of wind. Each Stage increases the area and damage of Strike. This Skill has its own Attack time.
- [x] +1.3 metres to Melee Strike Range
- [x] Maximum 3 Stages / Channelling ends 1 second after reaching maximum Stages
- [x] 150% more Damage per additional Stage
- [x] Deals 32.9 Physical damage per second
- [x] 150% more damage per additional stage
- [x] Blood Ground duration is 8 seconds
- [x] Sandstorm duration is 1.2 seconds
- [x] Sandstorm hits every 0.15 seconds

## Left out (15)

### Ancestral Warrior Totem

Needs Endurance Charges, which these combos do not make. One Hand Mace, Two Hand Mace. Gem level 13.

- Consume 3 Endurance Charges to Raise a Totem that conjures spirit warriors. Each warrior uses a socketed Mace Skill once, then disappears. Cannot use Channelling Skills or Skills with Cooldowns.
- [x] Totem duration is 8 seconds
- Conjures a spirit warrior every 150% of socketed Attack time
- [x] Cannot have more than 10 Ancestral Warrior Totems

### Arctic Howl

Needs enemies that are nearly Frozen, and attacks in the shape of a wolf. Talisman. Gem level 5.

- Shapeshift into a Werewolf and let out an icy howl that damages enemies and Freezes Primed enemies. If an enemy is Frozen or a Frozen enemy is Hit, this Skill Empowers your attacks with added Cold damage, causes Empowered Slams to create Chilled Ground, and grants your Allies added Cold damage. This Skill's cooldown can be bypassed by expending an Endurance Charge.
- [x] Deals 43 to 64 Cold Damage
- [x] Cannot cause Freeze Buildup
- [x] Knocks Back Enemies
- Freeze enemies that are Primed for Freeze
- [x] Empowers one Attack per 5 enemy Power in / range, counting up to 50 Power
- [x] Warcry radius is 5.5 metres
- [x] Buff duration is 8 seconds
- Buff grants Allies 9 to 13 added Cold damage to Attacks
- Empowered Attacks deal 28 to 43 additional Cold damage

### Barrage

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Bow, Spear. Gem level 5.

- Ready a volley of arrows or spears, Empowering your next Repeatable Bow or Projectile Spear Attack to Repeat multiple times. Consumes your Frenzy Charges on use to add additional repeats.
- [x] Empowered Attacks Repeat +2 times, and a further +1 time per Frenzy Charge consumed
- [x] Repeats deal 50% less Damage
- 510% of Empowered Skill's attack time is added to this skill's cooldown, to a maximum of 30 seconds

### Charged Staff

Needs Power Charges, which these combos do not make. Quarterstaff. Gem level 9.

- Consume all Power Charges to charge your Quarterstaff with electricity, adding Lightning damage and a Lightning shockwave to your Quarterstaff Attacks. Reusing this skill while the Buff is active adds to the Buff's duration and damage.
- [x] Buff grants 1 to 7 Added Quarterstaff Attack Lightning damage per Power Charge Consumed, up to your maximum Power Charges
- [x] Buff duration is 6 seconds per Power Charge Consumed
- [x] Converts 80% of Physical damage to Lightning damage
- [x] Wave length is 5 metres

### Echoing Strikes

Needs Frenzy Charges, which these combos do not make. One Hand Sword, Two Hand Sword. Gem level 9.

- Consume all Frenzy Charges to Empower your next Strike with unnatural swiftness. The Empowered Strike creates fleeting afterimages of yourself that Echo the Strike in additional locations. Requires at least one Frenzy Charge to use.
- Creates 1 afterimage, plus 1 additional afterimage per Frenzy Charge Consumed

### Eviscerate

Needs Frenzy Charges, which these combos do not make. One Hand Sword, Two Hand Sword. Gem level 11.

- Consumes your Frenzy Charges to teleport to enemies around you and Strike them. Killing blows Dismember enemies and prolong the Skill use, causing you to teleport and Strike even more times in a larger area.
- You cannot gain Frenzy Charges while using this Skill
- [x] Both weapons Hit separately while Dual Wielding
- Killing Blows Dismember targets
- Requires 1 Frenzy Charge to use this Skill
- Killing Blows grant Additional Strikes
- [x] Base Zone radius is 6 metres
- [x] Strikes 3 times per Frenzy Charge Consumed, with 480% more Attack Speed
- Zone radius is increased by 10% per Killing Blow with this Skill during its use, up to 100%
- [x] Deals 5% more damage per previous Strike during Skill use

### Feral Invocation

Uses up mana you spent for attacks in the shape of an animal. Talisman. Gem level 14, 60 Spirit.

- While active, gains Energy when you spend Mana. Using the Invocation once sufficient Energy is gathered will consume the Energy to create visages which attack once with a socketed Shapeshifting Attack, creating multiple visages if it has enough Energy.
- [x] 27% increased Energy gained
- Gains 1 Energy per 20 Mana spent
- [x] Maximum Energy is 500
- Consumes 10 Energy per 0.1 seconds of Base Skill Attack Time of Socketed Attacks to create a visage which uses that Attack

### Ferocious Roar

Needs Rage, and attacks in the shape of a bear. Talisman. Gem level 7.

- Shapeshift into a Bear and roar in defiance, immediately gaining Rage if there are enemies nearby and Empowering subsequent Attacks to Break Armour. Alternatively, socketing a human-form Warcry into this Skill triggers that Warcry instead, and augments its damage and area. This Skill's cooldown can be bypassed by expending an Endurance Charge.
- [x] Empowers one Attack per 8 enemy Power in / range, counting up to 64 Power
- [x] Warcry radius is 7 metres
- Gain 2 Rage per enemy Power in range
- Empowered Attacks Break 236 Armour on Hit
- Triggers Socketed Warcry instead of Ferocious Roar's effects
- [x] Socketed Skills have 50% increased Area of Effect
- [x] Socketed Skills deal 57% increased damage
- [x] Attacks Empowered by Socketed / Skills deal 57% increased damage

### Fortifying Cry

Makes attacks with a shield stronger. Targe. Gem level 9.

- Perform a Warcry that grants Guard and Triggers Shield Wave when subsequent Shield Attacks deal damage. This Skill's cooldown can be bypassed by expending an Endurance Charge.
- [x] Warcry radius is 4 metres
- [x] Guard duration is 4 seconds
- Can Trigger Shield Wave once per 5 enemy Power in / range, counting up to 50 Power
- Grants 35 Guard for every 5 enemy Power in / range, counting up to 20 Power
- [x] 33 to 50 Base Off Hand Physical Damage
- [x] 5 to 7 Added Physical Damage per 15 Armour on Shield
- [x] This Attack is Triggered by Fortifying Cry and counts as Empowered by it
- [x] Shockwave radius is 2 metres
- [x] Modifiers to Damage with Warcries affect this Skill

### Ice-Tipped Arrows

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Bow, Spear. Gem level 9.

- Ready your active Bow or Spear, Empowering your next Repeatable Bow or Projectile Spear Attacks to Convert Physical Damage to Cold Damage and Trigger Ice Fragments on Hit at most once per enemy per Skill use. This Skill's cooldown can be bypassed by expending a Frenzy Charge. Cannot Empower Sustained Skills.
- Empowers 4 Attacks
- [x] Detonation Time is 2.5 seconds
- [x] Converts 100% of Physical damage to Cold damage
- [x] Fires 5 Projectiles
- [x] 50% more Projectile Speed
- [x] Explosion radius is 1.8 metres

### Lunar Blessing

Needs Rage, and attacks in the shape of a wolf. Talisman. Gem level 13.

- Shapeshift into a Werewolf and offer your Rage to the moon to receive a blessing, gaining bonus Cold damage for yourself and any Wolf Minions you have from Wolf Pack or Predator's Mark. Spends all Rage to extend the Buff's duration. While the Buff is active, your Werewolf Melee Attacks call down Moonbeams on Hit.
- [x] Knocks back enemies in a 4 metre radius
- [x] Buff duration is 5 seconds, plus 0.2 seconds per Rage spent
- Buff grants 49% of damage Gained as Cold damage
- [x] Converts 100% of Physical damage to Cold damage
- [x] Impact radius is 1.6 metres
- [x] Calls down a Moonbeam on the target Hit and up to 4 other targets within 6 metres

### Magma Barrier

Needs a raised shield. Buckler, Targe. Gem level 4, 30 Spirit.

- While active, increases your Block Chance passively and imbues your Shield with lava over time. When fully imbued, your next Block with your Shield raised will expend the lava to Trigger the Magma Spray skill and grant you an Endurance Charge.
- [x] Fully imbues Shield in 4 seconds
- Modifiers to Cooldown Recovery Rate also apply to / Imbuement rate
- [x] Grants 25% increased Block chance
- [x] 5 to 7 Added Fire damage per 15 Armour on Shield
- [x] 5 to 7 Added Fire damage per 15 Evasion on Shield
- [x] 40 to 60 Base Off Hand Fire Damage
- [x] Magma Spray radius is 2.8 metres

### Slicing Winds

Needs Frenzy Charges, which these combos do not make. One Hand Sword, Two Hand Sword. Gem level 7.

- Consume all Frenzy Charges to envelop your Sword with wind, adding Physical damage, causing your Sword Attacks to apply Wind Blades, and adding a Physical wind wave to your Sword Attacks. Reusing this Skill while the Buff is active adds to the Buff's duration and damage.
- Hits inflict 1 Wind Blade
- Buff duration is 6 seconds per Frenzy Charge consumed
- Buff grants 1 to 2 Added Sword Attack Physical damage per Frenzy Charge Consumed, up to your maximum Frenzy Charges
- [x] Wave length is 4 metres

### Walking Calamity

Needs Glory from Rage, in the shape of a bear. Talisman. Gem level 13.

- Build Glory by gaining Rage while already at maximum Rage. When you have maximum Glory, roar to the heavens to bring them down upon your enemies. For the duration of the Skill, meteors rain down around you and you Gain Fire damage and Rage regeneration. This Skill's effects are suppressed if you leave Bear form, but will resume if you return to Bear form before the duration expires.
- [x] Requires 50 Glory to use
- +0.3 seconds to base attack time if not standing
- Trigger a Meteor every 0.15 seconds
- A large Meteor falls every 15 Meteors
- [x] Meteors fall in 8 metre radius
- Meteors Trigger 50% more frequently for each / additional enemy in radius, up to 200%
- Large meteors can target a single enemy only / once every 2 seconds
- [x] Buff duration is 10 seconds
- Buff grants 5 Rage regenerated per second
- Buff grants 30% of damage Gained as Fire damage
- [x] Converts 100% of Physical damage to Fire damage
- [x] Impact radius is 0.8 metres
- [x] Impact radius is 1.4 metres
- [x] Ignited Ground duration is 5 seconds

### Wind Serpent's Fury

Needs Frenzy Charges, which these combos do not make. Spear. Gem level 13.

- Consume all Frenzy Charges to perform a gigantic spear thrust that Knocks Back enemies. For each Frenzy Charge consumed, a Wind Serpent follows in the spear's wake. Each Serpent also damages and Knocks Back enemies.
- 200% more Knockback Distance against Unique Enemies
- Knocks Back Enemies
- [x] Thrust length is 10 metres
- [x] Thrust width is 1.7 metres
- Requires 1 Frenzy Charge to use
- Requires 1 Frenzy Charge to use this Skill
- [x] Serpent length is 10 metres
- [x] Serpent width is 1.7 metres
