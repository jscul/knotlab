"""MEMORY-LIFETIME-20261218-001: are the variation starts UP2 (501, 525) and UQ2 (501, 549) renamings
of the main starts UP (490, 514) and UQ (490, 538) just after the choice?  Writes out/startcheck.json."""
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core as C  # noqa: E402
w0, s = C.world_S()
W = {k: w0.pay(*p) for k, p in dict(UP=(490, 514), UQ=(490, 538), UP2=(501, 525), UQ2=(501, 549)).items()}
P = {k: [C.Part(f) for f in w.factors] for k, w in W.items()}
res = {}
for a, b in (('UP', 'UP2'), ('UQ', 'UQ2'), ('UP', 'UQ'), ('UP2', 'UQ2')):
    res['%s against %s' % (a, b)] = C.renamings(P[a], P[b])
res['descendant parts'] = {k: sorted((p.n for p in ps if p.names & set(x for x, X in W[k].lineage.items() if X in C.ISS)), reverse=True) for k, ps in P.items()}
print(res)
(HERE / 'out' / 'startcheck.json').write_text(json.dumps(res, indent=1))
