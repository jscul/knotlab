"""Footprint of the draw on every stored tape (own code): for each accepted old birth after the start,
how many of the new knot's three pairs already shared a knot. The 'either' rule forces at least two
(payer held, third shares a knot with a payer name); the uniform rule needs only the payer.
Also counts the fresh births whose payer pair was not held (should be none under either rule)."""
import json, os, glob
from collections import Counter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
H = os.path.dirname(os.path.abspath(__file__))
def run(path, skip):
    d = json.load(open(path))
    base = [tuple(k) for k in d['base']]
    acc = d['accepted']
    held = set()
    def add(k):
        a, b, c = sorted(k)
        held.update({(a, b), (a, c), (b, c)})
    for k in base: add(k)
    cnt = Counter(); fresh_bad = 0
    for i, (k, kind) in enumerate(acc):
        a, b, c = sorted(k)
        h = sum(p in held for p in ((a, b), (a, c), (b, c)))
        if i >= skip:
            if kind == 'old':
                cnt[h] += 1
            else:
                n = max(k)
                fresh_bad += ((min(a, b), sorted(k)[1]) not in held)
        add(k)
    return dict(cnt), fresh_bad
out = {}
for p in sorted(glob.glob(f'{ROOT}/research/NEIGHBOUR-THIRD-20261208-001/tapes/*.json')):
    d = json.load(open(p)); skip = 10 if d['start'] == 'after_ten' else 0
    out[os.path.basename(p)] = run(p, skip)
for p in sorted(glob.glob(f'{ROOT}/research/RUNNING-CLOSINGS-20261207-001/tapes/after10_s*.json')):
    out['uniform_' + os.path.basename(p)] = run(p, 10)
for k, v in out.items(): print(k, 'old births by held pairs before:', v[0], 'fresh with unheld payer:', v[1])
json.dump(out, open(os.path.join(H, 'footprint.json'), 'w'), indent=1)
