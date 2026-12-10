"""Referee R1, item 4: is the high final share specific to names S's word fixes most?  Control sets of four old names
(born before S): the four with the lowest exact single-name i among names 0-99, and four drawn with equal weight from
names 0-99 (seeded).  Final 1,200-name stage, referee's own reader.
Usage (repository root): .venv/bin/python -B research/FIX-RATE-20261210-001/referee-R1/control4.py KEY"""
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import r1_reader as RR   # noqa: E402

ROOT = HERE.parents[2]
key = sys.argv[1]
h, start, acc = RR.load(ROOT / f'research/LATE-KINDS-20261209-001/histories/{key}.json.gz')
law = RR.names_prefix(start + acc, 1200)
f4 = json.loads((HERE / f'f4_{key}.json').read_text())
ex = {int(k): v for k, v in f4['exact_i'].items()}
old = sorted(v for v in ex if v < 100)
low = sorted(old, key=lambda v: (ex[v], v))[:4]
rnd = random.Random(777).sample(old, 4)
for label, B in (('F4', f4['stored_F4']), ('lowest-i old', low), ('random old', rnd)):
    r = RR.read(law, B)
    print(key, label, B, 'single i', [round(ex[v], 3) for v in B], 'i(B)', round(r['i'], 3), 'E4', round(r['E'][4], 3),
          'H4', round(r['H'][4], 3), 'share', round(r['E'][4] / r['H'][4], 3), flush=True)
