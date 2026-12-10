import json, sys
from carriers_check import groups
def shifted(far, b, m): return sorted({tuple(x + b * k for x in u) for u in far for k in range(m + 1)})
for f in sys.argv[1:]:
    rows = [json.loads(l) for l in open(f)][1:]
    car = [r for r in rows if r.get('carriers')]
    kinds = {}
    streams = []
    for r in car:
        b = r['tpl'][0]; ks = set()
        for c in r['carriers']:
            g6 = groups(shifted(c['far'], b, 6))[0]; g12 = groups(shifted(c['far'], b, 12))[0]
            ks.add('stream' if g6 == g12 else 'growing')
        k = 'stream' if 'stream' in ks else 'growing'
        kinds[k] = kinds.get(k, 0) + 1
        if k == 'stream': streams.append(r['tpl'])
        periods = {(c['r_from'], c['r_period']) for c in r['carriers']}
    print(f, 'carriers', len(car), kinds, 'streams', streams)
    print(' r_from/period set', sorted({(c['r_from'], c['r_period']) for r in car for c in r['carriers']}))
    print(' block sizes', sorted({r['tpl'][0] for r in car}), [sum(1 for r in car if r['tpl'][0]==b) for b in (3,4)])
