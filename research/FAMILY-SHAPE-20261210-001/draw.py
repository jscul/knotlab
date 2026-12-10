"""Draw members of the family with no common name under the count-once weighting: the counting-once study's Metropolis
chain (even on single-write faithful stages using every name, any number of knots), storing the stage every EVERY steps
in the second half. START is sparse (disjoint knots; the default), star (a one-name stage) or tri:A,B,C (the confined
ladder's base stage for a three-part split with those sizes).
Usage: python draw.py N STEPS EVERY SEED OUT.json [START]"""
from pathlib import Path
import json
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/COUNT-ONCE-20261210-001'))
import sampler as S   # noqa: E402

n, steps, every, seed, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
rng = random.Random(seed)
start = sys.argv[6] if len(sys.argv) > 6 else 'sparse'
if start == 'sparse':
    K0 = S.sparse(n, rng)
elif start == 'star':
    K0 = S.star(n, rng)
else:
    sa, sb, sc = sorted(int(x) for x in start[4:].split(','))
    names = list(range(n)); rng.shuffle(names)
    A, B, C = names[:sa], names[sa:sa + sb], names[sa + sb:]
    K0 = [tuple(sorted((A[i % sa], B[i % sb], z))) for i, z in enumerate(C)]
ch = S.CountOnce(K0, n, seed)
stages = []
for i in range(steps):
    ch.step()
    if i >= steps // 2 and i % every == 0:
        stages.append([list(k) for k in ch.K])
Path(out).write_text(json.dumps({'n': n, 'steps': steps, 'seed': seed, 'start': start, 'stages': stages}) + '\n')
print(n, len(stages), sum(len(s) for s in stages) / len(stages))
