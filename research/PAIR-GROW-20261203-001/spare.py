"""spare.py: where the knots not needed at the top lie in a grown second height.  PAIR-GROW-20261203-001.

For every finished, thinned height-3 layer in the given outputs: each knot is read needed at the top or not (the top
bound without it?), and grouped by its parent (the knot of the layer above whose blocks it lies on).  For each parent:
its knots beneath, how many are spare at the top, the size of its unit (shared-pair component of the layer above), and
whether the knots beneath it bind it alone (no other knot needed for its readings never to be all equal).
Usage: spare.py FILE.json [FILE.json ...]"""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
CA = ROOT / 'research/CHECK-ABOVE-20261203-001'
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(CA))
_argv = sys.argv[:]
import above as A
import tied
import pairgrow as PG
sys.argv = _argv

if __name__ == '__main__':
    out = []
    for f in sys.argv[1:]:
        d = json.load(open(f))
        for r in d['rows']:
            if not r['finished']:
                continue
            P6 = [tuple(k) for k in d['layers']['1']]; K2 = [tuple(k) for k in d['layers']['2']]
            T = [tuple(k) for k in r['thinned list']]
            tw = tied.Tower(T, 3, {1: P6, 2: K2}); sel = tw.sel
            spare = [tw.bound(tw.top, sel[:i] + sel[i + 1:]) for i in range(len(T))]
            unit_of = {}
            for ui, u in enumerate(PG.components(K2)):
                for k in u:
                    unit_of[k] = len(u)
            by = collections.defaultdict(lambda: [0, 0])
            for t, sp in zip(T, spare):
                par = A.blocks_of(t); by[par][0] += 1; by[par][1] += sp
            def alone(p):
                S = [t for t in T if A.blocks_of(t) == p]
                tws = tied.Tower(S, 3, {2: K2}) if S else None
                return bool(S) and tws.bound(tws.lits(2, p), tws.sel)
            alone2 = {u: alone(tuple(sorted(u))) for u in K2}
            rows = [{'parent': p, 'knots': v[0], 'spare': v[1], 'unit size': unit_of.get(p), 'binds alone':
                     alone2.get(p)} for p, v in sorted(by.items())]
            agg = collections.defaultdict(lambda: [0, 0, 0])
            for x in rows:
                key = (x['unit size'], x['binds alone'])
                agg[key][0] += 1; agg[key][1] += x['knots']; agg[key][2] += x['spare']
            summary = {f'unit {k[0]}, alone {k[1]}': {'parents': v[0], 'knots': v[1], 'spare': v[2]} for k, v in sorted(agg.items(), key=str)}
            row = {'file': Path(f).name, 'run': r['run'], 'knots': len(T), 'spare at the top': sum(spare),
                   'parents with a spare knot': sum(x['spare'] > 0 for x in rows), 'parents': len(rows), 'by unit size and alone': summary}
            out.append(row); print(json.dumps(row), flush=True)
    (HERE / 'out' / 'spare.json').write_text(json.dumps(out, indent=1))
