# The rule list

What the optimizer believes about the game, so you can check it. A tick means it is in the math. No tick means it is missing. The words come from the game's own popup texts, which you can also read in the game with Alt. On 2026-12-31 they were held against [poe2k.com](https://poe2k.com/db) (data under CC BY 4.0) for patch 1.0.1.

If something here is wrong, [open an issue](https://github.com/smallchungus/poe2-respec/issues) with the name of the line.

<!-- numbers -->
| | In the math | Missing | Left out |
| --- | --- | --- | --- |
| [Spirit gems](rules/spirit.md) | 14 | 4 | 44 |
| [Skills you press](rules/skills.md) | 29 | 7 | 45 |
| [Support gems](rules/supports.md) | 307 | 25 | |
| [Lines on passives](rules/passives.md) | 948 | 33 | 1537 |
| [Lines on gear](rules/gear.md) | 223 | 204 | 345 |
<!-- end -->

## What it aims for

- [x] A boss fight takes 10 seconds, give or take 2. 30 seconds is a long one, and 60 a really hard one.
- [x] A Trap that goes off after the boss is dead counts for nothing.
- [x] A Freeze or a buff that needs 8 of those 10 seconds to start is worth little.
- [x] Your best combo starts with every cooldown ready, full Darkness and full mana, and then repeats.
- [x] All damage is divided by all time, so waiting costs you.
- [x] Your mana has to last 60 seconds, without a flask.
- [x] Life that you get back, by regeneration, Leech, Recoup or for each hit, counts for as long as a boss that keeps hitting needs to kill you. Against the biggest hit it does nothing.
- [x] Packs are 6, 10 or 16 monsters, 15 metres apart, and you walk between them. Each is played as tough as its level says, 13% weaker and 13% tougher.

## Stealth and Darkness

- [x] Shroud puts you in Stealth and leaves a Shade.
- [x] The first Attack out of Stealth is an Ambush. It spends all Darkness, and each one adds 2% more damage.
- [x] A Shade repeats a melee Ambush for half the damage.
- [x] Traps, Marks and Ethereal Knives keep you in Stealth. Every other skill ends it.
- [x] Cooldowns stand still in Stealth, but each Trap gets one use back when you enter.
- [x] Traps you place in Stealth wait, and go off in order when Stealth ends.
- [x] Killing an enemy gives you Shroud back.
- [x] A stab out of Stealth fails 4 times in 10. This is a guess.
- [x] Enemies Engulfed in Darkness give 1 Darkness for each Impale you put in them (Blade of Night, Null Trap).
- [x] Dark Torture spends 30 Darkness to make a stab count as an Ambush. It does not hide you.
- [x] Detonate out of Stealth makes every Trap that waits an Ambush.

## Impale

- [x] An Impale stores 30% of the Physical damage of the hit, before Armour.
- [x] An Attack that cannot Impale takes one out and adds it to its hit. The strongest one goes first.
- [x] Up to 20 Impales on one enemy.
- [x] Taken out of a Poisoned enemy, it explodes for 20% more and leaves a Festering Wound, which makes Poison stronger.
- [x] Spectral Impales explode for 60%.
- [x] Freezing Trap takes out 2 at once, and that throws Ice Fragments.
- [x] Jagged Edge: every Impale you take out leaves a shard for 8 seconds, and shards add damage to melee hits.
- [ ] Electrified Impales (Electrocution Trap) explode for 40% as Lightning damage.
- [x] Blade Vortex makes a blade out of every Impale it takes out, up to 50. Blades from a Poisoned enemy make Poison that is 500% stronger.
- [x] It is no lasting buff. A blade breaks after 6 to 12 hits, depending on the level of the gem, and it hits a boss 1.5 times a second. Normal and magic monsters use up only 15% of a hit.

## Poison

- [x] Poison is 20% of the Physical and Chaos damage of the hit each second, for 4 seconds.
- [x] Only the strongest regular Poison counts, or two with Viper Strike and two weapons. Necrotic Poison has no limit.
- [x] Viper's Bite needs a Poisoned enemy. It turns all regular Poison Necrotic, starts it again, and calls the serpent if that is enough damage. So you need new Poison before every bite.
- [x] The serpent's explosion gets 5% bigger for each enemy that dies in it, up to 50%. In a pack it is taken as fully grown.
- [x] Viper Strike out of Stealth gives your next 4 melee Attacks a Virulent Burst.
- [x] Cobra Lash jumps from a Poisoned enemy to 4 to 6 more, depending on its level, and copies the regular Poison of the first one to all of them. The first one keeps it, so Viper's Bite works right after. If the Poisoned one dies first or its Poison runs out, there is nothing to copy, and you Poison the next one with Viper Strike.
- [x] Pestilent Volley leaves a gas cloud on a Poisoned enemy, and Fire Trap blows it up.
- [x] Herald of Plague: when a Poisoned enemy dies, its Poison goes to 4 enemies next to it. Nothing on a boss without other enemies.
- [x] Plague Bearer saves up 6% of your Poison damage. You let it go on the next pack or on the boss, but only where that is worth the second it takes. Its own Poison does not fill it again.
- [x] Ravenous Swarm keeps enemies within 4 metres Poisoned for you.
- [ ] Contagion copies Poison when its target dies.

## Freeze, fire and Lightning

- [x] Concussive Trap uses up a Freeze for an icy blast, and an Ignite for a fire projectile. A boss can be popped 3 times for one Freeze.
- [x] Freezing Mark: a boss Freezes at 70%, and then 30% of your damage counts again as Cold for 10 seconds.
- [x] A boss that was Frozen hardly builds up Freeze again for 14 seconds.
- [x] The strongest burn counts until it runs out or is popped. A stronger hit leaves a stronger burn.
- [ ] Voltaic Mark and Electrocution, the same thing for Lightning.

## Bleeding

- [x] Bleeding is 30% of the Physical damage of the hit each second, for 8 seconds. Armour and your other damage do not change it.
- [x] Only the strongest one counts, and the next hit starts it again. So more chance helps little once every few hits make one.
- [x] An enemy that walks takes twice as much. The math does not count that, since nobody knows how much a boss walks.

Over its whole time, 1 point of damage in a hit leaves this much more, before any bonus:

| | Each second | Lasts | In total | From | How many count |
| --- | --- | --- | --- | --- | --- |
| Poison | 20% | 4 seconds | 0.8 | Physical and Chaos | 1, or 2 with Viper Strike and two weapons. Necrotic has no limit |
| Bleeding | 30% | 8 seconds | 2.4 | Physical | 1 |
| Ignite | 20% | 5 seconds | 1.0 | Fire | 1 |
| Impale | | until an Attack takes it out | 0.3 | Physical | 20 |

## Culling Strike

- [x] A hit kills a boss with 5% of its life or less left. A Rare dies at 10%, a Magic one at 20% and a Normal one at 35%.
- [x] The damage type does not matter, but it has to be a hit. Poison, Bleeding and burns never cull.
- [x] So on a boss it is worth 5% more damage. Packs in the math have no Rares, so Culling Strike I and II give nothing there.

## What hits you

- [x] A boss's damage is 73% Physical, 11% Fire, 8% Cold, 7% Lightning and 2% Chaos. That is the average of all 229 bosses in the game's files (`tools/bosses.py`).
- [x] An attack of a boss hits 3.8 times as hard as a plain monster of its level.
- [x] Armour takes away A / (A + 10 x the whole hit) of the Physical part. So it does little against big hits.
- [x] You evade 0.95 x evasion / (evasion + 4 x accuracy) of the hits, as in the notes of patch 0.3.1. A red flash cannot be evaded, and 15% of a boss's damage has one.
- [x] How good your defences are is the middle of two things: how long you last, and the biggest hit you live through. Evasion only helps with the first one.

## Things that make the next hit bigger

- [x] Whispers of the Damned: the next 2 Attacks on a boss gain 39% as extra Chaos damage.
- [x] Infernal Cry: the same with Fire damage, for melee Attacks.
- [x] Intimidate: 10% increased damage taken for 8 seconds, and the next 2 melee Attacks set off a shockwave.
- [x] You press those three, and Marks, when they are ready, and go on without them when they are not.
- [x] Sniper's Mark: the next Critical Hit has 47% increased Critical Damage Bonus.
- [x] A Mark is on one enemy, so on packs it only takes time.
- [x] War Banner: 25% more Attack damage and 25% increased Attack Speed for 10 seconds. It needs 100 Glory, and a hit on a boss gives 10, at most every half second.
- [x] Nightmare: every Shade you make gives 10 of the 100 Glory it needs. It turns all your Shades and one more into demons that hit by themselves for 15 seconds. They no longer copy your stabs, and they take out Impales.
- [x] Nightmare gets no Glory while its demons are out, and loses 2 a second after 15 seconds without a new Shade.
- [x] Fully Broken Armour: 25% increased Physical damage from Hits for 15 seconds, and no Armour. Only from Ravenous Swarm so far.
- [x] Second Wind: twice as many uses of a cooldown, which comes back half as fast.
- [x] Multitrap: 3 Traps for each throw, 20% less damage, one use less. They land far apart, so a boss is only hit by some of them.
- [x] Chain Reaction: each Trap that goes off when you leave Stealth is 10% stronger than the one before.
- [x] Scrap Collector: a free Trap after about 6 Traps.
- [x] Grim Bargain: 12% more from every Darkness, and 3 Darkness a second.

## Seen in the game

A tick above means that a rule is in the math. These were also seen in a recording: one boss fight on 2026-12-31, patch 1.0.1, level 44, read with `tools/damage.py`.

- [x] At most 20 Impales on a boss.
- [x] With two daggers, 2 regular Poisons count at once.
- [x] Viper's Bite turns all regular Poison Necrotic, also what waits behind those two: 2 showed, and 6 more Necrotic ones came out.
- [x] Necrotic Poison has no limit at 20: there were 24.
- [x] Poison that turns Necrotic starts again. It was gone after 6.8 seconds, and the math says 6.76.
- [x] Each Impale taken out of a Poisoned boss leaves one Festering Wound. There are 20 at most, and each is gone after 8 seconds.
- [x] Withered stops at 50%.
- [x] What one Poison does: 370 a second with 50% Withered and no wounds, a burn included. The math says about 310, or 400 with War Banner.

Not seen yet: how much an Impale adds to a hit, how much Darkness and Stealth add, the serpent, and a Trap that rearms.

## Guesses

The game's files do not say these. Only a recording of a fight can prove them. All of them are in [rules.lua](../respec/lua/rules.lua), marked as a guess.

- [x] A boss dies up to 2 seconds sooner or later than after 10.
- [x] War Banner is 60% full when a boss fight starts.
- [x] Nightmare is full when a boss fight starts, since a Shade needs no enemy. Its demons have someone in reach 70% of the time, and leave your Shade Limit to new Shades.
- [x] Something hits you every 5 seconds.
- [x] 4 knives of Whirling Blades or Ethereal Knives hit the same boss, 8 out of Stealth.
- [x] 4 of the 6 knives of Pestilent Volley hit a boss, and leave one cloud.
- [x] One Dart Trap hits for each Trap.
- [x] Of 3 Traps in one throw, the first one and half of the others hit the same boss.
- [x] You are on full life half of the time.
- [x] A boss empties your life 3 times in a long fight.
- [x] A boss uses each of its attacks as often as the others. The files do not say how often.
- [x] An attack without a mark in the files can be evaded. 81 of the 229 bosses have none marked, so more than 15% may have a red flash.

## Missing, the full list

These can change your damage or your plan, and are not in the math yet.

<!-- missing -->
Spirit gems:

- [ ] **Cloak of Darkness** (60 Spirit): 8 Guard for each Darkness an Ambush spends. Defence only
- [ ] **Ghost Dance** (30 Spirit): Energy Shield back after a Hit. Defence only
- [ ] **Herald of Thunder** (30 Spirit): Needs Shocked enemies. Matters only with Electrocution or Lightning damage
- [ ] **Trail of Caltrops** (30 Spirit): 3 caltrops with each dodge. They Hit with their own damage, 62 to 92 each at gem level 11, not the weapon's. The plan does not know how often you dodge on packs

Skills:

- [ ] **Contagion**: Copies Poison to 4 enemies when its target dies, like Herald of Plague without Spirit. The plan only looks at dagger skills and Traps
- [ ] **Dark Effigy**: A Totem that shoots Poisoned enemies. Totems are not in the math
- [ ] **Duplicity**: Waits for a hit, then leaves a Shade, puts you in Stealth and Engulfs enemies in Darkness
- [ ] **Eclipse**: Counts once, in the look at level 80. Its Glory is not worked out for a normal fight
- [ ] **Frost Bomb**: Exposure for Cold, Fire and Lightning damage. The plan only looks at dagger skills and Traps
- [ ] **Shockwave Totem**: Totems are not in the math
- [ ] **Weaver's Trap**: Throws all Traps in it at once

Support gems:

- [ ] A burst of Lightning when a Mark goes off
- [ ] Cloud of Vipers: extra bites in a gas cloud
- [ ] Delayed Gratification: Eclipse or a Banner twice
- [ ] Elemental Confluence: a few percent on burning or frozen enemies
- [ ] Frostfire: a stronger burn for what is left of a Freeze
- [ ] Fully Broken Armour is 25% more Physical damage from Hits, and takes the Armour away. Only Ravenous Swarm plays it so far
- [ ] Glorious Carnage: a Banner that is full before the boss
- [ ] Inferno: burns last longer with Critical Hits
- [ ] Salvo: saves up projectiles between uses
- [ ] Shades that explode
- [ ] Sitting Duck: 20% more Physical damage while Pinned. Nothing plays Pin yet
- [ ] Supports for Whispers of the Damned
- [ ] Volt: extra Lightning damage after walking. Good for one big hit

Lines on gear and passives:

- [ ] Time-Lost Jewels change the passives around their socket, so what they give depends on where you put them. One that you wear counts, but none is suggested
- [ ] Ravenous Swarm breaks all Armour, and this line does not know about it yet
- [ ] Stronger, longer and quicker Marks
- [ ] Runes that have a name of their own, with an effect that only they have
- [ ] Needs 5 enemies within 3 metres. The packs here are big enough, but the math does not know how close they stand
- [ ] Shroud Blinds, but this line does not know for how long
- [ ] Only while you are hidden or your Energy Shield is up, and the walk between packs does not know that
<!-- end -->
