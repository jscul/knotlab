"""Known answer for the rate reader: on each of the 16 stored histories at read 200, `rate_by_size.read_kind` must list every
native five-name set the pinned-parity census found there (`FIVE-LEAST-20261209-001/out/native.json`). Sets it lists beyond
those (pins outside names 0 to 99, or names of a tied class the census did not grade) are counted too.
Run from the repository root:
  .venv/bin/python -B research/KIND-RATE-20261209-001/control_native.py HISTORY OUT.json
"""
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
import rate_by_size as R   # noqa: E402
import native as N   # noqa: E402


def main():
    h, out = sys.argv[1], sys.argv[2]
    st, acc = N.history(h)
    kn = st + acc
    kn = kn[:next(i for i, k in enumerate(kn) if max(k) >= 200)]
    ks, other, nrows, least = R.read_kind(kn, random.Random(1))
    found = {tuple(x['set']) for x in ks}
    nat = [tuple(r['set']) for r in json.loads((ROOT / 'research/FIVE-LEAST-20261209-001/out/native.json').read_text()) if r['history'] == h]
    res = {'history': h, 'native': len(nat), 'native_found': sum(s in found for s in nat), 'listed': len(found),
           'listed_beyond_native': len(found - set(nat)), 'missed': [list(s) for s in nat if s not in found], 'least_rows': least}
    Path(out).write_text(json.dumps(res) + '\n')
    print(res, flush=True)


if __name__ == '__main__':
    main()
