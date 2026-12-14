"""Replay the four additional cuts at 26 and every mixed candidate for the older six."""
import sys, json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parents[1]/'OFFERED-RETURNS-20261214-001'/'checks'),str(here.parent/'reaches')]
import rows,scan
base,book=scan.C.seed()
d=json.loads((here.parent/'reaches/discovery.json').read_text())
added=[scan.actual_candidate(book.entries[0],e) for e in d['candidates'][134:]]
if '--pilot' in sys.argv:added=added[:1]
out=rows.collect(added)
assert all(e['size']==26 for e in out['tables'])
print(json.dumps(out,indent=2))
