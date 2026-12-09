"""64-Maze Blitz: fast exact shortest-path solver for batches of grid mazes.

Reads one test batch and writes one answer per maze: the fewest
4-directional steps from 'S' to 'E', or -1 when 'E' cannot be reached.

Grading interface (per the competition rules): the batch is the single
file in /input/<id>.in and the answers go to /output/<id>.out. When no
input file is present (the listing's free-sample check), the program
reads the batch from standard input and prints the answers instead.

Method: breadth-first search, layer by layer, over a flat grid padded
with walls. The padding means every neighbour index is always valid,
so the inner loop needs no bounds checks. Visited cells are marked
directly in the grid, so no separate distance array is needed and the
layer number is the answer. Standard library only, deterministic.
"""

import os
import sys


def shortest(grid, width, start, end):
    """Fewest steps from start to end on the padded flat grid, or -1.

    grid is a bytearray of '#' (35) walls and open cells, with one cell
    of wall padding around the whole maze. start and end are flat
    indexes; width is the padded row length (columns + 2).
    """
    g = grid
    g[start] = 35  # mark the start visited
    frontier = [start]
    steps = 0
    while frontier:
        steps += 1
        nxt = []
        ap = nxt.append
        for p in frontier:
            nb = p - width
            if g[nb] != 35:
                if nb == end:
                    return steps
                g[nb] = 35
                ap(nb)
            nb = p + width
            if g[nb] != 35:
                if nb == end:
                    return steps
                g[nb] = 35
                ap(nb)
            nb = p - 1
            if g[nb] != 35:
                if nb == end:
                    return steps
                g[nb] = 35
                ap(nb)
            nb = p + 1
            if g[nb] != 35:
                if nb == end:
                    return steps
                g[nb] = 35
                ap(nb)
        frontier = nxt
    return -1


def solve_all(data):
    """Solve every maze in one batch. data is the whole input as bytes.

    Format: line 1 is T, the maze count. Each maze starts with a line
    'R C', followed by R lines of exactly C characters ('.', '#', 'S',
    'E'). Returns the answers as a list of strings, in input order.
    """
    lines = data.split(b"\n")
    total = int(lines[0])
    pos = 1
    answers = []
    for _ in range(total):
        r, c = lines[pos].split()
        r = int(r)
        c = int(c)
        pos += 1
        w = c + 2
        grid = bytearray(b"#" * (w * (r + 2)))
        start = -1
        end = -1
        for i in range(r):
            row = lines[pos]
            pos += 1
            base = (i + 1) * w + 1
            grid[base:base + c] = row
            s = row.find(b"S")
            if s >= 0:
                start = base + s
            e = row.find(b"E")
            if e >= 0:
                end = base + e
        answers.append(str(shortest(grid, w, start, end)))
    return answers


def main():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        answers = solve_all(data)
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "wb") as fh:
            fh.write(("\n".join(answers) + "\n").encode())
    else:
        data = sys.stdin.buffer.read()
        answers = solve_all(data)
        sys.stdout.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
