# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/IqbalRebel21/musecloe-futoshiki-20261217/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/IqbalRebel21/musecloe-futoshiki-20261217/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast exact solver for batches of Futoshiki puzzles (N = 4..8, up to 32
puzzles per file), written for the make.fun bounty above. `main.py` reads
the batch from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes the
solved grids to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`); with no
input directory it falls back to stdin/stdout for local checks.

## How it works

- Each cell's candidates are a bitmask domain.
- Queue-driven propagation: a singleton cell removes its value from all
  row/column peers, and every inequality `a < b` trims `a` below `b`'s
  largest remaining value and `b` above `a`'s smallest, so bounds travel
  through empty cells along inequality chains instead of waiting for a
  neighbour to be filled.
- When the queue drains, hidden singles (a value that fits in only one
  cell of a row/column) are applied and propagation resumes.
- Branching picks the first open cell with the fewest candidates (MRV)
  and tries its values least-constraining first.

## Local check

```sh
python3 -P -s main.py < sample.txt
```

with the brief's sample this prints

```text
1 2 3 4
3 4 1 2
4 3 2 1
2 1 4 3
```

## License

MIT — see [LICENSE](LICENSE).
