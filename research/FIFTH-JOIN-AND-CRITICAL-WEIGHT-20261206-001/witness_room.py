"""Count actual lower step balls occupied by the already published sixteen causes."""
from collections import Counter, deque
from itertools import combinations
import gzip
import json
from pathlib import Path

here = Path(__file__).resolve().parent
repo = here.parents[1]
study = 'ROUGH-CLOSING-WEIGHTS-20261206-001'
proof, = (repo / 'proofs' / (study+'W')).glob('*/history.json')
history = json.loads(proof.read_text())
with gzip.open(repo / history['source']) as f:
    tape = json.load(f)['knots']
with gzip.open(repo / history['full_receipt']) as f:
    paid = json.load(f)
lower = [tuple(row) for row in tape[:397]]
center = paid['conditional_route_row']['shared']
neighbors = {}
for row in lower:
    for u, v in combinations(row,2):
        neighbors.setdefault(u,set()).add(v)
        neighbors.setdefault(v,set()).add(u)
steps = {center: 0}
todo = deque([center])
while todo:
    u = todo.popleft()
    for v in neighbors[u]:
        if v not in steps:
            steps[v]=steps[u]+1
            todo.append(v)
assert len(steps)==320
indices = sorted(map(int,history['sixteen_lower_omissions']))
assert [list(lower[i]) for i in indices]==[history['sixteen_lower_omissions'][str(i)] for i in indices]
cover = max(steps[u] for i in indices for u in lower[i])
meet = max(min(steps[u] for u in lower[i]) for i in indices)
rows = []
for r in range(1,cover+1):
    ball={v for v in steps if steps[v]<=r}
    full=[i for i,row in enumerate(lower) if set(row)<=ball]
    count=sum(i in full for i in indices)
    assert len(full)<=2*len(ball)-4
    rows.append(dict(radius=r,names=len(ball),all_lower_knots_inside=len(full),named_causes_inside=count))
print(json.dumps(dict(shared_original=center,total_lower_names=320,total_lower_knots=397,
                      cause_rows=indices,cause_names=len({u for i in indices for u in lower[i]}),
                      least_radius_touching_each=meet,least_radius_containing_all=cover,balls=rows),indent=2))
