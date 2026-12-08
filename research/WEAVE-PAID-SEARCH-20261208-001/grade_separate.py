"""Grade every survivor of conditions A to D (separate.json) by the reader and the archived paid checks in every legal order.

For each survivor, every order of its births that is a sequence of A454 moves (grade_survivors.legal_orders) is read by
direction 1's reader (A464) at its frozen settings and graded by `search.grade_candidate`; the reader's credits along each
order are kept, so a zero says which closing went uncredited. Five orders per survivor (seed 0) are also read with a wider
support book (cap 48, supports of originals up to six letters), to see whether the reader's bounds hide a credit.
Run from the repository root (after separate.py; `--second` reads separate2.json, keeps rows meeting D and E' with one
free name, and writes graded_separate2.json):
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/grade_separate.py
"""
from multiprocessing import Pool
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from search import Growing, sample, prefix_at, grade_candidate  # noqa: E402
from grade_survivors import legal_orders  # noqa: E402


def credits_along(base, order, t, **kw):
    r = Growing(list(base), 60, **kw)
    outs = [r.write(k, max(k) == r.n) for k in list(order) + [t]]
    return [(i + 1, o['free'], o['depth']) for i, o in enumerate(outs) if o and o['credited']]


def one(row):
    base = prefix_at(sample(row['seed']), 60)
    seq = [tuple(k) for k in row['continuation']]
    t0 = tuple(row['close'])
    orders = legal_orders(base, seq, 60)
    graded, along = [], {}
    for order, m in orders:
        t = tuple(sorted(m.get(v, v) for v in t0))
        rec = grade_candidate(base, 60, order, t)
        graded.append({k: rec.get(k) for k in ('credited', 'depth', 'free', 'paid')})
        key = json.dumps(credits_along(base, order, t))
        along[key] = along.get(key, 0) + 1
    wide = []
    for order, m in random.Random(0).sample(orders, min(5, len(orders))):
        t = tuple(sorted(m.get(v, v) for v in t0))
        wide.append(credits_along(base, order, t, cap=48, kmax_original=6))
    return {'seed': row['seed'], 'window': row['window'], 'close': t0, 'free_d': row['free_d'], 'orders': len(orders),
            'last_credited': sum(1 for g in graded if g['credited']),
            'last_depth_two': sum(1 for g in graded if g['credited'] and (g['depth'] or 0) >= 2),
            'paid': sum(1 for g in graded if g.get('paid')),
            'credits_along': sorted(along.items(), key=lambda x: -x[1])[:8], 'wide': wide}


def main():
    second = '--second' in sys.argv
    src, dst, key = ('separate2.json', 'graded_separate2.json', 'passes_de') if second else \
        ('separate.json', 'graded_separate.json', 'passes_d')
    rows = [r for r in json.loads((HERE / src).read_text())['rows'] if r[key]]
    with Pool(min(6, len(rows) or 1)) as pool:
        out = pool.map(one, rows)
    for r in out:
        print(json.dumps({k: r[k] for k in ('seed', 'window', 'close', 'orders', 'last_credited', 'last_depth_two', 'paid')},
                         default=list), flush=True)
    summary = {'survivors': len(out), 'orders': sum(r['orders'] for r in out),
               'last_credited': sum(r['last_credited'] for r in out),
               'last_depth_two': sum(r['last_depth_two'] for r in out), 'paid': sum(r['paid'] for r in out)}
    (HERE / dst).write_text(json.dumps({'summary': summary, 'rows': out}, indent=1, default=list) + '\n')
    print(summary)


if __name__ == '__main__':
    main()
