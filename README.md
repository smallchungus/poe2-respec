# PoE 2 passive tree optimizer

Give it any Path of Exile 2 build. It finds points worth refunding, where to put them, and a click order that keeps the tree connected at every step. Every score comes from Path of Building's real calculator, run without its window.

## Windows app

1. Download `PoE2-Respec-Setup.exe` from [Releases](https://github.com/smallchungus/poe2-respec/releases) and double-click it. It asks nothing, needs no admin rights, and the app opens by itself.
2. Paste a build link and press "Make a plan". The first plan shows what to refund and take after about a minute. After that, "Update my plan" does it in about 15 to 25 seconds, with items and your next levels at about 45. It then keeps looking in the background for a few minutes, for a better combo with its own tree, and for the best ascendancy.
3. "Open the overlay" shows the plan on top of the game, "Full plan" opens it in your browser, and "Add to Build Planner" saves it where the game looks for it.

The setup puts an icon on your desktop and in the Start menu. Run a newer one any time to update, or the same one to repair: your plans stay. To remove it, use "Installed apps" in the Windows settings.

It only goes online to fetch the link you paste, and to open the wiki and trade pages you click. The app is not signed, so Windows may say "Windows protected your PC" the first time: click "More info" and "Run anyway". If you would rather not run it, use the steps below, which run the same code.

## Combos

The app works out what to press by itself, one combo for bosses and one for packs, and then plans the tree for those:

1. It lists every skill your level, weapons and uncut gems allow, not only the ones you have. Nothing you cannot get yet is shown.
2. Each of those skills gets its best support gems first. A good skill is not passed over for coming without them.
3. Every set of two and three skills gets a quick score, and the best ones are worked out in full. A skill you do not have yet must be worth at least 5%.
4. It plans the tree for the character you are now. Refunding is cheap, so nothing is held back for a later build. A look at the same character at level 80 comes last and is only there to look forward to.
5. It checks the support gems you already use too. One that adds nothing is marked as free to move, and a gem below your level is listed to be raised.
6. It switches your own buffs off and tries every one your Spirit, level and attributes allow, yours included. The best ones are listed, with the level to raise them to. It also names the buff to get with your next 30 Spirit. It tries every common rune that drops at your level and says how many percent each one adds. It plays every set of big passives of every ascendancy of your class: with the points you have, with your next 2, and with all 8. A Greater Body Rune can be used from level 30, for example, but only drops from level 57, so it is not suggested before that. Rare named runes, idols and soul cores are left out. An ascendancy line that the math cannot read is named.
7. It puts all gem changes in order, the best next one first, each counted on top of the ones before it. One that costs more mana than it is worth is left out.
8. It lists the lines and uniques to look for with links to the trade site, and the points of your next levels.

Name the skills you want to play with, like `Shroud, Blade Vortex`, and the combos are built around those. One you are too low for becomes a goal for later. Channelling skills like Blade Vortex, totems and most Glory skills are not in the math yet, so they are never suggested.

Pick "I type it" under Options, or leave out `--auto`, to have your own combos scored as they are.

To use your own, type what you press on a boss, like `Shrapnel Trap, Dagger Stab x4`. It is scored over one whole boss fight of 60 seconds: every charge is ready at the start, then the combo repeats, and all damage is divided by all time. Passives are then picked for the combo and not for one skill.

- Add the time you spend moving, like `Dagger Stab x4, Dodge 2s`. You deal no hits then, but burns keep ticking and cooldowns keep running. If you were waiting for a cooldown anyway, dodging costs nothing. Poison keeps ticking until it runs out.
- Some skills can be used while walking, like Cobra Lash or traps. Type those in place of the dodge, for example `Dagger Stab x4, Cobra Lash x4`.
- Impale counts here. Skills that Impale put them in, other attacks take them out. A stored Impale is 30% of the physical hit before armour, times magnitude. Path of Building does not have this yet, so it is our own estimate. What an attack takes out is added to its hit, so the Poison of that hit grows too.
- Poison is followed stack by stack. Only the strongest ones deal damage, one by default and two with Viper Strike and two weapons. Necrotic Poison has no limit. Viper's Bite turns regular Poison into Necrotic Poison and calls a serpent if enough damage is left in it, so it needs new Poison before every bite. Cobra Lash turns it too, at its own strength, and on packs it copies it to everyone it chains to.
- Burns and freezes get popped. Concussive Trap uses up an Ignite for a fire projectile (one of the three is assumed to hit) and a Freeze for an Icy Blast. The order you type matters: put it after the skill that ignites. A popped burn stops burning, so popping is not always better. An Icy Blast always lands while the buffs that the Freeze started are up (Freezing Mark, Ice Bite, Intimidate), so it gets them in full.
- Stealth counts. Type `Shroud, Dagger Stab x4` and the first stab is an Ambush: 2% more damage per Darkness, lucky with an Engraved Knife, both weapons hit if the skill says so, and a Shade repeats it for half. Traps, Marks and Ethereal Knives keep you hidden, anything else ends it. Knives thrown while hidden leave Spectral Impales, which come out first and explode for 60%. Viper Strike out of Stealth gives your next melee attacks a Virulent Burst. A stab out of Stealth is taken to fail 4 times in 10, because the enemy moved or saw you, which is a guess. So a combo that also works without it wins over one that only looks good on paper. Cooldowns stand still while hidden, but every trap gets one use back.
- Impales taken out of a poisoned enemy explode for 20% of their damage again, for the share of time it is poisoned, and leave a wound that makes Poison stronger. Freezing Trap's Ice Fragments count, one per trap that takes an Impale.
- "Increased Damage if your Hits have Extracted Impale" or "if you've inflicted a Damaging Ailment" count when your combo does that. The bonuses that start with a Freeze (Freezing Mark, Ice Bite, Intimidate) count for the share of time they last.
- Freeze needs 100% buildup, or 70% on a boss with Freezing Mark in the combo. A frozen boss can be popped 3 times, which a recording of a boss fight confirms. Buildup is counted as zero for 14 seconds after a Freeze, which is a guess from player reports.
- Pestilent Volley leaves a gas cloud if the enemy is Poisoned, and a Detonator such as Fire Trap sets it off. On a boss, 4 of the 6 knives are assumed to hit and leave one cloud, which is a guess: the game does not say. The same goes for the knives of Whirling Blades and Ethereal Knives (4 hit a boss, 8 out of Stealth).
- Trap weapons that grant Release Toxins count. When a trap goes off it leaves a gas cloud that poisons, and a Detonator such as Fire Trap blows it up.
- Whispers of the Damned makes your next attacks stronger, one attack per 10 monster power. A boss is worth two.
- Buffs, curses and exposure only count from skills you type, and from ones that are always on, like Heralds.
- Traps are always thrown with a trap weapon, as in the game.
- Cooldown uses count: a skill with 3 uses can be pressed 3 times in a row, then you wait. Traps that may rearm go off again for that chance.
- Mana counts, without a flask. A boss combo has to last a fight of 60 seconds on your mana and what you regenerate or leech, and one that costs more loses damage for the share you cannot pay. On packs you wait until you can pay for the next one. Ambrosia is never suggested, since it empties the mana flask you need.
- Withered counts on bosses and packs when a passive gives your hits a chance for it, up to 10 times. Haunted, from standing Shades, counts on bosses. For Withering Touch, which needs Chaos damage, nothing is added.
- Lethal Venom (Assassin): one regular Poison at a time, and half of those that run out come back as Necrotic Poison for 16 seconds, taken to be as strong as before. Darkness that comes back every second and Darkness that counts for more are in the math too. Stolen Sight (Infiltrator) counts all the time once Shroud is in the combo, because Shroud Blinds a boss from far away. A boss on High Alert cannot be Blinded, so the 8 seconds after an attack out of Stealth do not count.
- Every other line of both Shadow ascendancies counts as well, each choice of a passive with a choice on its own: Reaper's Touch, Killstreak, Bloodstalker, Into the Shadows, Neurotoxin, Critical Weakness, Leylines, the volcano and Conductive Runes with the Runic Ward they cost, Maligaro's Perfection and Izaro's Prototype. The rules for bonuses that come and go are in `respec/lua/moods.lua`, once for both ways of counting. Prospero's Coins and Soul Contracts count when they are in your coin slots, including Shock, Hulking Form and Boosted hits.
- Four guesses matter for the Assassin: something hits you every 5 seconds (Into the Shadows), a Killstreak is 300 at the end of a campaign area and 700 at the end of a map, each pack gives one Reaper's Touch, and you can stand on a Leyline half of the time (Infiltrator). With a Killstreak of 100 the Assassin loses about a quarter of its damage. Each one is marked as a guess in `respec/lua/rules.lua`, so it can be changed in one place.
- Withering Presence and Attrition count on bosses, as if the boss stays close to you for the whole fight.
- Jagged Edge counts: every Impale you take out leaves a shard for 8 seconds. The combo is played once to see how many shards it keeps up, up to the limit of the gem.
- Two Infiltrator passives that Path of Building does not have yet count: Maligaro's Workshop makes every Impale a Spectral one, and the Lord's Labyrinth fires Dart Traps with each trap (one dart is taken to hit).
- Passives that follow what you do count too: damage per Hazard triggered or Poison inflicted lately, bonuses for the first or third trap out of Stealth, longer living and extra Shades, more Impales on one enemy, and wounds. The combo is played once to see how much of each it reaches.
- Life that mana can take over counts only for the mana the combo leaves you, spread over three times that a boss empties your life in a fight. That three is a guess.
- Bonuses against one kind of monster, such as Undead, count for the share of bosses that are of that kind.
- Not counted: pops from other skills, Withering Touch, Conduit, flasks, longer or shorter fuses on traps, and bonuses for low life. `respec/lua/skips.lua` lists every kind of line that is left out, each with its reason. Things that need a group, like chains and Herald explosions, count for packs, see below.

The plan also looks for a stronger combo by itself. It tries the skills in your build in different orders and amounts, and shows the best one with what each skill adds. It never asks you to stand still longer or dodge less than the combo you typed. With nothing typed it allows 4 hits in a row before you must be able to move, so type a combo with your dodge time for honest advice. "Make a plan with this" in the app picks passives for it.

## Packs while you walk

Type what you press on packs in the second box, like `Fire Trap, Cobra Lash`. Passives are then picked for the boss combo and for packs, half and half, and neither may get more than 3% worse. The score is packs per minute, walking included.

It is played press by press: 6, 10 or 16 monsters of your level, tight or spread out, 15 metres to the next pack. You press the combo once, then repeat its last skill without a cooldown until they are dead. Skills that let you walk keep you moving. Area, chains, burns, poison, freezes, Herald of Ice, Shroud's dash and charges all count, and the plan shows one fight as a list. It also suggests a faster combo made only of skills you can use while walking.

The monsters stand still, and curses and exposure you press are left out. Use the number to compare combos, not as a promise. The presses stay the same when a passive makes you faster, so a few percent up or down on packs means little.

## How the tree is found

One real score of a tree takes Path of Building about 20 milliseconds, so trying many thousands of trees that way would take minutes. Instead, several calculators first work out together what each passive within 10 steps changes, seen from the best tree so far. Those changes are added up for thousands of trees, which is quick, and only the best of them get a real score. The winner is where the next round starts, until two rounds in a row bring nothing. The plan you see always has a real score. The search also takes pieces out of the middle of the tree and joins the rest up another way, and of two paths that are as short it prefers the one with the better passives on it.

Nobody can walk every possible tree, just as no chess program walks every game: there are far too many. Two things keep the search honest. A test walks every tree of up to 7 passives from the start one by one, 735 of them, and none may beat what the search finds. And because the combo is worked out for your old tree, and could keep a much better tree away, the plan is checked once more at the end: a tree that may cost one combo a lot, the best combo on that tree, and then a proper tree for that combo. Combos of other skills that come close get their own support gems and their own tree as well. The better plan of all of these is the one you see.

## How the math is checked

There are many ways skills work together, so nothing here relies on one person remembering them all.

- **One rulebook.** `respec/lua/rules.lua` holds every number about how skills work together. Most are read from the game's own text, and the program stops with a message if a patch changes that text. The few that are typed in by hand say so, and only a recording can prove those.
- **Two ways to the same answer.** `respec/lua/core.lua` scores a boss combo with a formula. `respec/lua/packs.lua` plays the same fight press by press with real dice. If they differ by more than 10%, the plan says so. `tests/combos.lua` compares them on random combos, and that is how most mistakes were found.
- **A list of what is missing.** `respec/lua/audit.lua` takes every line of your passives and gear, and every support gem, off once. If no number moves, the line goes on the "Not in the math" list in your plan. So does every gem effect that nobody reads.
- **No line without a reason.** `tests/lines.lua` goes through every line of the tree, both Shadow ascendancies and all coins. Each one has to be read, or be in `respec/lua/skips.lua` with a reason, so a new line after a patch cannot go unnoticed.
- **Every passive of the tree.** `tests/tree.lua` puts each of the about 2,460 different passive lines on the build, one at a time. None may break the score, and more damage or attack speed may never lower the damage.

After a change, run `python tests/test_math.py`. It runs all of this side by side, in about two minutes. Give it a build of your own as well, like `python tests/test_math.py myplan/next.xml`. What none of it can find is a rule that was read wrong, because every part shares that reading. For that, compare with the game. There are two ways:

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

The game shows a damage number above the right end of a boss's life bar, yellow after a critical hit. This finds the boss fights in a recording, reads that number 30 times a second and lists the damage a second, the share of burns and poison and the biggest hits, next to what the plan from that day says. `--out hits.json` writes every single hit. It needs ffmpeg, and it has only been tried on recordings of 1920 by 1080. It cannot tell which skill a hit came from. `python tests/test_damage.py` checks it.

## Overlay for playing

Press "Open the overlay" after you have a plan. A small panel stays on top of the game. The game must run in windowed or borderless mode.

- **Combo**: what to press on a boss and on packs, in order, each with its key. Green is a gem you still need. "Change" opens the skills to build around, the level of your best uncut skill gem and your free passive points.
- **Optimize** is always at the top. What to refund and take shows up in about 15 to 25 seconds after the first time, and the rest follows while you play. When something changed since the last plan, like your level or a ring, it first plans for the same combo and then checks whether another one is better. It uses the character from when you made the plan, unless you connected your account, see below.
- **Auto**, next to it, shows up once your account is connected. When you enter a town or your hideout, it imports your character, at most once in 5 minutes. If your level, gear, gems or passives changed, it makes a new plan in the background, at low priority, and your old plan stays on screen until that is done. Click it to turn it off.
- **Tree**: the next respec step on a map with the pictures of the game. Red is the passive to refund, green the one to take, gold is what you have, and the corner shows where that is on your whole tree. A click makes the map bigger. The white ring is the big passive next to it, and "Copy name" copies its name for the search box of the passive tree, because many small ones share a name. "2 of 11" opens the list of all steps. After the respec come the points of your next levels. Each line of the passive has the number behind it for your character, like Life 683 to 717. "Not counted" means the math cannot read that line. At the bottom are your next ascendancy points.
- **Gems** and **Gear**: what to cut, move, buy and look for. Gear also says when another kind of weapon would be better with the same lines as yours, and it has two buttons that copy a search text for vendors, one for weapons and one for armour and jewellery. Press Ctrl+V in the vendor's search box, and everything with a good roll of a line you want lights up. Where the build is going is in the full plan, linked at the bottom of Combo.
- **Quests**: the campaign rewards you keep for good that you do not have yet, with the area, what to kill or do, and what each one gives your character. Where you have to pick one, like the Venom Draughts, it says which and why. What you missed in earlier acts is there too. When you enter an area that has one, a gold line says so on every tab. Click one you already have and it goes away.
- A click on a skill opens its page on the [PoE2 wiki](https://www.poe2wiki.net). "Buy" opens the search on the official trade site, for things your level can use.
- Hover an item in the game and press Ctrl+C. It says if the item is better than what you wear, for damage, life and biggest hit, and what you would lose.
- "I put it on" compares new items with that one until you close the overlay.
- "Hide" leaves only the title bar. An item you check still shows up there.
- To record it in OBS, add a Window Capture, pick "PoE2 Respec overlay" and set the match to "Window title must match". Capturing only the game window leaves it out.

It sends nothing to the game. It reads three things from the game's log file, `logs/Client.txt`: the area you enter, your level, and passive points from quests. That keeps your free points right while you play. Nothing from it leaves your PC. It looks at the clipboard once after you copy something, only while Path of Exile 2 is the front window. It knows the gear from when you made the plan, so make a new plan after big changes.

## Connect your account

With this, every press on "Optimize" or "Update my plan" first gets your character from pathofexile.com. You log in once in your browser. The site ends such a login after 7 days, then it asks again.

Grinding Gear Games wants every program to have its own client id for this, and this project does not have one yet. So it is off in the download. If you have an id, put it in `client.txt` in `%LOCALAPPDATA%\PoE2Respec`. Its return address must be `http://localhost` on port 49082, 49083 or 49084.

The login can only read characters. It is stored on your PC, locked to your Windows account, and is only ever sent to pathofexile.com.

## Setup without the app

Needs Windows, Git and Python 3.9 or newer. No Python packages. Run in this folder:

    git clone --depth 1 --branch v0.28.0 https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2 pob

That is the version this was tested with. `python respec/app.py` opens the window, `python tools/build_app.py` builds the app and its setup, and `python tests/test_setup.py dist` tries that setup on copies. For a release add `--no-pictures`, because the pictures of the tree belong to Grinding Gear Games.

## Use

    python respec/optimize.py https://pobb.in/XXXX --out mybuild

Input can be a pobb.in or poe.ninja/poe2/pob link, a Path of Building code, or a Path of Building `.xml` file.

| Option | Meaning | Default |
|---|---|---|
| `--points N` | unspent points | 0 |
| `--refund N` | most points to refund | no limit |
| `--weight 0..1` | 0 = all defence, 1 = all damage | 0.5 |
| `--skill "Name"` | skill to optimize | the one selected in the build |
| `--combo "A, B x4"` | what you press on a boss, see Combos | off |
| `--clear "A, B"` | what you press on packs, see Packs while you walk | off |
| `--auto` | works out what to press, on a boss and on packs, and plans the tree for that | off, on in the app |
| `--want "A, B"` | with `--auto`: skills the combos must use | none |
| `--gem N` | with `--auto`: level of your best uncut skill gem | any your level allows |
| `--fresh` | with a character file: gets that character from pathofexile.com first, see Connect your account | off |
| `--quest N` | passive points from quests. With this the unspent points follow from your level | not used |
| `--last FOLDER` | an earlier plan. It is kept unless a new one is more than 1% better, so the tree does not change its mind every level | none |
| `--secs N` | longest time to look for a better tree. It stops earlier when two rounds in a row bring nothing | 8 |
| `--free` | may also refund nodes the calculator sees no value in | off |

Output: `plan.html` (picture and steps), `plan.md` (steps and warnings), `plan.svg` (picture), `plan.build` (for the in-game Build Planner), `plan.xml` (opens in Path of Building).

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

Check: `python tests/test_optimize.py`, `python tests/test_math.py`, `python tests/test_damage.py`, `python respec/paint.py`, and `python tests/test_overlay.py PLANFOLDER` and `python tests/test_app.py PLANFOLDER` with the folder of a finished plan. Those two click every button there is; `--press` makes real plans as well.

## What is where

- `respec/`: the app. `app.py` is the window, `overlay.py` the overlay with `paint.py` for its pictures, `look.py` holds the colours and buttons of both, `optimize.py` makes a plan with `ask.py` (questions for the calculator), `search.py` (the best tree), `trees.py` (order, map), `advice.py` (gems, gear, shopping) and `report.py` (the page). `calc.py` starts the calculators.
- `respec/lua/`: the math, which runs inside Path of Building. `rules.lua` is the rulebook, `core.lua` the formulas, `opt.lua` the search for a tree.
- `tests/`: everything that checks the math, the plan and the buttons.
- `tools/`: building the app, reading the game's files, and reading damage numbers from a recording.
- `gamedata/`: a searchable copy of the game's numbers and rule texts.

## Credits

The files in `gamedata/` are the property of Grinding Gear Games, read out of the game with [SnosMe's decoder](https://github.com/SnosMe/poe-dat-viewer) (MIT). This project is not affiliated with them.

All calculations and tree data come from [Path of Building Community](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) (MIT). The app includes the parts of it that do the calculations, and a copy of Python (PSF license). `tools/check_game.py` reads the game's files with [pathofexile-dat](https://github.com/SnosMe/poe-dat-viewer) (MIT), which it installs for itself.

This product isn't affiliated with or endorsed by Grinding Gear Games in any way.
