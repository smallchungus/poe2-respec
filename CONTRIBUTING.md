# Contributing

Thanks for helping. Small changes are welcome, and so are bug reports without any code.

## Report a wrong number

[Open an issue](https://github.com/smallchungus/poe2-respec/issues/new) with:

1. your build link,
2. what the app says,
3. what the game says. A screenshot is great. A recording of a boss fight is even better, because the game shows its own damage number on the boss's life bar.

## Set up

You need Windows, Git and Python 3.9 or newer. There are no Python packages to install.

```
git clone https://github.com/smallchungus/poe2-respec
cd poe2-respec
git clone --depth 1 --branch v0.28.0 https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2 pob
python respec/app.py
```

The map shows plain dots. The pictures of the passives belong to Grinding Gear Games, so they are not in this repository. `node tools/icons.mjs` (Node 22.15 or newer) unpacks them from your copy of Path of Building.

## Where things are

| Folder | What is in it |
|---|---|
| `respec/` | The app. `app.py` is the window, `overlay.py` the overlay (`paint.py` draws its pictures), and `look.py` holds the colours and buttons of both. |
| | `optimize.py` makes a plan, with `ask.py` (questions for the calculator), `search.py` (the best tree), `trees.py` (order and map), `advice.py` (gems, gear, shopping) and `report.py` (the page). `calc.py` starts the calculators. |
| `respec/lua/` | The math, which runs inside Path of Building. `rules.lua` is the rulebook, `core.lua` the formulas, `packs.lua` plays fights press by press, and `skips.lua` lists what is left out and why. |
| `gamedata/` | The game's numbers and rule texts, as plain text you can search. |
| `tests/` | The checks for the math, the plan and the buttons. |
| `tools/` | Building the app, reading the game's files, and reading damage numbers from a recording. |

[How it works](docs/how-it-works.md) explains the math and every guess in it. The [rule list](docs/rules.md) shows every skill, support gem and passive with what counts and what does not. `python tools/rules.py` writes it again after a change.

## Good places to start

- Anything without a tick in the [rule list](docs/rules.md).
- A line of the tree that is not counted yet: pick one from `respec/lua/skips.lua`.
- A guess that a recording can prove or fix: search for "guess" in `respec/lua/rules.lua`.
- Anything under [Limits](docs/how-it-works.md#limits).

To look up how the game words or counts something:

```
python tools/gamedata.py viper poison
```

## Test your change

| You changed | Run |
|---|---|
| the math or the search | `python tests/test_math.py` (about two minutes) |
| how a plan is made | `python tests/test_optimize.py` |
| the window | `python tests/test_app.py PLANFOLDER` |
| the overlay | `python tests/test_overlay.py PLANFOLDER`, `python tests/test_map.py PLANFOLDER`, `python respec/paint.py` and `python respec/treemap.py` |
| the damage reader | `python tests/test_damage.py` (needs ffmpeg) |
| `gamedata/` | `python tests/test_gamedata.py` |
| the setup | `python tools/build_app.py`, then `python tests/test_setup.py dist` |

`PLANFOLDER` is the folder of a finished plan of a real character. "Folder" in the app opens the one you made last. Those two tests click every button there is, and with `--press` they make real plans as well.

## Send it

1. Fork the repository and make a branch.
2. Keep it to one change, and say what it does and how you checked it.
3. Open a pull request. The tests run on GitHub, except the two that need your own plan. Once they pass, a maintainer looks at it and merges it.

A new rule needs a source: the game's own text, or a recording. If it is a guess, mark it as one in `rules.lua`.

For a release, build with `python tools/build_app.py --no-pictures`, because the pictures of the tree belong to Grinding Gear Games. If the app looks different now, `python tools/pictures.py PLANFOLDER ITEM.txt` makes the pictures of the README again.
