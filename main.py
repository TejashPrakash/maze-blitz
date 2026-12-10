import os
import sys

# '#' -> 1 (blocked), everything else -> 0 (open)
TR = bytes(1 if i == 35 else 0 for i in range(256))
# '#' -> '0', everything else -> '1' (ASCII bits for int(..., 2))
TRB = bytes(48 if i == 35 else 49 for i in range(256))


def bit_solve(rows, R, C, W, start, target):
    # One bit per padded cell; bit i is cell i (padding bits are 0 in openmask,
    # so shifts into the padding are masked out and no edge masks are needed).
    openmask = 0
    for r, row in enumerate(rows):
        padded = b"0" + row.translate(TRB) + b"0"
        openmask |= int(padded[::-1], 2) << ((r + 1) * W)
    frontier = 1 << start
    targetbit = 1 << target
    seen = frontier
    d = 0
    while frontier:
        if frontier & targetbit:
            return d
        frontier = (((frontier << 1) | (frontier >> 1) |
                     (frontier << W) | (frontier >> W)) & openmask) & ~seen
        seen |= frontier
        d += 1
    return -1


def solve(data):
    tok = data.split()
    p = 0
    t = int(tok[p])
    p += 1
    out = []
    for _ in range(t):
        R = int(tok[p]); C = int(tok[p + 1]); p += 2
        W = C + 2
        # Padded grid: a wall border with no bounds checks needed in the BFS.
        # Byte 1 means wall or already visited, 0 means open and unseen.
        rows = tok[p:p + R]; p += R
        vis = bytearray(b"\x01" * (W * (R + 2)))
        start = target = -1
        for r, row in enumerate(rows):
            base = (r + 1) * W + 1
            vis[base:base + C] = row.translate(TR)
            i = row.find(b"S")
            if i >= 0:
                start = base + i
            i = row.find(b"E")
            if i >= 0:
                target = base + i
        # Open-cell fraction decides the engine: bitset BFS expands a whole
        # layer with a few big-int ops, so it wins when layers are wide and
        # answers short (open/dense mazes); corridor mazes (serpentine,
        # perfect) are ~50% open with answers in the thousands, where the
        # per-cell layer BFS wins. Measured locally, see README.
        size = W * (R + 2)
        open_cells = R * C - (vis.count(b"\x01") - (size - R * C))
        bit_by_open = open_cells * 100 >= 60 * R * C
        vis[start] = 1
        cur = [start]
        d = 0
        found = -1
        use_bit = False
        # Sparse checkpoints (16, then every 48 layers): one compare per
        # layer. At 16, open-heavy mazes restart as bitset (pocketed starts
        # have already ended by then); later, a frontier 24+ wide also
        # restarts as bitset. Corridor mazes stay classic throughout.
        check_at = 16
        while cur:
            if vis[target]:
                found = d
                break
            if d == check_at:
                if (check_at == 16 and bit_by_open) or \
                        (check_at > 16 and len(cur) >= 24):
                    use_bit = True
                    break
                check_at += 48
            nxt = []
            app = nxt.append
            for pos in cur:
                n = pos - W
                if not vis[n]:
                    vis[n] = 1; app(n)
                n = pos + W
                if not vis[n]:
                    vis[n] = 1; app(n)
                n = pos - 1
                if not vis[n]:
                    vis[n] = 1; app(n)
                n = pos + 1
                if not vis[n]:
                    vis[n] = 1; app(n)
            cur = nxt
            d += 1
        if use_bit:
            found = bit_solve(rows, R, C, W, start, target)
        out.append(found)
    return out


def main():
    argv = sys.argv
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")] \
        if os.path.isdir(in_dir) else []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as f:
            data = f.read()
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        os.makedirs(out_dir, exist_ok=True)
    elif len(argv) > 2:
        with open(argv[1], "rb") as f:
            data = f.read()
        out_path = argv[2]
    else:
        return
    ans = solve(data)
    with open(out_path, "wb") as f:
        f.write(("\n".join(map(str, ans)) + "\n").encode())


if __name__ == "__main__":
    main()
