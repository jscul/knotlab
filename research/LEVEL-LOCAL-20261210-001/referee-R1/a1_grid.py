"""Referee: word counts of the sets from 75, 100, 150 and 300 at 150, 300, 600 and 1,200 names, by my own reader."""
import sys, json, time
sys.path.insert(0, 'research/LEVEL-LOCAL-20261210-001/referee-R1')
import rr
SETS = {'from 75': 75, 'from 100': 100, 'from 150': 150, 'from 300': 300}
out = {}
for tag in sys.argv[2:]:
    start, acc = rr.load(tag)
    t = time.time(); r = {}
    for N in (150, 300, 600, 1200):
        kn, b = rr.stage(start, acc, N)
        if kn is None:
            r[N] = None; continue
        names = {v for k in kn for v in k}
        r[N] = {'births': b, 'knots': len(kn)}
        for name, s0 in SETS.items():
            W = list(range(s0, s0 + 16))
            if not all(v in names for v in W):
                r[N][name] = None; continue
            r[N][name] = len(rr.words(kn, W))
    out[tag] = r
    print(tag, round(time.time() - t, 1), flush=True)
    json.dump(out, open(sys.argv[1], 'w'))
