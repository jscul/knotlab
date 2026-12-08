"""Beyond the brief's depth three: attachability (i)-(iii) of the archived depth-five construction (depth5.json, eight
constituents) checked by itself with my own code, and the longest route an old write needs (steps.md predicts 8 at
depth five). Every prefix's faithfulness by my SAT-cover check.
Run from the repository root (four threads):
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_depth5.py
"""
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib  # noqa: E402
from check_planted import build_pattern, pattern_checks  # noqa: E402


def main():
    t0 = time.time()
    d, seq, upper, upper_fresh, lower_set = build_pattern('depth5.json')
    m = len(d['modules'])
    out = {'modules': m, 'lower_matches_archive': set(seq) == lower_set and len(seq) == len(lower_set),
           'lower': len(seq), 'expected_lower': 56 * m - 2, 'upper': len(upper), 'expected_upper': 12 * m - 2,
           'upper_fresh': sum(upper_fresh), 'expected_upper_fresh': 8 * m - 1,
           'shared_original': d['shared_original']}
    print(out, flush=True)
    res = pattern_checks(seq, upper, faith=rlib.Faith(seed=5, start_states=240))
    out.update(res)
    out['seconds'] = round(time.time() - t0, 1)
    print({k: v for k, v in out.items()}, flush=True)
    (HERE / 'check_depth5.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
