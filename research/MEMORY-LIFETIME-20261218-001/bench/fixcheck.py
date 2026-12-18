"""MEMORY-LIFETIME-20261218-001, step 1 check: after every fixing draw, is any pair of the branch's
erasing classes still legal?  Writes bench/out/fixcheck.json."""
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core as C  # noqa: E402

d = json.loads((HERE / 'out' / 'step1.json').read_text())
w0, s = C.world_S()
lab = {x: '%s.%s' % k for k, g in s['groups'].items() for x in g}
res = {}
for b, pair in (('1', (490, 514)), ('2', (490, 538))):
    wb = w0.pay(*pair)
    z0 = C.first_name(w0.k)
    for z in range(z0, z0 + 6):
        lab[z] = 'Z1'
    cls = d['branch ' + b]['classes']
    erase = [tuple(c['groups']) for c in cls if c['desc'] and c['erasing']]
    names = {}
    for x, g in lab.items():
        names.setdefault(g, []).append(x)
    rows = []
    for c in cls:
        if not (c['desc'] and not c['erasing'] and c['after_settled']):
            continue
        o = wb.pay(*c['pair'])
        live = set(o.lineage)
        legal = 0
        tried = 0
        for g1, g2 in erase:
            for x in names[g1]:
                for y in names[g2]:
                    if x == y or x not in live or y not in live:
                        continue
                    tried += 1
                    try:
                        i = o.factor_of(x)
                    except KeyError:
                        continue
                    adj = o.menus()[i][0]
                    if y in adj and adj[x] >> y & 1:
                        legal += 1
        rows.append(dict(fixing=c['groups'], erasing_pairs_tried=tried, still_legal=legal))
    res['branch ' + b] = dict(erasing_classes=erase, after_each_fixing_class=rows,
                              all_refused=all(r['still_legal'] == 0 for r in rows))
    print(b, res['branch ' + b]['all_refused'], [(r['fixing'], r['erasing_pairs_tried'], r['still_legal']) for r in rows][:4])
(HERE / 'out' / 'fixcheck.json').write_text(json.dumps(res, indent=1))
