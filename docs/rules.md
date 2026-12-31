# The rule list

What the optimizer believes about the game, so you can check it. A tick means it is in the math. No tick means it is missing. The words come from the game's own popup texts, which you can also read in the game with Alt.

If something here is wrong, [open an issue](https://github.com/smallchungus/poe2-respec/issues) with the name of the line.

<!-- numbers -->
| | In the math | Missing | Left out |
| --- | --- | --- | --- |
| [Spirit gems](rules/spirit.md) | 12 | 5 | 45 |
| [Skills you press](rules/skills.md) | 18 | 19 | 44 |
| [Support gems](rules/supports.md) | 268 | 41 | |
| [Lines on passives](rules/passives.md) | 2101 | | 417 |
<!-- end -->

## What it aims for

- [x] A boss fight takes 10 seconds, give or take 2. 30 seconds is a long one, and 60 a really hard one.
- [x] A Trap that goes off after the boss is dead counts for nothing.
- [x] A Freeze or a buff that needs 8 of those 10 seconds to start is worth little.
- [x] Your best combo starts with every cooldown ready, full Darkness and full mana, and then repeats.
- [x] All damage is divided by all time, so waiting costs you.
- [x] Your mana has to last 60 seconds, without a flask.
- [x] Packs are 6, 10 or 16 monsters, 15 metres apart, and you walk between them.

## Stealth and Darkness

- [x] Shroud puts you in Stealth and leaves a Shade.
- [x] The first Attack out of Stealth is an Ambush. It spends all Darkness, and each one adds 2% more damage.
- [x] A Shade repeats a melee Ambush for half the damage.
- [x] Traps, Marks and Ethereal Knives keep you in Stealth. Every other skill ends it.
- [x] Cooldowns stand still in Stealth, but each Trap gets one use back when you enter.
- [x] Traps you place in Stealth wait, and go off in order when Stealth ends.
- [x] Killing an enemy gives you Shroud back.
- [x] A stab out of Stealth fails 4 times in 10. This is a guess.
- [ ] Enemies Engulfed in Darkness give Darkness when you Impale them (Blade of Night, Null Trap).
- [ ] Detonate out of Stealth makes every Trap an Ambush.

## Impale

- [x] An Impale stores 30% of the Physical damage of the hit, before Armour.
- [x] An Attack that cannot Impale takes one out and adds it to its hit. The strongest one goes first.
- [x] Up to 20 Impales on one enemy.
- [x] Taken out of a Poisoned enemy, it explodes for 20% more and leaves a Festering Wound, which makes Poison stronger.
- [x] Spectral Impales explode for 60%.
- [x] Freezing Trap takes out 2 at once, and that throws Ice Fragments.
- [x] Jagged Edge: every Impale you take out leaves a shard for 8 seconds, and shards add damage to melee hits.
- [ ] Electrified Impales (Electrocution Trap) explode for 40% as Lightning damage.
- [ ] Blade Vortex makes blades out of Impales.

## Poison

- [x] Poison is 20% of the Physical and Chaos damage of the hit each second, for 4 seconds.
- [x] Only the strongest regular Poison counts, or two with Viper Strike and two weapons. Necrotic Poison has no limit.
- [x] Viper's Bite needs a Poisoned enemy. It turns all regular Poison Necrotic, starts it again, and calls the serpent if that is enough damage. So you need new Poison before every bite.
- [x] Viper Strike out of Stealth gives your next 4 melee Attacks a Virulent Burst.
- [x] Cobra Lash jumps to 5 more enemies from a Poisoned one, and copies its Poison to them.
- [x] Pestilent Volley leaves a gas cloud on a Poisoned enemy, and Fire Trap blows it up.
- [x] Herald of Plague: when a Poisoned enemy dies, its Poison goes to 4 enemies next to it. Nothing on a boss without other enemies.
- [x] Plague Bearer saves up 6% of your Poison damage and lets it go on the next pack.
- [x] Ravenous Swarm keeps enemies within 4 metres Poisoned for you.
- [ ] Contagion copies Poison when its target dies.

## Freeze, fire and Lightning

- [x] Concussive Trap uses up a Freeze for an icy blast, and an Ignite for a fire projectile. A boss can be popped 3 times for one Freeze.
- [x] Freezing Mark: a boss Freezes at 70%, and then 30% of your damage counts again as Cold for 10 seconds.
- [x] A boss that was Frozen hardly builds up Freeze again for 14 seconds.
- [x] The strongest burn counts until it runs out or is popped. A stronger hit leaves a stronger burn.
- [ ] Voltaic Mark and Electrocution, the same thing for Lightning.

## Things that make the next hit bigger

- [x] Whispers of the Damned: the next 2 Attacks on a boss gain 39% as extra Chaos damage.
- [x] Infernal Cry: the same with Fire damage, for melee Attacks.
- [x] Intimidate: 10% increased damage taken for 8 seconds, and the next 2 melee Attacks set off a shockwave.
- [x] You press those three, and Marks, when they are ready, and go on without them when they are not.
- [x] Sniper's Mark: the next Critical Hit has 47% increased Critical Damage Bonus.
- [x] War Banner: 25% more Attack damage and 25% increased Attack Speed for 10 seconds. It needs 100 Glory, and a hit on a boss gives 10, at most every half second.
- [x] Fully Broken Armour: 25% increased Physical damage from Hits for 15 seconds, and no Armour. Only from Ravenous Swarm so far.
- [x] Second Wind: twice as many uses of a cooldown, which comes back half as fast.
- [x] Multitrap: 3 Traps for each throw, 20% less damage, one use less.
- [x] Chain Reaction: each Trap that goes off when you leave Stealth is 10% stronger than the one before.
- [x] Scrap Collector: a free Trap after about 6 Traps.
- [x] Grim Bargain: 12% more from every Darkness, and 3 Darkness a second.

## Guesses

The game's files do not say these. Only a recording of a fight can prove them. All of them are in [rules.lua](../respec/lua/rules.lua), marked as a guess.

- [x] A boss dies up to 2 seconds sooner or later than after 10.
- [x] War Banner is 60% full when a boss fight starts.
- [x] Something hits you every 5 seconds.
- [x] 4 knives of Whirling Blades or Ethereal Knives hit the same boss, 8 out of Stealth.
- [x] 4 of the 6 knives of Pestilent Volley hit a boss, and leave one cloud.
- [x] One Dart Trap hits for each Trap.
- [x] You are on full life half of the time.
- [x] A boss empties your life 3 times in a long fight.

## Missing, the full list

These can change your damage or your plan, and are not in the math yet.

<!-- missing -->
Spirit gems:

- [ ] **Cloak of Darkness** (60 Spirit): 8 Guard for each Darkness an Ambush spends. Defence only
- [ ] **Ghost Dance** (30 Spirit): Energy Shield back after a Hit. Defence only
- [ ] **Herald of Thunder** (30 Spirit): Needs Shocked enemies. Matters only with Electrocution or Lightning damage
- [ ] **Overwhelming Presence** (30 Spirit): Enemies have 19% less Elemental Ailment Threshold, so they Freeze and get Electrocuted sooner
- [ ] **Trail of Caltrops** (30 Spirit): 3 caltrops with each dodge. They Hit with their own damage, not the weapon's

Skills:

- [ ] **Blade Vortex**: Blades made out of Impales, for walking around. Needs a level 11 gem. Not in the math yet
- [ ] **Blade of Night**: Plays as a normal stab. The Darkness from enemies Engulfed in Darkness is not read
- [ ] **Contagion**: Copies Poison to 4 enemies when its target dies, like Herald of Plague without Spirit. The plan only looks at dagger skills and Traps
- [ ] **Dark Effigy**: A Totem that shoots Poisoned enemies. Totems are not in the math
- [ ] **Despair**: -41% Chaos Resistance, so stronger Poison. Only on enemies up to the level on the gem. Curses count when you type them, but the plan does not try them
- [ ] **Detonate**: Sets off all your Traps at once. Out of Stealth every one of them counts as an Ambush and gets the Darkness bonus
- [ ] **Duplicity**: Waits for a hit, then leaves a Shade, puts you in Stealth and Engulfs enemies in Darkness
- [ ] **Eclipse**: Counts once, in the look at level 80. Its Glory is not worked out for a normal fight
- [ ] **Electrocution Trap**: Plays as a normal Trap. Electrified Impales, which explode for 40% as Lightning damage, are not read
- [ ] **Elemental Weakness**: Curses count when you type them, but the plan does not try them
- [ ] **Frost Bomb**: Exposure for Cold, Fire and Lightning damage. The plan only looks at dagger skills and Traps
- [ ] **Nightmare**: Turns Shades into demons that fight for 15 seconds. Needs 100 Glory, 10 for a Shade
- [ ] **Null Trap**: Plays as a normal Trap. The Darkness from enemies Engulfed in Darkness is not read
- [ ] **Shadow Assault**: Plays as a normal attack. The dash of the other Shades is not read
- [ ] **Shadow Extraction**: Plays as a normal attack. The extra Shade on enemies Engulfed in Darkness is not read
- [ ] **Shockwave Totem**: Totems are not in the math
- [ ] **Voltaic Mark**: 30% of damage as extra Lightning for 10 seconds once the enemy is Electrocuted, like Freezing Mark does for Cold. Needs Electrocution Trap
- [ ] **Vulnerability**: Takes away Armour, so stronger stabs. Curses count when you type them, but the plan does not try them
- [ ] **Weaver's Trap**: Throws all Traps in it at once

Support gems:

- [ ] A burst of Lightning when a Mark goes off
- [ ] Blade Eruption: a blade in the ground that hits now and then
- [ ] Bursting Plague: Poisoned enemies explode when they die. For packs
- [ ] Cadence: faster each time, then a break of 10 seconds. Good for a short fight
- [ ] Cloud of Vipers: extra bites in a gas cloud
- [ ] Crescendo: Shadow Assault ends twice
- [ ] Dark Torture: every stab can be an Ambush while you have Darkness
- [ ] Delayed Gratification: Eclipse or a Banner twice
- [ ] Elemental Confluence: a few percent on burning or frozen enemies
- [ ] Frostfire: a stronger burn for what is left of a Freeze
- [ ] Fully Broken Armour is 25% more Physical damage from Hits, and takes the Armour away. Only Ravenous Swarm plays it so far
- [ ] Glorious Carnage: a Banner that is full before the boss
- [ ] Inferno: burns last longer with Critical Hits
- [ ] Nothing plays Electrocution yet
- [ ] One Boosted strike every few seconds. Counts from the passive, not from the gem
- [ ] Part of Dark Torture
- [ ] Salvo: saves up projectiles between uses
- [ ] Shades that explode
- [ ] Sitting Duck: 20% more Physical damage while Pinned. Nothing plays Pin yet
- [ ] Supports for Whispers of the Damned
- [ ] Volcanic Eruption: strikes on a burning enemy set off an extra blast
- [ ] Volt: extra Lightning damage after walking. Good for one big hit
- [ ] Wildfire: burns that spread in packs. Counts from the passive, not from the gem
- [ ] Withering Touch: enemies take more damage over time. Needs Chaos damage from Hits
<!-- end -->
