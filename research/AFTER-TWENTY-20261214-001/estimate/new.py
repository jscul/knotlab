"""Recompute the three extra marked tables. Compare on whole prepayment words."""
from pathlib import Path
from dataclasses import replace
import sys, json
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root.parents[1]/'OFFERED-RETURNS-20261214-001'/'checks'),str(root.parent/'repeat')]
import rows, tape
ledger=json.loads((root.parent/'reached'/'reachable.json').read_text())
_,book=rows.menu.fresh.reload_candidates(ledger)
for k in ['guardCross20','G24']:
    e=tape.candidate(k)
    same=[x for x in book.entries if rows.figure(x.acting)==rows.figure(e.acting)]
    assert all(rows.C.matching(e.acting,e.paid.pair,x.acting,x.paid.pair) is None for x in same)
    if k=='G24':
        assert not same
        advanced=replace(e,number=126)
marks=[*book.entries[124:126],advanced]
assert [len(x.acting.names) for x in marks]==[22,24,24]
out=rows.collect(marks)
assert [sum(n for _,__,sizes,n in row['exterior'] if len(sizes)==1) for row in out["tables"]]==[75,60,136]
print(json.dumps(out,indent=2))
