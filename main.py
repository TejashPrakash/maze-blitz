import os
import sys

# '#' -> 1 (wall), everything else -> 0 (open)
TR = bytes(1 if i == 35 else 0 for i in range(256))
# '#' -> '0', everything else -> '1', for int(row, 2) bit packing
TR01 = bytes(48 if i == 35 else 49 for i in range(256))


def solve(data):
    tok = data.split()
    if not tok:
        return []
    p = 0
    t = int(tok[p])
    p += 1
    out = []
    visited = [0]  # stamp array, reused across cases; stamp = case number
    for case in range(1, t + 1):
        R = int(tok[p])
        C = int(tok[p + 1])
        p += 2
        if R * C <= 4000000:
            # Bit-parallel BFS: one big int holds every cell. The row
            # width C+2 keeps a zero wall column on each side (and zero
            # wall rows top/bottom), so +/-1 and +/-W shifts cannot wrap
            # between rows. Row bits are read right-to-left by int(..., 2),
            # i.e. each row is mirrored; mirroring preserves distances.
            W = C + 2
            open_mask = 0
            start_bit = target_bit = 0
            for r in range(R):
                row = tok[p]
                p += 1
                pr = r + 1
                open_mask |= int(row.translate(TR01), 2) << (pr * W + 1)
                i = row.find(b"S")
                if i >= 0:
                    start_bit = 1 << (pr * W + (C - i))
                i = row.find(b"E")
                if i >= 0:
                    target_bit = 1 << (pr * W + (C - i))
            if not start_bit or not target_bit:
                out.append(-1)
                continue
            unseen = open_mask ^ start_bit
            frontier = start_bit
            dist = 0
            ans = -1
            while True:
                frontier = ((frontier << 1) | (frontier >> 1) |
                            (frontier << W) | (frontier >> W)) & unseen
                if not frontier:
                    break
                dist += 1
                if frontier & target_bit:
                    ans = dist
                    break
                unseen ^= frontier
            out.append(ans)
            continue
        # Fallback for grids too large to pack cheaply: plain flat-grid
        # BFS with a wall border, so neighbours need no bounds checks.
        W = C + 2
        size = W * (R + 2)
        if len(visited) < size:
            visited.extend([0] * (size - len(visited)))
        grid = bytearray(b"\x01" * size)
        start = target = -1
        for r in range(R):
            row = tok[p]
            p += 1
            base = (r + 1) * W + 1
            grid[base:base + C] = row.translate(TR)
            i = row.find(b"S")
            if i >= 0:
                start = base + i
            i = row.find(b"E")
            if i >= 0:
                target = base + i
        if start < 0 or target < 0:
            out.append(-1)
            continue
        visited[start] = case
        offsets = (-W, W, -1, 1)
        cur = [start]
        dist = 0
        ans = -1
        while cur:
            if visited[target] == case:
                ans = dist
                break
            nxt = []
            app = nxt.append
            for pos in cur:
                for off in offsets:
                    n = pos + off
                    if not grid[n] and visited[n] != case:
                        visited[n] = case
                        app(n)
            cur = nxt
            dist += 1
        out.append(ans)
    return out


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    names = [f for f in os.listdir(in_dir) if f.endswith('.in')] \
        if os.path.isdir(in_dir) else []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), 'rb') as f:
            data = f.read()
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, name[:-3] + '.out')
    elif len(sys.argv) > 2:
        src, dst = sys.argv[1], sys.argv[2]
        if os.path.isdir(src):
            names = [f for f in os.listdir(src) if f.endswith('.in')]
            if not names:
                return
            name = names[0]
            with open(os.path.join(src, name), 'rb') as f:
                data = f.read()
            os.makedirs(dst, exist_ok=True)
            out_path = os.path.join(dst, name[:-3] + '.out')
        else:
            with open(src, 'rb') as f:
                data = f.read()
            if os.path.isdir(dst):
                out_path = os.path.join(dst, os.path.basename(src)[:-3] + '.out')
            else:
                out_path = dst
            parent = os.path.dirname(out_path)
            if parent:
                os.makedirs(parent, exist_ok=True)
    else:
        return
    ans = solve(data)
    with open(out_path, 'wb') as f:
        f.write(('\n'.join(map(str, ans)) + '\n').encode() if ans else b'')


if __name__ == '__main__':
    main()
