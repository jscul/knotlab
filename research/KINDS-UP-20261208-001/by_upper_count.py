"""Not frozen, added at the close (A475's registered challenge, the advisor's first check): the share of implied knots
missing two or more pairs, by size and by the number of upper-born names in the set, pooled within each arm, unweighted
and weighted by one over pairs. Run from the repository root:
  .venv/bin/python -B research/KINDS-UP-20261208-001/by_upper_count.py
"""
from collections import defaultdict
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def main():
    rows = json.loads((HERE / 'implied_knots.json').read_text())
    out = defaultdict(dict)
    for arm in sorted({r['arm'] for r in rows}):
        for n in range(4, 8):
            line = {}
            for u in range(0, n + 1):
                ks = [r for r in rows if r['arm'] == arm and r['size'] == n and r['upper_born'] == u]
                if len(ks) < 10:
                    continue
                multi = sum(1 for r in ks if r['pairs'] >= 2)
                w = sum(1 / r['pairs'] for r in ks)
                line[u] = {'n': len(ks), 'multi': multi, 'share': round(multi / len(ks), 3),
                           'weighted': round(sum(1 / r['pairs'] for r in ks if r['pairs'] >= 2) / w, 3)}
            out[arm][n] = line
    (HERE / 'by_upper_count.json').write_text(json.dumps(out, indent=1) + '\n')
    for arm, sizes in out.items():
        for n, line in sizes.items():
            print(f"{arm:16s} size {n}: " + '  '.join(f"u{u}: {v['multi']}/{v['n']} ({v['share']})" for u, v in line.items()))


if __name__ == '__main__':
    main()
