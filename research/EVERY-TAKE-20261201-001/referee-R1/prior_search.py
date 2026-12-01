"""Save the object-index searches used to identify earlier results."""
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
EPICS=('ONE-BLOCK-20261201-001','OUTSIDE-TAKE-20261201-001','TWO-STACK-20261130-001','HOLDER-LAW-20261201-001')
QUERIES=('crossing strict bound triples shared block','branching choices weights meeting rule histories',
         'disjoint sign-bearing blocks')
data=[]
for epic,query in [*((e,'') for e in EPICS),*(('',q) for q in QUERIES)]:
    args=['scripts/track.py','objects','--limit','8','--json']
    if epic: args+=['--epic',epic]
    if query: args+=[query]
    rows=json.loads(subprocess.check_output([sys.executable,'-B',*args],cwd=ROOT))['index']
    selected=[dict(id=r['id'],record=r['record']) for r in rows]
    data.append(dict(arguments=args,results=selected))
(HERE/'prior_objects.json').write_text(json.dumps(data,indent=2)+'\n')
