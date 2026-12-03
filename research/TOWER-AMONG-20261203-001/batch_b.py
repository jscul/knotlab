"""batch_b.py: half (b) over every pair of roles and the identifications.  TOWER-AMONG-20261203-001.
Height 1: the identity and six seeds of a random place-tree automorphism (at height 1 every permutation of the three
places is one).  Height 2: the identity, three seeds of each of 'tree' and 'random', and two shared groups (identity).
Height 3: the identity and two seeds of 'random'.
Then the other tower pattern (S6, ONE-HELD's second six-law class): S6 with S6 and P6 with S6, heights 1 and 2, the
identity, every role pair, one and two shared groups.
Usage: batch_b.py OUT [patterns]   ('patterns' runs only the S6 part)"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_b

PLAN = {1: [('identity', 0)] + [('tree', s) for s in range(6)],
        2: [('identity', 0)] + [('tree', s) for s in range(3)] + [('random', s) for s in range(3)],
        3: [('identity', 0)] + [('random', s) for s in range(2)]}

if __name__ == '__main__':
    only_patterns = len(sys.argv) > 2 and sys.argv[2] == 'patterns'
    with open(HERE / sys.argv[1], 'w') as f:
        for pa, pb in [('S6', 'S6'), ('P6', 'S6'), ('S6', 'P6')] if only_patterns else []:
            for h in (1, 2):
                for s in range(3):
                    for r in range(3):
                        for roles in ([(s, r)], [(s, r), ((s + 1) % 3, (r + 1) % 3)]):
                            d = run_b.sample(h, roles, 'identity', 0, pa, pb)
                            f.write(json.dumps(d) + '\n'); f.flush()
        for h, plan in ({} if only_patterns else PLAN).items():
            for s in range(3):
                for r in range(3):
                    for phi, seed in plan:
                        d = run_b.sample(h, [(s, r)], phi, seed)
                        f.write(json.dumps(d) + '\n'); f.flush()
                    if h <= 2:
                        d = run_b.sample(h, [(s, r), ((s + 1) % 3, (r + 1) % 3)], 'identity', 0)
                        f.write(json.dumps(d) + '\n'); f.flush()
