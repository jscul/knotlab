"""control.py: two controls on every sample whose tower could not complete beside its neighbours (neighbours before the
layer).  TOWER-AMONG-20261203-001.

  order   the same tower grown first, whole, then the same neighbours proposed in their sampled order, each through the
          gate: the tower completes by construction; how many neighbours are refused (the advisor's F4: first come,
          first kept; a sample where none is refused would contradict it);
  laying  the grown stage read under TAKE-UP's laying rule (A340): a relation the stage implies of the knot's own shape
          is laid as a knot instead of refusing; a bond of another shape, a tie or a frozen distinction still refuses.
          Does the tower complete under that rule?
Usage: control.py IN.jsonl OUT.json"""
import sys, json
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import among as am
import takeup as tk


def main(inp, outp):
    rows = [json.loads(l) for l in open(HERE / inp)]
    fails = [d for d in rows if d['when'] == 'before' and not d['grown stage faithful']]
    res = Counter(); per = []
    cache = {}
    for d in fails:
        h = d['h']
        if h not in cache:
            cache[h] = am.copies(h)
        laws_up, n_up, cps = cache[h]
        knots = list(laws_up); refused = 0
        for t in d['neighbours']:
            t = tuple(t)
            if am.faithful(knots + [t]):
                knots.append(t)
            else:
                refused += 1
        S = list(laws_up) + [tuple(t) for t in d['neighbours']]
        V, T = am.compact(S)
        kept, up, why = tk.gate('take', V, T[:-1], T[-1])
        res[('neighbours refused when the tower comes first', min(refused, 3))] += 1
        res[('laying rule', why)] += 1
        per.append({'h': h, 'weighting': d['weighting'], 'b': d['b'], 'k': d['k'], 'seed': d['seed'],
                    'refused when the tower comes first': refused, 'laying rule': why, 'knots laid': len(up)})
    out = {'input': inp, 'failing samples': len(fails), 'tally': {' | '.join(map(str, k)): v for k, v in sorted(res.items(), key=str)},
           'samples': per}
    json.dump(out, open(HERE / outp, 'w'), indent=1)
    print(json.dumps(out['tally'], indent=1))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
