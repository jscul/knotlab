"""Referee R1, own code: controls that separate "born early" from "holds many knots" for Part 5 (W = names 100..115 at
1,200 names). Each arm deletes every knot on a set of names; bits are W's hidden bits (bits_ref).
  early_low      the ten names among 10..59 with fewest knots (born early, few knots)
  late_top10     the ten names with most knots among names >= 200 (born late, many knots for their age)
  rnames_first10 uniform names outside W and 0..59, drawn one at a time until at least as many knots are deleted as
                 the first-ten arm deletes (two draws): whole names, matched on knots deleted, born late
  rnames_top10o  the same, matched on the top-ten-outside arm's count (two draws)
Usage: loc_ref2.py NAME OUT.json
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bits_ref as B  # noqa: E402
from loc_ref import load, prefix, without  # noqa: E402


def main():
    name, outp = sys.argv[1], sys.argv[2]
    seed = int(name.split('_')[1])
    knots = prefix(load(name), 1200)
    W = list(range(100, 116))
    Ws = set(W)
    deg = Counter(v for k in knots for v in k)
    rec = {'name': name}
    first_del = len(knots) - len(without(knots, range(10)))
    top_out = sorted((v for v in deg if v >= 10), key=lambda v: (-deg[v], v))[:10]
    topo_del = len(knots) - len(without(knots, top_out))
    arms = {
        'early_low': sorted((v for v in range(10, 60) if v not in Ws), key=lambda v: (deg[v], v))[:10],
        'late_top10': sorted((v for v in deg if v >= 200), key=lambda v: (-deg[v], v))[:10],
    }
    rr = random.Random(seed * 11 + 5)
    pool = [v for v in range(60, 1200) if v not in Ws]
    for label, target in (('rnames_first10', first_del), ('rnames_top10o', topo_del)):
        for j in range(2):
            order = pool[:]
            rr.shuffle(order)
            chosen, dele = [], 0
            for v in order:
                chosen.append(v)
                dele = len(knots) - len(without(knots, chosen))
                if dele >= target:
                    break
            arms[f'{label}_{j}'] = sorted(chosen)
    rec['targets'] = {'first10_deleted': first_del, 'top10_out_deleted': topo_del}
    for a, names in arms.items():
        t1 = time.time()
        kept = without(knots, names)
        b, info = B.bits(kept, W)
        rec[a] = {'names': names if len(names) <= 12 else len(names), 'mean_birth_rank': sum(names) / len(names),
                  'name_knots_total': sum(deg[v] for v in names), 'deleted_knots': len(knots) - len(kept),
                  'bits': b, **info, 'seconds': round(time.time() - t1, 1)}
        print(a, rec[a]['deleted_knots'], round(rec[a]['mean_birth_rank'], 1), round(b, 4), rec[a]['seconds'], flush=True)
    Path(outp).write_text(json.dumps(rec) + '\n')


if __name__ == '__main__':
    main()
