# Looking up how the game works

Search the game's own data first, before reading `pob/` or decoding game files again:

- `python gamedata.py viper poison` finds every record that has all of these words: skills, supports, passives, ascendancies, items, mods, runes, monsters, rules, constants and stats. Put words that belong together in quotes. `--in passives` searches one file, `--all` prints every record whole.
- `python gamedata.py --extract` writes `gamedata/` again after a game patch. The decoded tables, with every column, are in `out/game/game.json`; `gamedata.load()` opens them.
- `python check_game.py --ask "words"` says which numbers Path of Building or this tool reads, and which nobody does.

A column named `?12` is one that nobody has worked out yet. Do not guess what it means.
The code that plays a fight out is not in the game's files. Whether two effects work together takes a recording, see `damage.py`.
