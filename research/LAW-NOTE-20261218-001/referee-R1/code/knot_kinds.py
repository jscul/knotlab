# Independent enumeration of the law's local knot tables (Theorem 1): rows (x, y) even, not zero, not mu.
from itertools import product
def parts(n, lo=1):
    if n == 0: yield (); return
    for m in range(lo, n+1):
        for r in parts(n-m, m): yield (m,)+r
kinds = 0; issues = []
for l in range(9):
    for ms in parts(8-l):
        if not ms: continue
        kinds += 1
        d = len(ms); mu = (1,)*l + tuple(m % 2 for m in ms)
        full = [r for r in product((0,1), repeat=l+d) if sum(r) % 2 == 0 and any(r) and r != mu]
        proj = sorted({r[l:] for r in full})
        own_forced = [p for p in range(d) if len({r[p] for r in proj}) == 1]
        every = len(proj) == 2**d
        tag = None
        if l >= 3: tag = 'l>=3 every row' if every else 'l>=3 NOT every row'
        if (l + d) <= 3 or not every and l < 3:
            print(f"l={l} ms={ms} places={l+d} fullrows={len(full)} proj={proj} own_forced={own_forced}")
        if l + d >= 4 and (len(full) < 6 or own_forced): issues.append((l, ms))
        if l >= 3 and not every: issues.append(('l>=3', l, ms))
print('kinds', kinds, 'issues', issues)
