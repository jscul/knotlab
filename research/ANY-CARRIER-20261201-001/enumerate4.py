"""enumerate4.py: every crossing two-layer carrier whose middle layer is a minimal crossing binding of the top and whose
raw layer is one four-law cover per crossing triple, up to relabelling, checked against the meeting rule's necessary
conditions (LAY-TWO's roles.py, outside laws allowed, any start, FLOOR0: the weakest setting, so a none there is a
none everywhere).  ANY-CARRIER-20261201-001; README.md.

A four-law cover of a crossing triple uses two members of each of its three blocks and keeps the four laws of one parity
class on them.  With m covers the carrier has 4m laws and 12m holdings, every used member held twice per cover, so
Lemma 1 (take count) needs the D used members to satisfy 12m - 2D <= 4m - 2, that is D >= 4m + 1; with D <= 27 only
bindings of four, five or six triples can qualify.  Every class of minimal binding of those sizes is read
(out/minimal.json).  Within a block, which members the covers through it use matters only up to permuting the block's
three members, so each block's tuple of member pairs is enumerated once per such class; every parity of every cover is
enumerated (a member permutation may change parities, so all are kept)."""
import sys, json, itertools, time
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'LAY-TWO-20261201-001'))
import roles

PAIRS = [(0, 1), (0, 2), (1, 2)]
PERMS = list(itertools.permutations(range(3)))


def canon_tuples(k):
    """tuples of k member pairs, one per cover through a block, one per class under permuting the block's members"""
    seen, out = set(), []
    for tup in itertools.product(range(3), repeat=k):
        imgs = []
        for p in PERMS:
            imgs.append(tuple(PAIRS.index(tuple(sorted((p[PAIRS[i][0]], p[PAIRS[i][1]])))) for i in tup))
        c = min(imgs)
        if c not in seen:
            seen.add(c); out.append(c)
    return out


def carriers_for(T):
    """T: crossing triples as (block in group 0, block in group 1, block in group 2), blocks 0-8"""
    through = {b: [ti for ti, t in enumerate(T) if b in t] for b in range(9)}
    blocks = [b for b in range(9) if through[b]]
    opts = [canon_tuples(len(through[b])) for b in blocks]
    for choice in itertools.product(*opts):
        pair = {}
        for b, tup in zip(blocks, choice):
            for ti, pi in zip(through[b], tup):
                pair[ti, b] = PAIRS[pi]
        used = {3 * b + m for (ti, b), pr in pair.items() for m in pr}
        if 12 * len(T) - 2 * len(used) > 4 * len(T) - 2:          # Lemma 1
            continue
        for par in itertools.product((0, 1), repeat=len(T)):
            laws = []
            for ti, t in enumerate(T):
                M = [[3 * b + m for m in pair[ti, b]] for b in t]
                for a, b_, c in itertools.product((0, 1), repeat=3):
                    if (a + b_ + c) % 2 == par[ti]:
                        laws.append((M[0][a], M[1][b_], M[2][c]))
            yield laws, choice, par


if __name__ == '__main__':
    import z3
    z3.set_param('timeout', 120000)
    mini = json.load(open(HERE / 'out/minimal.json'))
    classes = [c for c in mini['classes'] if c['size'] <= 6]
    only = [int(a) for a in sys.argv[1:]] or list(range(len(classes)))
    tag = '_'.join(map(str, only)) if sys.argv[1:] else 'all'
    out = []; t0 = time.time()
    for ci, c in enumerate(classes):
        if ci not in only:
            continue
        T = [(a, 3 + b, 6 + cc) for a, b, cc in c['representative']]
        n = ok = admitted = unknown = 0
        for laws, choice, par in carriers_for(T):
            n += 1
            res = roles.solve(laws, 'out', 'FLOOR0', rounds=None, census=False, minimize=False)
            if res['result'] == 'sat':
                admitted += 1
                out.append({'class': ci, 'size': c['size'], 'triples': T, 'laws': laws, 'pairs': choice, 'parities': par,
                            'rounds_of': res['rounds_of'], 'roles': res['roles'], 'outside': res['outside']})
            elif res['result'] != 'unsat':
                unknown += 1
                out.append({'class': ci, 'size': c['size'], 'triples': T, 'laws': laws, 'result': res['result']})
        row = {'class': ci, 'size': c['size'], 'members': c['members'], 'carriers read': n, 'admitted': admitted, 'unknown': unknown,
               'seconds so far': round(time.time() - t0)}
        print(json.dumps(row), flush=True)
        json.dump(out, open(HERE / ('out/enumerate4_hits_%s.json' % tag), 'w'))
