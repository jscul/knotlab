"""Referee R2, point 4: the partners check at 1,200 names, recomputed with my own reader and my own controls.

W = names 100 to 115 (the law's labels). Partners P = the ten names outside W sharing the most knots with W (ties by
most knots, then name: the study's rule). Neighbours N2 = the next names by shared knots (ranks 11 on). Arms:
- whole names: P; names 0-9; controls matched on knots deleted: late names (200-1,199, seeded random order), the next
  neighbours (ranks 11 on, in rank order), the busiest names sharing no knot with W (in order of knots);
- joining: the knots holding a name of W and a partner; controls matched on count: W's knots with no partner (two
  uniform draws), W's knots to the next neighbours (ranks 11 on, all their knots with W, in rank order, cut to count);
- off-set: the partners' knots holding no name of W; controls matched on count, all avoiding W: uniform knots (two
  draws), the next neighbours' knots avoiding W (in rank order, cut), the busiest non-neighbours' knots (cut).
Each arm reports knots deleted, W's own knots deleted, and the share of W's bits kept.
Run from the repository root:  .venv/bin/python -B .../referee-R2/p4_partners.py OUT.json NAME [NAME ...]
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2lib as R  # noqa: E402


def names_until(knots, order, target):
    """Whole names from `order`, in order, until at least `target` knots are deleted (the closer of the last two)."""
    pick, prev = [], None
    for v in order:
        pick.append(v)
        got = len(knots) - len(R.without_names(knots, pick))
        if got >= target:
            if prev and abs(prev[1] - target) < abs(got - target):
                return prev
            return list(pick), got
        prev = (list(pick), got)
    return prev


def main():
    outp = Path(sys.argv[1])
    out = json.loads(outp.read_text()) if outp.exists() else {}
    for name in sys.argv[2:]:
        if name in out:
            continue
        t0 = time.time()
        K = R.prefix_names(R.load(name), 1200)
        assert len(R.names_of(K)) == 1200
        rank = R.birth_rank(K)
        W = list(range(100, 116))
        Ws = set(W)
        rng = random.Random('r2-p4-' + name)
        share = Counter()
        for k in K:
            if set(k) & Ws:
                for v in k:
                    if v not in Ws:
                        share[v] += 1
        deg = Counter(v for k in K for v in k)
        ranked = sorted(share, key=lambda v: (-share[v], -deg[v], v))
        P = ranked[:10]
        Ps = set(P)
        nextn = ranked[10:]
        nonnb = sorted((v for v in deg if v not in Ws and share[v] == 0), key=lambda v: (-deg[v], v))
        full = R.bits(K, W)
        setk = [k for k in K if set(k) & Ws]

        def arm(kept):
            ks = set(kept)
            return {'deleted': len(K) - len(kept), 'set_knots_deleted': sum(1 for k in setk if k not in ks),
                    'bits': R.bits(kept, W), 'kept_share': R.bits(kept, W) / full}

        rec = {'full': full, 'partners': P, 'partner_birth_ranks': sorted(rank[v] for v in P),
               'partner_shared': [share[v] for v in P], 'partner_knots': [deg[v] for v in P],
               'set_knots': len(setk), 'names_sharing_a_knot': len(share), 'arms': {}}
        A = rec['arms']
        # whole names
        kp = R.without_names(K, P)
        target = len(K) - len(kp)
        A['partners'] = arm(kp)
        A['first'] = arm(R.without_names(K, range(10)))
        late = [v for v in range(200, 1200) if v not in Ws]
        for d in range(2):
            order = rng.sample(late, len(late))
            pick, got = names_until(K, order, target)
            A[f'P_ctrl_late{d}'] = {**arm(R.without_names(K, pick)), 'names': len(pick)}
        pick, got = names_until(K, nextn, target)
        A['P_ctrl_next_neighbours'] = {**arm(R.without_names(K, pick)), 'names': len(pick),
                                       'median_birth_rank': sorted(rank[v] for v in pick)[len(pick) // 2]}
        pick, got = names_until(K, nonnb, target)
        A['P_ctrl_busy_non_neighbours'] = {**arm(R.without_names(K, pick)), 'names': len(pick),
                                           'median_birth_rank': sorted(rank[v] for v in pick)[len(pick) // 2]}
        # joining knots
        joining = [k for k in setk if set(k) & Ps]
        js = set(joining)
        A['joining'] = arm([k for k in K if k not in js])
        own_other = [k for k in setk if not set(k) & Ps]
        for d in range(2):
            drop = set(rng.sample(own_other, min(len(joining), len(own_other))))
            A[f'J_ctrl_own_uniform{d}'] = arm([k for k in K if k not in drop])
        to_next = []
        for v in nextn:
            for k in setk:
                if v in k and k not in js and k not in to_next:
                    to_next.append(k)
            if len(to_next) >= len(joining):
                break
        drop = set(to_next[:len(joining)])
        A['J_ctrl_next_neighbours'] = arm([k for k in K if k not in drop])
        # off-set knots
        off = [k for k in K if set(k) & Ps and not set(k) & Ws]
        os_ = set(off)
        A['off_set'] = arm([k for k in K if k not in os_])
        avoid = [k for k in K if not set(k) & Ws]
        avoid_np = [k for k in avoid if not set(k) & Ps]
        for d in range(2):
            drop = set(rng.sample(avoid_np, len(off)))
            A[f'O_ctrl_uniform{d}'] = arm([k for k in K if k not in drop])
        for label, pool in (('O_ctrl_next_neighbours', nextn), ('O_ctrl_busy_non_neighbours', nonnb)):
            drop = []
            seen = set()
            for v in pool:
                for k in avoid_np:
                    if v in k and k not in seen:
                        seen.add(k)
                        drop.append(k)
                if len(drop) >= len(off):
                    break
            dset = set(drop[:len(off)])
            A[label] = arm([k for k in K if k not in dset])
        rec['seconds'] = round(time.time() - t0, 1)
        out[name] = rec
        outp.write_text(json.dumps(out) + '\n')
        print(name, round(full, 3), {a: round(v['kept_share'], 3) for a, v in A.items()}, rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
