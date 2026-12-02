"""strict_open.py: of the patterns open to one-distinction births (out/patterns.json, "open patterns": they bind their
top, hold all nine slots, lack a differing pair in some group and have no self-forcing set at heights 2 and 3), which
give a strict tower?  ONE-HELD-20261202-001.

Strict at height 1: every law needed at the top (exact over 512 states).  For those, strict at height 2: every law of
the 36- or 49-law stage needed at the top and every crossing bound (TAKE-UP's `controls.readings`).  The crossings
alone bind the next layer because the pattern binds its top on free readings.  Up to the 1,296 relabellings of slots and
groups the patterns fall into few classes; a class representative is the least relabelled form.
Usage: strict_open.py [PATTERNS_FILE in out/]"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001'))
_argv = sys.argv[:]
import patterns as PT
import controls
sys.argv = _argv

SYM = []
for gperm in itertools.permutations(range(3)):
    for sp in itertools.product(itertools.permutations(range(3)), repeat=3):
        SYM.append((gperm, sp))


def canon(T):
    best = None
    for gperm, sp in SYM:
        img = []
        for l in T:
            new = [None] * 3
            for g in range(3):
                new[gperm[g]] = 3 * gperm[g] + sp[gperm[g]][l[g] - 3 * g]
            img.append(tuple(new))
        img = tuple(sorted(img))
        if best is None or img < best:
            best = img
    return best


def strict1(T):
    M = (1 << 512) - 1
    for t in T:
        M &= PT.NAE[t]
    if M & PT.TOPEQ:
        return False
    for t in T:
        Mi = (1 << 512) - 1
        for u in T:
            if u != t:
                Mi &= PT.NAE[u]
        if not (Mi & PT.TOPEQ):
            return False
    return True


if __name__ == '__main__':
    t0 = time.time()
    src = sys.argv[1] if len(sys.argv) > 1 else 'patterns.json'
    rows = json.load(open(HERE / 'out' / src))['open patterns']
    classes = {}
    for r in rows:
        T = [tuple(t) for t in r['laws']]
        c = canon(T)
        classes.setdefault(c, []).append(T)
    out = {'open patterns': len(rows), 'classes up to relabelling': len(classes)}
    res = []
    for c, members in sorted(classes.items(), key=lambda kv: (len(kv[0]), kv[0])):
        T = list(c)
        s1 = strict1(T)
        row = {'class': [list(t) for t in T], 'laws': len(T), 'patterns in the class': len(members), 'strict at height 1': s1,
               'differing pair in groups': PT.differing_groups(T)}
        if s1:
            laws, n = controls.stage(T, 2)
            r2 = controls.readings(T, laws, 2, n)
            row['strict at height 2'] = bool(r2['top bound'] and r2['laws needed at the top'] == len(laws)
                                              and all(m['bound'] == m['crossing triples'] for m in r2['middle layers']))
            row['laws needed at the top, height 2'] = r2['laws needed at the top']
        res.append(row)
    out['classes strict at height 1'] = sum(r['strict at height 1'] for r in res)
    out['classes strict at height 2'] = sum(bool(r.get('strict at height 2')) for r in res)
    out['patterns strict at height 2'] = sum(r['patterns in the class'] for r in res if r.get('strict at height 2'))
    out['P6 class'] = next((r for r in res if sorted(map(tuple, r['class'])) == sorted(canon([(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]))), None)
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps({k: v for k, v in out.items()}, indent=1))
    json.dump({**out, 'classes': res}, open(HERE / ('out/strict_open.json' if src == 'patterns.json' else 'out/strict_open_' + src), 'w'), indent=1)
