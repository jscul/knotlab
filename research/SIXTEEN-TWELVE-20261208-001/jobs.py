"""Part 2's job list, one line per stage: TAPE BIRTHS OUT. Run from the repository root:
  .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/jobs.py > jobs.txt
"""
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = 'research/SIXTEEN-TWELVE-20261208-001/out'
for rule in ('closed', 'open'):
    for s in range(9, 17):
        print(f'research/MISSING-CELLS-20261208-001/tapes/l94_{rule}_s{s}.json 300 {OUT}/l94_{rule}_s{s}.json')
for s in (0, 2, 6, 8, 9, 10, 15, 16):
    p = f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz'
    kn = json.loads(gzip.decompress((ROOT / p).read_bytes()))['accepted']
    births = next(i for i, k in enumerate(kn) if max(k) >= 600)
    print(f'{p} {births} {OUT}/A_c0.9_s{s}.json')
for s in range(8):
    print(f'research/ONE-LAW-CHANCE-20261208-001/histories/A_c0.5_s{s}_b1200.json.gz 1200 {OUT}/A_c0.5_s{s}.json')
