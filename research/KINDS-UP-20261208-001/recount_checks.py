"""Recount (after the close): the three rows of the check kind in the referee's originals-only probes
(referee-R1/check4_restricted_1.jsonl and _25.jsonl), recomputed with kinds.py, with whether the bare lower already
misses their words and the birth at which each missed pair fell. Run from the repository root:
  .venv/bin/python -B research/KINDS-UP-20261208-001/recount_checks.py
"""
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


def first_fall(knots, S, w):
    a, b = 0, len(knots)
    while a < b:
        mid = (a + b) // 2
        st = K.Stage(knots[:mid + 1]); ok = st.sat(dict(zip(S, map(int, w)))); st.close()
        if ok:
            a = mid + 1
        else:
            b = mid
    return a


def main():
    out = []
    cases = []
    for name, S in (('l94_open_s10', [4, 9, 15, 56, 78, 83]), ('l94_open_s11', [4, 7, 10, 69, 82])):
        V, base, up = load(ROOT / f'research/MISSING-CELLS-20261208-001/tapes/{name}.json')
        cases.append((name, S, V, base, base + up[:300]))
    h = json.loads(gzip.decompress((ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s9_b3000.json.gz').read_bytes()))
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    first = next(i for i, k in enumerate(kn) if max(k) >= 100)
    last = next(i for i, k in enumerate(kn) if max(k) >= 300)
    cases.append(('A_c0.9_s9 at name 300', [21, 23, 44, 51, 64, 76], 100, kn[:first], kn[:last]))
    for name, S, V, lower, stage in cases:
        st = K.Stage(stage); k = K.kind(st, S); st.close()
        lo = K.Stage(lower); bare = lo.missing(sorted(S)); lo.close()
        falls = {w: first_fall(stage, sorted(S), w) - len(lower) + 1 for w in k['missing'][:len(k['missing']) // 2]}
        rec = {'stage': name, 'set': S, 'upper_born': [v for v in S if v >= V], **{x: k[x] for x in ('size', 'pairs', 'kind', 'groups', 'check_weight', 'missing')},
               'bare_lower_missed_pairs': len(bare) // 2, 'upper_birth_each_pair_fell': falls}
        out.append(rec)
        print(json.dumps(rec))
    (HERE / 'recount_checks.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
