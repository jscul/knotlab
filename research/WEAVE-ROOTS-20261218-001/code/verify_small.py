"""Independent replay check of the added measurements on a separate seed.

Rebuilds the chronological roster from the archived producer's prefix mode, recomputes
in plain Python the selvage length after each birth, the step balls about the added
roots, their birth spans and selvage-at-birth summaries, and compares every value
with the driver's output at the same weight, seed and size."""
import hashlib, json, subprocess, sys
from collections import defaultdict
FINE, ROOTS = sys.argv[1], sys.argv[2]
N = 16384
ok = True
for w, tag in ((3748, 'p'), (3747, 'q'), (1000, 'r')):
    seed = int.from_bytes(hashlib.sha256(f'WEAVE-ROOTS-20261218-001|replay|{tag}'.encode()).digest()[:8], 'big')
    pre = json.loads(subprocess.run([FINE, str(w), str(seed), str(N), 'replay'], capture_output=True, check=True).stdout)
    row = json.loads(subprocess.run([ROOTS, str(w), str(seed), str(N)], capture_output=True, check=True).stdout)
    assert pre['write_hash'] == row['write_hash'] and pre['names'] == N
    held = defaultdict(int); adj = defaultdict(set); born = {}; names = 0
    for knot in pre['knots']:
        for i in range(3):
            for j in range(i + 1, 3):
                a, b = knot[i], knot[j]; held[(min(a, b), max(a, b))] += 1; adj[a].add(b); adj[b].add(a)
        single = sum(1 for c in held.values() if c == 1)
        top = max(knot)
        if top >= names:            # a write that gave a new name (the seed knot gives three)
            for v in range(names, top + 1): born[v] = single
            names = top + 1
    assert names == N
    def ball(roots, R=512):
        dist = {v: 0 for v in roots}; frontier = list(roots); shells = [len(roots)]
        lo = min(roots); hi = max(roots); vals = [born[v] for v in roots]
        lev = [seeddist[v] for v in roots]; level = seeddist[roots[0]]
        spans = {0: (lo, hi, min(vals), sorted(vals)[len(vals) // 2], min(lev), max(lev), lev.count(level))}
        for r in range(1, R + 1):
            nxt = []
            for v in frontier:
                for u in adj[v]:
                    if u not in dist: dist[u] = r; nxt.append(u)
            if not nxt: break
            shells.append(len(nxt)); frontier = nxt
            lo = min(lo, min(nxt)); hi = max(hi, max(nxt)); vals.extend(born[u] for u in nxt)
            lev.extend(seeddist[u] for u in nxt)
            if r & (r - 1) == 0: spans[r] = (lo, hi, min(vals), sorted(vals)[len(vals) // 2], min(lev), max(lev), lev.count(level))
        return shells, spans
    M = (1 << 64) - 1
    def mix(x):
        x = ((x ^ (x >> 30)) * 0xbf58476d1ce4e5b9) & M
        x = ((x ^ (x >> 27)) * 0x94d049bb133111eb) & M
        return x ^ (x >> 31)
    edges = [3, 64, 512, 4096, 32768, 262144, 2097152, 16777216]
    for k, e in enumerate(row['epochs']):
        want = sorted(range(edges[k], min(edges[k + 1], N)), key=lambda v: (mix(seed ^ 0x6a09e667f3bcc908 ^ v), v))[:8]
        got = [r['name'] for r in e['roots']]
        if sorted(got) != sorted(want) or e['lo'] != edges[k]: ok = False; print('epoch selection mismatch', w, k)
    def bfs(sources):
        dist = {v: 0 for v in sources}; frontier = list(sources)
        while frontier:
            nxt = []
            for v in frontier:
                for u in adj[v]:
                    if u not in dist: dist[u] = dist[v] + 1; nxt.append(u)
            frontier = nxt
        return dist
    selvage = sorted({v for (a, b), c in held.items() if c == 1 for v in (a, b)})
    assert len(selvage) == row['selvage']
    depth = bfs(selvage); seeddist = bfs([0, 1, 2])
    for rec in [r for e in row['epochs'] for r in e['roots']] + row['seed_single'] + row['grown_balls']:
        if rec['clearance'] != depth[rec['name']] or rec['from_seed'] != seeddist[rec['name']]:
            ok = False; print('distance mismatch', w, rec['name'])
    seed_sh = [0] * (max(seeddist.values()) + 1)
    for v in seeddist.values(): seed_sh[v] += 1
    if seed_sh != row['seed_shells']: ok = False; print('seed shells mismatch', w)
    levels = sorted(seeddist[v] for v in selvage)
    q = lambda k: levels[min(len(levels) - 1, k * len(levels) // 4)]
    if row['selvage_from_seed'] != [levels[0], q(1), q(2), q(3), levels[-1]]: ok = False; print('selvage spread mismatch', w)
    from fractions import Fraction
    from math import gcd
    g = gcd(w, 1000); p_, q_ = w // g, 1000 // g
    bins_w = [0] * 33; bins_r = [0.0] * 33; bins_m = [0.0] * 33
    for F, C in pre['menus'][:pre['writes'] - 1]:
        b = F.bit_length() - 1
        bins_w[b] += 1; bins_r[b] += C / F; bins_m[b] += (q_ * F - p_ * C) / (q_ * F + p_ * C)
    db = row['drift_bins']
    if db['writes'] != bins_w or any(abs(a - c) > 1e-6 * max(1, abs(a)) for a, c in zip(db['rho_sum'] + db['mu_sum'], bins_r + bins_m)):
        ok = False; print('drift bins mismatch', w)
    assert row['late_narrow'] == [] and row['late_wide'] == []
    checks = 0
    roots = [(r, [r['name']]) for e in row['epochs'] for r in e['roots']] + [(r, [r['name']]) for r in row['seed_single']]
    roots.append((row['seed_set_ball'] | {'ball': row['seed_set_ball']}, [0, 1, 2]))
    for rec, rs in roots:
        b = rec['ball']; shells, spans = ball(rs)
        cum = 0; counts = {}
        for r, c in enumerate(shells):
            cum += c
            if r <= 16 or r & (r - 1) == 0 or r + 1 == len(shells): counts[str(r)] = cum
        if counts != b['counts']: ok = False; print('counts mismatch', w, rs)
        for k, r in enumerate(sorted(spans)):
            got = (b['min_birth'][k], b['max_birth'][k], b['min_selvage_at_birth'][k], b['median_selvage_at_birth'][k],
                   b['min_from_seed'][k], b['max_from_seed'][k], b['own_shell'][k])
            lo_, hi_ = spans[r][4], spans[r][5]
            if abs(b['mean_seed_shell'][k] - sum(seed_sh[lo_:hi_ + 1]) / (hi_ - lo_ + 1)) > 1e-9: ok = False; print('mean shell mismatch')
            if got != spans[r]: ok = False; print('span mismatch', w, rs, r, got, spans[r])
        if len(rs) == 1 and rec['selvage_at_birth'] != born[rs[0]]: ok = False; print('born mismatch', rs)
        checks += 1
    print(w, 'roots checked', checks)
print('REPLAY EQUAL' if ok else 'REPLAY FAILED')
