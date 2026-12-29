# PoE 2 passive tree optimizer

Give it any Path of Exile 2 build. It finds points worth refunding, where to put them, and a click order that keeps the tree connected at every step. Every score comes from Path of Building's real calculator, run without its window.

## Windows app

1. Download `PoE2-Respec-Windows.zip` from [Releases](https://github.com/smallchungus/poe2-respec/releases) and unzip the whole folder.
2. Open `PoE2 Respec.exe`, paste a build link and press "Find a better tree". It takes about half a minute.
3. The picture and steps open in your browser. "Add to in-game Build Planner" saves the plan where the game looks for it.

Nothing to install. It only goes online to fetch the link you paste. The app is not signed, so Windows may show a warning. If you would rather not run it, use the steps below, which run the same code.

## Combos

Type what you press on a boss, like `Shrapnel Trap, Dagger Stab x4`. The whole loop is scored: all damage divided by all time, with cooldowns. Passives are then picked for the combo and not for one skill.

- Add the time you spend moving, like `Dagger Stab x4, Dodge 2s`. You deal no hits then, but burns keep ticking and cooldowns keep running. If you were waiting for a cooldown anyway, dodging costs nothing. Poison is cut by the share of time you dodge.
- Some skills can be used while walking, like Cobra Lash or traps. Type those in place of the dodge, for example `Dagger Stab x4, Cobra Lash x4`.
- Impale counts here. Skills that Impale put them in, other attacks take them out. A stored Impale is 30% of the physical hit before armour, times magnitude. Path of Building does not have this yet, so it is our own estimate.
- Burns and freezes get popped. Concussive Trap uses up an Ignite for a fire projectile (one of the three is assumed to hit) and a Freeze for an Icy Blast. The order you type matters: put it after the skill that ignites. A popped burn stops burning, so popping is not always better.
- Stealth counts. Type `Shroud, Dagger Stab x4` and the first stab is an Ambush: 2% more damage per Darkness, lucky with an Engraved Knife, both weapons hit if the skill says so, and a Shade repeats it for half. Traps and Marks keep you hidden, anything else ends it. Cooldowns stand still while hidden, but every trap gets one use back.
- Impales taken out of a poisoned enemy explode for the same damage again, for the share of time it is poisoned. Freezing Trap's Ice Fragments count, one per trap that takes an Impale.
- "Increased Damage if your Hits have Extracted Impale" or "if you've inflicted a Damaging Ailment" count when your combo does that. The bonuses that start with a Freeze (Freezing Mark, Ice Bite, Intimidate) count for the share of time they last.
- Freeze needs 100% buildup, or 70% on a boss with Freezing Mark in the combo. A frozen boss can be popped 3 times. Buildup is counted as zero for 14 seconds after a Freeze, which is a guess from player reports.
- Buffs, curses and exposure only count from skills you type, and from ones that are always on, like Heralds.
- Traps are always thrown with a trap weapon, as in the game.
- Not counted: pops from other skills, Spectral Impales, Impales from items or passives, the limit on Impales per enemy, Blind, and anything that only helps against groups, like Herald explosions, chains and skills that reset on a kill.

The plan also looks for a stronger combo by itself. It tries the skills in your build in different orders and amounts, and shows the best one with what each skill adds. It never asks you to stand still longer or dodge less than the combo you typed. With nothing typed it assumes you can stand still all the time, so type a combo with your dodge time for honest advice. "Make a plan for this combo" in the app picks passives for it.

## Overlay for playing

Press "Play with overlay" after you have a plan. A small panel stays on top of the game. The game must run in windowed or borderless mode.

- It shows the next respec step. "Copy name" copies the passive's name, so you can paste it into the search box of the passive tree.
- Hover an item in the game and press Ctrl+C. It says if the item is better than what you wear, for damage, life and biggest hit, and what you would lose.
- "I put it on" compares new items with that one until you close the overlay.

It sends nothing to the game. It looks at the clipboard once after you copy something, only while Path of Exile 2 is the front window. It knows the gear from when you made the plan, so make a new plan after big changes.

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
| `--combo "A, B x4"` | score a loop of skills, see Combos | off |
| `--secs N`, `--seeds N` | search time and number of searches | 5, half your CPU threads (2 to 6) |
| `--free` | may also refund nodes the calculator sees no value in | off |

Output: `plan.html` (picture and steps), `plan.md` (steps and warnings), `plan.svg` (picture), `plan.build` (for the in-game Build Planner), `plan.xml` (opens in Path of Building).

## What it will not do

- Change gear, gems, jewels, keystones, ascendancy or weapon set points.
- Refund a node whose text the calculator cannot read, or that it sees no value in. Those are listed instead.
- Accept a plan that loses more than 3% overall damage or defence, more than 10% mana, recovery, stun or ailment threshold, any movement speed, or a gear requirement.

## Limits

- Results are good plans, not a proven best. Longer searches can find better ones.
- Scores are only as good as the Configuration tab of the build. It warns when a gain depends on enemy resistance.
- Some effects are only partly counted. Read "You give up" in `plan.md` before refunding.
- The `.build` file has not been tested in game yet.

Check: `python test_optimize.py`. For the combo rules, set `IN` to the full path of `test_build.xml` and `COMBO` to `Fire Trap, Concussive Trap x2, Dagger Stab x4`, then run `python -I pob.py pob test_combo.lua`. Run it again with `Dagger Stab x4, Dodge 2s` and `Shroud, Fire Trap x2, Dagger Stab x4`.

## Credits

All calculations and tree data come from [Path of Building Community](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) (MIT). The app includes the parts of it that do the calculations, and a copy of Python (PSF license).

This product isn't affiliated with or endorsed by Grinding Gear Games in any way.
