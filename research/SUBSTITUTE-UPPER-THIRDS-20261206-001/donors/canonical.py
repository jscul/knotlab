"""Run the canonical CLI on the exact projected relations in the four example receipts."""

import json
import os
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
selected={(47,4,22,'alternate'),(47,8,22,'cases'),(139,4,20,'cases'),(139,14,129,'transported')}
credits=json.loads((HERE/'credits.json').read_text())
results=[]
for r in credits['rows']:
    for q in r['routes']:
        key=(r['n'],r['age'],r['third'],q['route'])
        if key not in selected:continue
        profile=q['readings'][-1]
        names=['v'+str(i) for i in profile['axes']]
        words=profile['lost_words']
        formula='; '.join(' '.join(('-' if b=='1' else '')+v for v,b in zip(names,w,strict=True)) for w in words)
        cmd=[sys.executable,'-B','-m','knotlab','check','--cnf='+formula,'--loops',*names[:-1],
             '--contact',names[-1],'--json']
        checked=subprocess.run(cmd,cwd=ROOT,env=dict(os.environ,PYTHONPATH='tools'),check=True,capture_output=True,text=True)
        answer=json.loads(checked.stdout)
        assert answer['is_knot'] and answer['minimum_width']==len(names) and len(answer['allowed'])==(1<<len(names))-2
        assert not set(answer['allowed']).intersection(words)
        results.append({'case':key,'literal_projected_clauses':formula,'allowed_count':len(answer.pop('allowed')),'canonical':answer})
assert len(results)==len(selected)
(HERE/'canonical.json').write_text(json.dumps(results,indent=2)+'\n')
print([(r['case'],r['allowed_count']) for r in results])
