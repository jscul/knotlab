"""Referee R1: is "S's bits + mean free names over distinct patterns" one constant across histories? (own reader)

Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/FIX-PATTERNS-20261210-001/referee-R1/ref_free.py OUT.json HIST N1 N2 ...
"""
from math import log2
from pathlib import Path
import json
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_read as RR   # noqa: E402


def main():
    outp, hp = sys.argv[1], sys.argv[2]
    Ns = [int(x) for x in sys.argv[3:]]
    seq = RR.load(hp)
    res = []
    for N in Ns:
        t0 = time.time()
        knots, _ = RR.stage(seq, N)
        R, _ = RR.words_dfs(knots)
        pats, one, two, three = RR.enum_patterns(knots)
        free = [sum(1 for j in range(RR.M) if not (b[2 * j] or b[2 * j + 1])) for b in pats]
        sz = [int(RR.set_of(b, two, three).sum()) for b in pats]
        tot = sum(sz)
        ml = float(np.mean(np.log2(sz)))
        lR = log2(len(R))
        r = {'hist': Path(hp).name, 'N': N, 'two_S_knots': len(two), 'words': int(len(R)), 'S_bits': RR.M - lR,
             'patterns': len(pats), 'mean_free_patterns': float(np.mean(free)),
             'S_bits_plus_mean_free': RR.M - lR + float(np.mean(free)), 'overlap_patterns': log2(tot) - lR,
             'mean_log2_size': ml, 'S_bits_plus_mean_log2_size': RR.M - lR + ml,
             'seconds': round(time.time() - t0, 1)}
        print(json.dumps(r), flush=True)
        res.append(r)
        Path(outp).write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
