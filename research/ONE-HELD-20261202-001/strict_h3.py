"""strict_h3.py: the three open classes strict at height 2 (out/strict_open.json), read at height 3: strict?  And are
their height-3 towers grown by one-distinction births from one knot (breadth-first; fast gate on every prefix, the
registered gate on every tenth)?  ONE-HELD-20261202-001.
Usage: strict_h3.py [STRICT_OPEN_FILE in out/]"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/TAKE-UP-20261202-001'))
_argv = sys.argv[:]
import controls, onedist
sys.argv = _argv

if __name__ == '__main__':
    t0 = time.time()
    src = sys.argv[1] if len(sys.argv) > 1 else 'strict_open.json'
    d = json.load(open(HERE / 'out' / src))
    out = []
    for r in d['classes']:
        if not r.get('strict at height 2'):
            continue
        T = [tuple(t) for t in r['class']]
        laws, n = controls.stage(T, 3)
        rd = controls.readings(T, laws, 3, n)
        g, _ = onedist.grow(laws, n, 1, 10)
        gp, _ = onedist.grow(laws, n, 2, 10)
        row = {'class': r['class'], 'laws at height 3': len(laws), 'top bound': rd['top bound'],
               'laws needed at the top': rd['laws needed at the top'], 'crossings': rd['middle layers'],
               'strict at height 3': rd['top bound'] and rd['laws needed at the top'] == len(laws)
               and all(m['bound'] == m['crossing triples'] for m in rd['middle layers']),
               'one held distinction': g, 'held pair: laws reached': gp['laws reached by the proposal (breadth-first)']}
        out.append(row); print(json.dumps(row), flush=True)
    json.dump({'classes': out, 'seconds': round(time.time() - t0, 1)},
              open(HERE / ('out/strict_h3.json' if src == 'strict_open.json' else 'out/strict_h3_' + src.replace('strict_open_', '')), 'w'), indent=1)
