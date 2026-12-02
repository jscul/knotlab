"""patterns8.py: the eight-law patterns (all nine slots, faithful, top bound), read only as far as the strict reading
needs.  A law spare in a pattern stays spare in every substitution, so only patterns strict at height 1 (every law
needed at the top) can give a strict tower.  For those: connected by shared pairs?, differing pairs by group, classes up
to relabelling, strict at height 2, and the largest self-forcing set at heights 2 and 3.  ONE-HELD-20261202-001.
Usage: patterns8.py"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001'))
_argv = sys.argv[:]
import patterns as PT
import strict_open as SO
import controls, robust
sys.argv = _argv

if __name__ == '__main__':
    t0 = time.time()
    binding = 0; strict1 = []
    for T in itertools.combinations(PT.TR, 8):
        if len({x for t in T for x in t}) < 9:
            continue
        M = (1 << 512) - 1
        for t in T:
            M &= PT.NAE[t]
        if M & PT.TOPEQ or not PT.faithful(T, M):
            continue
        binding += 1
        if SO.strict1(list(T)):
            strict1.append(T)
    classes = {}
    for T in strict1:
        classes.setdefault(SO.canon(list(T)), []).append(T)
    res = []
    for c, members in sorted(classes.items()):
        T = list(c)
        laws, n = controls.stage(T, 2)
        r2 = controls.readings(T, laws, 2, n)
        row = {'class': [list(t) for t in T], 'patterns': len(members), 'pair-connected': PT.connected(T, 2),
               'distinction-connected': PT.connected(T, 1), 'differing pair in groups': PT.differing_groups(T),
               'laws needed at the top, height 2': r2['laws needed at the top'],
               'strict at height 2': bool(r2['top bound'] and r2['laws needed at the top'] == len(laws)
                                          and all(m['bound'] == m['crossing triples'] for m in r2['middle layers']))}
        rb = []
        for h in (2, 3):
            L, nn = controls.stage(T, h)
            C, _ = robust.largest_robust(L, nn, 0)
            rb.append(len(C))
        row['largest self-forcing set at heights 2, 3'] = rb
        res.append(row)
    out = {'eight-law patterns (all nine slots, faithful, top bound)': binding, 'strict at height 1': len(strict1),
           'classes strict at height 1': len(classes), 'classes strict at height 2': sum(r['strict at height 2'] for r in res),
           'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    for r in res:
        print(r['patterns'], r['pair-connected'], r['differing pair in groups'], r['laws needed at the top, height 2'], r['strict at height 2'], r['largest self-forcing set at heights 2, 3'])
    json.dump({**out, 'classes': res}, open(HERE / 'out/patterns8.json', 'w'), indent=1)
