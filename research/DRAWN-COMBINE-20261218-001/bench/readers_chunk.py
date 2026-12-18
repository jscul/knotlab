"""DRAWN-COMBINE-20261218-001, added after the freeze (compute only): the frozen `readers` phase of
search.py run on the I-th of N subsets of the joint classes (class number mod N), each in its own
process, because one process for all 69 classes of `seven` reached its 8 GB cap.  Writes
out/readers_<prep>_<I>.json; `combine` merges them into out/readers_<prep>.json."""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import search  # noqa: E402

OUT = HERE / 'out'
prep = sys.argv[1]
if sys.argv[2] == 'combine':
    parts = sorted(OUT.glob('readers_%s_[0-9]*.json' % prep))
    rows = [r for p in parts for r in json.loads(p.read_text())['rows']]
    rows.sort(key=lambda r: r['class'])
    pattern = lambda v, key: v['S'][key] and v['a'][key] and v['b'][key] and v['ab'][key] is False
    summ = dict(prep=prep, chunks=len(parts), classes=len(rows),
                readers_confirmed=all(pattern(v, 'pays') for row in rows for v in row['readers'].values()),
                readers_checked=sum(len(row['readers']) for row in rows),
                five_payment_test_agrees=all(pattern(v, 'pays') for row in rows for v in row['five'].values()),
                single_payments_confirmed=all(pattern(v, 'legal') for row in rows for v in row['pays'].values()),
                single_payments_checked=sum(len(row['pays']) for row in rows),
                readers_in_turn_confirmed=all(pattern(v, 'pays') for row in rows for v in row['together'].values()),
                readers_in_turn_checked=sum(len(row['together']) for row in rows),
                readers_in_turn_from_the_table_only=sum(row['together_from_the_table_only'] for row in rows))
    (OUT / ('readers_%s.json' % prep)).write_text(json.dumps(dict(summary=summ, rows=rows), indent=1, sort_keys=True))
    print(json.dumps(summ, indent=1))
    sys.exit()
I, N = int(sys.argv[2]), int(sys.argv[3])
res = search.load('search_%s.json' % prep)
res['rows'] = [r for r in res['rows'] if r['joint'] and r['class'] % N == I]
tmp = OUT / ('_readers_%s_%d' % (prep, I))
tmp.mkdir(exist_ok=True)
(tmp / ('search_%s.json' % prep)).write_text(json.dumps(res))
search.OUT = tmp
search.readers_phase(prep)
shutil.move(str(tmp / ('readers_%s.json' % prep)), str(OUT / ('readers_%s_%d.json' % (prep, I))))
(tmp / ('search_%s.json' % prep)).unlink()
tmp.rmdir()
