# How it works

Everything the app does and assumes, in detail. To just use it, the [README](../README.md) is enough.

- [Combos](#combos)
- [Packs while you walk](#packs-while-you-walk)
- [How the tree is found](#how-the-tree-is-found)
- [How the math is checked](#how-the-math-is-checked)
- [Overlay for playing](#overlay-for-playing)
- [Connect your account](#connect-your-account)
- [Command line](#command-line)
- [What it will not do](#what-it-will-not-do)
- [Limits](#limits)

## Combos

The app works out what to press by itself, one combo for bosses and one for packs, and then plans the tree for those:

1. It lists every skill your level and weapons allow, not only the ones you have. Spells that need no weapon, like Firestorm or Tornado, are left out unless you own them: without a wand or staff and the passives for spells they do a few percent of what a good attack does. Every skill has its own line on [these pages](rules/skills.md), and so do [the ones for other weapons](rules/weapons.md). A level 13 gem needs level 52, for example, so from there on all your gems count as ones you can raise to 13. Nothing you cannot get yet is shown.
2. Each of those skills gets its best support gems first. A good skill is not passed over for coming without them. It gets one set for bosses and one for packs: a skill that you only use on packs needs nothing that is good on a boss. Before that was so, Shroud, Viper Strike and Cobra Lash was number 810 on the list of sets for packs, and it is the best one.
3. Every pair of skills gets a quick score. The 24 best pairs also get it with each other skill added, and the best sets of all are worked out in full. So three skills that are only good together, where no two of them are, can be missed by this quick look. The look in the background after the plan does that with the 150 best pairs. Trying all of them found nothing better for the character this was made with. It also takes the best sets that really differ, about 12 for each fight, and gives each the supports that are best inside it. That brought 7% on a boss for the character this was made with. Inside a combo each support is also traded for every other one, for as long as that helps. Skills you asked for come on top of those, so a boss combo can have five. In one round it switches between skills 8 times at most, or nobody could play it. A skill you do not have yet must be worth at least 5%. The plain attack of your weapon, one you put no support gems in, must be worth at least 10%, since it takes a key and supports of its own. With 30 Spirit or more, the best sets are played once more as if you had Ravenous Swarm. It Poisons by itself, so it makes combos possible that look weak without it. It has to beat the rest by more than another buff would give for the same Spirit.
4. It plans the tree for the character you are now. Nothing is held back for a later build, but a passive that your next levels would take back is not refunded in the first place. A refund has to bring about 1% more damage. If the passive is one that a plan of your last five levels told you to take, or a new passive is one that such a plan told you to refund, it has to bring about three times that. So one plan does not send you back and forth after the other. A look at the same character at level 80 comes last, after the plan is finished. Until that is done you see what the last plan said about it. It counts with what players call ready for maps: 75% fire, cold and lightning resistance after the full penalty of 60%, 40% chaos, and boots with 30% movement speed. The plan lists how much of that you still lack. It is only there to look forward to. An attribute passive can become another attribute without a refund of what is behind it. So when a skill asks for more Intelligence than you have, and you have Strength or Dexterity to spare, that skill still counts as one you can get, and the plan says which attribute passives to change. For a higher level of a gem it changes one at most. It also changes one that does nothing for you, if that brings more than 5 points of life would. The same goes for armour and weapons. Attribute passives are the road to bigger ones. Only as many as your gear and gems ask for become the attribute you lack, and the others become whichever does the most for you, which is often life from Strength. The list says which big passive each one leads to.
5. It checks the support gems you already use too. One that adds nothing is marked as free to move, and a gem below your level is listed to be raised. A gem with a third socket gets a third support. At the very end each skill is compared once more with the supports it has now, and keeps those unless the change brings 2%.
6. It switches your own buffs off and tries every one your Spirit, level and attributes allow, yours included. Each buff may use whichever of the closest combos suits it, since a combo made for one buff makes all others look bad. The best ones are listed, with the level to raise them to. It also names the buff to get with your next 30 Spirit. It tries every rune you can have at your level and says how many percent each one adds. It looks at every set of big passives of every ascendancy of your class: with the points you have, with your next 2, and with all 8. The sets that look best also get the press order that is best for them, since the best set for your old combo is often not the best one, and the others then try those orders too. This waits for your new tree, because a small lead on the old one can be gone there. The orders are remembered, so the next click takes half as long. In the same way it puts on every weapon of the kinds you use that your level allows, with the skill that comes with it, and looks for the best combo for that weapon before it says how much better it is. For armour it compares the best evasion, armour, energy shield and mixed base of your level, each with your lines. A Greater Body Rune can be used from level 30, for example, but only drops from level 57, so it is not suggested before that. Named runes, idols, eyes and soul cores are for sale on the game's Currency Exchange, so those count from the level you can use them. Only the "Legacy" runes are left out, which are not sold there. An ascendancy line that the math cannot read is named.
7. It puts all gem changes in order, the best next one first, each counted on top of the ones before it. One that costs more mana than it is worth is left out.
8. It lists the lines and uniques to look for with links to the trade site, and the points of your next levels.

Name the skills you want to play with, like `Shroud, Blade Vortex`, and the combos are built around those. One you are too low for becomes a goal for later. Totems, most Glory skills and channelling skills other than Blade Vortex are not in the math yet, so they are never suggested.

Pick "I type it" under Options, or leave out `--auto`, to have your own combos scored as they are.

To use your own, type what you press on a boss, like `Shrapnel Trap, Dagger Stab x4`. It is scored over one boss fight of about 10 seconds: every charge is ready at the start, then the combo repeats, and all damage is divided by all time. The boss may die up to 2 seconds sooner or later, so what you do near the end counts for less. Nobody presses keys perfectly either, so the fight is played at four paces, up to 6% slower than possible, and the damage is the average. That is a guess too. Passives are then picked for the combo and not for one skill.

- Add the time you spend moving, like `Dagger Stab x4, Dodge 2s`. You deal no hits then, but burns keep ticking and cooldowns keep running. If you were waiting for a cooldown anyway, dodging costs nothing. Poison keeps ticking until it runs out.
- Some skills can be used while walking, like Cobra Lash or traps. Type those in place of the dodge, for example `Dagger Stab x4, Cobra Lash x4`.
- Impale counts here. Skills that Impale put them in, other attacks take them out. A stored Impale is 30% of the physical hit before armour, times magnitude. Path of Building does not have this yet, so it is our own estimate. What an attack takes out is added to its hit, so the Poison of that hit grows too.
- Poison is followed stack by stack. Only the strongest ones deal damage, one by default and two with Viper Strike and two weapons. Necrotic Poison has no limit. Viper's Bite turns regular Poison into Necrotic Poison and calls a serpent if enough damage is left in it, so it needs new Poison before every bite. Cobra Lash leaves it as it is, and on packs it copies it to everyone it chains to. A bonus for targets that are not Poisoned, such as Low Tolerance, only counts for a Poison that lands on a clean enemy.
- Burns and freezes get popped. Concussive Trap uses up an Ignite for a fire projectile (one of the three is assumed to hit) and a Freeze for an Icy Blast. The order you type matters: put it after the skill that ignites. A popped burn stops burning, so popping is not always better. An Icy Blast always lands while the buffs that the Freeze started are up (Freezing Mark, Ice Bite, Intimidate), so it gets them in full.
- Stealth counts. Type `Shroud, Dagger Stab x4` and the first stab is an Ambush: 2% more damage per Darkness, lucky with an Engraved Knife, both weapons hit if the skill says so, and a Shade repeats it for half. Traps, Marks and Ethereal Knives keep you hidden, anything else ends it. Knives thrown while hidden leave Spectral Impales, which come out first and explode for 60%. Viper Strike out of Stealth gives your next melee attacks a Virulent Burst. A stab out of Stealth is taken to fail 4 times in 10, because the enemy moved or saw you, which is a guess. So a combo that also works without it wins over one that only looks good on paper. Cooldowns stand still while hidden, but every trap gets one use back.
- Impales taken out of a poisoned enemy explode for 20% of their damage again, for the share of time it is poisoned, and leave a wound that makes Poison stronger. Freezing Trap's Ice Fragments count, one per trap that takes an Impale.
- "Increased Damage if your Hits have Extracted Impale" or "if you've inflicted a Damaging Ailment" count when your combo does that. The bonuses that start with a Freeze (Freezing Mark, Ice Bite, Intimidate) count for the share of time they last.
- Freeze needs 100% buildup, or 70% on a boss with Freezing Mark in the combo. A frozen boss can be popped 3 times, which a recording of a boss fight confirms. Buildup is counted as zero for 14 seconds after a Freeze, which is a guess from player reports.
- Pestilent Volley leaves a gas cloud if the enemy is Poisoned, and a Detonator such as Fire Trap sets it off. On a boss, 4 of the 6 knives are assumed to hit and leave one cloud, which is a guess: the game does not say. The same goes for the knives of Whirling Blades and Ethereal Knives (4 hit a boss, 8 out of Stealth).
- Trap weapons that grant Release Toxins count. When a trap goes off it leaves a gas cloud that poisons, and a Detonator such as Fire Trap blows it up.
- Trap weapons that grant Conduit count too: a beam of lightning with a trap that goes off, once a second at most, which chains from enemy to enemy.
- Whispers of the Damned makes your next attacks stronger, one attack per 10 monster power. A boss is worth two.
- Buffs and exposure only count from skills you type, and from ones that are always on, like Heralds.
- Curses (Despair, Vulnerability, Elemental Weakness) are tried on bosses. One counts for as long as it lasts, starts after its delay, and does nothing to enemies above the level on the gem. That level goes up with the gem level, so a curse gem that is too low is not suggested.
- Traps thrown out of Stealth wait until you come out. If Detonate is what brings you out, every one of them counts as an Ambush and gets the bonus of your Darkness.
- Dark Torture makes a stab count as an Ambush for 30 Darkness, without Stealth. Darkness comes from passives, from Grim Bargain, and from Impales in an enemy that Blade of Night or Null Trap Engulfed in Darkness.
- Cadence makes a skill faster for each use in the past 4 seconds, and stops it for 10 seconds after 6 of them.
- Traps are always thrown with a trap weapon, as in the game.
- Cooldown uses count: a skill with 3 uses can be pressed 3 times in a row, then you wait. Traps that may rearm go off again for that chance, 4 seconds later. The chance is rolled once per Trap.
- What takes time counts when it happens: the Impales of a Trap are there when it goes off, not when you throw it, and the wounds that make Poison stronger build up during the fight and last 8 seconds each. In a fight of 10 seconds that matters a lot.
- Mana counts, without a flask. A boss combo has to last a fight of 60 seconds on your mana and what you regenerate or leech, and one that costs more loses damage for the share you cannot pay. On packs you wait until you can pay for the next one. Ambrosia is never suggested, since it empties the mana flask you need.
- Withered counts on bosses and packs when a passive gives your hits a chance for it, up to 10 times. Haunted, from standing Shades, counts on bosses. For Withering Touch, which needs Chaos damage, nothing is added.
- Lethal Venom (Assassin): one regular Poison at a time, and half of those that run out come back as Necrotic Poison for 16 seconds, taken to be as strong as before. Darkness that comes back every second and Darkness that counts for more are in the math too. Stolen Sight (Infiltrator) counts all the time once Shroud is in the combo, because Shroud Blinds a boss from far away. A boss on High Alert cannot be Blinded, so the 8 seconds after an attack out of Stealth do not count.
- Every other line of both Shadow ascendancies counts as well, each choice of a passive with a choice on its own: Reaper's Touch, Killstreak, Bloodstalker, Into the Shadows, Neurotoxin (a boss it paralyses only counts as harmless for what is left of the fight), Critical Weakness, Leylines, the volcano and Conductive Runes with the Runic Ward they cost, Maligaro's Perfection and Izaro's Prototype. The rules for bonuses that come and go are in `respec/lua/moods.lua`, once for both ways of counting. Prospero's Coins and Soul Contracts count when they are in your coin slots, including Shock, Hulking Form and Boosted hits.
- Four guesses matter for the Assassin: something hits you every 5 seconds (Into the Shadows), a Killstreak is 300 at the end of a campaign area and 700 at the end of a map, each pack gives one Reaper's Touch, and you can stand on a Leyline half of the time (Infiltrator). With a Killstreak of 100 the Assassin loses about a quarter of its damage. Each one is marked as a guess in `respec/lua/rules.lua`, so it can be changed in one place.
- Withering Presence and Attrition count on bosses, as if the boss stays close to you for the whole fight.
- Jagged Edge counts: every Impale you take out leaves a shard for 8 seconds. The combo is played once to see how many shards it keeps up, up to the limit of the gem.
- With the Lord's Labyrinth (Infiltrator), one dart hits with every Trap that goes off, in every combo.
- Two Infiltrator passives that Path of Building does not have yet count: Maligaro's Workshop makes every Impale a Spectral one, and the Lord's Labyrinth fires Dart Traps with each trap (one dart is taken to hit).
- Passives that follow what you do count too: damage per Hazard triggered or Poison inflicted lately, bonuses for the first or third trap out of Stealth, longer living and extra Shades, more Impales on one enemy, and wounds. The combo is played once to see how much of each it reaches.
- Life that mana can take over counts only for the mana the combo leaves you, spread over three times that a boss empties your life in a fight. That three is a guess.
- Bonuses against one kind of monster, such as Undead, count for the share of bosses that are of that kind.
- Not counted: pops from other skills, Withering Touch, Conduit, flasks, longer or shorter fuses on traps, and bonuses for low life. `respec/lua/skips.lua` lists every kind of line that is left out, each with its reason. Things that need a group, like chains and Herald explosions, count for packs, see below.

The plan also looks for a stronger combo by itself. It tries the skills in your build in different orders and amounts, and shows the best one with what each skill adds. It never asks you to stand still longer or dodge less than the combo you typed. With nothing typed it allows 4 hits in a row before you must be able to move, so type a combo with your dodge time for honest advice. "Make a plan with this" in the app picks passives for it.

## Packs while you walk

Type what you press on packs in the second box, like `Fire Trap, Cobra Lash`. Passives are then picked for the boss combo and for packs, half and half, and neither may get more than 3% worse. The score is packs per minute, walking included.

It is played press by press: 6, 10 or 16 monsters of your level, tight or spread out, 15 metres to the next pack. All of them are played with monsters as tough as their level says, 13% weaker and 13% tougher. With one toughness alone, a combo could win or lose 10% because a Trap went off a moment too early or too late. You press the combo once, then repeat its last skill without a cooldown until they are dead. Skills that let you walk keep you moving. Area, chains, burns, poison, freezes, Herald of Ice, Shroud's dash and charges all count, and the plan shows one fight as a list. It also suggests a faster combo, with at most one skill that you have to stop walking for. Movement speed counts here and nowhere else: it shortens the way to the next pack. That it also helps you get out of the way is not in the math, and packs that are further apart than 15 metres make it worth more.

The monsters stand still, and curses and exposure you press are left out. Use the number to compare combos, not as a promise. The presses stay the same when a passive makes you faster, so a few percent up or down on packs means little.

## How the tree is found

A tree is a set of passives that hang together, with a limit on points. Finding the best one is known in research as the maximum weight connected subgraph problem with a budget, a cousin of the Steiner tree problem. Nobody can walk every tree, just as no chess program walks every game. So the search borrows from both. What 600 papers say about it, in plain words, is in [Search research](research/README.md):

- **Guess first, then check.** One real score takes Path of Building about 30 milliseconds. So the calculators first work out what each passive changes, seen from the best tree so far. Adding those changes up is thousands of times as fast. Only the best 100 or so different trees of each round get a real score, and the plan you see always has one.
- **Many starts, shaken values, and merging.** Thousands of times a second, the search changes the last tree, grows one from nothing with values that are shaken a bit, or merges two good ones. This follows [Pajor, Uchoa and Werneck](https://arxiv.org/abs/1412.2787). It walks through jewel sockets that are empty.
- **The presses and the tree together.** How often to press what is worked out for the tree you have, and the tree for those presses, so each can keep the other from a much better one. So the first search may cost one of your two combos a lot. Then the same skills get the best order for that tree, and only then comes the proper search, which may not cost either combo more than 3%. Combos of other skills that come close get their own support gems, and take part in the same search: a tree is worth what the best combo of each kind does with it.
- **Every small change, one by one.** Two passives can do the same job, like both giving enough mana, and a bit more speed can change nothing until there is enough of it. A sum cannot see that. So before the search stops, it lists every way to one more passive, up to 4 long, for every 3 passives or fewer that could go. That is about 25,000 trees in a tenth of a second, and the best 150 get a real score.
- **Learning from its mistakes.** Effects do not always add up: a pack dies in 3 hits or in 4, not in 3.5. So every real score corrects the guess for the next round.
- **Looking only where it matters.** After each step, only the passives that the good trees do not agree on are worked out again. When nothing better turns up, everything is worked out once more, and the search only stops if that brings nothing either. Passives that did nothing last time are tried twelve at once, and one by one only if a number moves.
- **Calculators that stay open.** Loading Path of Building takes about 3 seconds of work, and a plan asks it close to a hundred questions. So a few calculators stay open and answer one question after another, which takes about half a second each to begin. A test makes sure that a used one gives the same answers as a new one.
- **A core for each calculator.** Windows likes to put two busy programs on one core while other cores do nothing, and then each works at about 60% of its speed. So every calculator gets its own core, and two cores stay free for the game.
- **Quick first, deep after.** Your next plan starts from the skills, gems and buffs of the last one, and works out the best supports, presses and tree for your new level. While you wear the same gear and press the same skills, what the last plan said about items and the ascendancy stands for that moment too. As soon as the plan is finished, the slow part starts in the background, at the lowest priority: every skill, support gem and combo from nothing, each with a tree of its own, and the items and the ascendancy once more. If that finds a better plan, the overlay says by how much, and the next click gives you that one. The first plan of a character has nothing to start from, so it looks at every skill before you see it, and the sets of three with supports of their own follow in the background.

Each refund has to bring about 1% more damage in one of the two fights, or the plan leaves that passive alone. Set `--refund` if you want fewer.

Two things keep it honest. A test walks every tree of up to 7 passives from the start one by one, 735 of them, and none may beat what the search finds. On the character this was made with, eight searches with different dice all ended at the same plan.

## How the math is checked

There are many ways skills work together, so nothing here relies on one person remembering them all.

- **One rulebook.** `respec/lua/rules.lua` holds every number about how skills work together. Most are read from the game's own text, and the program stops with a message if a patch changes that text. The few that are typed in by hand say so, and only a recording can prove those.
- **Two ways to the same answer.** `respec/lua/core.lua` scores a boss combo with a formula. `respec/lua/packs.lua` plays the same fight press by press with real dice. If they differ by more than 10%, the plan says so. `tests/combos.lua` compares them on random combos, and that is how most mistakes were found.
- **A list of what is missing.** `respec/lua/audit.lua` takes every line of your passives and gear, and every support gem, off once. If no number moves, the line goes on the "Not in the math" list in your plan. So does every gem effect that nobody reads.
- **No line without a reason.** `tests/lines.lua` goes through every line of the tree, both Shadow ascendancies and all coins. Each one has to be read, or be in `respec/lua/skips.lua` with a reason, so a new line after a patch cannot go unnoticed.
- **Every passive of the tree.** `tests/tree.lua` puts each of the about 2,460 different passive lines on the build, one at a time. None may break the score, and more damage or attack speed may never lower the damage.
- **Every stat on gear.** `tools/gear.lua` puts each of the about 770 different lines that rings, armour, daggers, traps, jewels and runes can have on the build, and every line of a passive that Path of Building reads, and looks if a number moves. [One list for gear](rules/gear.md) and [one for passives](rules/passives.md) say what counts, what is missing and what is left out, and why. That a line is read is not enough: more than half of the passive lines that Path of Building reads change nothing for these combos. The math tests fail as soon as a line has no answer.

After a change, run `python tests/test_math.py`. It runs all of this side by side, in about two minutes. GitHub splits it over six computers. Give it a build of your own as well, like `python tests/test_math.py myplan/next.xml`. What none of it can find is a rule that was read wrong, because every part shares that reading. For that, compare with the game. There are two ways:

```
python tools/check_game.py
python tools/damage.py recording.mp4
```

The first reads the files of the game on this computer and compares every number of every gem, the game's constants and the rule texts with the ones used here. Run it after a patch. It needs [Node](https://nodejs.org) and takes a few seconds. The files hold the numbers, conditions and texts, but not the code that plays a fight out, because that runs on the game's servers. So whether two effects really work together takes the second way, a recording.

**Looking something up.** `gamedata/` holds the game's own data as plain text: classes, ascendancies, every passive and what it is next to, skills and support gems with their numbers at each level, items, mods with their chances, runes, monsters with resistances and skills, bosses, rule texts, constants, and more than 400 smaller tables. Search all of it at once with any words that should appear together:

```
python tools/gamedata.py viper poison
python tools/gamedata.py --in passives "killstreak"
```

The best records come out whole, the rest by name. After a patch, `python tools/gamedata.py --extract` writes the folder again, and `git diff` shows what the patch changed. `python tests/test_gamedata.py` compares it with Path of Building. The names of the numbers often tell more than the text in the game does. Two things are not in there, because the game does not ship them: the code that plays a fight out, and which mods a unique item has. `uniques.txt` comes from Path of Building.

`python tools/check_game.py --ask "necrotic poison"` also says who reads each number: Path of Building, this tool, or nobody.

**Testing one rule.** Press "Optimize" first, so that what you wear is saved. Then fight the same boss twice while you record, and leave one skill out the second time. Press nothing else, except a War Banner if you have one: the math counts it, so place it in both fights as soon as it is full. `--pressed`, once for each fight, puts the math for those presses next to what the game showed:

```
python tools/damage.py recording.mp4 --pressed "Viper Strike, Viper's Bite" --pressed "Shrapnel Trap x2, Viper Strike, Viper's Bite"
```

The game shows a damage number above the right end of a boss's life bar, yellow after a critical hit. This finds the boss fights in a recording, reads that number 30 times a second and lists the damage a second, the share of burns and poison and the biggest hits, next to what the plan from that day says. It also reads the icons below the life bar five times a second: how many Poisons, Necrotic Poisons, Impales and Festering Wounds the boss has, and how Withered it is. From that it works out what one Poison does in a second. That tests one rule at a time, while the damage of a whole fight only says that something is off. `--out hits.json` writes every single hit and every count. It needs ffmpeg, and it has been tried on recordings of 1920 by 1080 and 3840 by 2160. It cannot tell which skill a hit came from. `python tests/test_damage.py` checks it.

## Overlay for playing

Press "Open the overlay" after you have a plan. A small panel stays on top of the game. The game must run in windowed or borderless mode. If it was open the last time, it opens by itself when you start the app. After an update your last plan is worked out again in the background, since the math may have changed, and the old one stays on screen until that is done.

- **Combo**: what to press on a boss and on packs, in order, each with its key. Green is a gem you still need. "Change" opens the skills to build around and your free passive points.
- **Optimize** is always at the top. What to refund and take shows up in about half a minute on a fast PC, and the rest follows while you play. The first plan of a character takes longer. "Your list is final" at the top means that only extras are missing. After that the app keeps looking in the background for something better, and says so in green when it finds it. It uses the character from when you made the plan, unless you connected your account, see below.
- **Auto**, next to it, shows up once your account is connected. When you enter a town or your hideout, it imports your character, at most once in 5 minutes. If your level, gear, gems or passives changed, it makes a new plan in the background, at low priority, and your old plan stays on screen until that is done. Click it to turn it off.
- **Tree**: the next respec step on a map with the pictures of the game. All refunds come first, then the attribute passives to change, then everything to take. The plan is made so that this works: a tree that only holds together after you take something new counts as much worse. Red is the passive to refund, green the one to take, gold the one to change and what you have, and the corner shows where that is on your whole tree. Drag the map to look around, and zoom with the mouse wheel or + and −. Point at any passive to read it. Click it to see how many points it takes from where you are, or how many you would give back, and what that does to your damage and life, worked out like everything else here. An attribute passive on the way counts as nothing in that. "Bigger" doubles the map, and "Center" goes back to the step. The buttons, the map and the window keep their place from step to step. The white ring is the big passive next to it, and "Copy name" copies its name for the search box of the passive tree, because many small ones share a name. "2 of 11" opens the list of all steps. After the respec come the points of your next levels. Each line of the passive has the number behind it for your character, like Life 683 to 717. "Not counted" means the math cannot read that line. At the bottom are your next ascendancy points.
- **Gems** and **Gear**: what to cut, move, buy and look for. "Upgrade what you have" says what one more support socket or 20% quality would bring, on which gem or weapon, with currency that drops at your level. Under "Runes" are also the named runes, idols and soul cores that do the most for you, which you can buy on the Currency Exchange. The full plan has a list of every stat that gear can have at your level, with what its best roll gives you, and every rune the same way. Stats that are in no score, like increased Rarity, Stun Threshold, flasks and charms, have a list of their own that compares each with something you know: 10% Rarity is up to 10% more rare loot, which clearing 10% faster gives you too, and 1 Stun Threshold is like 1 life, but only against Stuns. The game does not say how fast more Rarity wears off, so that number is the most it can be. Under "Jewel" it says which colour and which two lines to look for, and where the nearest empty socket is. It is only advice: the plan for the tree does not spend points on a way to a socket. Gear also says when another kind of weapon would be better with the same lines as yours, and it has two buttons that copy a search text for vendors, one for weapons and one for armour and jewellery. Press Ctrl+V in the vendor's search box, and everything with a good roll of a line you want lights up. Where the build is going is in the full plan, linked at the bottom of Combo.
- **Quests**: the campaign rewards you keep for good that you do not have yet, with the area, what to kill or do, and what each one gives your character. Where you have to pick one, like the Venom Draughts, it says which and why. What you missed in earlier acts is there too. When you enter an area that has one, a gold line says so on every tab. Click one you already have and it goes away.
- A click on a skill opens its page on the [PoE2 wiki](https://www.poe2wiki.net). "Buy" opens the search on the official trade site, for things your level can use.
- Hover an item in the game and press Ctrl+C. It says if you should put the item on or keep yours, and why. Below that is what changes: damage, life against many small hits and against big ones, and what you would lose, like a charm slot. What no score has stands under "Not in the score", like Rarity or flask charges, and a line that the math cannot read is named. Of two items that are as strong, the one with more Rarity wins. Both items are judged with the press order that is best for them. If you have to change an attribute passive before you can wear it, it says so.
- "I put it on" compares new items with that one until you close the overlay.
- Drag a side or a corner to make it any size. The map grows along, and what does not fit scrolls. It opens at that size the next time. A double click on a side brings the normal size back.
- "Hide" leaves only the title bar. An item you check still shows up there.
- To record it in OBS, add a Window Capture, pick "PoE2 Respec overlay" and set the match to "Window title must match". Capturing only the game window leaves it out.

It sends nothing to the game. It reads three things from the game's log file, `logs/Client.txt`: the area you enter, your level, and passive points from quests. That keeps your free points right while you play. Nothing from it leaves your PC. It looks at the clipboard once after you copy something, only while Path of Exile 2 is the front window. It knows the gear from when you made the plan, so make a new plan after big changes.

## Connect your account

With this, every press on "Optimize" or "Update my plan" first gets your character from pathofexile.com. You log in once in your browser. The site ends such a login after 7 days, then it asks again.

Grinding Gear Games wants every program to have its own client id for this, and this project does not have one yet. So it is off in the download. If you have an id, put it in `client.txt` in `%LOCALAPPDATA%\PoE2Respec`. Its return address must be `http://localhost` on port 49082, 49083 or 49084.

The login can only read characters. It is stored on your PC, locked to your Windows account, and is only ever sent to pathofexile.com.

## Command line

    python respec/optimize.py https://pobb.in/XXXX --out mybuild

Input can be a pobb.in or poe.ninja/poe2/pob link, a Path of Building code, or a Path of Building `.xml` file.

| Option | Meaning | Default |
|---|---|---|
| `--points N` | unspent points | 0 |
| `--refund N` | most points to refund | no limit |
| `--weight 0..1` | 0 = all life, 1 = all damage | 0.8 |
| `--skill "Name"` | skill to optimize | the one selected in the build |
| `--combo "A, B x4"` | what you press on a boss, see Combos | off |
| `--clear "A, B"` | what you press on packs, see Packs while you walk | off |
| `--auto` | works out what to press, on a boss and on packs, and plans the tree for that | off, on in the app |
| `--want "A, B"` | with `--auto`: skills the combos must use | none |
| `--gem N` | with `--auto`: level of your best uncut skill gem | any your level allows |
| `--fresh` | with a character file: gets that character from pathofexile.com first, see Connect your account | off |
| `--quest N` | passive points from quests. With this the unspent points follow from your level | not used |
| `--last FOLDER` | an earlier plan. It is kept unless a new one is more than 1% better, so the tree does not change its mind every level | none |
| `--secs N` | longest time to look for a better tree. It stops earlier when two rounds in a row bring nothing | 40 |
| `--free` | may also refund nodes the calculator sees no value in | off |

Output: `plan.html` (picture and steps), `plan.md` (steps and warnings), `plan.svg` (picture), `plan.build` (for the in-game Build Planner), `plan.xml` (opens in Path of Building).

## Other weapons

The plan is for the kind of weapon you wear. To see if another kind would be better, a level 53 Infiltrator got a typical rare weapon of each kind, and the whole search ran again for each: every skill that weapon can use, its supports, the buffs and a new tree with all refunds free.

| Weapon | Boss damage a second | Packs a minute | Best on a boss |
| --- | --- | --- | --- |
| Two daggers | 87,700 | 14.2 | Shrapnel Trap, Viper Strike, Viper's Bite |
| Spear | 37,200 | 12.1 | Traps |
| Quarterstaff | 36,600 | 12.6 | Traps |
| Crossbow | 36,500 | 10.6 | Poison Trap and Plasma Blast |
| One or two hand sword | 35,200 | 11.3 | Traps |
| Bow | 34,400 | 13.0 | Traps |
| Talisman | 34,200 | 11.5 | Traps |
| Two hand mace | 33,500 | 10.9 | Traps |
| One hand mace | 31,400 | 11.2 | Traps |

So the passives of the Shadow make Traps and daggers strong, and no attack of another weapon beat throwing Traps on a boss. On packs Rain of Arrows, Storm Wave, Lightning Spear and Plasma Blast won for their weapons. What is special about those skills, like stages and combo points, is mostly not read, so their real numbers can be higher. It would have to be more than twice as much to catch up with daggers. [Every skill for other weapons](rules/weapons.md) has its own answer. Hammer of the Gods is the strongest single hit of all, but it needs full Glory from Heavy Stunning enemies, which is not in the math.

## What it will not do

- Change your gear, gems, jewels, keystones, ascendancy or weapon set points by itself. It only tells you which gems, buffs, runes and items to look for, and which ascendancy passives add the most.
- Refund a node whose text the calculator cannot read, or that it sees no value in. Those are listed instead.
- Accept a plan that loses more than 3% overall damage or defence, more than 10% mana, recovery, stun or ailment threshold, any movement speed, or a gear requirement.

## Limits

- Results are good plans, not a proven best.
- Scores are only as good as the Configuration tab of the build. It warns when a gain depends on enemy resistance.
- A bonus that needs something the math never switches on counts as nothing: an enemy that is Ignited, Chilled, Marked, Immobilised or on full life, being hit recently, moving, and a rare or unique enemy nearby.
- Some effects are only partly counted. Read "You give up" in `plan.md` before refunding. Bonuses that need full life count for half of the time, which is a guess.
- The `.build` file has not been tested in game yet.
- Weapon set passive points are not planned, only the normal ones.
- The places of quest rewards come from player guides for 1.0, not from the game's files. What they give does come from the game's files.
- The log cannot tell characters apart when you get a quest point. If you play two at the same time, set your free points by hand.

The pictures on the map belong to Grinding Gear Games, so they are not in this repository. `node tools/icons.mjs` (Node 22.15 or newer) unpacks them from your copy of Path of Building. Without them the map shows plain dots.
