"""batch_a.py: run half (a) over cells and write one JSON line per sample.  TOWER-AMONG-20261203-001.
Seeds: sample s of a cell uses seed 20261203 * 1000 + s (the same seeds in every cell, so cells differ only by k, the
weighting, b and the order).
Usage: batch_a.py H SAMPLES OUT [WHEN] [KS] [WEIGHTINGS] [NEIGHBOUR-CADENCE]
  (KS like 1,2,4,8,16; WEIGHTINGS like one:0.3,one:0.6; NEIGHBOUR-CADENCE each or batch)"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_a

if __name__ == '__main__':
    h, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    when = sys.argv[4] if len(sys.argv) > 4 else 'before'
    ks = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else [1, 2, 4, 8, 16]
    ws = [(w.split(':')[0], float(w.split(':')[1])) for w in sys.argv[6].split(',')] if len(sys.argv) > 6 else \
        [('one', 0.3), ('one', 0.6), ('pair', 0.3), ('pair', 0.6)]
    nbc = sys.argv[7] if len(sys.argv) > 7 else 'each'
    done = set()
    p = HERE / out
    if p.exists():
        for line in open(p):
            d = json.loads(line); done.add((d['k'], d['weighting'], d['b'], d['seed']))
    with open(p, 'a') as f:
        for w, b in ws:
            for k in ks:
                for s in range(n):
                    seed = 20261203 * 1000 + s
                    if (k, w, b, seed) in done:
                        continue
                    d = run_a.sample(h, k, w, b, seed, when, nb_cadence=nbc)
                    f.write(json.dumps(d) + '\n'); f.flush()
