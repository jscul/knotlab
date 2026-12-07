"""Read the four recorded six-name groups and check ordinary seed step counts."""

from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

source=Path(__file__).with_name('small_controls.json')
raw=source.read_bytes()
rows=json.loads(raw)['bounded_schedule_four_periods']['rows']
adjacent=defaultdict(set)
for row in rows:
    for a,b in combinations(row,2):
        adjacent[a].add(b)
        adjacent[b].add(a)
steps={v:0 for v in rows[0]}
pending=deque(steps)
while pending:
    v=pending.popleft()
    for w in adjacent[v]:
        if w not in steps:
            steps[w]=steps[v]+1
            pending.append(w)
shells=Counter(steps.values())
assert shells=={0:3,1:9,2:6,3:6,4:6}
assert all(steps[v]==1+(v-6)//6 for v in range(6,30))
assert all(sum(d<=r for d in steps.values())==6*r+6 for r in range(1,5))
print(json.dumps({'source_sha256':sha256(raw).hexdigest(),'seed':rows[0],'written_knots':len(rows),
                  'step_shells':dict(sorted(shells.items())),'positive_radius_balls':[12,18,24,30]},indent=2))
