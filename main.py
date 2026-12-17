"""Futoshiki Blitz solver.

Queue-driven constraint propagation over bitmask domains:
  * a singleton cell removes its value from every row/column peer;
  * an inequality a < b trims a below b's largest remaining value and
    b above a's smallest remaining value, so bounds travel through
    empty cells along inequality chains;
  * after the queue drains, hidden singles (a value that fits in only
    one cell of a row/column) are applied to the rows/columns that
    changed, then the queue runs again;
  * branching picks the first open cell with the fewest candidates
    (MRV) and tries its values least-constraining first (the value
    appearing in the fewest peer domains goes first).

Reads the batch from $MAKEFUN_INPUT_DIR (default /input), writes the
solved grids to $MAKEFUN_OUTPUT_DIR (default /output).  With no input
directory present it falls back to stdin/stdout for local checks.
"""

from os import environ, listdir, path

# Per-size tables, built once and shared by every puzzle of that size:
# peers (row+column neighbours), units (rows then columns), and for each
# cell a bitmask of its two units (for dirty-unit tracking).
_TABLES = {}


def _tables(n):
    t = _TABLES.get(n)
    if t is None:
        peers = []
        ubits = []
        for r in range(n):
            for c in range(n):
                p = [r * n + cc for cc in range(n) if cc != c]
                p += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(p))
                ubits.append((1 << r) | (1 << (n + c)))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        t = (peers, units, ubits)
        _TABLES[n] = t
    return t


def solve(n, givens, ineqs):
    """Return the solved grid as a list of N*N ints (values 1..N)."""
    peers, units, ubits = _tables(n)
    cells = n * n
    full = (1 << n) - 1
    # lt[x]: cells that must be greater than x; gt[x]: cells smaller.
    lt = [[] for _ in range(cells)]
    gt = [[] for _ in range(cells)]
    degree = [0] * cells
    for a, b in ineqs:
        lt[a].append(b)
        gt[b].append(a)
        degree[a] += 1
        degree[b] += 1
    dom0 = [full if g == 0 else 1 << (g - 1) for g in givens]

    def search(dom, queue, dirty):
        # --- propagation to a fixed point -------------------------------
        inq = bytearray(cells)
        for x in queue:
            inq[x] = 1
        while True:
            while queue:
                x = queue.pop()
                inq[x] = 0
                dx = dom[x]
                if dx & (dx - 1) == 0:  # singleton: clear peers
                    keep = full ^ dx
                    for p in peers[x]:
                        dp = dom[p]
                        nd = dp & keep
                        if nd != dp:
                            if nd == 0:
                                return None
                            dom[p] = nd
                            dirty |= ubits[p]
                            if not inq[p]:
                                inq[p] = 1
                                queue.append(p)
                # Inequality bounds from x's current extremes.
                # x < y  =>  y > min(x);   y < x  =>  y < max(x).
                if lt[x]:
                    low = (dx & -dx).bit_length()  # min value of x
                    keep = full ^ ((1 << low) - 1)
                    for y in lt[x]:
                        dy = dom[y]
                        nd = dy & keep
                        if nd != dy:
                            if nd == 0:
                                return None
                            dom[y] = nd
                            dirty |= ubits[y]
                            if not inq[y]:
                                inq[y] = 1
                                queue.append(y)
                if gt[x]:
                    high = dx.bit_length()  # max value of x
                    keep = (1 << (high - 1)) - 1
                    for y in gt[x]:
                        dy = dom[y]
                        nd = dy & keep
                        if nd != dy:
                            if nd == 0:
                                return None
                            dom[y] = nd
                            dirty |= ubits[y]
                            if not inq[y]:
                                inq[y] = 1
                                queue.append(y)
            if not dirty:
                break
            # --- hidden singles in the rows/columns that changed --------
            # once/twice masks find values fitting in exactly one cell of
            # a unit without counting value by value.
            scan = dirty
            dirty = 0
            changed = False
            while scan:
                bit = scan & -scan
                scan ^= bit
                unit = units[bit.bit_length() - 1]
                once = 0
                twice = 0
                for x in unit:
                    dx = dom[x]
                    twice |= once & dx
                    once |= dx
                if once != full:
                    return None
                hidden = once & ~twice
                if hidden:
                    for x in unit:
                        dx = dom[x]
                        inter = dx & hidden
                        if inter and inter != dx:
                            if inter & (inter - 1):
                                return None
                            dom[x] = inter
                            dirty |= ubits[x]
                            changed = True
                            if not inq[x]:
                                inq[x] = 1
                                queue.append(x)
            if not changed:
                break
        # --- branch on the most constrained open cell -------------------
        best = -1
        best_cnt = n + 1
        for x in range(cells):
            c = dom[x].bit_count()
            if 1 < c < best_cnt:
                best = x
                best_cnt = c
                if c == 2:
                    break
        if best < 0:
            return dom
        # Least-constraining value first.
        vals = []
        m = dom[best]
        while m:
            b = m & -m
            m ^= b
            vals.append((sum(1 for p in peers[best] if dom[p] & b), b))
        vals.sort()
        for _, b in vals:
            child = dom[:]
            child[best] = b
            got = search(child, [best], ubits[best])
            if got is not None:
                return got
        return None

    queue = [x for x in range(cells) if givens[x] or degree[x]]
    solved = search(dom0, queue, (1 << (2 * n)) - 1)
    return [d.bit_length() for d in solved]


def run(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    digits = (b"1", b"2", b"3", b"4", b"5", b"6", b"7", b"8")
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        cells = n * n
        givens = nums[pos:pos + cells]
        pos += cells
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        grid = solve(n, givens, ineqs)
        for r in range(n):
            out.append(b" ".join(digits[v - 1] for v in grid[r * n:(r + 1) * n]))
    return b"\n".join(out) + b"\n"


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        for name in names:
            with open(path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            with open(path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
                fh.write(run(data))
    else:
        import sys
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
