"""Referee R2, point 4 (third step): an order-free stand-in for 'early': names sharing no knot with W ranked by how
many of their knots lie inside the stage's 50 busiest names (both other names among them), matched on knots deleted
to the partners arm. Beside it, the same ranking restricted to names born after 200 and before 100 (diagnosis only).
Run from the repository root:  .venv/bin/python -B .../referee-R2/p4c_dense.py OUT.json NAME [NAME ...]
"""
from collections import Counter
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2lib as R  # noqa: E402
from p4_partners import names_until  # noqa: E402


def main():
    outp = Path(sys.argv[1])
    out = {}
    for name in sys.argv[2:]:
        K = R.prefix_names(R.load(name), 1200)
        rank = R.birth_rank(K)
        W = list(range(100, 116))
        Ws = set(W)
        share = Counter()
        for k in K:
            if set(k) & Ws:
                for v in k:
                    if v not in Ws:
                        share[v] += 1
        deg = Counter(v for k in K for v in k)
        P = sorted(share, key=lambda v: (-share[v], -deg[v], v))[:10]
        target = len(K) - len(R.without_names(K, P))
        full = R.bits(K, W)
        top50 = set(sorted(deg, key=lambda v: (-deg[v], v))[:50])
        inside = Counter()
        for k in K:
            for v in k:
                if all(u in top50 for u in k if u != v):
                    inside[v] += 1
        nonnb = [v for v in deg if v not in Ws and share[v] == 0]
        pools = {'dense_non_neighbours': sorted(nonnb, key=lambda v: (-inside[v], -deg[v], v)),
                 'dense_late_non_neighbours': sorted((v for v in nonnb if rank[v] >= 200),
                                                    key=lambda v: (-inside[v], -deg[v], v))}
        rec = {'full': full, 'target_knots': target, 'top50_birth_rank_median': sorted(rank[v] for v in top50)[25],
               'top50_born_after_200': sum(1 for v in top50 if rank[v] >= 200), 'arms': {}}
        for label, pool in pools.items():
            pick, got = names_until(K, pool, target)
            b = R.bits(R.without_names(K, pick), W)
            rec['arms'][label] = {'names': len(pick), 'deleted': got, 'kept_share': b / full,
                                  'median_birth_rank': sorted(rank[v] for v in pick)[len(pick) // 2],
                                  'median_inside_top50': sorted(inside[v] for v in pick)[len(pick) // 2]}
        out[name] = rec
        outp.write_text(json.dumps(out) + '\n')
        print(name, rec['top50_birth_rank_median'], rec['top50_born_after_200'],
              {a: (v['names'], v['deleted'], round(v['kept_share'], 3), v['median_birth_rank'], v['median_inside_top50'])
               for a, v in rec['arms'].items()}, flush=True)


if __name__ == '__main__':
    main()
