# Looking up how the game works

Search the game's own data first, before reading `pob/` or decoding game files again:

- `python tools/gamedata.py viper poison` finds every record that has all of these words: skills, supports, passives, ascendancies, items, mods, runes, monsters, rules, constants and stats. Put words that belong together in quotes. `--in passives` searches one file, `--all` prints every record whole.
- `python tools/gamedata.py --extract` writes `gamedata/` again after a game patch. The decoded tables, with every column, are in `out/game/game.json`; `gamedata.load()` opens them.
- `python tools/check_game.py --ask "words"` says which numbers Path of Building or this tool reads, and which nobody does.

A column named `?12` is one that nobody has worked out yet. Do not guess what it means.
Before you say that a line is not in the math, look in `respec/lua/skips.lua`: every line of the tree, the Shadow ascendancies and the coins is either read or listed there with a reason, and `tests/lines.lua` checks that. A bonus that comes and goes during a fight belongs in `respec/lua/moods.lua`, so that the formula (`respec/lua/core.lua`) and the replay (`respec/lua/packs.lua`) share it.

The code that plays a fight out is not in the game's files. Whether two effects work together takes a recording, see `tools/damage.py`.
