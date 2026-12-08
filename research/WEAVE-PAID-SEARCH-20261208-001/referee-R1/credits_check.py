"""Referee R1, claim 1 (an empirical probe of the necessity argument): every closing the frozen reader credits, at any
depth, must meet the reader-side conditions, since their derivations use only the reader's soundness, separate and
non-nested readings and prime words:
  E' (as in exact.conditions2) and
  D'  = D with B's 'f takes both values' (the sibling's part) replaced by 'some state has f = s' (the word is allowed before).
Reads a seeded sample of legal orders of the two 32-row stages and of other survivors' stages with the reader (black box)
and checks every credited closing with the referee's tables at the stage just before it.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/credits_check.py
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
from ref_lib import load_base, selvage_windows, Menu, allowed_patterns, Table, cond_d, births_and_closes  # noqa: E402
from orders import all_legal_orders  # noqa: E402

BASE = load_base(0, 60)


def read(args):
    import search  # the study's reader, black box
    order = args
    r = search.Growing(list(BASE), 60)
    outs = [r.write(k, max(k) == r.n) for k in order]
    return [(i, o['free'], tuple(o['operands']), o['depth'], o['word']) for i, o in enumerate(outs) if o and o['credited']]


def check(window, allowed, order, i, f, ops):
    before = list(order[:i])
    t = order[i]
    born, _, _ = births_and_closes(before, 60)
    tab = Table(window, born, allowed)
    p, q = ops
    S = tab.states(before)
    P, Q, F = tab.v(p), tab.v(q), tab.v(f)
    q0, p0 = ~(S & Q).any(axis=1), ~(S & P).any(axis=1)
    E = bool((allowed & q0 & (S & P & ~F).any(axis=1)).any()) and bool((allowed & p0 & (S & Q & ~F).any(axis=1)).any())
    pat = allowed & ~(S & (P | Q)).any(axis=1) & (S & ~F).any(axis=1)
    D = bool(pat.any()) and cond_d(tab, before, p, q, pat)
    return E, D


def main():
    rows = [r for r in json.loads((HERE.parent / 'separate2.json').read_text())['rows']]
    ws = selvage_windows(BASE)
    rng = random.Random(7)
    picks = [r for r in rows if r.get('passes_de')][:1] + [r for r in rows if r.get('passes_de')][16:17]
    picks += rng.sample([r for r in rows if r['seed'] == 0 and not r.get('passes_de')], 6)
    jobs = []
    for r in picks:
        w = ws[r['window']]
        seq = [tuple(k) for k in r['continuation']]
        orders = all_legal_orders(BASE, seq, 60, w)
        for o, _ in rng.sample(orders, min(60, len(orders))):
            jobs.append((r['window'], tuple(o)))
    with Pool(4) as pool:
        res = pool.map(read, [o for _, o in jobs], chunksize=4)
    tally = Counter()
    bad = []
    allowed = {}
    for (wi, order), credits in zip(jobs, res):
        if wi not in allowed:
            allowed[wi] = allowed_patterns(BASE, list(ws[wi]))
        for i, f, ops, d, word in credits:
            E, D = check(ws[wi], allowed[wi], order, i, f, ops)
            tally[f'depth{d}'] += 1
            tally['E_prime_holds'] += E
            tally['D_relaxed_holds'] += D
            if not (E and D):
                bad.append({'window': wi, 'order': order, 'birth': i + 1, 'free': f, 'operands': ops, 'E': E, 'D': D})
    out = {'orders_read': len(jobs), 'credited_closings': sum(v for k, v in tally.items() if k.startswith('depth')),
           'tally': dict(tally), 'violations': bad[:20], 'violation_count': len(bad)}
    print(json.dumps(out, default=list))
    (HERE / 'credits_check.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
