# 64-Maze Blitz: Fastest Python Solver Wins

[![Bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Hasanrdp/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Hasanrdp/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast, exact shortest-path solver for batches of grid mazes, written
in pure Python 3.13 with the standard library only. For each maze it
prints the fewest 4-directional steps from `S` to `E`, or `-1` when
`E` cannot be reached. The entry is built for speed: the fastest
qualifying solvers share the $2 pot, so every cell of work counts.


## How to run

Grading reads the batch from `/input/<id>.in` and expects the answers
in `/output/<id>.out`:

```sh
python3 main.py
```

For the free sample, pipe the batch through standard input instead:

```sh
python3 main.py < sample.txt
```

Sample input (2 mazes) prints:

```text
8
-1
```

## Method

Breadth-first search, layer by layer, over a flat grid padded with
walls. The padding makes every neighbour index valid, so the inner
loop needs no bounds checks; visited cells are marked in the grid
itself, so no distance array is kept and the layer number is the
answer. Input is read as bytes and parsed in one pass. The program is
deterministic: the same input always gives the same output.
