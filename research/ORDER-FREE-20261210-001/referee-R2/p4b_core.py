"""Referee R2, point 4 (second step): is it the partners, or the stage's busy early part, that W's bits pass through?
Whole-name deletions sharing no knot with W, matched on knots deleted to the partners arm (as in p4_partners.py):
- busy_early_non_neighbours: the names with most knots among names sharing no knot with W, born before name 100;
- busy_late_non_neighbours:  the same among names born after name 200 (birth labels used only to diagnose);
- uniform_non_neighbours:    names sharing no knot with W, in a seeded random order (two draws);
- partners_of_partners:      names sharing no knot with W, ranked by knots shared with the partners (no birth label).
Run from the repository root:  .venv/bin/python -B .../referee-R2/p4b_core.py OUT.json NAME [NAME ...]
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2lib as R  # noqa: E402
from p4_partners import names_until  # noqa: E402


def main():
    outp = Path(sys.argv[1])
    out = json.loads(outp.read_text()) if outp.exists() else {}
    for name in sys.argv[2:]:
        if name in out:
            continue
        t0 = time.time()
        K = R.prefix_names(R.load(name), 1200)
        rank = R.birth_rank(K)
        W = list(range(100, 116))
        Ws = set(W)
        rng = random.Random('r2-p4b-' + name)
        share = Counter()
        for k in K:
            if set(k) & Ws:
                for v in k:
                    if v not in Ws:
                        share[v] += 1
        deg = Counter(v for k in K for v in k)
        P = sorted(share, key=lambda v: (-share[v], -deg[v], v))[:10]
        Ps = set(P)
        target = len(K) - len(R.without_names(K, P))
        full = R.bits(K, W)
        nonnb = [v for v in deg if v not in Ws and share[v] == 0]
        pshare = Counter()
        for k in K:
            if set(k) & Ps:
                for v in k:
                    if v not in Ps:
                        pshare[v] += 1
        pools = {
            'busy_early_non_neighbours': sorted((v for v in nonnb if rank[v] < 100), key=lambda v: (-deg[v], v)),
            'busy_late_non_neighbours': sorted((v for v in nonnb if rank[v] >= 200), key=lambda v: (-deg[v], v)),
            'partners_of_partners': sorted((v for v in nonnb if pshare[v]), key=lambda v: (-pshare[v], -deg[v], v)),
        }
        for d in range(2):
            pools[f'uniform_non_neighbours{d}'] = rng.sample(nonnb, len(nonnb))
        rec = {'full': full, 'target_knots': target, 'arms': {}}
        for label, pool in pools.items():
            pick, got = names_until(K, pool, target)
            b = R.bits(R.without_names(K, pick), W)
            rec['arms'][label] = {'names': len(pick), 'deleted': got, 'kept_share': b / full,
                                  'median_birth_rank': sorted(rank[v] for v in pick)[len(pick) // 2],
                                  'median_knots': sorted(deg[v] for v in pick)[len(pick) // 2]}
        rec['seconds'] = round(time.time() - t0, 1)
        out[name] = rec
        outp.write_text(json.dumps(out) + '\n')
        print(name, round(full, 3), {a: (v['names'], v['deleted'], round(v['kept_share'], 3), v['median_birth_rank'])
                                     for a, v in rec['arms'].items()}, rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
