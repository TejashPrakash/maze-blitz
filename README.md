# Maze blitz — fastest Python solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/TejashPrakash/maze-blitz-fastest/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/TejashPrakash/maze-blitz-fastest/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Shortest path (fewest steps, or -1) from `S` to `E` for every maze in a batch.
`main.py` (repo root, Python 3.13 stdlib only) reads the sole `/input/<id>.in`
and writes `/output/<id>.out`, one integer per maze — the make.fun file contract.

## Run

Grader (file contract): place the input at `/input/<id>.in`; the program
writes the answers to `/output/<id>.out`.

Locally (argv fallback when `/input` holds no `.in` file):

```
python main.py input.in output.out
```

## Design

Two engines, chosen per maze, both BFS over the same padded flat grid
(width `C+2`, wall border baked in, so neighbor indices need no bounds checks):

- **Classic layer BFS** — one `bytearray` is both wall map and visited set
  (`1` = wall or seen), two frontier lists swapped per layer, target detected
  by a single `vis[target]` byte check per layer. Best when layers are narrow
  and answers long (serpentine / perfect-maze corridors, ~50% open cells).
- **Bitset BFS** — the whole padded grid is one Python `int`, one bit per
  cell. A layer expands with four shifts, three ORs and two ANDs in C, so it
  wins when layers are wide and answers short (open / dense-random mazes).
  Padding bits are 0 in the open mask, so no edge masks are needed.

Selection: classic BFS always runs the first 16 layers (a pocketed start
dies there for free). Open-heavy mazes (≥60% open cells, counted by one C
scan of the grid bytearray) then restart as bitset; corridor mazes stay
classic, with later sparse checkpoints (every 48 layers) restarting as
bitset if the frontier reaches 24 cells wide. Parsing is `data.split()`
plus per-row `bytes.translate` into the padded grid — no per-cell Python.

## Measured timings (local, best of interleaved reps)

This dev machine (Python 3.14, shared/loaded) — grader runs Python 3.13 on
its own hardware, so compare only within this table:

| case | plain deque BFS | classic only | this solver |
| --- | ---: | ---: | ---: |
| practice (40 mazes, ~212k cells) | 760 ms | 184 ms | **72 ms** |
| open 19×120×120 | 1417 ms | 300 ms | **95 ms** |
| random dense 17×120×120 | 429 ms | 110 ms | **83 ms** |
| serpentine 18 mazes | 558 ms | 171–257 ms | 206–334 ms |
| perfect mazes 19 | 269 ms | 92–133 ms | 133–213 ms |
| pocketed-S 26 | 4 ms | 9 ms | 12 ms |

Cold subprocess on the practice example: ~310–520 ms wall here, of which a
null `python -c pass` startup measured ~214 ms on this loaded machine.
All three kit examples byte-match their references, and 426 randomized
stress cases (open/dense/serpentine/perfect/pocket/2-wide edges) match an
independent deque-BFS checker.
