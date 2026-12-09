"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Reads a batch from /input/<id>.in (the only file in /input) and writes one
answer per maze to /output/<id>.out: the fewest 4-directional steps from 'S'
to 'E', or -1 when 'E' cannot be reached. With no /input file it reads the
same batch from standard input and prints the answers, so the listing's
sample check works too. Deterministic, standard library only, no network.

Method: a bit-parallel breadth-first search over the two checkerboard
colours of the grid. Each colour's open cells are packed into one big
integer (one bit per cell, wall columns padding every row so a shift by one
cell can never wrap around to the next row). A BFS layer is then four
shifts and three ORs on that integer, masked by the cells not yet visited;
the frontier alternates colour every layer, so each layer costs one
expansion on a half-size integer. A straight run along one row is answered
directly from the row. When the frontier stays at most two cells wide for
256 layers in a row, the maze is a long corridor and a plain scalar BFS
over a flat padded grid finishes it faster, so the search restarts that
way. Both searches are exact, so the answer is the true shortest path.
"""

import os
import sys

# '#' -> 0, every other byte -> 1. The translated bytes of a maze are one
# 0/1 byte per cell, wall columns and padding included.
_TAB = bytes(0 if i == 35 else 1 for i in range(256))


def _gather(t):
    """Pack 0/1 bytes into bits: bit k of the result is byte k of t.

    Each byte of t holds one cell, so byte j of the running integer holds
    the window of cells j..j+7 once the low bits have been filled in.
    Shifting right by 7 seven times slides each cell's bit one slot down
    inside the previous byte; after seven rounds every byte holds eight
    consecutive cells, and taking every eighth byte packs them.
    """
    y = int.from_bytes(t, "little")
    for _ in range(7):
        y |= y >> 7
    return int.from_bytes(y.to_bytes(len(t), "little")[0::8], "little")


def _scalar(stream, st, ps, pe):
    """Plain level-by-level BFS on a flat padded byte grid.

    g is the padded stream with a wall row of st bytes on both ends, so
    p-1, p+1, p-st and p+st are always in range. Visited cells are
    overwritten with '#', which is both the wall test and the visited test.
    """
    g = bytearray(b"#" * st) + bytearray(stream) + bytearray(b"#" * st)
    s = ps + st
    e = pe + st
    g[s] = 35
    q = [s]
    head = 0
    d = 0
    while head < len(q):
        d += 1
        end = len(q)
        while head < end:
            p = q[head]
            head += 1
            for nb in (p - 1, p + 1, p - st, p + st):
                if g[nb] != 35:
                    if nb == e:
                        return d
                    g[nb] = 35
                    q.append(nb)
    return -1


def solve_maze(R, C, rows):
    """Shortest S->E distance for one maze, or -1 when unreachable."""
    # One or two wall bytes close every row. The stride is odd either way,
    # so a padded position's parity is the parity of row+column: even
    # positions are the black squares, odd positions the white ones.
    if C & 1:
        sep = b"##"
        st = C + 2
    else:
        sep = b"#"
        st = C + 1
    stream = sep.join(rows) + sep
    stream += b"#" * (-len(stream) % 8)
    t = stream.translate(_TAB)
    open_b = _gather(t[0::2])
    open_w = _gather(t[1::2])
    ps = stream.find(b"S")
    pe = stream.find(b"E")
    sr, sc = divmod(ps, st)
    er, ec = divmod(pe, st)
    # Same row with nothing but open cells between S and E: the straight
    # walk is the Manhattan distance, which no path can beat.
    if sr == er:
        lo = sc if sc < ec else ec
        hi = ec if sc < ec else sc
        if b"#" not in stream[sr * st + lo: sr * st + hi + 1]:
            return hi - lo
    # Packed index of a cell is half its padded position. A black cell's
    # white neighbours sit at the same index, one below, one row up and
    # one row down; a white cell's black neighbours mirror that.
    s1 = (st + 1) >> 1
    s0 = (st - 1) >> 1
    ks = ps >> 1
    ke = pe >> 1
    e_black = pe % 2 == 0
    if ps % 2 == 0:
        fb = 1 << ks
        fw = 0
        rem_b = open_b ^ fb
        rem_w = open_w
        tgt_b = 1 << ke if e_black else 0
        tgt_w = 0 if e_black else 1 << ke
        black = True
    else:
        fw = 1 << ks
        fb = 0
        rem_w = open_w ^ fw
        rem_b = open_b
        tgt_b = 1 << ke if e_black else 0
        tgt_w = 0 if e_black else 1 << ke
        black = False
    d = 0
    narrow = 0
    while True:
        if black:
            if not fb:
                return -1
            d += 1
            nf = ((fb >> s1) | (fb << s0) | (fb >> 1) | fb) & rem_w
            if nf & tgt_w:
                return d
            rem_w ^= nf
            fw = nf
            fb = 0
        else:
            if not fw:
                return -1
            d += 1
            nf = ((fw << s1) | (fw >> s0) | (fw << 1) | fw) & rem_b
            if nf & tgt_b:
                return d
            rem_b ^= nf
            fb = nf
            fw = 0
        black = not black
        # A frontier of at most two cells for 256 layers running means a
        # long corridor: the bit search pays a whole-grid step per cell,
        # while the scalar search pays one visit per cell. Restart it.
        if d % 16 == 0:
            f = fb if black else fw
            if f.bit_count() <= 2:
                narrow += 1
                if narrow >= 16:
                    return _scalar(stream, st, ps, pe)
            else:
                narrow = 0


def _parse(data):
    """Split a batch into mazes: (R, C, rows) per maze."""
    lines = data.split(b"\n")
    n = int(lines[0])
    mazes = []
    i = 1
    for _ in range(n):
        r, c = map(int, lines[i].split())
        i += 1
        mazes.append((r, c, lines[i:i + r]))
        i += r
    return mazes


def _find_case(input_dir):
    """The one .in file in a directory, or None: (path, case id)."""
    try:
        names = os.listdir(input_dir)
    except OSError:
        return None
    for name in sorted(names):
        if name.endswith(".in"):
            return input_dir + "/" + name, name[:-3]
    return None


def main():
    in_path = None
    case_id = None
    out_path = None
    if len(sys.argv) > 1:
        # Local use: python3 main.py <input> [<output>].
        in_path = sys.argv[1]
        if len(sys.argv) > 2:
            out_path = sys.argv[2]
    else:
        # The mounts are /input and /output; the process driver stands in
        # for them with MAKEFUN_INPUT_DIR and MAKEFUN_OUTPUT_DIR.
        found = _find_case(os.environ.get("MAKEFUN_INPUT_DIR") or "/input")
        if found is None:
            found = _find_case("/input")
        if found is not None:
            in_path, case_id = found
    if in_path is not None:
        with open(in_path, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    if not data.strip():
        return 0
    answers = [solve_maze(r, c, rows) for r, c, rows in _parse(data)]
    out = b"\n".join(b"%d" % a for a in answers) + b"\n"
    if out_path is not None:
        with open(out_path, "wb") as fh:
            fh.write(out)
    elif case_id is not None:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        os.makedirs(out_dir, exist_ok=True)
        with open(out_dir + "/" + case_id + ".out", "wb") as fh:
            fh.write(out)
    else:
        sys.stdout.buffer.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
