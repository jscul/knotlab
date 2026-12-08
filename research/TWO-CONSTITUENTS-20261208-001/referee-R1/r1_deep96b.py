"""Referee R1, item 6 supplement: the reading the frozen reader itself credits at depth two on closed seed 1 birth 96
when its support book is widened to cap 48 (found by r1_reader96.py, frozen reader run as a black box), put through the
referee's own exact checks (r1_deep.check).  Parents: every earlier credited closing of either operand is omitted alone.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/referee-R1/r1_deep96b.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from r1_deep import check   # noqa: E402  (referee's own)

r48 = json.loads((HERE / 'reader96.json').read_text())['48']['probe_96']
cen = json.loads((HERE.parent / 'census/closed_s1.json').read_text())
parents = sorted(r['birth'] for r in cen['closings'] if r['birth'] < 96 and r['free'] in (101, 108))
case = {'label': 'closed s1 birth 96, reader at cap 48', 'arm': 'closed', 'seed': 1, 'birth': 96,
        'operands': r48['operands'], 'free': r48['free'], 'axes': r48['axes'], 'word': r48['word'],
        'causes': r48['causes'], 'parents': parents}
res = check(case)
(HERE / 'deep96b.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
