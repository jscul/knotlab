"""Bootstrap the neighbour-minus-uniform band ratio by start, and the ratios at a common 1,100-name cap.
Run from the repository root: .venv/bin/python -B research/NEIGHBOUR-THIRD-20261208-001/differences.py
"""
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyse as A   # noqa: E402

ROOT = HERE.parents[1]


def main():
    nb = A.read(sorted((HERE / 'census').glob('either_*.json')))
    un = A.read([p for p in sorted((ROOT / 'research/RUNNING-CLOSINGS-20261207-001/census').glob('*.json'))
                 if p.name != 'summary.json' and 'run_139' not in p.name])
    res = {}
    for name, kn, ku in [('bare', lambda n: 'bare' in n, lambda n: n.startswith('run_47')),
                         ('after_ten', lambda n: 'after_ten' in n, lambda n: n.startswith('after10')),
                         ('all', lambda n: True, lambda n: True)]:
        N = [c for n, c, _ in nb if kn(n)]; U = [c for n, c, _ in un if ku(n)]
        rng = random.Random(11); diffs = []
        for _ in range(4000):
            x = A.ratio([rng.choice(N) for _ in N])[2]; y = A.ratio([rng.choice(U) for _ in U])[2]
            if x is not None and y is not None:
                diffs.append(x - y)
        diffs.sort()
        res[name] = {'neighbour': A.ratio(N), 'uniform': A.ratio(U), 'diff_95': (round(diffs[100], 3), round(diffs[3899], 3)),
                     'share_diff_above_0': round(sum(d > 0 for d in diffs) / len(diffs), 3), 'neighbour_boot': A.boot(N)}

    def capped(ts, cap):
        a = b = 0
        for n, c, d in ts:
            for r in d['closings']:
                if r['depth'] >= 2 and r['birth'] <= 10:
                    continue
                if 300 < r['n'] <= 600:
                    a += 1
                elif 600 < r['n'] <= cap:
                    b += 1
        return a, b, round(b / a, 3)
    res['cap1100'] = {'neighbour': capped(nb, 1100), 'uniform': capped(un, 1100)}
    (HERE / 'differences.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
