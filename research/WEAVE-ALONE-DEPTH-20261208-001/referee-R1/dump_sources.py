"""Referee: call same_payer_replay.sources() once (permitted by the brief) and dump each archive's lower and upper tape
to plain JSON. Nothing else from the author's code is used afterwards."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import same_payer_replay as old  # noqa: E402

out = {}
for n, src in old.sources().items():
    out[str(n)] = {'n': n, 'base': [list(k) for k in src.base],
                   'tape': [[list(p), z, bool(f)] for p, z, f in src.tape]}
(HERE / 'data' / 'sources.json').write_text(json.dumps(out) + '\n')
print({k: (len(v['base']), len(v['tape'])) for k, v in out.items()})
