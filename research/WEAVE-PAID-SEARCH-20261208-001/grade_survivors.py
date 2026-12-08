"""Grade every survivor of the exact search by the reader and the archived paid checks, in every legal order of its births.

A survivor (search_exact.py) is a stage and a close meeting conditions A, B and C of exact.py with some free name; the
conditions do not depend on the order of births, but the reader (A464) does. For each survivor every order of its
continuation in which each birth is an A454 move at its stage is listed (new names renumbered by birth order), stages
equal up to renaming are merged (the least sorted order is the key), and `search.grade_candidate` reads the close in each
order (at most --max-orders of them, a sample with seed 0 when there are more): the reader's credit, then, at depth two, independence, the sibling, four-to-three and each operand's cut.
Run from the repository root:
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/grade_survivors.py --seed 0 --births 10 --window 0
"""
from argparse import ArgumentParser
from pathlib import Path
import copy
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from search import Growth, sample, prefix_at, grade_candidate  # noqa: E402


def legal_orders(base, seq, base_n):
    """Orders of seq whose births are A454 moves in turn; each as (renamed births, renaming of new names).

    Not every legal order: each new name is born only by its birth knot in seq, and which knot births a name is not a
    function of the stage (referee R1: the 2 final stages have 3,105 legal orders each, of which this lists 441;
    referee-R1/orders.py lists all)."""
    birth = {}
    for k in seq:
        z = max(k)
        if z >= base_n and z not in birth.values():
            birth[k] = z
    out = []

    def dfs(g, done, mapping, order):
        if len(order) == len(seq):
            out.append((order, mapping))
            return
        offered = g.offered_knots()
        for k in seq:
            if k in done:
                continue
            z = birth.get(k)
            if any(v >= base_n and v != z and v not in mapping for v in k):
                continue
            m = dict(mapping)
            if z is not None:
                m[z] = len(g.incident)
            kk = tuple(sorted(m.get(v, v) for v in k))
            if kk in offered:
                g2 = copy.deepcopy(g)
                g2.write(kk)
                dfs(g2, done | {k}, m, order + [kk])
    dfs(Growth.replay(list(base)), frozenset(), {}, [])
    return out


def survivors_of(seed, births, window):
    path = HERE / 'exact' / f'log_s{seed}_b{births}_w{window}.txt'
    out = []
    for line in path.read_text().splitlines():
        if line.startswith('{"SURVIVOR"'):
            d = json.loads(line)
            out.append(([tuple(k) for k in d['continuation']], tuple(d['close']), d['free']))
    return out


def grade(seed, births, window, names=60, max_orders=None):
    base = prefix_at(sample(seed), names)
    seen, rows = set(), []
    for seq, t, free in survivors_of(seed, births, window):
        orders = legal_orders(base, seq, names)
        key = None
        for order, m in orders:
            tt = tuple(sorted(m.get(v, v) for v in t))
            k = (tuple(sorted(order)), tt)
            key = k if key is None or k < key else key
        if key in seen:
            continue
        seen.add(key)
        graded = []
        chosen = orders if max_orders is None or len(orders) <= max_orders else random.Random(0).sample(orders, max_orders)
        for order, m in chosen:
            tt = tuple(sorted(m.get(v, v) for v in t))
            rec = grade_candidate(base, names, order, tt)
            graded.append({k: rec.get(k) for k in ('credited', 'depth', 'operands', 'free', 'independent', 'sibling',
                                                   'four_to_three', 'part_cuts', 'paid')})
            if rec.get('paid'):
                print(json.dumps({'PAID': True, 'order': order, 'close': tt, **graded[-1]}, default=list), flush=True)
        row = {'continuation': seq, 'close': t, 'exact_free': free, 'orders': len(orders), 'orders_graded': len(chosen),
               'credited_depth': sorted({g['depth'] for g in graded if g['credited']}),
               'depth_two_orders': sum(1 for g in graded if g['credited'] and (g['depth'] or 0) >= 2),
               'paid_orders': sum(1 for g in graded if g.get('paid')),
               'depth_two': [g for g in graded if g['credited'] and (g['depth'] or 0) >= 2][:5]}
        rows.append(row)
        print(json.dumps({k: row[k] for k in ('close', 'exact_free', 'orders', 'orders_graded', 'credited_depth', 'depth_two_orders',
                                              'paid_orders')}, default=list), flush=True)
    return rows


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--births', type=int, default=10)
    p.add_argument('--window', type=int, required=True)
    p.add_argument('--max-orders', type=int, default=None)
    a = p.parse_args()
    rows = grade(a.seed, a.births, a.window, max_orders=a.max_orders)
    path = HERE / 'graded' / f's{a.seed}_b{a.births}_w{a.window}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'seed': a.seed, 'births': a.births, 'window': a.window, 'max_orders': a.max_orders,
                                'survivors': rows},
                               indent=1, default=list) + '\n')
    print('wrote', path.name, len(rows), 'distinct survivors', flush=True)


if __name__ == '__main__':
    main()
