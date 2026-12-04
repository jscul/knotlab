"""completion.py: the advisor's completion criterion, read on every stored layer above and thinned height-3 layer.
STRICT-UP-20261203-001.

A crossing u of a layer above U has a **completion** when some state of U's distinctions breaks u, keeps every other
knot of U, has the three top readings equal, and gives every other knot holding a distinction of u its other two
distinctions unequal (so that knot holds whatever u's distinction does).  One SAT call per crossing; it names no group.
The advisor's argument (3 December 2026, by hand): if u has a completion, every knot in u's need set at height 3 is
needed at the top.  Read: for every stored thinned height-3 layer (this study and PAIR-GROW), every knot spare at the
top, the crossings whose need set holds it, and whether any of them has a completion (a counterexample to the
argument).  Also: the group-renaming check of `private.py` (P6² with groups 1 and 2 exchanged).
Usage: completion.py"""
import sys, json, glob, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import strictup as SU, private as PR
import tied
sys.argv = _argv


def completions(U, T):
    out = {}
    for u in U:
        rest = [k for k in U if k != u]
        tw = tied.Tower(rest, 2, {1: T})
        for k in rest:
            for d in set(k) & set(u):
                e, f = [x + 1 for x in k if x != d][:2] if len(set(k) - {d}) == 2 else (None, None)
                if e is None:
                    continue
                tw.s.add_clause([e, f]); tw.s.add_clause([-e, -f])
        a, b, c = (x + 1 for x in u)
        ok = tw.s.solve(assumptions=tw.sel + list(tw.top) + [a, b, c]) or \
            tw.s.solve(assumptions=tw.sel + list(tw.top) + [-a, -b, -c])
        out[tuple(u)] = bool(ok)
    return out


if __name__ == '__main__':
    res = {'layers above': {}, 'thinned layers': []}
    comp_cache = {}
    files = sorted(glob.glob(str(HERE / 'out' / 'h3_*.json'))) + \
        sorted(glob.glob(str(ROOT / 'research/PAIR-GROW-20261203-001/out/h3_*.json')))
    bad = 0
    for f in files:
        d = json.load(open(f)); T = [tuple(k) for k in d['layers']['1']]; U = [tuple(k) for k in d['layers']['2']]
        key = tuple(sorted(U))
        if key not in comp_cache:
            comp_cache[key] = completions(U, T)
            res['layers above'][Path(f).name] = {'crossings': len(U), 'with a completion': sum(comp_cache[key].values())}
            print(Path(f).name[:50], 'crossings', len(U), 'with a completion', sum(comp_cache[key].values()), flush=True)
        C = comp_cache[key]
        for r in d['rows']:
            if not r.get('finished') or 'thinned list' not in r:
                continue
            K = [tuple(k) for k in r['thinned list']]
            tw = tied.Tower(K, 3, {1: T, 2: U}); sel = tw.sel
            spare = [i for i in range(len(K)) if tw.bound(tw.top, sel[:i] + sel[i + 1:])]
            ns = tw.need_sets(layers=[2])
            where = collections.Counter()
            for i in spare:
                cr = [k[2] for k, N in ns if N and i in N]
                where['in the need set of a crossing with a completion' if any(C[tuple(c)] for c in cr) else
                      ('in need sets of crossings without one' if cr else 'in no need set')] += 1
            bad += where['in the need set of a crossing with a completion']
            row = {'file': Path(f).name, 'run': r['run'], 'knots': len(K), 'spare': len(spare), 'where': dict(where)}
            res['thinned layers'].append(row); print(row, flush=True)
    U = SU.layers_for('plain:P6')[2]
    sw = lambda x: x if x < 9 else (x + 9 if x < 18 else x - 9)
    U2 = [tuple(sorted(sw(x) for x in k)) for k in U]
    units, pr = PR.privacy(U2)
    res['P6² with groups 1 and 2 exchanged: private units'] = [sum(pr), len(units)]
    res['counterexamples to the argument'] = bad
    print('renamed P6² private units', sum(pr), 'of', len(units), '; counterexamples', bad)
    (HERE / 'out' / 'completion.json').write_text(json.dumps(res, indent=1, default=str))
