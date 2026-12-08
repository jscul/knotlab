"""Referee R1: do the parts of the archived (paid) depth-two joins share measured originals, as every ready record here does?

Reader (black box) along the archived tapes; prints each archived join's two parts' readings and their shared originals.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/jscul/p-vs-np-contact-first')
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/reader'))
from growing import Growing  # noqa: E402

src = json.loads((HERE / 'control_sources.json').read_text())
want = {'47': {10: (4, 8)}, '139': {10: (4, 8), 20: (14, 18)}}
out = []
for key, cases in want.items():
    base = [tuple(k) for k in src[key]['base']]
    tape = [tuple(sorted((*p, z))) for p, z, f in src[key]['tape']]
    reader = Growing(base, int(key))
    credits = {}
    for i, k in enumerate(tape[:max(cases)], 1):
        o = reader.write(k, max(k) == reader.n)
        if o is not None and o['credited']:
            credits[i] = {'free': o['free'], 'axes': list(o['axes']), 'word': o['word'], 'causes': list(o['causes']),
                          'operands': list(o['operands']), 'depth': o['depth']}
    for at, (a, b) in cases.items():
        P, Q = credits[a], credits[b]
        sp, sq = set(P['axes'][:-1]), set(Q['axes'][:-1])
        out.append({'n': int(key), 'birth': at, 'parts': (a, b), 'P': P, 'Q': Q, 'shared_originals': sorted(sp & sq)})
        print(json.dumps(out[-1]), flush=True)
(HERE / 'control_overlap.json').write_text(json.dumps(out, indent=1) + '\n')
