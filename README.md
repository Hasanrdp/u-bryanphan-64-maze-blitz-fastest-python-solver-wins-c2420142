[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Hasanrdp/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Hasanrdp/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz: Fastest Python Solver

An exact shortest-path solver for [make.fun's 64-Maze Blitz bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142). One program, `main.py`, reads a batch of up to 64 grid mazes and writes the fewest 4-directional steps from `S` to `E` for each, or `-1` when `E` cannot be reached. Deterministic, standard library only, no network.

## How it solves

- **Bit-parallel BFS over the checkerboard.** Each colour's open cells are packed into one big integer, one bit per cell, with a wall column padding every row so a shift by one cell can never wrap around to the next row. A BFS layer is then four shifts and three ORs on that integer, masked by the cells not yet visited. The frontier alternates colour every layer, so each layer costs one expansion on a half-size integer.
- **Straight-row fast path.** When `S` and `E` share a row with nothing but open cells between them, the answer is the distance along the row, which no path can beat.
- **Corridor restart.** When the frontier stays at most two cells wide for 256 layers running, the maze is a long corridor: the bit search pays a whole-grid step per cell, while a plain scalar BFS over a flat padded grid pays one visit per cell, so the search restarts that way. Both searches are exact.

## Run it

Python 3.13, no dependencies:

```
python3 main.py
```

It reads the batch from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes one answer per line to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`). With no input directory it reads the same batch from standard input and prints the answers, so the listing's sample check works too:

```
python3 main.py < sample.txt
```

## Local grade

Kit `grade-local`, process driver: **100 of 100 points, 3 of 3 cases pass** (ex1-brief 34/34, ex2-edges 33/33, p1-practice 33/33), reproduced byte for byte. On this machine the practice test (40 mazes, ~212,000 cells) solves in about 6 ms plus interpreter start-up, well inside the 0.75 s cap per case.

## Layout

- `main.py` — the solver.
- `LICENSE` — MIT.
- `.makefun/owner.json` — the payout wallet.
