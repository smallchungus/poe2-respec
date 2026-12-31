# PoE2 Respec

**Paste your Path of Exile 2 build. See which passives to refund, which ones to take, and what to press.**

[**Download for Windows**](https://github.com/smallchungus/poe2-respec/releases/latest/download/PoE2-Respec-Setup.exe) · [How it works](docs/how-it-works.md) · [Rule list](docs/rules.md) · [Contribute](CONTRIBUTING.md) · Free, MIT license

![The overlay: the combo to press, the next passive to take on a map of the tree, and the gear to look for](docs/pictures/overlay.png)

A real one, from a level 38 Infiltrator: refund 5 passives, take 6 others, and get **19% more damage without losing life**.

## What it does

- **Fixes your tree.** It finds the points worth refunding and where to put them, one click at a time. Your tree stays connected at every step.
- **Finds your combo.** One for bosses and one for packs, made from every skill your level and weapons allow.
- **Ranks your upgrades.** The next gem to raise, support to move, item to buy and rune to use, each with what it gives *your* character.
- **Checks drops.** Hover an item in the game, press Ctrl+C, and see if it beats what you wear.
- **Lists what you missed.** Campaign rewards you keep for good, like passive points, with where to get them.

Scores come from [Path of Building](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2)'s own calculator, which runs inside the app. The math for combos is added on top, and [checked in several ways](docs/how-it-works.md#how-the-math-is-checked).

## Start in three steps

**1. Install it.** [Download the setup](https://github.com/smallchungus/poe2-respec/releases/latest/download/PoE2-Respec-Setup.exe) and double-click it. It needs no admin rights, and the app opens by itself.

> The app is not signed, so Windows may say "Windows protected your PC". Click "More info", then "Run anyway". Rather not? [Run the code yourself](#run-it-from-the-code), it is the same.

**2. Paste your build** and press "Make a plan". Links from pobb.in and poe.ninja work, and so do Path of Building codes. The first plan takes a minute or two.

<img src="docs/pictures/start.png" width="422" alt="The app with a build link pasted in, and the Make a plan button">

**3. Open the overlay** and follow it in the game, which has to run in windowed or borderless mode. "Next" shows the next passive to click.

<img align="top" src="docs/pictures/app.png" width="422" alt="A finished plan: 19% more damage, 6 passives to take and 5 to refund"> <img align="top" src="docs/pictures/tree.png" width="404" alt="One step in the overlay: the passive to take, what it adds, and where it is on the tree">

Changed something? "Update my plan" shows the new list in about half a minute on a fast PC, and in about two minutes on a small one. "Add to Build Planner" saves the plan where the game's own Build Planner looks for it.

## More pictures

| Gems to raise and move | Is this ring better? | Rewards you missed |
|---|---|---|
| ![The Gems tab: what to do next, each with its gain](docs/pictures/gems.png) | ![An item check: damage, life and biggest hit, compared with the ring you wear](docs/pictures/item.png) | ![The Quests tab: missed campaign rewards, with the area and what to do](docs/pictures/quests.png) |

The full plan opens in your browser, with every step numbered:

![The full plan: green passives to take, red ones to refund, gold ones to keep](docs/pictures/plan.png)

## Questions

**Does it touch the game?** No. It sends nothing to the game. It reads the area, your level and your quest points from the game's log file. When you copy something in the game, it looks at the clipboard once.

**Does it send my data anywhere?** No. It goes online to fetch the build you paste, and to open the wiki and trade pages you click.

**Which classes work?** You can paste any build. The math for combos knows the Shadow and its two ascendancies best. Totems and most Glory skills are not in it yet, so they are never suggested. [The full list](docs/rules.md#missing-the-full-list) says what else is missing.

**Is the plan the best one possible?** It is a good one, not a proven best. A few effects are guesses, and the plan lists what it could not count. See the [limits](docs/how-it-works.md#limits).

**How do I update, repair or remove it?** Run a newer setup to update, or the same one to repair. Your plans stay. Remove it under "Installed apps" in the Windows settings.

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

All options are in [Command line](docs/how-it-works.md#command-line).

## Help make it better

- **A number looks wrong?** [Open an issue](https://github.com/smallchungus/poe2-respec/issues/new) with your build link, what the app says and what the game says. That is the most useful thing you can send, and you don't need to code.
- **Want to code?** [CONTRIBUTING.md](CONTRIBUTING.md) has the setup, where everything is, and which test to run.
- **Like it?** A star helps other players find it.

## Credits

Not affiliated with Grinding Gear Games. The files in `gamedata/` are their property, read out of the game with [SnosMe's decoder](https://github.com/SnosMe/poe-dat-viewer) (MIT). The calculator is [Path of Building](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2).
