"""scan.py: held readings in TOWER-AMONG's sampled stages.  HELD-READING-20261203-001.
A stage holds a bottom block's reading exactly when it holds the three gadget knots on that block with one output (the
gadget is forced, `held.py`).  Counts, over every sampled stage of TOWER-AMONG (the P6^(h+1) numbering, blocks of three
consecutive distinctions), the most gadget knots sharing one block and one third distinction.
Usage: scan.py OUT.json"""
import sys, json, glob
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
tot = 0; most = Counter()
for f in sorted(glob.glob(str(ROOT / 'research/TOWER-AMONG-20261203-001/out/a_h*_*.jsonl'))):
    if '_all' in f:
        continue
    for line in open(f):
        d = json.loads(line); n_up = 3 ** (d['h'] + 2); tot += 1
        N = {tuple(sorted(t)) for t in d['neighbours']}
        best = 0
        for b in range(n_up // 3):
            blk = set(range(3 * b, 3 * b + 3)); outs = Counter()
            for t in N:
                s = set(t)
                if len(s & blk) == 2:
                    outs[next(iter(s - blk))] += 1
            if outs:
                best = max(best, max(outs.values()))
        most[best] += 1
out = {'sampled stages': tot, 'most gadget knots on one block with one output: stages': dict(sorted(most.items())),
       'stages holding a reading': most.get(3, 0)}
json.dump(out, open(HERE / sys.argv[1], 'w'), indent=1); print(out)
