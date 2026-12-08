"""Positive control: the archived three-level join over the 94-original two-constituent lower, read with the
frozen closing reader at caps 12 and 48. Run from the repository root:
  .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/control.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/RUNNING-CLOSINGS-20261207-001/reader'))
from closings import Census   # noqa: E402

SRC = ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/depth3.json'


def main():
    d = json.loads(SRC.read_text())
    out = {}
    for cap in (12, 48):
        C = Census(d['lower'], 94, cap=cap)
        rows = []
        for i, (pair, third, fresh) in enumerate(d['upper'], 1):
            r = C.write((*pair, third), fresh)
            if r is not None:
                rows.append({'birth': i, 'credited': r['credited'], 'depth': r.get('depth'), 'axes': r.get('axes')})
        out[str(cap)] = rows
        print(cap, [(x['birth'], x['depth']) for x in rows], flush=True)
    out['archived_root_axes'] = d['axes']
    (HERE / 'control.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
