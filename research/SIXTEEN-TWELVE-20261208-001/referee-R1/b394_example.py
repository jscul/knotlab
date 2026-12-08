"""B394's supplied boundary example (proof.md, "Sharpness of the two-slot projection argument"), by the referee's own truth
table: which four-name sets go from 16 words to 12 at which write, and which knots hold how many of their names.
Run from the repository root:
  .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/b394_example.py
"""
from itertools import combinations, product
from pathlib import Path
import json

NAMES = 'rszwmcyuvphk'
BASE = ['rsm', 'cuv', 'zwp']
WRITES = ['zwm', 'cuh', 'chk', 'hky']


def supplied(a):
    return not (a['r'] == a['s'] and a['c'] == a['y']) or (a['z'] == a['w'] == 1 - a['r'])


def states(knots):
    out = []
    for bits in product((0, 1), repeat=len(NAMES)):
        a = dict(zip(NAMES, bits))
        if supplied(a) and all(len({a[x] for x in k}) > 1 for k in knots):
            out.append(a)
    return out


def table(rows, S):
    return {''.join(str(a[x]) for x in S) for a in rows}


def main():
    res = {}
    prefixes = [BASE + WRITES[:j] for j in range(len(WRITES) + 1)]
    rows = [states(p) for p in prefixes]
    # every four-name set (over the names present in the final roster) that goes 16 -> 12 at one write, parts free after
    changes = []
    for S in combinations(NAMES, 4):
        for j in range(1, len(prefixes)):
            b, a = table(rows[j - 1], S), table(rows[j], S)
            if len(b) == 16 and len(a) == 12 and all(len({''.join(w[i] for i in range(4) if i != skip) for w in a}) == 8 for skip in range(4)):
                miss = sorted(set(''.join(map(str, x)) for x in product((0, 1), repeat=4)) - a)
                changes.append({'set': ''.join(S), 'at': WRITES[j - 1], 'holds': len(set(S) & set(WRITES[j - 1])), 'missing': miss})
    res['one_write_16_to_12'] = changes
    # the five-name fact before the closing (h, k, y): h = k and r = s force y = h
    pre = rows[3]
    res['before_closing_h=k_and_r=s_force_y=h'] = all(a['y'] == a['h'] for a in pre if a['h'] == a['k'] and a['r'] == a['s'])
    res['tables'] = {S: [len(table(r, S)) for r in rows] for S in ('rscy', 'rszw', 'rshk')}
    Path(__file__).with_suffix('.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
