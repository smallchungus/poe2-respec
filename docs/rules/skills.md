# Every skill a dagger Shadow can press

All that come out of an uncut gem and work with a dagger, a Trap or no weapon. A ticked line is in the math. A line without a tick is not, and says why. Made by `python tools/rules.py`, so do not change it by hand.

## Nobody has looked (0)

## Missing (3)

### Eclipse

Counts once, in the look at level 80. Its Glory is not worked out for a normal fight. Gem level 13.

- Build Glory by gaining Darkness. When you have maximum Glory, you may entreat Prospero for aid, binding your Shades to your will. While the Skill lasts, every Attack you make counts as being used from Stealth and your Shades cannot expire. However, your Darkness drains at an accelerating rate, and the Skill ends when you run out.
- [x] Requires 100 Glory to use
- [x] Attacks count as being used from Stealth and / expending maximum Darkness / Shades' durations are paused / After the first 3 seconds, drains 8.3 Darkness per / second, increasing by 100% each second (Only in the look at level 80, where Eclipse counts once)
- [x] 80% less Darkness gained while active (Only in the look at level 80, where Eclipse counts once)

### Frost Bomb

Exposure, which only helps Cold, Fire and Lightning damage. Gem level 1.

- Create a pulsing Orb of frost. Each pulse inflicts Elemental Exposure on nearby enemies. When the Orb's duration ends, it Detonates, dealing Cold damage to surrounding enemies and leaving behind a Cold Infusion.
- [x] Deals 57 to 86 Cold Damage
- [x] Detonation Time is 4 seconds
- [x] Chills Enemies as though dealing 300% more damage
- Infusion Remnants you create can be collected from any distance
- [x] Initially applies 30% Elemental Exposure and 2% Exposure per pulse, up to a maximum of 50%
- [x] Pulse and explosion radius are 2.7 metres
- Limit 1 Frost Bomb
- [x] Exposure duration is 8 seconds
- Cannot apply Exposure to enemies of level higher than 52

### Weaver's Trap

Throws all Traps in it at once. The text does not say which supports they then have. Gem level 13.

- Throws all Socketed Traps at once, expending their cooldowns. Traps that Trigger immediately on arming do so in the order they are Socketed, from left to right. If a Socketed Skill has no Cooldowns available or this Skill throws more Traps than the number of Socketed Skills, the next Trap in order is thrown.
- This Skill's base cost is equal to 70% of the base / costs of Socketed Skills

## Counted (29)

### Blade Vortex

The plan tries it from gem level 11. Impales it takes out become blades that hit everyone next to you 1.5 times a second, 7 times or more on a boss, and stay for the next pack. A boss is taken to stand inside the circle. Gem level 11.

- Channel to periodically Extract Impales from targets in a large radius around you, creating blades that are pulled into orbit around you. These blades disintegrate after Hitting enemies a fixed number of times, but continue orbiting if you stop Channelling. Your weapon also orbits you as a blade while Channelling, but returns to your hand when you stop.
- [ ] Hits one Impaled target per Attack time to create a blade / Removes an Impale from a Corpse instead if no target was Hit (left out: Needs corpses)
- [x] Cannot Impale (Blade Vortex: the blades stay between packs, and it needs another skill that leaves Impales)
- [x] 30% more attack speed while Dual Wielding / Other modifiers to Attack speed also affect this Skill's cost
- [x] Extraction radius is 6 metres
- [ ] Modifiers to number of Impales Extracted also apply to number of Impales removed from Corpses (left out: Needs corpses)
- [x] Cannot inflict or Extract Impale
- [x] Blade radius is 0.7 metres
- [x] Blade orbit radius is 1.5 metres
- [x] Blades orbit you every 540 seconds
- [x] Maximum 50 non-weapon blades
- [x] Non-weapon blades disintegrate after 7 Hits
- [x] Blades disintegrate 85% slower against / Normal and Magic monsters
- [x] Blades vanish if you create no blades for 30 seconds (Blade Vortex: the blades stay between packs, and it needs another skill that leaves Impales)
- [x] Blades Extracted from Poisoned targets Poison on / Hit, with 500% more Magnitude
- [x] Spectral blades Gain 50% of damage as Chaos damage
- [ ] Electrified blades Gain 50% of damage as / Lightning damage, and their Lightning / damage Contributes to Electrocution Buildup (left out: Measured: one Electrocution Trap fills about 2% of what it takes to Electrocute a boss. The rest of what it does is counted)
- [x] Blades deal 100% more damage for each additional / Impale Extracted to create them

### Blade of Night

The plan tries it. Impales in the Engulfed enemy give Darkness and it is Blinded. The blast at the end is left out. Gem level 3.

- Cleave with your dagger, Triggering Grasp of Darkness on enemies Hit. When Ambushing, dash to your target and Hit all enemies within a wide swathe.
- [x] +0.5 metres to Melee Strike Range
- [x] 30% more attack speed while Dual Wielding
- [x] 40% more Attack Speed
- [x] While Dual Wielding, both weapons Hit separately with 35% / less damage
- [ ] Remnants last for 12 seconds (left out: Things to pick up after a kill)
- [x] Explosion radius is 1.8 metres
- [x] Engulfed in Darkness duration is 6 seconds

### Cluster Trap

The plan tries it. Gem level 13.

