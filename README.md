# PoE 2 passive tree optimizer

Give it any Path of Exile 2 build. It finds points worth refunding, where to put them, and a click order that keeps the tree connected at every step. Every score comes from Path of Building's real calculator, run without its window.

## Windows app

1. Download `PoE2-Respec-Windows.zip` from [Releases](https://github.com/smallchungus/poe2-respec/releases) and unzip the whole folder.
2. Open `PoE2 Respec.exe`, paste a build link and press "Find a better tree". The first plan takes about four minutes, later ones about a minute and a half.
3. The picture and steps open in your browser. "Add to in-game Build Planner" saves the plan where the game looks for it.

Nothing to install. It only goes online to fetch the link you paste. The app is not signed, so Windows may show a warning. If you would rather not run it, use the steps below, which run the same code.

## Combos

The app works out what to press by itself, one combo for bosses and one for packs, and then plans the tree for those:

1. It lists every skill your level, weapons and uncut gems allow, not only the ones you have. Nothing you cannot get yet is shown.
2. Each of those skills gets its best support gems first. A good skill is not passed over for coming without them.
3. Every set of two and three skills gets a quick score, and the best ones are worked out in full. A skill you do not have yet must be worth at least 5%.
4. It plans the same character at level 80, for a boss kill in about 4 seconds. The passives you take today are only ones that this later tree also has.
5. It checks the support gems you already use too. One that adds nothing is marked as free to move, and a gem below your level is listed to be raised.
6. It switches your own buffs off and tries every one your Spirit, level and attributes allow, yours included. The best ones are listed, with the level to raise them to. It also tries every rune you can use, and every ascendancy passive, and says how many percent each one adds. An ascendancy line that the math cannot read is named.
7. It puts all gem changes in order, the best next one first, each counted on top of the ones before it. One that costs more mana than it is worth is left out.
8. It lists the lines and uniques to look for with links to the trade site, and the points of your next levels.

Name the skills you want to play with, like `Shroud, Blade Vortex`, and the combos are built around those. One you are too low for becomes a goal for later. Channelling skills like Blade Vortex, totems and most Glory skills are not in the math yet, so they are never suggested.

Untick the box, or leave out `--auto`, to have your own combos scored as they are.

To use your own, type what you press on a boss, like `Shrapnel Trap, Dagger Stab x4`. The whole loop is scored: all damage divided by all time, with cooldowns. Passives are then picked for the combo and not for one skill.

- Add the time you spend moving, like `Dagger Stab x4, Dodge 2s`. You deal no hits then, but burns keep ticking and cooldowns keep running. If you were waiting for a cooldown anyway, dodging costs nothing. Poison keeps ticking until it runs out.
- Some skills can be used while walking, like Cobra Lash or traps. Type those in place of the dodge, for example `Dagger Stab x4, Cobra Lash x4`.
- Impale counts here. Skills that Impale put them in, other attacks take them out. A stored Impale is 30% of the physical hit before armour, times magnitude. Path of Building does not have this yet, so it is our own estimate. What an attack takes out is added to its hit, so the Poison of that hit grows too.
- Poison is followed stack by stack. Only the strongest ones deal damage, one by default and two with Viper Strike and two weapons. Necrotic Poison has no limit. Viper's Bite turns regular Poison into Necrotic Poison and calls a serpent if enough damage is left in it. Cobra Lash turns it too, at its own strength, and on packs it copies it to everyone it chains to.
- Burns and freezes get popped. Concussive Trap uses up an Ignite for a fire projectile (one of the three is assumed to hit) and a Freeze for an Icy Blast. The order you type matters: put it after the skill that ignites. A popped burn stops burning, so popping is not always better.
- Stealth counts. Type `Shroud, Dagger Stab x4` and the first stab is an Ambush: 2% more damage per Darkness, lucky with an Engraved Knife, both weapons hit if the skill says so, and a Shade repeats it for half. Traps, Marks and Ethereal Knives keep you hidden, anything else ends it. Knives thrown while hidden leave Spectral Impales, which come out first and explode for 60%. Viper Strike out of Stealth gives your next melee attacks a Virulent Burst. Cooldowns stand still while hidden, but every trap gets one use back.
- Impales taken out of a poisoned enemy explode for 20% of their damage again, for the share of time it is poisoned, and leave a wound that makes Poison stronger. Freezing Trap's Ice Fragments count, one per trap that takes an Impale.
- "Increased Damage if your Hits have Extracted Impale" or "if you've inflicted a Damaging Ailment" count when your combo does that. The bonuses that start with a Freeze (Freezing Mark, Ice Bite, Intimidate) count for the share of time they last.
- Freeze needs 100% buildup, or 70% on a boss with Freezing Mark in the combo. A frozen boss can be popped 3 times. Buildup is counted as zero for 14 seconds after a Freeze, which is a guess from player reports.
- Pestilent Volley leaves a gas cloud if the enemy is Poisoned, and a Detonator such as Fire Trap sets it off. On a boss, 4 of the 6 knives are assumed to hit and leave one cloud, which is a guess: the game does not say. The same goes for the knives of Whirling Blades and Ethereal Knives (4 hit a boss, 8 out of Stealth).
- Whispers of the Damned makes your next attacks stronger, one attack per 10 monster power. A boss is worth two.
- Buffs, curses and exposure only count from skills you type, and from ones that are always on, like Heralds.
- Traps are always thrown with a trap weapon, as in the game.
- Cooldown uses count: a skill with 3 uses can be pressed 3 times in a row, then you wait. Traps that may rearm go off again for that chance.
- Mana counts, without a flask. A boss combo has to last a fight of 60 seconds on your mana and what you regenerate or leech, and one that costs more loses damage for the share you cannot pay. On packs you wait until you can pay for the next one. Ambrosia is never suggested, since it empties the mana flask you need.
- Withering Presence and Attrition count on bosses, as if the boss stays close to you for the whole fight.
- Jagged Edge counts: every Impale you take out leaves a shard for 8 seconds. The combo is played once to see how many shards it keeps up, up to the limit of the gem.
- Two Infiltrator passives that Path of Building does not have yet count: Maligaro's Workshop makes every Impale a Spectral one, and the Lord's Labyrinth fires Dart Traps with each trap (one dart is taken to hit).
- Not counted: pops from other skills, Impales from items, Neurotoxin, and Blind. Things that need a group, like chains and Herald explosions, count for packs, see below.

The plan also looks for a stronger combo by itself. It tries the skills in your build in different orders and amounts, and shows the best one with what each skill adds. It never asks you to stand still longer or dodge less than the combo you typed. With nothing typed it allows 4 hits in a row before you must be able to move, so type a combo with your dodge time for honest advice. "Make a plan with this" in the app picks passives for it.

## Packs while you walk

Type what you press on packs in the second box, like `Fire Trap, Cobra Lash`. Passives are then picked for the boss combo and for packs, half and half, and neither may get more than 3% worse. The score is packs per minute, walking included.

It is played press by press: 6, 10 or 16 monsters of your level, tight or spread out, 15 metres to the next pack. You press the combo once, then repeat its last skill without a cooldown until they are dead. Skills that let you walk keep you moving. Area, chains, burns, poison, freezes, Herald of Ice, Shroud's dash and charges all count, and the plan shows one fight as a list. It also suggests a faster combo made only of skills you can use while walking.

The monsters stand still, and curses and exposure you press are left out. Use the number to compare combos, not as a promise.

## How the math is checked

There are many ways skills work together, so nothing here relies on one person remembering them all.

- **One rulebook.** `rules.lua` holds every number about how skills work together. Most are read from the game's own text, and the program stops with a message if a patch changes that text. The few that are typed in by hand say where they come from.
- **Two ways to the same answer.** `core.lua` scores a boss combo with a formula. `packs.lua` plays the same fight press by press with real dice. If they differ by more than 10%, the plan says so. `check_combos.lua` compares them on random combos, and that is how most mistakes were found.
- **A list of what is missing.** `audit.lua` takes every line of your passives and gear, and every support gem, off once. If no number moves, the line goes on the "Not in the math" list in your plan. So does every gem effect that nobody reads.

After a change, run `python test_math.py`. It runs all of this side by side. What none of it can find is a rule that the game's text gets wrong: for that, compare a number with the game.

## Overlay for playing

Press "Play with overlay" after you have a plan. A small panel stays on top of the game. The game must run in windowed or borderless mode.

- **Combo**: what to press on a boss and on packs, in order. Green is a gem you still need. Below that is a key for each skill, the skills to build around, the level of your best uncut skill gem and your free passive points.
- **Optimize now** is always at the top. New combos show up in about 15 seconds after the first time, and the rest follows while you play. It uses the character from when you made the plan, unless you connected your account, see below.
- **Tree**: the next respec step with a small map. The ring is the exact passive to refund or take, gold is what you have, and the corner shows where that is on your whole tree. Many passives share a name, so it also says which big passive is next to it. "Copy name" copies that name for the search box of the passive tree. After the respec come the points of your next levels. Below the map is the order for your ascendancy points.
- **Gems**, **Gear** and **Later**: what to cut, move, buy and look for, and where the build is going.
- A click on a skill opens its page on the [PoE2 wiki](https://www.poe2wiki.net). "Buy" opens the search on the official trade site, for things your level can use.
- Hover an item in the game and press Ctrl+C. It says if the item is better than what you wear, for damage, life and biggest hit, and what you would lose.
- "I put it on" compares new items with that one until you close the overlay.
- "Hide" leaves only the title bar. An item you check still shows up there.
- To record it in OBS, add a Window Capture, pick "PoE2 Respec overlay" and set the match to "Window title must match". Capturing only the game window leaves it out.

It sends nothing to the game. It looks at the clipboard once after you copy something, only while Path of Exile 2 is the front window. It knows the gear from when you made the plan, so make a new plan after big changes.

## Connect your account

With this, every press on "Optimize now" first gets your character from pathofexile.com. You log in once in your browser. The site ends such a login after 7 days, then it asks again.

Grinding Gear Games wants every program to have its own client id for this, and this project does not have one yet. So it is off in the download. If you have an id, put it in `client.txt` in `%LOCALAPPDATA%\PoE2Respec`. Its return address must be `http://localhost` on port 49082, 49083 or 49084.

The login can only read characters. It is stored on your PC, locked to your Windows account, and is only ever sent to pathofexile.com.

## Setup without the app

Needs Windows, Git and Python 3.9 or newer. No Python packages. Run in this folder:

    git clone --depth 1 --branch v0.28.0 https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2 pob

That is the version this was tested with. `python app.py` opens the window, `python build_app.py` builds the app.

## Use

    python optimize.py https://pobb.in/XXXX --out mybuild

Input can be a pobb.in or poe.ninja/poe2/pob link, a Path of Building code, or a Path of Building `.xml` file.

| Option | Meaning | Default |
|---|---|---|
| `--points N` | unspent points | 0 |
| `--refund N` | most points to refund | 10 |
| `--weight 0..1` | 0 = all defence, 1 = all damage | 0.5 |
| `--skill "Name"` | skill to optimize | the one selected in the build |
| `--combo "A, B x4"` | what you press on a boss, see Combos | off |
| `--clear "A, B"` | what you press on packs, see Packs while you walk | off |
| `--auto` | works out what to press, on a boss and on packs, and plans the tree for that | off, on in the app |
| `--want "A, B"` | with `--auto`: skills the combos must use | none |
| `--gem N` | with `--auto`: level of your best uncut skill gem | any your level allows |
| `--fresh` | with a character file: gets that character from pathofexile.com first, see Connect your account | off |
| `--quest N` | passive points from quests. With this the unspent points follow from your level | not used |
| `--secs N`, `--seeds N` | search time and number of searches | 20, half your CPU threads (2 to 6) |
| `--free` | may also refund nodes the calculator sees no value in | off |

Output: `plan.html` (picture and steps), `plan.md` (steps and warnings), `plan.svg` (picture), `plan.build` (for the in-game Build Planner), `plan.xml` (opens in Path of Building).

## What it will not do

- Change your gear, gems, jewels, keystones, ascendancy or weapon set points by itself. It only tells you which gems, buffs, runes and items to look for, and which ascendancy passives add the most.
- Refund a node whose text the calculator cannot read, or that it sees no value in. Those are listed instead.
- Accept a plan that loses more than 3% overall damage or defence, more than 10% mana, recovery, stun or ailment threshold, any movement speed, or a gear requirement.

## Limits

- Results are good plans, not a proven best. Longer searches can find better ones.
- Scores are only as good as the Configuration tab of the build. It warns when a gain depends on enemy resistance.
- Some effects are only partly counted. Read "You give up" in `plan.md` before refunding.
- The `.build` file has not been tested in game yet.

Check: `python test_optimize.py`, `python test_math.py`, and `python test_overlay.py PLANFOLDER` with the folder of a finished plan.

## Credits

All calculations and tree data come from [Path of Building Community](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) (MIT). The app includes the parts of it that do the calculations, and a copy of Python (PSF license).

This product isn't affiliated with or endorsed by Grinding Gear Games in any way.
