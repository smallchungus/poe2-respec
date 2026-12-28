# PoE 2 passive tree optimizer

Give it any Path of Exile 2 build. It finds points worth refunding, where to put them, and a click order that keeps the tree connected at every step. Every score comes from Path of Building's real calculator, run without its window.

## Setup

Needs Windows, Git and Python 3.9 or newer. No Python packages. Run in this folder:

    git clone --filter=blob:none https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2 pob
    git -C pob checkout 4ca8cb203a5220c38c9be970bf7124c62391b790

That is the version this was tested with.

## Use

    python optimize.py https://pobb.in/XXXX --out mybuild

Input can be a pobb.in or poe.ninja/poe2/pob link, a Path of Building code, or a Path of Building `.xml` file.

| Option | Meaning | Default |
|---|---|---|
| `--points N` | unspent points | 0 |
| `--refund N` | most points to refund | 10 |
| `--weight 0..1` | 0 = all defence, 1 = all damage | 0.5 |
| `--skill "Name"` | skill to optimize | the one selected in the build |
| `--secs N`, `--seeds N` | search time and number of searches | 5, half your CPU threads (2 to 6) |
| `--free` | may also refund nodes the calculator sees no value in | off |

Output: `plan.md` (steps and warnings), `plan.svg` (picture), `plan.build` (for the in-game Build Planner), `plan.xml` (opens in Path of Building).

## What it will not do

- Change gear, gems, jewels, keystones, ascendancy or weapon set points.
- Refund a node whose text the calculator cannot read, or that it sees no value in. Those are listed instead.
- Accept a plan that loses more than 3% overall damage or defence, more than 10% mana, recovery, stun or ailment threshold, any movement speed, or a gear requirement.

## Limits

- Results are good plans, not a proven best. Longer searches can find better ones.
- Scores are only as good as the Configuration tab of the build. It warns when a gain depends on enemy resistance.
- Some effects are only partly counted. Read "You give up" in `plan.md` before refunding.
- The `.build` file has not been tested in game yet.

Check: `python test_optimize.py`

## Credits

All calculations and tree data come from [Path of Building Community](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) (MIT), which you download separately.

This product isn't affiliated with or endorsed by Grinding Gear Games in any way.
