"""DRAWN-COMBINE-20261218-001, added after the freeze: paid confirmation of a sample of the
joint effects found with the within copy in the transfer (wT), whose search read verdicts from the
table only.  The sample is every tenth wT class with a joint effect on a reader, taken in class
order (a stated rule, no seed needed); for each, the four-payment reader on that six at the four
states, each on a fresh copy.  Writes out/wt_confirm.json."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import search  # noqa: E402

S, law = search.S, search.law
B = search.base('wT')
h, k, groups = B['h'], B['k'], B['groups']
first = S.first_name(k)
rows = [r for r in search.load('search_wT.json')['rows'] if any(j[0] == 'six' for j in r['joint'])]
out = []
for r in rows[::10]:
    a, b = tuple(r['a']), tuple(r['b'])
    ha = law.step(h, a, first)[0]
    hb = law.step(h, b, first)[0]
    hab = law.step(ha, b, first + 6)[0]
    states = dict(S=(h, first), a=(ha, first + 6), b=(hb, first + 6), ab=(hab, first + 12))
    for j in r['joint']:
        if j[0] != 'six':
            continue
        v = {t: search.reader(H, n0, groups[int(j[1])])['pays'] for t, (H, n0) in states.items()}
        out.append(dict(cls=r['class'], a=r['a'], b=r['b'], six=j[1], paid=v,
                        confirmed=v['S'] and v['a'] and v['b'] and not v['ab']))
summ = dict(classes_with_a_reader_effect=len(rows), sampled_classes=len(rows[::10]), readers=len(out),
            all_confirmed=all(o['confirmed'] for o in out))
(HERE / 'out' / 'wt_confirm.json').write_text(json.dumps(dict(summary=summ, rows=out), indent=1))
print(json.dumps(summ))
