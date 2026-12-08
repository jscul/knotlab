"""Run the implied-knot sampler on the registered stages and tabulate kinds by class under both layer scaffolds.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/run_kinds.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/READER-GUARD-20261208-001'))
import kinds as K   # noqa: E402
from guard import load   # noqa: E402

PROBES = 20000


def tape_stage(path, birth):
    V, base, upper = load(ROOT / path)
    return V, base, base + upper[:birth]


def history_stage(path, W=100, N=300):
    h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
    knots = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    first = next(i for i, k in enumerate(knots) if max(k) >= W)
    last = next(i for i, k in enumerate(knots) if max(k) >= N)
    return W, knots[:first], knots[:last]


def stages():
    out = []
    for s in range(9, 17):
        out.append(('closed 94', f'l94_closed_s{s}', tape_stage(f'research/MISSING-CELLS-20261208-001/tapes/l94_closed_s{s}.json', 300)))
        out.append(('open 94', f'l94_open_s{s}', tape_stage(f'research/MISSING-CELLS-20261208-001/tapes/l94_open_s{s}.json', 300)))
    for s in range(1, 9):
        out.append(('open 94 at 1/2', f'l94_openc05_s{s}', tape_stage(f'research/SPARE-BITS-20261208-001/tapes/l94_openc05_s{s}.json', 400)))
    for s in (0, 2, 6, 8, 9, 10, 15, 16):
        out.append(('one law 9/10', f'A_c0.9_s{s}', history_stage(f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz')))
    for s in range(8):
        out.append(('one law 1/2', f'A_c0.5_s{s}', history_stage(f'research/ONE-LAW-CHANCE-20261208-001/histories/A_c0.5_s{s}_b1200.json.gz')))
    return out


def main():
    rows = []
    for idx, (arm, name, (V, base, stage)) in enumerate(stages()):
        st = K.Stage(stage)
        lower = K.Stage(base)
        found, hits, info = K.sample(st, PROBES, 1000 + idx)
        for S, k in found.items():
            if not k or k['size'] < 4:
                continue
            S = sorted(S)
            up = sum(v >= V for v in S)
            d1 = 'lower' if up == 0 else ('upper' if up == len(S) else 'mixed')
            if up == 0 and set(lower.missing(S)) == set(k['missing']):
                d2 = 'lower'
            else:
                d2 = 'upper'
            rows.append({'arm': arm, 'stage': name, 'set': S, 'hits': hits[frozenset(S)], 'upper_born': up, 'd1': d1, 'd2': d2,
                         **{x: k[x] for x in ('size', 'pairs', 'kind', 'groups', 'check_weight', 'missing')}})
        print(json.dumps({'arm': arm, 'stage': name, 'names': len(st.names), 'knots': len(st.knots), **info,
                          'implied_knots_4_plus': sum(1 for k in found.values() if k and k['size'] >= 4)}), flush=True)
        st.close(); lower.close()
    (HERE / 'implied_knots.json').write_text(json.dumps(rows) + '\n')


if __name__ == '__main__':
    main()
