"""Referee R1, claims 6 and 8: read the two distinct (stage, close) pairs behind the 32 rows in EVERY legal order of their
nine births (orders.all_legal_orders: any knot may birth a name), with the frozen reader (A464) and search.py's paid
checks used as black boxes, and mark which orders the study read (grade_survivors.legal_orders fixes each name's birth
knot to the kept representative's; re-implemented in orders.fixed_birth_orders and checked to reproduce its counts).
Also reads a few orders with a wider book (cap 48, six-letter original supports).
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/reader_orders.py
"""
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from ref_lib import load_base, selvage_windows, Menu  # noqa: E402
from orders import all_legal_orders, fixed_birth_orders  # noqa: E402

BASE = load_base(0, 60)


def read_one(args):
    import search  # the study's module: reader (Growing) and grade_candidate, black box
    order, t, kw = args
    r = search.Growing(list(BASE), 60, **kw)
    outs = [r.write(k, max(k) == r.n) for k in list(order) + [t]]
    along = [(i + 1, o['free'], o['depth']) for i, o in enumerate(outs[:-1]) if o and o['credited']]
    last = outs[-1]
    rec = {'along': along, 'last_credited': bool(last['credited']), 'last_depth': last.get('depth'),
           'last_candidates': last.get('candidates'), 'last_fails': last.get('fails'),
           'last_free': last.get('free')}
    if not kw and last['credited'] and last['depth'] >= 2:
        g = search.grade_candidate(BASE, 60, list(order), t)
        rec['paid'] = g.get('paid')
        rec['grade'] = {k: g.get(k) for k in ('independent', 'sibling', 'four_to_three', 'part_cuts')}
    return rec


def main():
    rows = [r for r in json.loads((HERE.parent / 'separate2.json').read_text())['rows'] if r.get('passes_de')]
    ws = selvage_windows(BASE)
    fams = {}
    for r in rows:
        fams.setdefault(frozenset(v for k in r['continuation'] for v in k if v < 60), []).append(r)
    report = []
    with Pool(4) as pool:
        for names, rs in fams.items():
            rep = rs[0]
            w = ws[rep['window']]
            menu = Menu(BASE, 60, w)
            seq = [tuple(k) for k in rep['continuation']]
            t0 = tuple(rep['close'])
            orders = []
            for o, m in all_legal_orders(BASE, seq, 60, w):
                t = tuple(sorted(m.get(v, v) for v in t0))
                if t in menu.offers(o):
                    orders.append((tuple(o), t))
            studied = set()
            for r in rs:
                if r['window'] != rep['window']:
                    continue
                s2 = [tuple(k) for k in r['continuation']]
                for o, m in fixed_birth_orders(BASE, s2, 60, w):
                    t = tuple(sorted(m.get(v, v) for v in r['close']))
                    if t in menu.offers(o):
                        studied.add((tuple(o), t))
            assert studied <= set(orders), 'a studied order is not among all legal orders'
            res = pool.map(read_one, [(o, t, {}) for o, t in orders], chunksize=8)
            tally = Counter()
            along = Counter()
            fails = Counter()
            for (o, t), x in zip(orders, res):
                tag = 'studied' if (o, t) in studied else 'unread'
                tally[(tag, 'orders')] += 1
                tally[(tag, 'last_credited')] += x['last_credited']
                tally[(tag, 'last_depth_two')] += bool(x['last_credited'] and x['last_depth'] >= 2)
                tally[(tag, 'paid')] += bool(x.get('paid'))
                tally[(tag, 'two_or_more_earlier_credits')] += len(x['along']) >= 2
                along[json.dumps(sorted({(f, d) for _, f, d in x['along']}))] += 1
                fails[json.dumps(x['last_fails'], sort_keys=True) + f" candidates={x['last_candidates']}"] += 1
            wide_pick = random.Random(1).sample(orders, 6)
            wide = pool.map(read_one, [(o, t, {'cap': 48, 'kmax_original': 6}) for o, t in wide_pick])
            rec = {'family_names': sorted(names), 'rows': len(rs), 'windows': sorted({r['window'] for r in rs}),
                   'legal_orders': len(orders), 'studied_orders_distinct': len(studied),
                   'tally': {f'{a}:{b}': v for (a, b), v in sorted(tally.items())},
                   'earlier_credits_free_depth': along.most_common(12),
                   'last_close_refusals': fails.most_common(12),
                   'wide_book_six_orders': [{'last_credited': x['last_credited'], 'last_depth': x['last_depth'],
                                             'along': x['along'], 'last_fails': x['last_fails']} for x in wide]}
            print(json.dumps(rec), flush=True)
            report.append(rec)
    (HERE / 'reader_orders.json').write_text(json.dumps(report, indent=1) + '\n')


if __name__ == '__main__':
    main()
