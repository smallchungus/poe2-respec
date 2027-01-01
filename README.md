<div align="center">

<img src="docs/pictures/icon.png" width="88" alt="">

# PoE2 Respec

**Stop guessing what to respec.**<br>
Paste your Path of Exile 2 build. See what to refund, what to take, what to press and what to buy.

[![Download for Windows](https://img.shields.io/github/v/release/smallchungus/poe2-respec?style=for-the-badge&label=Download%20for%20Windows&labelColor=242936&color=b8892b)](https://github.com/smallchungus/poe2-respec/releases/latest/download/PoE2-Respec-Setup.exe)

Free and open source · No account · No admin rights · Made for the Shadow: Assassin and Infiltrator

![The app in seven steps: paste a build, see the gain, the combo to press, the passives to click on a map, gems, gear, and an item check](docs/pictures/demo.gif)

</div>

## One real example

A level 49 Infiltrator with one point to spend. Refund 7 passives, take 8:

| | Before | After | |
|---|---|---|---|
| Damage per second on a boss | 22,110 | 27,284 | **+23%** |
| Packs cleared per minute | 8.7 | 10.4 | **+20%** |
| Effective life | 1,489 | 1,445 | −3% |

Gear, gems and combo are the same on both sides, so this is the tree alone. The numbers are the app's own, not measured in the game. If your tree is already good, you gain less, and the app says so.

![The full plan on the passive tree: green passives to take, red ones to refund, gold ones to keep](docs/pictures/plan.png)

## What it does for you

- **Fixes your tree.** Which points are wasted and where they should go, one click at a time. All refunds come first, and your tree stays connected at every step.
- **Finds your combo.** One for bosses and one for packs, from every skill your level and weapons allow.
- **Ranks your upgrades.** The next gem, support, item and rune, each with what it gives *your* character, and a link to the trade site.
- **Checks every drop.** Hover an item, press Ctrl+C, and it says "Put it on" or "Keep yours", and why.
- **Finds what you missed.** Campaign rewards you keep for good, like passive points, with where to get them.

| Follow the map in the game | Is this drop better? |
|---|---|
| ![One step in the overlay: the passive to take, what it adds, and where it is on the tree](docs/pictures/tree.png) | ![An item check: put it on, 11% more damage and 5% more life](docs/pictures/item.png) |

<details>
<summary><b>More pictures:</b> what each stat is worth, and rewards you missed</summary>
<br>

| What is each stat worth on your build? | Rewards you missed |
|---|---|
| ![The Gear tab with stat values: one physical damage is as good as 2.2 lightning damage on this build](docs/pictures/worth.png) | ![The Quests tab: missed campaign rewards, with the area and what to do](docs/pictures/quests.png) |

</details>

## Start in three steps

1. **Install it.** [Download the setup](https://github.com/smallchungus/poe2-respec/releases/latest/download/PoE2-Respec-Setup.exe) and double-click it. The app opens by itself.
2. **Paste your build** and press "Make a plan". Links from pobb.in and poe.ninja work, and so do Path of Building codes. Your first list takes a minute or two.
3. **Open the overlay** and follow it in the game, which has to run in windowed or borderless mode.

> The app is not signed, so Windows may say "Windows protected your PC". Click "More info", then "Run anyway". Rather not? [Run the code yourself](#run-it-from-the-code), it is the same.

Changed something? "Update my plan" takes about half a minute on a fast PC, and about two minutes on a small one.

## Why trust the numbers?

- **They come from the game.** Skill numbers, rule texts and what 229 bosses hit you with are read from the game's own files.
- **Path of Building does the base math.** [Its calculator](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) runs inside the app. The math for combos is added on top, and [checked in several ways](docs/how-it-works.md#how-the-math-is-checked).
- **You can look up every rule.** The [rule list](docs/rules.md) has over 2,000 passive lines and 300 support gems, and says what counts, what is missing and what is a guess.
- **It tells you its limits.** You get a good plan, not a proven best. Damage numbers are for comparing, and most have not been checked against the game yet. [All limits](docs/how-it-works.md#limits)

## Questions

**Does it touch the game?** No. It sends nothing to the game. It reads the area, your level and your quest points from the game's log file. When you copy something in the game, it looks at the clipboard once.

**Does it send my data anywhere?** No. It goes online to fetch the build you paste, and to open the wiki and trade pages you click.

**Does it work for my class?** It is made for the Shadow. You can paste other classes too, but most of their skills are not in the math for combos yet, so don't expect a good plan. Totems and most Glory skills are missing as well. [The full list](docs/rules.md#missing-the-full-list)

**Can I show it on stream?** Yes. In OBS, add a Window Capture and pick "PoE2 Respec overlay".

**How do I update, repair or remove it?** Run a newer setup to update, or the same one to repair. Your plans stay. Remove it under "Installed apps" in the Windows settings.

## Help make it better

- **Like it?** A star helps other players find it.
- **A number looks wrong?** [Open an issue](https://github.com/smallchungus/poe2-respec/issues/new) with your build link, what the app says and what the game says. That is the most useful thing you can send, and you don't need to code.
- **Want to code?** [CONTRIBUTING.md](CONTRIBUTING.md) has the setup, where everything is, and which test to run.

## Run it from the code

You need Windows, Git and Python 3.9 or newer. There are no Python packages to install.

```
git clone https://github.com/smallchungus/poe2-respec
cd poe2-respec
git clone --depth 1 --branch v0.28.0 https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2 pob
python respec/app.py
```

Or without a window:

```
python respec/optimize.py https://pobb.in/XXXX --auto --out mybuild
```

All options are in [Command line](docs/how-it-works.md#command-line), and [How it works](docs/how-it-works.md) explains the rest.

## Credits

Not affiliated with Grinding Gear Games. The files in `gamedata/` are their property, read out of the game with [SnosMe's decoder](https://github.com/SnosMe/poe-dat-viewer) (MIT). The calculator is [Path of Building](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2). The app itself is under the [MIT license](LICENSE).