- Throw a Trap that fires a mass of small bomb Projectiles when Triggered. The bombs explode after a delay, or when Detonated. Both the Trap and the bombs Impale enemies with shrapnel when they explode.
- [x] Impales 3 times on Hit
- [x] 200% more Impale Magnitude
- [x] Explosion radius is 2.4 metres
- [x] Detonation Time is 3 seconds
- [x] Number of Projectiles cannot be modified
- [x] Fires 15 Projectiles
- [x] Impales on Hit
- [x] Projectiles cannot Fork
- [ ] Fires Projectiles in a circle (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Explosion radius is 1.2 metres

### Cobra Lash

The plan tries it. Gem level 5.

- Throw a serpentine Projectile that feeds on Poison. If the Projectile Hits a Poisoned target, it Chains between targets, and Spreads that target's non-Necrotic Poison to each subsequent target Hit.
- [x] 30% more attack speed while Dual Wielding
- [x] Chains +5 times after Hitting a Poisoned target
- [x] Cannot otherwise inflict Poison (Cobra Lash only copies Poison that is there)

### Concussive Trap

The plan tries it. Gem level 3.

- Throw a Trap that emits a forceful blast wave when Triggered, causing significant Heavy Stun buildup. Frozen targets Hit have their icy coating shattered into an explosion, Ignited targets release Projectiles that explode and Spread the Ignite as Ignited Ground on impact, and any gas clouds in the area are expanded.
- [x] 500% more Stun buildup
- [x] Knocks Back Enemies
- [x] Shockwave radius is 3.2 metres
- [ ] Consumes Freeze on Hit to cause an icy blast / Consumes Ignite on Hit to fire Projectiles (left out: Where projectiles fly. One enemy gets hit the same way)
- [ ] Gas clouds in area gain 50% more area of effect (left out: The cloud reaches a little further than the math says)
- [x] Converts 100% of Physical damage to Cold damage
- [x] Blast radius is 2 metres
- [x] Converts 100% of Physical damage to Fire damage
- [x] Fires 3 Projectiles
- [x] Explosion and Ignited Ground radius are 1.5 metres
- [x] Ignited Ground duration is 4 seconds

### Contingency Plan

The plan tries it from gem level 11. You press it once in a fight, since the cooldown is 50 seconds. Gem level 11.

- Dip into your emergency reserves, gaining a temporary Buff that lets you throw more Traps.
- [x] Cooldown does not recover during Buff effect
- [x] Buff duration is 6 seconds
- [x] Trap Skills throw 2 additional Traps during Buff effect
- [x] +4 to Trap Limit during Buff effect (The Trap Limit is 7, and 11 while this is up)

### Despair

The plan tries it on bosses, for as long as it lasts and only if the gem reaches the enemy's level. Left out on packs. Gem level 9.

- Curse all targets in an area after a short delay, lowering their Chaos Resistance.
- [x] Curse applies after 1.5 seconds delay
- [x] Curse does not apply to enemies above level 52
- [x] Curse inflicts -41% to Chaos Resistance
- [x] Curse radius is 2.3 metres
- [x] Curse duration is 8.4 seconds

### Detonate

The plan tries it. Out of Stealth every Trap that waits counts as an Ambush and gets the Darkness bonus. Gem level 9.

- Trigger your placed Traps within a large area, causing them to detonate in the order in which you placed them. If you use this Skill from Stealth, all of the detonations count as Ambushing, and this Skill spends your Darkness to grant its damage bonus to the Traps.
- [ ] Has no Sockets (left out: About the gem itself)
- [ ] Traps Triggered have 10% more area of effect (left out: Traps reach a little further than the math says)
- [x] Trigger radius is 5.5 metres

### Electrocution Trap

The plan tries it. Impales on who it hits become Electrified: taking one out explodes for 40% of it, and on packs a beam hits one more. The beam is left out on a boss that stands alone. Electrocuting a boss is left out: one Trap fills about 2% of what that takes. Gem level 9.

- Throw a Trap that discharges a blast of electricity when Triggered, Electrocuting targets caught in the blast. Any Impale on targets Hit is Electrified, causing it to deal extra Lightning damage and also Electrocute when Extracted.
- [x] Converts 100% of Physical damage to Lightning damage
- [x] Lightning damage from this skill Contributes to / Electrocution Buildup
- [x] 150% more Electrocution buildup
- [x] Cannot Shock
- [x] Blast radius is 2.4 metres

### Elemental Weakness

The plan tries it on bosses, for as long as it lasts and only if the gem reaches the enemy's level. Left out on packs. Gem level 7.

- Curse all targets in an area after a short delay, lowering their Elemental Resistances.
- [x] Curse applies after 1.5 seconds delay
- [x] Curse does not apply to enemies above level 52
- [x] Curse radius is 2.3 metres
- [x] Curse inflicts -49% to Elemental Resistances
- [x] Curse duration is 8.4 seconds

### Ethereal Knives

The plan tries it. Gem level 1.

- Flip backwards and throw a fan of daggers, multiple of which can Hit the same target, damaging and Impaling them. Using this Skill from Stealth does not break Stealth or backflip, and throws spectral knives in a tighter spread. The spectral knives do not Hit targets or deal damage, but inflict powerful Spectral Impales.
- [x] Fires 11 Projectiles
- [ ] Fires 35% more Projectiles while Dual Wielding, distributed between your weapons (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Impales on Hit
- [x] 100% more Impale Magnitude
- [x] 35% more Projectile Speed
- [x] Impales inflicted are Spectral (Spectral Impales explode for 60%)
- [x] Does not Hit, but Impales targets as though Hitting

### Fire Trap

The plan tries it. Gem level 5.

- Throw a Trap that deals Fire damage when Triggered and is particularly effective at Igniting targets.
- [x] Converts 100% of Physical damage to Fire damage
- [x] Inflicts 300% more Flammability Magnitude
- [x] 150% more Ignite Magnitude
- [x] Explosion radius is 2.4 metres

### Freezing Mark

The plan tries it. Gem level 7.

- Mark a target, making them more susceptible to being Frozen. When the Marked target is Frozen, the Mark Activates, granting you a Buff which gives extra Cold damage and Consuming the Mark. Marking another target while you have the Buff will remove the Buff.
- [x] Limit 1 Marked target (One Mark on one boss. On packs Marks are left out)
- [x] Hits against Marked enemy cause 30% more Freeze buildup (On a marked boss)
- [x] Marked enemy becomes Frozen when / Hit while Primed for Freeze
- [x] Mark duration is 8 seconds
- [x] Buff grants 30% of damage Gained as Cold damage
- [x] Buff duration is 10 seconds

### Freezing Trap

The plan tries it. Gem level 1.

- Throw a Trap that emits an icy burst followed by a series of smaller explosions when Triggered, with very high potential to Freeze targets. Extracting Impale from a target Triggers Ice Fragments.
- [x] Converts 100% of Physical damage to Cold damage
- [x] 300% more Freeze Buildup
- [x] Extracts an additional Impale on Hit
- [x] Explosion radius is 2 metres
- [x] Creates 7 small explosions
- [x] Explosion radius is 1 metre
- [x] Detonation Time is 2.5 seconds
- [x] 60% more Projectile Speed
- [x] Explosion radius is 1.8 metres

### Infernal Cry

The plan tries it. You press it when it is ready, and it ends Stealth. The burst on corpses is left out. Gem level 3.

- Perform a Warcry, Empowering subsequent Melee Attacks if there are enemies nearby. Enemies in the warcry's area are destabilised and will Combust on death. This Skill's cooldown can be bypassed by expending an Endurance Charge.
- [x] Empowers one Attack per 10 enemy Power in / range, counting up to 50 Power
- [x] Empowered Attacks Gain 39% of damage as extra Fire damage
- [x] Warcry radius is 4 metres
- [x] Destabilises Enemies for 8 seconds
- [x] Converts 100% of Physical damage to Fire damage
- [ ] Deals 10% more Fire Damage per 1 Power of exploding Corpse (left out: Needs corpses)
- [x] Explosion radius is 1.6 metres

### Intimidate

The plan tries it. You press it when it is ready, and it ends Stealth. Gem level 3.

- Perform a Warcry, Intimidating nearby enemies and Empowering subsequent Melee Attacks to Trigger a damaging shockwave on Hit. This Skill's cooldown can be bypassed by expending an Endurance Charge.
- [x] Empowers one Attack per 10 enemy Power in / range, counting up to 50 Power
- [x] Intimidates enemies for 8 seconds
- [x] Warcry radius is 4 metres
- [ ] Empowered Attacks Trigger a Shockwave on up to the first 6 enemies Hit (left out: Needs Shock, which is rare with these skills)
- [x] 100% more Stun buildup
- [x] Explosion radius is 1.4 metres

### Nightmare

The plan tries it from gem level 13. Every Shade gives 10 of the 100 Glory it needs, and a boss fight starts with all of it. It turns all your Shades and one more into demons that fight for 15 seconds, and they have someone in reach 70% of the time, which is a guess. They take out Impales, and get stronger from Darkness you spend. Gem level 13.

- Build Glory by creating Shades. When you have maximum Glory, invoke unspeakable powers to create a new Shade, then transform all of your Shades into invulnerable creatures of nightmare. These demonic shades act on their own and no longer copy your Skills or deal your damage, but can move and Attack freely until the energy animating them expires.
- [x] Generate 10 Glory for each Shade you create
- [x] Requires 100 Glory to use
- [x] Demon Shade duration is 15 seconds
- [x] 30% more attack speed while Dual Wielding

### Null Trap

The plan tries it. Impales in the Engulfed enemy give Darkness and it is Blinded. The blast at the end is left out. Gem level 11.

- Throws a Trap that rips a hole in space when Triggered, dealing chaos damage and Triggering Grasp of Darkness on each target Hit.
- [x] Converts 100% of Physical damage to Chaos damage
- [x] Explosion radius is 3.2 metres
- [ ] Remnants last for 12 seconds (left out: Things to pick up after a kill)
- [x] Explosion radius is 1.8 metres
- [x] Engulfed in Darkness duration is 6 seconds

### Pestilent Volley

The plan tries it. Gem level 3.

- Jump back and throw multiple knives, which stick into their target or terrain and explode after a short delay. Knives lodged in a Poisoned enemy create a Gas Cloud in the same area, Spreading the strongest Poison affecting the enemy the knife lodged in as Necrotic Poison. The cloud will explode if hit by a Detonator Skill, creating a fiery blast.
- [x] Detonation Time is 0.6 seconds
- [x] Fires 6 Projectiles
- [x] Cannot Chain
- [ ] Projectiles are distributed between your / weapons while Dual Wielding (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Explosion radius is 0.6 metres, +1 metre if / lodged in a Poisoned target
- [x] Gains 20% more Radius per second, up to a maximum of 80% (Clouds of Pestilent Volley grow until a Trap sets them off. Poison Trap grows too, but one enemy gets hit the same way)
- [x] Cloud duration is 8 seconds
- [x] Spreads strongest Poison on target to enemies in the cloud as Necrotic Poison
- [x] Converts 100% of Physical damage to Fire damage

### Poison Trap

The plan tries it. Gem level 7.

- Throw a Trap that spews Poisonous gas when Triggered. The cloud will explode if hit by a Detonator Skill, creating a fiery blast.
- [x] Inflicts Necrotic Poison on targets within the cloud as though Hitting them
- [x] Gains 10% more Radius per second, up to a maximum of 40% (Clouds of Pestilent Volley grow until a Trap sets them off. Poison Trap grows too, but one enemy gets hit the same way)
- [x] Cloud radius is 1.6 metres
- [x] Cloud duration is 8 seconds
- [x] Converts 100% of Physical damage to Fire damage
- [x] Inflicts 100% more Flammability Magnitude

### Shadow Assault

The plan tries it. Three strikes, and the third makes a Shade that dashes, with all your other Shades. Out of Stealth the third comes at once. Another skill in between starts over. The dash gets nothing from your Darkness. Gem level 5.

- Strike rapidly three times, with the Final Strike creating a Shade that dashes through enemies, and causing any other Shades you have to teleport to the target and repeat the dash. When Ambushing, dash to the target and immediately perform the Final Strike.
- [x] First and third Attack Hit separately with / both weapons while Dual Wielding (Shadow Assault: with two daggers the first and third strike hit with both)
- [x] Shades have 393 maximum Life
- [x] Both weapons Hit separately while Dual Wielding

### Shadow Extraction

The plan tries it. Two turns hit twice, and once more with two daggers. On an enemy that is Engulfed in Darkness it makes a Shade that backstabs, up to three times on a boss. Gem level 7.

- Spin forward, Hitting targets around you twice. Hitting an enemy that is Engulfed in Darkness Consumes the Debuff, manifesting a Shade that backstabs the enemy.
- [x] Performs an additional main hand Hit while Dual Wielding
- [x] Shades have 393 maximum Life
- [x] While Dual Wielding, both weapons Hit separately with 35% / less damage

### Shroud

The plan tries it. Gem level 1.

- Cloak yourself in shadow, dash in the target direction and enter Stealth, creating a Shade at your previous location. Targets near the Shade take minor damage and are Blinded, and Unique monsters are Blinded in a much larger radius. This Skill can be used while using other Skills to interrupt them.
- [x] Can't be Evaded
- [x] 300% more Stun buildup
- [x] Shades have 497 maximum Life
- [x] Hits and Blinds targets within 2.5 metre radius
- [x] Blinds Unique monsters within 8 metre radius
- [x] Killing an enemy resets this Skill's Cooldown if it has no / uses available and you are not in Stealth

### Sniper's Mark

The plan tries it. The next Critical Hit takes the Mark. Gem level 7.

- Mark a target. The next Critical Hit the target receives Activates the Mark, Consuming it to deal extra damage and grant you a Frenzy Charge, with higher Rarity monsters granting additional Charges.
- [x] Limit 1 Marked target (One Mark on one boss. On packs Marks are left out)
- [x] Maximum Mark duration is 8 seconds
- [x] Next Critical Hit against Marked Enemy has 47% increased Critical Damage Bonus
- [ ] Normal and Magic monsters grant 1 Frenzy Charge / Rare monsters grant 2 Frenzy Charges / Unique monsters grant 3 Frenzy Charges (left out: No skill in these combos spends Charges)

### Viper Strike

The plan tries it. Gem level 1.

- Perform a noxious stab that Poisons enemies. If the target is further away, dash to them and Trigger Virulent Burst in addition to the stab. Ambushing a target Empowers your next few Melee Attacks to also Trigger Virulent Burst the first time they Hit a target.
- [x] +0.3 metres to Melee Strike Range
- [x] Hits inflict Poison
- [x] 120% more Magnitude of Poison inflicted
- [x] While Dual Wielding, both weapons Hit separately with 30% / less damage
- [x] Targets can be affected by +1 Poison from this Skill at the same time while you are Dual Wielding
- [x] Ambushing an enemy Empowers your next 4 Melee Attacks to Trigger Virulent Burst on Hit
- [x] 200% more Magnitude of Poison inflicted
- [x] Explosion radius is 1.5 metres

### Viper's Bite

The plan tries it. Gem level 9.

- Lunge forward and stab a target with a venom-coated blade. If the target is Poisoned, all regular Poison on the target is transformed into Necrotic Poison and its duration is refreshed. Targets that are heavily Poisoned are highlighted, and stabbing one of these targets will lure a massive serpent to attack them, inflicting even more Necrotic Poison. The serpent deals damage when it emerges and again when its jaws slam shut.
- [x] While Dual Wielding, both weapons Hit separately with 35% / less damage
- [x] Inflicting Necrotic Poison with total predicted damage of at least 10% of target's Ailment Threshold lures a serpent
- [x] Hits inflict Poison
- [x] Poison inflicted is Necrotic (Necrotic Poison has no limit)
- [x] 50% more Magnitude of Poison inflicted
- [x] Bite radius is 1.8 metres
- [ ] Serpent gains 5% more area of effect for each / enemy it has killed in this area, up to 50% (left out: Only when something dies, and too small or too rare for the pack score)

### Vulnerability

The plan tries it on bosses, for as long as it lasts and only if the gem reaches the enemy's level. Left out on packs. Gem level 7.

- Curse all targets in an area after a short delay, making Hits against them ignore a portion of their Armour.
- [x] Curse applies after 1.5 seconds delay
- [x] Curse does not apply to enemies above level 52
- [x] Curse radius is 2.3 metres
- [x] Curse inflicts -1136 to Total Armour
- [x] Curse duration is 8.4 seconds

### Whirling Blades

The plan tries it. Gem level 7.

- Spin forward and throw a volley of knives in a spiral around you, Impaling targets Hit. Multiple knives can hit the same target. When Ambushing, throws additional knives based on the amount of Darkness expended.
- [x] Fires 20 Projectiles
- [ ] Fires an additional Projectile per / Darkness expended when Ambushing (left out: Where projectiles fly. One enemy gets hit the same way)
- [ ] Fires 35% more Projectiles while Dual Wielding, distributed between your weapons (left out: Where projectiles fly. One enemy gets hit the same way)
- [x] Impales on Hit
- [x] 200% more Impale Magnitude

### Whispers of the Damned

The plan tries it. Gem level 5.

- Whisper a malediction that condemns all who hear it to a shared fate. Chaos damage dealt to one linked target causes every other linked targets to Lose Life equal to a portion the Chaos damage dealt. Also Empowers subsequent Attacks you use or Trigger to deal extra Chaos damage. Does not break Stealth.
- [x] Warcry radius is 6 metres
- [x] Links enemies' fates for 7 second duration
- [ ] Chaos damage taken by a linked target causes other linked targets to lose Life equal to 25% of damage taken (left out: Life or mana you get back)
- [ ] 10% less life loss per linked target, up to 50% (left out: Life or mana you get back)
- [x] Empowers one Attack per 10 enemy Power in / range, counting up to 50 Power
- [x] Empowered Attacks Gain 39% of damage as extra Chaos damage

## Left out (49)

### Ancestral Cry

Needs 100 Glory from burning enemies. Gem level 13.

- Perform a Warcry using Glory gained by Igniting enemies to turn you into an embodiment of Kaom. While embodying Kaom, you Trigger Volcanic Steps while travelling, Melee Strikes and Slams you use are Ancestrally Boosted, and your Melee Strikes Trigger Volcanic Eruption.
- [x] Requires 100 Glory to use
- This skill generates 100% of Monster Power as Glory when you Ignite a target
- [x] Warcry radius is 4 metres
- Knocks back and interrupts enemies in a smaller area
- [x] Warcry duration is 8 seconds
- Consumes all Endurance Charges to increase Warcry duration by 50% per charge
- Converts 100% of Physical Damage to Fire damage with Boosted Attacks
- Trigger Volcanic Steps every 1.2 metres travelled
- [x] Slam radius is 1.2 metres
- [x] Converts 100% of Physical damage to Fire damage
- [x] Impact Radius is 0.8 metres
- [x] Fires 3 Molten Projectiles

### Arc

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 5.

- An arc of Lightning stretches from the caster to a targeted enemy and Chains on to other nearby enemies. Consumes a Lightning Infusion if possible to deal more damage and Chain further.
- [x] Deals 8 to 146 Lightning Damage
- [x] Chains 6 additional times when Lightning Infused
- [x] 100% more damage when Lightning Infused
- [x] Chains 7 times
- [x] 50% increased Magnitude of Shock inflicted

### Ball Lightning

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 11.

- Fire a slow-moving Projectile that moves through enemies. The Projectile itself does not Hit enemies, but repeatedly discharges bolts of Lightning at nearby enemies. Consumes a Fire Infusion if possible to slow down over time, create Ignited Ground as it travels, and explode dealing Fire damage in an Area after it dissipates.
- [x] Deals 2 to 30 Lightning Damage
- [x] Hits enemies in range every 0.2 seconds
- [x] 500% more chance to Shock
- Bolts target enemies within 1.8 metres
- [x] Fire-Infused explosion radius is 2.6 metres
- Creates Ignited Ground every 0.35 seconds
- [x] Fire-Infused explosion deals 142 to 213 Fire damage
- [x] Ignited Ground radius is 0.9 metres
- [x] Ignited Ground duration is 4 seconds
- [x] Ignites as though dealing 170 to 256 Fire damage

### Blood Rage

Needs Rage. Gem level 7.

- Overcome the fury of battle to consume all your current Rage to gain Frenzy Charges.
- Consumes all Rage on use / 5% Surpassing Chance to gain a Frenzy Charge per Rage Consumed

### Bloodhound's Mark

Needs Blood Loss. Gem level 9.

- Mark a target, making them suffer Heavy Stun build up from Blood Loss. The Mark will Activate, Consuming itself to Trigger Blood Explosion, when they are Heavy Stunned, or when they are killed if they suffered enough Blood Loss. The Mark's duration does not expire while the Marked target is suffering Blood Loss.
- Limit 1 Marked target
- [x] Mark duration is 8 seconds
- Marked target receives Heavy Stun buildup equal to / 300% of Blood Loss
- [x] Activates when Marked enemy is Heavy Stunned / Activates when Marked enemy dies if they had at least 5% Heavy Stun buildup from Blood Loss / Triggers blood explosion when Activated
- [x] 76 to 114 base Physical Damage
- [x] Cannot inflict Bleeding
- [x] Explosion radius is 2.6 metres
- Gains up to 100% more damage and 100% more area of / effect based on the percentage of target's / Heavy Stun buildup caused by Blood Loss

### Bone Cage

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 3.

- Raise a ring of bone spikes around you. The spikes are destroyed when enemies touch them, damaging and Pinning those enemies. Raising a new ring of spikes destroys the previous one.
- [x] Deals 80 to 119 Physical Damage
- [x] Hits are Pinning
- Pins Enemies as though dealing 50% more Damage
- [x] Cage radius is 1.8 metres
- [x] Explosion radius is 1 metre
- [x] Cage duration is 1.6 seconds

### Bone Offering

Minions. Gem level 11.

- Impale a Skeleton on a bone spike to shield your Minions while the spike remains, reducing the amount of damage taken from Hits. Taking a Hit that deals damage above a certain threshold will cause that Minion's shield to absorb all damage from that Hit, then explode. The bone spike is itself a Minion, and shields itself. If it dies, shields on your other Minions disappear.
- Limit 1 Bone Offering Spike
- [x] Spike duration is 8 seconds
- Minions take 20% reduced damage from Hits while shielded
- Absorbs first Hit dealing over 5% of Minion's maximum life
- Damage reduction lingers for 3 seconds after Shield is lost

### Bonestorm

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 5.

- Channel to conjure a swarm of bone spikes in the air, then release to fire them at enemies and explode. Shrapnel Impales enemies Hit, causing subsequent Attack Hits against those targets to deal extra damage. Consumes your Power Charges to cause much larger explosions.
- [x] Deals 31 to 47 Physical Damage
- [x] Impales on Hit
- [x] 200% more Impale Magnitude
- Modifiers to cast speed also affect this skill's cost
- [x] Can fire up to 20 Projectiles
- [x] Deals 24 to 36 Physical Damage
- [x] Explosion radius is 0.5 metres
- [x] 40% more Area of Effect per Power Charge Consumed
- [x] +0.7 metres to explosion radius if a / Power Charge was Consumed

### Comet

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 11.

- Call down a mass of ice from the sky, dealing high damage at the targeted location. Targeting close to you will cause you to jump back as you cast. Consumes a Fire Infusion if possible to cause a devastating blast of ice and fire.
- [x] Deals 180 to 271 Cold Damage
- [x] Impact radius is 2.8 metres
- [x] Deals 180 to 271 Fire Damage
- [x] Impact radius is 3.4 metres

### Contagion

Copies Poison to 4 enemies when its target dies, as Herald of Plague does without a press. Measured on a level 53 Poison build: that herald clears packs 1% faster, and casting Contagion costs a second per pack, out of five. Gem level 1.

- Afflict a single enemy with a Debuff that deals Chaos damage over time. If the enemy dies while affected by Contagion, it spreads itself, Curses, and other Chaos damage over time Debuffs on the target to nearby enemies. Each Poison Spread this way is Spread to a fixed number of targets in range, whereas other Debuffs are Spread to all targets. Reanimating or detonating a corpse affected by Contagion will cause the Minion or explosion to apply Contagion on Hit.
- [x] Deals 19.7 Chaos damage per second
- [x] Inflicts 9.8 Decay per second
- [x] Modifiers to Spell Damage apply to Debuff's Damage over Time
- Debuff deals 100% more Damage for each / time it has spread, up to 300%
- [x] Spread radius is 1.7 metres
- [x] Debuff duration is 5 seconds
- [x] Spreads Poison to 4 enemies

### Dark Effigy

A Totem that shoots Poisoned enemies. Measured at level 53: 70 damage a second, where a combo does 50,000. Gem level 9.

- Raise a Totem that bombards enemies afflicted by Chaos damage over time Debuffs.
- [x] Totem duration is 8 seconds
- [x] Limit 1 Totem
- [x] Deals 17 to 32 Chaos Damage
- [x] Impact radius is 1.2 metres

### Detonate Dead

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 7.

- Cause a Corpse to violently explode, damaging surrounding enemies.
- [x] Deals 57 to 86 Fire Damage
- [x] Deals Physical damage equal to 7.7% of / Corpse's maximum Life
- Explosion radius is 2.6 metres

### Duplicity

It only does something if an enemy hits you while you wait for it, so it cannot be a step of a combo. When it works, it leaves a Shade, puts you in Stealth and Engulfs enemies in Darkness. Gem level 9.

- Prepare yourself to bait an attack and take advantage. The next time a nearby enemy would Hit you, Engulf them and all nearby enemies in Darkness, and teleport behind them in Stealth, leaving a Shade in your position to take the Hit instead and retaliate. Avoiding damage in this way causes you to accumulate Heavy Stun buildup, and none of this Skill's other effects will occur if the Hit Heavy Stuns you.
- [x] Can Block Damage from enemies within 2 metres
- [x] Can Block Projectile Damage from enemies within 3 metres
- [x] Shades have 393 maximum Life
- [x] Triggers Grasp of Darkness on enemies within 2.5 metre radius
- Remnants last for 12 seconds
- [x] Explosion radius is 1.8 metres
- [x] Engulfed in Darkness duration is 6 seconds

### Enfeeble

A Curse for defence. Gem level 3.

- Curse all targets in an area after a short delay, making them deal less damage.
- [x] Curse applies after 1.5 seconds delay
- [x] Curse does not apply to enemies above level 52
- [x] Curse radius is 2.3 metres
- [x] Curse makes targets deal 24% less Damage
- [x] Curse duration is 8.4 seconds

### Entangle

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 1.

- Conjures a rootbound fissure that crawls forward, damaging enemies in its path. While the fissure persists, vines lash out from it and attach to nearby enemies, damaging and Slowing them.
- [x] Deals 28 to 42 Physical Damage
- [x] Fissure length is 8 metres
- [x] Attaches Vines to enemies within 1.5 metres
- Limit 6 Fissures
- [x] Fissure duration is 8 seconds
- Attaches a Vine every 0.1 seconds
- Overgrown fissures expire 25% slower
- [x] Deals 7 to 10 Physical Damage
- [x] Vines can stretch to a 2 metre length before breaking
- Each attached Vine Slows enemy by 15%
- Vines remain attached for up to 1 second
- Can attach up to 3 Vines to each enemy
- Overgrown fissures can attach up to 3 additional Vines

### Essence Drain

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 3.

- Fire a Projectile that applies a powerful Chaos damage over time debuff to enemies it hits.
- [x] Deals 34 to 64 Chaos Damage
- [x] Deals 84.6 Chaos damage per second
- [x] Inflicts 42.3 Decay per second
- [x] Modifiers to Spell Damage apply to Debuff's Damage over Time
- Debuff duration is 4 seconds

### Eye of Winter

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 13.

- Fire a single Eye Projectile which does not Hit enemies. The Eye constantly releases damaging shard Projectiles in a spiral as it flies. If the Eye passes over an Elemental Ground Surface or Orb, it will take on that surface's effect causing shards to deal more damage of the corresponding Type.
- [x] Deals 6 to 8 Cold Damage
- [x] Fires 20 Shard Projectiles per second
- [x] Gains 50% of damage as damage of the corresponding / Type when passing over an Elemental Ground Effect or Orb
- Each use of this Skill deals 400% more damage with its / first Hit against each enemy

### Fireball

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 3.

- Launch a large ball of Fire which explodes on impact. The explosion Consumes a Fire Infusion if possible to launch a ring of smaller firebolts.
- [x] Deals 66 to 99 Fire Damage
- [x] Explosion radius is 1.7 metres
- [x] Number of Projectiles cannot be modified
- [x] Fires 12 Projectiles
- [x] Inflicts 100% more Flammability Magnitude

### Firestorm

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 11.

- Rain a storm of flaming bolts over the targeted area. Can Consume all three types of Elemental Infusion, creating a much larger storm when Fire-Infused, causing lightning bolts when Lightning-Infused, and raining ice bolts when Cold-Infused.
- [x] Deals 32 to 48 Fire Damage
- [x] Can Hit each enemy only once every 0.15 seconds
- Impact radius is 1 metre
- [x] Storm radius is 3 metres
- [x] Storm duration is 6 seconds
- [x] One impact every 0.2 seconds
- Fire Infusion grants 100% increased bolt frequency
- Fire Infusion grants 100% more Damage
- Fire Infusion grants +1.5 metres to storm radius
- Limit 1 Firestorm
- [x] Deals 27 to 41 Cold Damage
- Impact radius is 1.5 metres
- [x] Deals 5 to 86 Lightning Damage
- Impact radius is 0.7 metres

### Flame Wall

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 1.

- Create a wall of Fire in front of you, which Ignites everything within its area. Any Projectiles fired through the wall by you and Allies deal added Fire damage. Consumes a Lightning Infusion if possible to also add Lightning damage to the Projectiles.
- [x] Wall deals 13.6 Fire Damage per second
- [x] Wall duration is 5.4 seconds
- [x] Ignites as though dealing 41 to 62 Fire damage
- Wall length is 5.9 metres
- [x] Projectiles which pass through the wall deal 10 to 15 Added Fire Damage
- [x] Projectiles which pass through the Infused wall deal 1 to 24 Added Lightning Damage

### Flameblast

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 13.

- Channel to build destructive energy around you. Releasing the energy causes a devastating explosion that is larger and more intense the longer you Channel for.
- [x] Deals 56 to 84 Fire Damage
- [x] 75% more damage per Stage
- Modifiers to cast speed also affect this skill's cost
- [x] 10 maximum Stages
- [x] Explosion radius is 0.6 metres per Stage

### Frost Darts

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 3.

- Conjures a number of icy Projectiles that launch towards the target. Projectiles that Hit a Chilled or Frozen target create chunks of ice that deal additional damage on impacting the ground. Consumes a Cold Infusion if possible to cause each Projectile to lodge into the enemy then explode.
- [x] Deals 12 to 18 Cold Damage
- [x] Cannot cause Freeze buildup or inflict Chill
- [x] Fires 3 Projectiles
- [x] Deals 18 to 27 Cold Damage
- [x] Explosion radius is 1.8 metres
- Each explosion creates 3 Ice Chunks
- [x] Deals 14 to 22 Cold Damage
- [x] Number of Projectiles cannot be modified
- [x] Impact radius is 0.8 metres
- [x] Each dart creates 2 ice chunks

### Frost Wall

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 9.

- Create a wall of Ice Crystals which holds back enemies. The Crystals explode if sufficiently damaged, or if pushed hard enough, damaging nearby enemies. Consumes a Lightning Infusion if possible to add another Lightning explosion if destroyed.
- [x] Deals 50 to 76 Cold Damage
- [x] 50% more Magnitude of Chill inflicted
- [x] 50% more Freeze Buildup
- 80% less damage if destroyed within 0.5 seconds by something other than you
- [x] Explosion radius is 2 metres
- [x] Ice Crystal duration is 8 seconds
- [x] Ice Crystals have 1100 maximum Life
- Wall is 4.2 metres long
- [x] Deals 6 to 120 Lightning Damage
- [x] Explosion radius is 2.8 metres

### Frostbolt

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 5.

- Fire a slow-moving Piercing Projectile that is effective at Chilling enemies and explodes on colliding with terrain.
- [x] Deals 38 to 56 Cold Damage
- [x] 145% more Magnitude of Chill inflicted
- [x] Pierces all Targets
- [x] Deals 62 to 93 Cold Damage
- [x] Explosion radius is 2.4 metres

### Hexblast

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 11.

- Detonate a Curse on every enemy in an area, causing explosions of Chaos damage but removing the Curse. The explosions are larger and more damaging from Curses for which at least half of the duration has expired.
- [x] Deals 59 to 109 Chaos Damage
- [x] Explosion radius is 2 metres
- [x] Explodes a Curse on enemies in a 2 metre radius
- 100% more explosion area of effect if at least 50% of / removed Curse duration had expired
- Deals 200% more damage if at least 50% of / removed Curse duration had expired
- Maximum 10 Explosions per cast

### Ice Nova

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 1.

- Conjure a wave of ice in all directions, Knocking Back enemies based on how close they are to you. Casting Ice Nova targeting near a Frostbolt Projectile will cause it to originate from the Frostbolt instead of you. Consumes a Cold Infusion if possible to leave a patch of Chilled Ground.
- [x] Deals 34 to 51 Cold Damage
- [x] 127% more Magnitude of Chill inflicted
- [x] 127% more Freeze Buildup
- [x] Knocks Back Enemies
- [x] Nova radius is 3.2 metres
- [x] Deals 112 to 168 Cold Damage
- [x] Explosion and Chilled Ground radius are 4.8 metres
- [x] Chilled Ground duration is 8 seconds

### Incinerate

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 9.

- Gain fuel by spending Mana on any Skill, then use the accumulated fuel to conjure a torrent of Fire from your hand, Igniting enemies in front of you. Consumes a Fire Infusion if possible to also create Ignited Ground. Cannot gain fuel while using this skill.
- [x] Cone length is 5.8 metres
- Ignites from a single use of this Skill Compound if not / from Ignited Ground
- [x] Deals 46.1 Fire Damage per second
- Gains 7 milliseconds of fuel per Mana spent
- Can store up to 5 seconds of fuel
- [x] Ignites as though dealing 19 to 28 Fire damage, every 0.075 seconds
- [x] Ignited Ground duration is 8 seconds
- [x] Ignites as though dealing 209 to 313 Fire damage

### Lightning Conduit

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 13.

- Call down Lightning to hit all enemies in a cone in front of you, dealing significantly more damage to Shocked enemies. If there is a Shocked enemy in the target area, additional lightning bolts are distributed among the targets hit. Targeting close to you will cause you to jump back as you cast.
- [x] Deals 30 to 91 Lightning Damage
- [x] 10% more damage with Hits per 5% Shock Effect on Enemy
- [x] Cone length is 10 metres
- 2 additional bolts if a Shocked enemy is in the target area

### Lightning Warp

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 9.

- Target an enemy to either teleport inside the target's body if they are under the Cull threshold, causing it to violently explode, or to apply a Debuff to them, which will cause the same effect if that enemy falls under the Cull threshold during its duration. Can also be used on Ball Lightning Projectiles. On teleport, the target is destroyed, and the explosion deals Lightning damage to surrounding enemies. If targeting an enemy, the explosion also creates Shocked Ground. Creates a Lightning Infusion on successful use. Highlights enemies that can be Culled.
- [x] Deals 12 to 236 Lightning Damage
- [x] Explosion and Shocked Ground radius are 3 metres
- [x] Shocked Ground duration is 8 seconds
- [x] Debuff duration is 6 seconds

### Living Bomb

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 3.

- Plant a seed of Fire inside an enemy. Dealing enough damage to the enemy, or killing it outright, causes the seed to explode, dealing damage in an area and leaving behind a Fire Infusion Remnant.
- [x] Deals 101 to 152 Fire Damage
- Infusion Remnants you create can be collected from any distance
- [x] Explosion radius is 2.5 metres
- [x] Seed duration is 15 seconds
- Limit 1 active Seed
- Explodes after enemy is dealt damage equal to 200% of its Ailment Threshold

### Mana Tempest

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 7.

- Create a storm of arcane energies that Empowers your Mana-costing Spells while you remain inside it. Maintaining the storm constantly drains your Mana, and spending more causes it to drain faster. The storm will dissipate when you exit it or run out of Mana.
- [x] Cooldown does not recover during Buff effect
- Effects of Mana Tempest linger for 2 seconds after leaving the Tempest
- Empowered Spells Gain 58% of damage as Lightning Damage
- Empowered Spells Split to 2 additional targets
- 30% of Mana and Life spent while in the storm is / added to this Skill's Mana Cost per Second

### Orb of Storms

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 5.

- Create an Orb of electricity that fires Chaining Lightning bolts at nearby enemies. The Orb leaves behind a Lightning Infusion Remnant when it expires.
- [x] Deals 3 to 62 Lightning Damage
- Fires a bolt every 4 seconds, and when you / cast a Spell near the Orb
- Infusion Remnants you create can be collected from any distance
- [x] Chains 4 times
- Orb expires after firing 6 bolts
- [x] Orb radius is 3.6 metres
- [x] Orb duration is 12 seconds
- Limit 1 Orb of Storms

### Pain Offering

Minions. Gem level 5.

- Skewer a Skeleton on a bone spike to send nearby Minions into a frenzy as long as the spike remains, making their skills faster and harder hitting. ; The bone spike is itself a Minion. If it dies, the effect ends immediately.
- Limit 1 Pain Offering Spike
- Minion Aura radius is 6 metres
- [x] Spike duration is 6 seconds
- [x] Aura grants Minions 24% increased Attack and Cast Speed
- [x] Aura grants Minions 38% increased damage

### Profane Ritual

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 7.

- Mark a Corpse with a profane rune, dealing Chaos damage over time to nearby enemies. When the ritual is complete the Corpse is consumed and you gain a Power Charge.
- [x] Deals 137 Chaos damage per second
- [x] Inflicts 68.5 Decay per second
- Limit 5 active rituals
- [x] Modifiers to Spell Damage apply to Debuff's Damage over Time
- [x] Ritual radius is 2.2 metres
- [x] Ritual duration is 2 seconds

### Raise Zombie

Minions. Gem level 5.

- Consume a Corpse or Power Charge to create a short-lived Zombie. Zombies created from Power Charges are Empowered and also create two additional non-empowered Zombies.
- [x] Limit 10 Raised Zombies
- [x] Zombie duration is 20 seconds
- Empowered Zombies take 30% less damage
- Empowered Zombies deal 155% more damage with Hits
- Empowered Zombies have 25% more movement speed

### Seismic Cry

Empowers Slams, and a dagger has none. Gem level 11.

- Perform a damaging Warcry, Knocking Back nearby enemies and Heavy Stunning enemies that are Primed for Stun. If an enemy is Heavy Stunned or a currently Heavy Stunned enemy is Hit, this Skill Empowers subsequent Slams to perform an additional Aftershock. This Skill's cooldown can be bypassed by expending an Endurance Charge.
- [x] Deals 51 to 77 Physical Damage
- [x] Knocks Back Enemies
- [x] Warcry radius is 4 metres
- [x] Empowers one Slam per 10 enemy Power in / range, counting up to 50 Power

### Shockwave Totem

Measured at level 53: 370 damage a second, where a combo does 50,000. Gem level 3.

- Raise a Totem that Slams the ground around it, repeatedly damaging nearby enemies. Jagged Ground erupts when hit by this Slam, damaging enemies standing on it. The Totem cannot create Jagged Ground. This Skill can be used while Shapeshifted.
- [x] Totem duration is 12 seconds
- [x] Limit 1 Totem
- [x] Shockwave radius is 3 metres

### Snap

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 3.

- Consume the elemental energy from a Frozen, Shocked or Ignited enemy, creating an elemental blast that leaves behind an Infusion Remnant. The blast will spread to other enemies affected by the same Ailment, but those blasts cannot spread further. Can also be cast on a Frostbolt to create a larger cold blast.
- [x] Deals 108 to 162 Cold Damage
- [x] Enemy explosion radius is 1.6 metres
- [x] Frostbolt explosion radius is 3.2 metres
- [x] Deals 6 to 117 Lightning Damage
- [x] Deals 44 to 66 Fire Damage

### Soul Extraction

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 11.

- Reach forward and Channel to tear the souls of enemies in front of you, dealing Chaos Damage. Removes Decay on the enemy to do massively increased Damage.
- [x] Modifiers to Spell Damage apply to Debuff's Damage over Time
- [x] Cone length is 3.8 metres
- [x] Deals 28.2 Chaos damage per second
- [x] Deals {0:+} Chaos damage per second if target has Decay
- [x] Removes 383.6 Decay from targets per second

### Soul Offering

Minions. Gem level 13.

- Skewer a Skeleton on a bone spike, granting you a powerful Spell damage Buff as long as the spike remains. Does not affect your Minions. ; The bone spike is itself a Minion. If it dies, the effect ends immediately.
- Limit 1 Soul Offering Spike
- Spike duration is 6 seconds
- [x] Buff grants you 47% increased Spell damage

### Spell Totem

Casts Spells for you, and these combos have none. Gem level 7.

- Consume any combination of 3 Power and/or Endurance Charges to raise a Totem that uses socketed Spells. Cannot use Skills with Cooldowns.
- [x] Totem duration is 8 seconds
- [x] Limit 1 Totem
- Socketed Skills deal 20% more / damage per Power Charge Consumed
- 20% more Totem life per Endurance Charge Consumed
- 20% more Totem duration per Endurance Charge Consumed
- [x] Socketed Skills have 25% less Cast Speed

### Tame Beast

Minions. Gem level 7.

- Conjure Azmeri wisps to engulf a Rare Beast for a duration, Hindering them. If you defeat the Beast while it is engulfed in wisps, it will be captured by this gem, transforming the gem to instead allow you to summon the Beast as a Reviving Companion.
- While this Gem is Socketed you can view Monster Categories on Enemies
- Wisp duration is 9.8 seconds
- Tamed Beast retains up to four monster modifiers when summoned

### Temporal Chains

A Curse that slows. Gem level 7.

- Curse all enemies in an area, Slowing them and making other effects on them expire more slowly.
- [x] Curse applies after 1.5 seconds delay
- [x] Curse does not apply to enemies above level 52
- [x] Curse radius is 2.3 metres
- [x] Curse Slows targets by 49%
- [x] Curse duration is 8.4 seconds
- [x] Curse makes other effects on targets expire 25% slower

### Thrashing Vines

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 9.

- Spur the growth of huge vines, which emerge randomly within the target area. The vines crash to the ground then retreat, targeting nearby enemies if possible.
- [x] Deals 39 to 59 Physical Damage
- Overgrown vines deal 50% more damage
- [x] Vine length is 2.5 metres
- [x] Vine growth area radius is 4 metres
- Overgrown vines are 50% larger
- [x] Vines grow for 8 second duration
- Time between vine growths is 50% of this Skill's Cast Time
- Vines grow facing nearby targets, no more than once per / 0.5 seconds for each target
- Modifiers to Cast Speed also apply to per-target vine facing interval
- Limit 1 vine growth area

### Thunderstorm

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 5.

- Conjure a thunderstorm which causes lightning strikes and torrential rain in an area. Enemies in the area are Drenched, causing them to become Shocked or Frozen more easily. Plants in the area become Overgrown.
- [x] Deals 1 to 41 Lightning Damage
- [x] Storm radius is 2.3 metres
- [x] Impact radius is 0.8 metres
- [x] Storm duration is 12 seconds
- [x] Hits one target every 0.35 seconds
- [x] Can Hit each enemy only once every 0.5 seconds
- Cannot Drench enemies above level 52
- [x] Drenched lingers on targets for a 2 second duration
- Limit 1 Thunderstorm

### Tornado

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 11.

- Create a storm that sucks in enemies and deals Physical damage over time. A Tornado that overlaps an Elemental Ground Surface absorbs that surface's Debuff, applying it to enemies inside the Tornado and causing the Tornado to deal extra damage of that element.
- [x] Deals 46 Physical damage per second
- [x] Modifiers to Spell Damage apply to Debuff's Damage over Time
- [x] Tornado radius is 3 metres
- Deals 61.3 damage per second of each absorbed / Elemental Damage type
- [x] Tornado duration is 8 seconds
- Limit 1 Tornado

### Unearth

Minions. Gem level 1.

- Raise spikes of bone from the earth in front of you, damaging enemies. The bones of Corpses and dead Reviving Minions in the area are ripped out and reassembled into short-lived Bone Construct Undead Minions that fight for you. Larger Corpses create more than one Bone Construct.
- [x] Deals 29 to 44 Physical Damage
- [x] Limit 14 Bone Constructs
- [x] Cone length is 6 metres
- Bone Construct duration is 15 seconds
- Reviving Minions can only create / one Bone Construct per death

### Volcano

A Spell with its own damage. A dagger and attack passives do not make it stronger, so the plan does not look at it. Gem level 1.

- Uplift a volcano from the earth, damaging enemies standing on it and releasing a spray of molten Projectiles. While the volcano persists, Slamming it will cause another Projectile spray. Channelling this Skill for longer makes the initial eruption more violent, but does not affect subsequent Projectile sprays.
- [x] Deals 31 to 46 Fire Damage
- Modifiers to cast speed also affect this skill's cost
- [x] Fires Projectiles every 0.5 seconds
- Channelling ends when reaching 4 Stages
- [x] Eruption radius is 1.2 metres
- [x] Volcano duration is 8 seconds
- Limit 2 Volcanoes
- 150% more Eruption damage per additional Stage
- [x] Deals 25 to 37 Fire Damage
- [x] Fires 4 Projectiles
- [x] Impact radius is 0.6 metres
- [x] Fires Projectiles every 0.5 seconds, or when Slammed
- Initial eruption fires 4 additional / Projectiles per additional Stage
- Volcano is destroyed after 10 Slams

### Voltaic Mark

Measured: one Electrocution Trap fills about 2% of what it takes to Electrocute a boss, and this Mark needs 70%. A fight of 10 seconds is over long before that. Gem level 7.

- Mark a target, making them more susceptible to being Electrocuted. When the Marked target is Electrocuted, the Mark Activates, granting a Buff which gives extra Lightning damage and Consuming the Mark. Marking another target while you have the Buff will remove the Buff.
- Limit 1 Marked target
- Marked enemy becomes Electrocuted when / Hit while Primed for Electrocution
- [x] Buff duration is 10 seconds
- [x] Mark duration is 8 seconds
- [x] Buff grants 30% of damage Gained as Lightning damage
- [x] Hits against Marked enemy cause 30% increased Electrocute buildup
