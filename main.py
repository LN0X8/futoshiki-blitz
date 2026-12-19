import os, sys
sys.setrecursionlimit(10000)

def solve_one(n, grid, edges):
    m = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n
    dom0 = [full] * m
    for i, v in enumerate(grid):
        if v:
            dom0[i] = 1 << v
    less = [[] for _ in range(m)]   # cells that must be greater than i
    greater = [[] for _ in range(m)]  # cells that must be less than i
    for a, b in edges:
        less[a].append(b)
        greater[b].append(a)
    peers = []
    for r in range(n):
        for c in range(n):
            p = [r * n + cc for cc in range(n) if cc != c]
            p += [rr * n + c for rr in range(n) if rr != r]
            peers.append(p)
    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])

    def propagate(dom):
        # returns False on contradiction; mutates dom
        changed = True
        while changed:
            changed = False
            for i in range(m):
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # singleton: eliminate from peers
                    for p in peers[i]:
                        if dom[p] & d:
                            if dom[p] == d:
                                return False
                            dom[p] &= ~d
                            if dom[p] == 0:
                                return False
                            changed = True
            for a, b in edges:
                da, db = dom[a], dom[b]
                # a < b: a <= max(db)-1 ; b >= min(da)+1
                maxb = db.bit_length() - 1
                na = da & ((1 << maxb) - 1)
                if na != da:
                    if na == 0:
                        return False
                    dom[a] = na
                    changed = True
                mina = (da & -da).bit_length() - 1
                nb = db & ~((1 << (mina + 1)) - 1)
                if nb != db:
                    if nb == 0:
                        return False
                    dom[b] = nb
                    changed = True
            # hidden singles in rows/cols
            for u in units:
                for v in range(1, n + 1):
                    bit = 1 << v
                    cnt = 0
                    last = -1
                    for i in u:
                        if dom[i] & bit:
                            cnt += 1
                            last = i
                            if cnt > 1:
                                break
                    if cnt == 0:
                        return False
                    if cnt == 1 and dom[last] != bit:
                        dom[last] = bit
                        changed = True
        return True

    def search(dom):
        # MRV
        best = -1
        bestc = 99
        for i in range(m):
            c = dom[i].bit_count()
            if c > 1 and c < bestc:
                bestc = c
                best = i
                if c == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd):
                r = search(nd)
                if r is not None:
                    return r
        return None

    dom = dom0[:]
    if not propagate(dom):
        return grid
    sol = search(dom)
    return [sol[i].bit_length() - 1 for i in range(m)]

def main():
    inp = os.listdir('/input')
    nums = list(map(int, open('/input/' + inp[0], 'rb').read().split()))
    pos = 1
    t = nums[0]
    out = []
    for _ in range(t):
        n = nums[pos]; k = nums[pos + 1]; pos += 2
        grid = nums[pos:pos + n * n]; pos += n * n
        edges = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]; pos += 4
            edges.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, edges)
        for r in range(n):
            out.append(' '.join(str(sol[r * n + c]) for c in range(n)))
    os.makedirs('/output', exist_ok=True)
    name = inp[0][:-3] + '.out' if inp[0].endswith('.in') else inp[0] + '.out'
    open('/output/' + name, 'w').write('\n'.join(out) + '\n')

main()
