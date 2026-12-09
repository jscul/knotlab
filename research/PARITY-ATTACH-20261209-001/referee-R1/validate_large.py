"""Referee R1: my large-stage faithfulness scan against the archived reader on old offers to a stored exterior."""
import gzip, json, random, sys
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth
from ref_core import Big
h = json.loads(gzip.decompress((ROOT / 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s1_b1600.json.gz').read_bytes()))
ext = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted'][:150]]
n = len({v for k in ext for v in k})
held = sorted({p for k in ext for p in combinations(k, 2)})
rng = random.Random(3)
agree = refused = tot = 0
have = set(ext)
while tot < 40:
    p = rng.choice(held); z = rng.randrange(n)
    t = tuple(sorted((*p, z)))
    if len(set(t)) < 3 or t in have:
        continue
    tot += 1
    a = growth.faithful(ext + [t])
    bg = Big(ext + [t], seed=tot); b = bg.faithful()[0]; bg.close()
    agree += (a == b); refused += (not a)
print('old offers to a 150-birth walk-law exterior:', tot, 'agree', agree, 'refused by the archived reader', refused)
