"""patterns.py: which substituted patterns could held-pair births grow under the registered gate, and which can
one-distinction births grow?  ONE-HELD-20261202-001.

Every pattern of six or seven laws on three groups of three slots (each law one slot per group) that holds all nine
slots, is faithful and binds its top (the three group majorities never all equal), read exactly over its 512 states.
For each:
  - connected by shared pairs?  connected by shared distinctions?
  - the groups g in which two of its laws differ only in g (a "differing pair" in g);
  - by the dichotomy (proof.md, Theorem 2): if it has a differing pair in every group, its height-3 tower holds an
    eight-law set (any seven imply the eighth), so no order of births under the registered gate grows it, whatever
    the proposal; if it is not connected by shared pairs, its tower is not either, so held-pair births from one knot
    never grow the whole tower;
  - for the patterns with no differing pair in some group, the largest 1-robust set of the height-2 and height-3 towers
    (robust.py of TAKE-UP), which decides whether every-order growth is possible (proof.md, Lemma 1).
Usage: patterns.py [SIZES]   (comma list; default 6,7)"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001'))
_argv = sys.argv[:]
import controls, robust
sys.argv = _argv

TR = [(a, b, c) for a in range(3) for b in range(3, 6) for c in range(6, 9)]
STATES = range(512)


def bit(s, v):
    return (s >> v) & 1


NAE = {t: sum(1 << s for s in STATES if len({bit(s, x) for x in t}) == 2) for t in TR}
MAJ = lambda s, g: int(bit(s, 3 * g) + bit(s, 3 * g + 1) + bit(s, 3 * g + 2) >= 2)
TOPEQ = sum(1 << s for s in STATES if MAJ(s, 0) == MAJ(s, 1) == MAJ(s, 2))
WORD = {}
for vs in list(itertools.combinations(range(9), 2)) + list(itertools.combinations(range(9), 3)):
    for w in range(1 << len(vs)):
        WORD[(vs, w)] = sum(1 << s for s in STATES if all(bit(s, v) == (w >> i) & 1 for i, v in enumerate(vs)))


def faithful(T, M):
    if not M:
        return False
    for p in itertools.combinations(range(9), 2):
        if any(not (M & WORD[(p, w)]) for w in range(4)):
            return False
    Ts = set(T)
    for t in itertools.combinations(range(9), 3):
        if t not in Ts and any(not (M & WORD[(t, w)]) for w in range(8)):
            return False
    return True


def connected(T, share):
    seen = {0}; st = [0]
    while st:
        u = st.pop()
        for v in range(len(T)):
            if v not in seen and len(set(T[u]) & set(T[v])) >= share:
                seen.add(v); st.append(v)
    return len(seen) == len(T)


def differing_groups(T):
    g = set()
    for a, b in itertools.combinations(T, 2):
        d = [i for i in range(3) if a[i] != b[i]]
        if len(d) == 1:
            g.add(d[0])
    return sorted(g)


if __name__ == '__main__':
    t0 = time.time()
    sizes = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [6, 7]
    tag = '' if sizes == [6, 7] else '_' + '_'.join(map(str, sizes))
    rows = []
    for size in sizes:
        for T in itertools.combinations(TR, size):
            if len({x for t in T for x in t}) < 9:
                continue
            M = (1 << 512) - 1
            for t in T:
                M &= NAE[t]
            if M & TOPEQ or not faithful(T, M):
                continue
            rows.append({'laws': list(T), 'size': size, 'pair-connected': connected(T, 2),
                         'distinction-connected': connected(T, 1), 'differing pair in groups': differing_groups(T)})
    out = {'sizes': sizes, 'patterns (all nine slots, faithful, top bound)': len(rows)}
    for size in sizes:
        R = [r for r in rows if r['size'] == size]
        out[f'size {size}'] = {
            'patterns': len(R),
            'pair-connected': sum(r['pair-connected'] for r in R),
            'pair-connected without a differing pair in every group': sum(r['pair-connected'] and len(r['differing pair in groups']) < 3 for r in R),
            'differing pair in every group (height 3 refused under any proposal)': sum(len(r['differing pair in groups']) == 3 for r in R),
            'not pair-connected (held pairs never grow the whole tower)': sum(not r['pair-connected'] for r in R),
            'neither pair-connected nor a differing pair in every group': sum(not r['pair-connected'] and len(r['differing pair in groups']) < 3 for r in R),
            'distinction-connected': sum(r['distinction-connected'] for r in R)}
    # the patterns open to one-distinction births at every height: no differing pair in some group
    cand = [r for r in rows if len(r['differing pair in groups']) < 3 and r['distinction-connected']]
    checked = []
    for r in cand:
        res = {}; rounds = {}
        for h in (2, 3):
            laws, n = controls.stage([tuple(t) for t in r['laws']], h)
            C, rr = robust.largest_robust(laws, n, 0)
            res[h] = len(C); rounds[h] = rr
        # one pruning round removing every law means no law is implied by the others (every connected order legal)
        checked.append({**r, 'largest 1-robust set at heights 2, 3': [res[2], res[3]],
                        'no law implied by the others at heights 2, 3': [rounds[h] == [len(controls.stage([tuple(t) for t in r['laws']], h)[0])] for h in (2, 3)]})
    out['distinction-connected patterns lacking a differing pair in some group'] = len(cand)
    out['of which with no 1-robust set at heights 2 and 3'] = sum(c['largest 1-robust set at heights 2, 3'] == [0, 0] for c in checked)
    out['of which with no law implied by the others at heights 2 and 3'] = sum(all(c['no law implied by the others at heights 2, 3']) for c in checked)
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1))
    json.dump({**out, 'open patterns': checked}, open(HERE / f'out/patterns{tag}.json', 'w'), indent=1)
