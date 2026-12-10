"""The global Metropolis sampler from a sparse start: knots, tau and busiest share in each half (the advisor's P5).
Usage: python global_run.py N STEPS SEED OUT.json"""
from pathlib import Path
from statistics import mean
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sampler as S   # noqa: E402

n, steps, seed, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rng = random.Random(seed)
ch = S.CountOnce(S.sparse(n, rng), n, seed)
reads = []
for i in range(steps):
    ch.step()
    if i % 200 == 0:
        sh = S.shape(ch.K, n); sh['step'] = i; reads.append(sh)
half = [r for r in reads if r['step'] >= steps // 2]
first = [r for r in reads if steps // 4 <= r['step'] < steps // 2]
res = {'n': n, 'steps': steps, 'seed': seed, 'second_half_mean_m': mean(r['knots'] for r in half),
       'second_half_top_share': mean(r['top_share'] for r in half), 'third_quarter_mean_m': mean(r['knots'] for r in first),
       'tau_second_half': {str(t): sum(1 for r in half if r['tau'] == t) for t in (1, 2, 3, 4)}, 'tally': dict(ch.tally)}
Path(out).write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res))
