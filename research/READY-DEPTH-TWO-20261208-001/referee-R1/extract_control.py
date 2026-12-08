"""Referee R1, claim 5: dump the archived 47- and 139-original sources (base knots and tape) to JSON, as data only.

Runs the archived loader (research/RANDOM-UPPER-JOIN-20261206-001/alternatives/same_payer_replay.sources, which asserts
the archive hashes) in this separate process; no check is made here. Run from the repository root.
"""
import json
import sys
from pathlib import Path

ROOT = Path('/home/jscul/p-vs-np-contact-first')
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import same_payer_replay as old  # noqa: E402

out = {}
for n, src in old.sources().items():
    out[str(n)] = {'base': [sorted(k) for k in src.base],
                   'tape': [[list(p), z, bool(f)] for p, z, f in src.tape]}
(Path(__file__).resolve().parent / 'control_sources.json').write_text(json.dumps(out) + '\n')
print({k: (len(v['base']), len(v['tape'])) for k, v in out.items()})
