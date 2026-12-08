"""Referee R1: the advisor's step-to-four control stage (hivemind, 2026-12-08, item g), read with the referee's own code,
and written as a history file so that stock.py can be run on it as a black box.
a, b, c, d, h, q, x, p = 0, 1, 2, 3, 4, 5, 6, 7. Knots (a,b,h), (a,c,h), (a,d,h), (b,c,h), (b,d,h), (c,d,h), (c,d,q),
(a,c,x), (p,q,x), then the write (a,b,p); a closing knot (8, 9, 10) only so that a read at name 8 exists.
"""
import gzip, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mysat import Stage, klass, lots_missed
a, b, c, d, h, q, x, p = range(8)
before = [(a, b, h), (a, c, h), (a, d, h), (b, c, h), (b, d, h), (c, d, h), (c, d, q), (a, c, x), (p, q, x)]
after = before + [(a, b, p)]
out = {}
for label, kn in (('before the write', before), ('after the write', after)):
    st = Stage([tuple(sorted(k)) for k in kn])
    m = st.missed([0, 1, 2, 3]); free = st.parts_free([0, 1, 2, 3])
    out[label] = {'missing': m, 'pairs': len(m) // 2, 'class': klass(m), 'parts_free': free, 'lots': lots_missed(m)}
    st.close()
print(json.dumps(out, indent=1))
(HERE / 'control' / 'control_mine.json').write_text(json.dumps(out, indent=1) + '\n')
hist = {'start': [list(after[0])], 'accepted': [list(k) for k in after[1:]] + [[8, 9, 10]]}
(HERE / 'control' / 'step_to_four.json.gz').write_bytes(gzip.compress(json.dumps(hist).encode()))
