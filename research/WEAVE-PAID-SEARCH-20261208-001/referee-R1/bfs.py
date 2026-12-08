"""Referee R1: enumerate A454 continuations in one stretch with the referee's own menu and grade every candidate close
with the referee's own not-all-equal tables (ref_lib), then compare with the study's stored tallies.

Modes:
  author  - the study's breadth-first order (sorted menu, first-in first-out) and its merging key, re-implemented, so
            the per-kept-stage counts can be compared one for one with exact2/*.json; also counts distinct stages
            (true_key) per number of births and the distinct (stage, close) candidates.
  true    - an independent breadth-first search merging by true_key only (no birth bookkeeping); stage counts per births.
Both can dump the set of true keys per depth (--dump) for comparison.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/bfs.py \
      --seed 0 --window 0 --births 8 --mode author --out research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/runs/x.json
"""
from argparse import ArgumentParser
from collections import Counter, deque
from pathlib import Path
from time import perf_counter
import json
import pickle
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_lib import (load_base, selvage_windows, Menu, author_key, true_key, allowed_patterns, Table, conds,
                     births_and_closes)

N = 60


def _marked(seq, t, n):
    """Canonical form of (stage, close): the close enters as a four-entry tuple led by the never-used fixed name -1,
    so it stays distinguishable from the stage's knots under renaming."""
    return true_key([tuple(k) for k in seq] + [(-1,) + tuple(t)], n)


def run(seed, wi, births, mode, dump=None, grade_from=1, want_d=True):
    base = load_base(seed, N)
    window = selvage_windows(base)[wi]
    menu = Menu(base, N, window)
    allowed = allowed_patterns(base, list(window))
    t0 = perf_counter()
    frontier = deque([()])
    states_at, distinct_at = [1], [1]
    tally = Counter()
    survivors = []
    tested = set()
    dumps = {}
    distinct_cands = Counter()
    for depth in range(1, births + 1):
        nxt = deque()
        seen = set()
        last = depth == births
        cand_true = set()
        while frontier:
            seq = frontier.popleft()
            offers = sorted(menu.offers(seq))
            born, closes, _ = births_and_closes(seq, N)
            newname = N + len(born)
            tab = None
            for t in offers:
                is_close = newname not in t
                if mode == 'author' and is_close:
                    tally[f'closes'] += 1
                    if all(v >= N for v in t) and len(closes) >= 2:
                        key_seq, ren = author_key(seq, N)
                        key = (key_seq, tuple(sorted(ren.get(v, v) for v in t)))
                        if key not in tested:
                            tested.add(key)
                            tally[f'candidates_d{depth}'] += 1
                            if depth >= grade_from:
                                cand_true.add(_marked(seq, t, N))
                                if tab is None:
                                    tab = Table(window, born, allowed)
                                res = conds(tab, list(seq), t, want_d=False)
                                tally[f'A_d{depth}'] += any(r['A'] for r in res.values())
                                tally[f'B_d{depth}'] += any(r['B'] for r in res.values())
                                tally[f'AB_d{depth}'] += any(r['A'] and r['B'] for r in res.values())
                                tally[f'ABC_d{depth}'] += any(r['A'] and r['B'] and r['C'] for r in res.values())
                                tally[f'ABE_d{depth}'] += any(r['A'] and r['B'] and r['E'] for r in res.values())
                                tally[f'ABCE_d{depth}'] += any(r['A'] and r['B'] and r['C'] and r['E'] for r in res.values())
                                hit = [f for f, r in res.items() if r['A'] and r['B'] and r['C']]
                                if hit:
                                    row = {'continuation': [list(k) for k in seq], 'close': list(t), 'free': hit,
                                           'e': {str(f): res[f]['E'] for f in hit}}
                                    if want_d:
                                        from ref_lib import cond_d
                                        S = tab.states(list(seq))
                                        dd = {}
                                        for f in hit:
                                            p, q = [x for x in t if x != f]
                                            P, Q, F = tab.v(p), tab.v(q), tab.v(f)
                                            Bpat = (allowed & ~(S & (P | Q)).any(axis=1) & (S & ~F).any(axis=1)
                                                    & (S & F).any(axis=1))
                                            dd[str(f)] = cond_d(tab, list(seq), p, q, Bpat)
                                        row['d'] = dd
                                    survivors.append(row)
                if last:
                    continue
                child = seq + (t,)
                if mode == 'author':
                    ck = author_key(child, N)[0]
                else:
                    ck = true_key(child, N)
                if ck not in seen:
                    seen.add(ck)
                    nxt.append(child)
        if cand_true:
            distinct_cands[depth] = len(cand_true)
        frontier = nxt
        states_at.append(len(frontier))
        if mode == 'author':
            tk = {true_key(s, N) for s in frontier}
            distinct_at.append(len(tk))
            if dump is not None:
                dumps[depth] = tk
        else:
            distinct_at.append(len(frontier))
            if dump is not None:
                dumps[depth] = set(seen)
        print(json.dumps({'depth': depth, 'states': len(frontier), 'distinct': distinct_at[-1],
                          'candidates': tally[f'candidates_d{depth}'], 'A': tally[f'A_d{depth}'],
                          'B': tally[f'B_d{depth}'], 'AB': tally[f'AB_d{depth}'], 'ABC': tally[f'ABC_d{depth}'],
                          'ABE': tally[f'ABE_d{depth}'], 'ABCE': tally[f'ABCE_d{depth}'],
                          'distinct_candidates': distinct_cands.get(depth, 0),
                          'survivors': len(survivors), 'seconds': round(perf_counter() - t0, 1)}), flush=True)
    if dump is not None:
        with open(dump, 'wb') as fh:
            pickle.dump(dumps, fh)
    return {'seed': seed, 'window_index': wi, 'window': list(window), 'births': births, 'mode': mode,
            'allowed_patterns': int(allowed.sum()), 'states_at_depth': states_at, 'distinct_at_depth': distinct_at,
            'tally': dict(tally), 'distinct_candidates': dict(distinct_cands), 'survivors': survivors,
            'seconds': round(perf_counter() - t0, 1)}


def main():
    ap = ArgumentParser()
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--window', type=int, required=True)
    ap.add_argument('--births', type=int, required=True)
    ap.add_argument('--mode', choices=('author', 'true'), default='author')
    ap.add_argument('--grade-from', type=int, default=1)
    ap.add_argument('--no-d', action='store_true')
    ap.add_argument('--dump')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    res = run(a.seed, a.window, a.births, a.mode, a.dump, a.grade_from, not a.no_d)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1) + '\n')
    print('wrote', a.out)


if __name__ == '__main__':
    main()
