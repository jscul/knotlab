"""Beyond the brief: the depth-five construction (depth5.json, 540 writes) planted on the study's control exterior
(seed 1, b = 9/10, 300 births, launch on (11, 104)) with the same checks as check_planted.py.
Run from the repository root (four threads):
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_planted5.py
"""
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib  # noqa: E402
from check_planted import build_pattern, plant, load_history  # noqa: E402


def main():
    t0 = time.time()
    d, seq, upper, _, _ = build_pattern('depth5.json')
    ext = load_history('W0.5_c0.9_s1_b1600.json.gz', 300)
    res = plant(ext, seq, upper, rlib.Faith(seed=17, start_states=200), random.Random(5), launch=(11, 104), gate_sample=4)
    res['seconds'] = round(time.time() - t0, 1)
    print({k: v for k, v in res.items() if k != 'failures'}, len(res['failures']), flush=True)
    (HERE / 'check_planted5.json').write_text(json.dumps(res, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
