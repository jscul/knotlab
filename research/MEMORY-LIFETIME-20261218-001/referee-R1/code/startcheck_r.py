"""Referee R1: are the branch states from the second pair of each class (UP2 = (501, 525),
UQ2 = (501, 549)) renamings of those from (490, 514) and (490, 538)?  Exact, by renaming classes of
all parts.  Writes out/startcheck_r.json."""
from collections import Counter
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcore as R  # noqa: E402
reg = R.Registry()
w0, s = R.world_S()
key = lambda w: Counter(reg.cid(f) for f in w.parts)
st = {k: key(w0.pay(*p)) for k, p in dict(UP=(490, 514), UQ=(490, 538), UP2=(501, 525), UQ2=(501, 549)).items()}
res = {'UP2 renaming of UP': st['UP2'] == st['UP'], 'UQ2 renaming of UQ': st['UQ2'] == st['UQ'],
       'UP renaming of UQ': st['UP'] == st['UQ'],
       'descendant part sizes': {k: sorted((reg.part(f).n for f in w0.pay(*p).parts if next(iter(R.law.menu(f)[0])) in w0.lin or next(iter(R.law.menu(f)[0])) >= R.fname(w0.k)), reverse=True)
                                 for k, p in dict(UP=(490, 514), UQ=(490, 538), UP2=(501, 525), UQ2=(501, 549)).items()}}
(HERE.parent / 'out' / 'startcheck_r.json').write_text(json.dumps(res, indent=1))
print(res)
