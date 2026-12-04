"""completion4.py: the completion criterion on the strict height-3 layers grown here, read as layers above for a
fourth layer (`completion.completions` one height up: a state of the layer's 81 distinctions breaking the crossing,
keeping every other knot, top equal, every other knot holding one of its distinctions with its other two unequal).
STRICT-UP-20261203-001.
Usage: completion4.py"""
import sys, json, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import strictup as SU
import tied
sys.argv = _argv


def completions3(U, layers):
    out = 0
    for u in U:
        rest = [k for k in U if k != u]
        tw = tied.Tower(rest, 3, layers)
        for k in rest:
            for d in set(k) & set(u):
                o = [x + 1 for x in k if x != d]
                if len(o) == 2:
                    tw.s.add_clause(o); tw.s.add_clause([-o[0], -o[1]])
        a, b, c = (x + 1 for x in u)
        out += bool(tw.s.solve(assumptions=tw.sel + list(tw.top) + [a, b, c]) or
                    tw.s.solve(assumptions=tw.sel + list(tw.top) + [-a, -b, -c]))
    return out


if __name__ == '__main__':
    res = []
    for f in sorted(glob.glob(str(HERE / 'out' / 'h3_plain_*_k0_*.json'))):
        d = json.load(open(f)); layers = {1: [tuple(k) for k in d['layers']['1']], 2: [tuple(k) for k in d['layers']['2']]}
        for r in d['rows']:
            if r['finished'] and r['thinned']['strict']:
                K = [tuple(k) for k in r['thinned list']]
                n = completions3(K, layers)
                row = {'layer': f'{Path(f).name}#{r["run"]}', 'crossings': len(K), 'with a completion': n}
                res.append(row); print(row, flush=True)
    (HERE / 'out' / 'completion4.json').write_text(json.dumps(res, indent=1))
