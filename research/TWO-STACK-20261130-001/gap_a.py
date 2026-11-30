"""gap_a.py OUT.json: the advisor's Gap A, a strict bound triple on a stage that is not connected.  TWO-STACK-20261130-001.
On (0,1,2) (0,3,4) (1,3,5) (2,4,5) (6,7,8): the strict bound triples (ONE-RULE's strict_blocks.py) and the laws each needs."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'ONE-RULE-20261130-001'))
import strict_blocks as SB
S = ((0, 1, 2), (0, 3, 4), (1, 3, 5), (2, 4, 5), (6, 7, 8))
r = SB.bound_triples(S, 'maj', n_start=5)
out = {'stage': [list(k) for k in S], 'strict bound triples': len(r['bound triples']), 'triples': r['bound triples']}
json.dump(out, open(sys.argv[1], 'w'), indent=1); print(json.dumps({'strict bound triples': out['strict bound triples'],
      'laws needed': sorted({tuple(t['laws needed']) for t in r['bound triples']})}))
