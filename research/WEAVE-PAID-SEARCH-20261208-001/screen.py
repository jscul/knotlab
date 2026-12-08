"""A reader-free screen of the same search: does any reachable A454 close pass four-to-three, with any free name?

Superseded and stopped (finding.md, Records): it needs both operands upper-born, so a close with two upper-born names is
tested only with the original free, which no credited closing has (the advisor's check). `exact.py` replaces it.

`search.py` grades a close through direction 1's reader (A464), in the one order of births the search keeps per stage.
Four-to-three (the archived standard's test, readout.py `four_to_three`) is necessary for a paid join at any depth and
depends only on the knots before and after the close, not on the order or on the reader: with the free name fixed, some
complete original lets the two operands take all four values together before the close, and after it only the equal pair
is lost. An operand that is an original takes one value at a complete original, so only closes with two or more
upper-born names can pass, and only with a free name leaving both operands upper-born. Sign 0 suffices: reversing every
name maps witnesses to witnesses.

The search is the same breadth-first walk as `search.py` (same window, same moves, same canonical stages); every close it
reaches with two or more upper-born names is tested once per stage up to renaming, whatever the number of earlier closes.
Positive control (`--control`): the archived depth-two joins (47 originals birth 10; 139 originals births 10 and 20) must
pass with their own operands.
Run from the repository root:
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/screen.py --seed 0 --names 60 --stretch 6 --births 7 --window 0
"""
from argparse import ArgumentParser
from collections import deque
from pathlib import Path
from time import perf_counter
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import search  # noqa: E402
from search import Growth, R, sample, prefix_at, windows, moves, canonical  # noqa: E402


def renamed(seq, t, base_n):
    """The close t as written in canonical(seq): a close births nothing, so the renaming of seq applies to it."""
    before, after = canonical(seq, base_n), canonical(tuple(seq) + (t,), base_n)
    new = after - before
    return next(iter(new)) if new else None


def passes(base_n, before, after, t):
    out = []
    for f in t:
        p, q = [v for v in t if v != f]
        if p >= base_n and q >= base_n and R.four_to_three(base_n, before, after, (p, q), f, 0, {})['passes']:
            out.append(f)
    return out


def screen(base, window, births):
    base_n = max(max(k) for k in base) + 1
    start = perf_counter()
    seen, tested = {frozenset()}, set()
    frontier, states_at = deque([()]), [1]
    closes = upper2 = deep = 0
    found = []
    for depth in range(1, births + 1):
        nxt = deque()
        while frontier:
            seq = frontier.popleft()
            g = Growth.replay(list(base) + list(seq))
            new_names = set()
            n_closes = 0
            for k in seq:
                if max(k) >= base_n and max(k) not in new_names:
                    new_names.add(max(k))
                else:
                    n_closes += 1
            for t in moves(g, window, base_n):
                if t[-1] < len(g.incident):            # a close
                    key = (canonical(seq, base_n), renamed(seq, t, base_n))
                    if key not in tested:
                        tested.add(key)
                        closes += 1
                        if sum(v >= base_n for v in t) >= 2:
                            upper2 += 1
                            deep += n_closes >= 2
                            before = list(base) + list(seq)
                            free = passes(base_n, before, before + [t], t)
                            if free:
                                found.append({'continuation': list(seq), 'close': t, 'free': free,
                                              'earlier_closes': n_closes})
                                print(json.dumps({'PASS': True, **found[-1]}, default=list), flush=True)
                child = seq + (t,)
                ck = canonical(child, base_n)
                if ck not in seen:
                    seen.add(ck)
                    nxt.append(child)
        frontier = nxt
        states_at.append(len(frontier))
        print(json.dumps({'depth': depth, 'states': len(frontier), 'closes': closes, 'two_upper': upper2,
                          'two_upper_after_two_closes': deep, 'passing': len(found),
                          'seconds': round(perf_counter() - start, 1)}), flush=True)
        if not frontier:
            break
    return {'base_names': base_n, 'window': list(window), 'births': births, 'states_at_depth': states_at,
            'closes_tested': closes, 'two_upper': upper2, 'two_upper_after_two_closes': deep,
            'passing': found, 'seconds': round(perf_counter() - start, 1)}


def control():
    sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
    import same_payer_replay as old
    cases = []
    for n, src in old.sources().items():
        base = [tuple(sorted(k)) for k in src.base]
        written = []
        for i, (pair, third, fresh) in enumerate(src.tape, 1):
            knot = tuple(sorted((*pair, third)))
            if i in {47: (10,), 139: (10, 20)}[n]:
                before = base + written
                cases.append({'n': n, 'birth': i, 'write': knot, 'free': passes(n, before, before + [knot], knot)})
                print(cases[-1], flush=True)
            written.append(knot)
    ok = all(c['free'] for c in cases)
    (HERE / 'screen_control.json').write_text(json.dumps({'passes': ok, 'cases': cases}, indent=1) + '\n')
    print('screen control', 'passed' if ok else 'FAILED')


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--names', type=int, default=60)
    p.add_argument('--stretch', type=int, default=6)
    p.add_argument('--births', type=int, default=7)
    p.add_argument('--window', type=int, default=None)
    p.add_argument('--control', action='store_true')
    a = p.parse_args()
    if a.control:
        return control()
    base = prefix_at(sample(a.seed), a.names)
    ws = windows(Growth.replay(base), a.stretch)
    chosen = [ws[a.window]] if a.window is not None else ws
    results = [screen(base, w, a.births) for w in chosen]
    tag = f'_w{a.window}' if a.window is not None else ''
    path = HERE / 'screen' / f's{a.seed}_n{a.names}_k{a.stretch}_b{a.births}{tag}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'seed': a.seed, 'names': a.names, 'stretch': a.stretch, 'births': a.births,
                                'windows': results}, indent=1, default=list) + '\n')
    print('wrote', path.name)


if __name__ == '__main__':
    main()
