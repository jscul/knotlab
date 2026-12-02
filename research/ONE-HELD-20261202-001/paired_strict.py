"""paired_strict.py: the patterns connected by shared pairs (out/patterns.json counts 1,728 among seven-law patterns,
none among six) read for strictness at heights 1 and 2.  A pair-connected pattern strict at height 2 would be a whole
strict two-layer tower that held-pair births grow from one knot under the registered gate (proof.md, Lemma 1: strict
means no law is implied by the others, so every pair order is legal).  ONE-HELD-20261202-001.
Usage: paired_strict.py"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001'))
_argv = sys.argv[:]
import patterns as PT
import strict_open as SO
import controls
sys.argv = _argv

if __name__ == '__main__':
    t0 = time.time()
    rows = []
    for T in itertools.combinations(PT.TR, 7):
        if len({x for t in T for x in t}) < 9 or not PT.connected(T, 2):
            continue
        M = (1 << 512) - 1
        for t in T:
            M &= PT.NAE[t]
        if M & PT.TOPEQ or not PT.faithful(T, M):
            continue
        rows.append(T)
    classes = {}
    for T in rows:
        classes.setdefault(SO.canon(list(T)), []).append(T)
    res = []
    for c, members in sorted(classes.items()):
        T = list(c); s1 = SO.strict1(T)
        row = {'class': [list(t) for t in T], 'patterns': len(members), 'strict at height 1': s1}
        laws, n = controls.stage(T, 2)
        r2 = controls.readings(T, laws, 2, n)
        row['laws needed at the top, height 2'] = r2['laws needed at the top']
        row['strict at height 2'] = bool(s1 and r2['top bound'] and r2['laws needed at the top'] == len(laws)
                                         and all(m['bound'] == m['crossing triples'] for m in r2['middle layers']))
        row['is T7 class'] = sorted(map(tuple, row['class'])) == sorted(SO.canon(controls.PATTERNS['T7']))
        res.append(row)
    out = {'pair-connected seven-law patterns (all nine slots, faithful, top bound)': len(rows),
           'classes': len(classes), 'classes strict at height 1': sum(r['strict at height 1'] for r in res),
           'classes strict at height 2': sum(r['strict at height 2'] for r in res), 'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    for r in res:
        print(r['patterns'], r['strict at height 1'], r['laws needed at the top, height 2'], r['strict at height 2'], r['is T7 class'])
    json.dump({**out, 'rows': res}, open(HERE / 'out/paired_strict.json', 'w'), indent=1)
