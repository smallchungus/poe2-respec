# Search research

600 papers on questions like ours: which passives, gems and gear work best together when looking at all of them is impossible. Each one has a sentence in plain words, and what it could do for this optimizer.

- **[papers.csv](papers.csv)**: all 600. GitHub shows it as a table with a search box on top. Best ones first, then by topic.
- **[ideas.csv](ideas.csv)**: what is in the optimizer now, what was tried and brought nothing, and what comes next, with the numbers of the papers behind it.
- **[index.html](index.html)**: both on one page with search and filters. It needs a web server, so run `python -m http.server` in this folder and open `http://localhost:8000`.

## In short

Better guesses beat more searching. The tree search already finds the best tree its guess can see, so moves that search harder brought nothing. What helped was asking cheap questions first, never letting a calculator wait, and learning which things work in pairs. One guess for everything at once (tree, ascendancy, combo, gems, buffs, weapons and armour) was measured twice: the first test was wrong, because other ascendancy sets were played with the old key presses. With that fixed, judging the parts in turns finds the same best ascendancy set as giving each set a full tree of its own. What comes next is spending the seconds where they bring the most.

No paper has a proof that would work here. A score comes out of a simulated fight, and nothing in the 600 gives a safe upper limit for that.

## How it was read

1,344 papers were collected from arXiv and OpenAlex, and the 600 closest to our questions were kept. For nearly all of them only the abstract was read. Eight were opened: 39, 168, 219, 258, 286, 421, 460 and 579. `worth` says how well an idea fits this optimizer, not how good the paper is. All sentences are our own.
