"""Referee R2, point 2 (second clock): the sub-stage induced on an order's first N names (every knot of the 1,200-name
stage whose three names are among them), N = 150, 300, 600, 1,200, for the law's order and the same reversed uniform
peeling as p2_clock.py (same seed), read for the law's names 100-115 and the peel's own names 100-115.
Run from the repository root:  .venv/bin/python -B .../referee-R2/p2b_induced.py OUT.json NAME [NAME ...]
"""
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2lib as R  # noqa: E402
from p2_clock import read, SIZES  # noqa: E402


def induced(K, rank, n):
    first = {v for v, r in rank.items() if r < n}
    return [k for k in K if set(k) <= first]


def main():
    outp = Path(sys.argv[1])
    out = json.loads(outp.read_text()) if outp.exists() else {}
    for name in sys.argv[2:]:
        if name in out:
            continue
        t0 = time.time()
        K = R.prefix_names(R.load(name), 1200)
        seed = int(name.split('_')[1])
        law_rank = R.birth_rank(K)
        W_law = sorted(v for v, r in law_rank.items() if 100 <= r < 116)
        peel = R.peel_order_lazy(K, random.Random(f'r2-bigpeel-{seed}'))
        rank = R.birth_rank(peel)
        W_ord = sorted(v for v, r in rank.items() if 100 <= r < 116)
        rec = {'law_induced': {}, 'peel_induced': {}}
        for n in SIZES:
            rec['law_induced'][str(n)] = read(induced(K, law_rank, n), W_law)
            P = induced(K, rank, n)
            rec['peel_induced'][str(n)] = {'law_set': read(P, W_law), 'own_set': read(P, W_ord)}
        rec['seconds'] = round(time.time() - t0, 1)
        out[name] = rec
        outp.write_text(json.dumps(out) + '\n')
        print(name, rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
