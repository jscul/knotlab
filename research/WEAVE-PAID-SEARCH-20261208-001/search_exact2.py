"""Second version of `search_exact.py`, after the advisor's close review: conditions A, B, C' and E' (`exact.conditions2`).

The search of `search.py` with the reader replaced by the exact, order-free conditions of `exact.py`.

Same stages (every legal A454 continuation inside one stretch, merged by `canonical`), same window rule. Every close with
three upper-born names after two earlier closes is tested once per stage up to renaming, with each free name, for
conditions A (four-to-three), B (fixed operands, needed by the sibling) and C (a returning cut for each operand). A close
meeting all three for some free name is a survivor: every paid close is one, and survivors are graded by the reader in
every order afterwards. Children of the last depth are not built.
Run from the repository root:
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/search_exact.py --seed 0 --names 60 --stretch 6 --births 9 --window 0
"""
from argparse import ArgumentParser
from collections import Counter, deque
from pathlib import Path
from time import perf_counter
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from search import Growth, sample, prefix_at, windows, moves, canonical  # noqa: E402
from exact import Stage, allowed_patterns, conditions2  # noqa: E402



def renamed(seq, t, base_n):
    """The close t as written in canonical(seq): a close births nothing, so the renaming of seq applies to it."""
    new = canonical(tuple(seq) + (t,), base_n) - canonical(seq, base_n)
    return next(iter(new)) if new else None


def search_exact(base, window, births):
    base_n = max(max(k) for k in base) + 1
    allowed = allowed_patterns(base, list(window))
    start = perf_counter()
    seen, tested = {frozenset()}, set()
    frontier, states_at = deque([()]), [1]
    tally = Counter()
    survivors = []
    for depth in range(1, births + 1):
        nxt = deque()
        last = depth == births
        while frontier:
            seq = frontier.popleft()
            g = Growth.replay(list(base) + list(seq))
            born, closes = [], []
            for k in seq:
                if max(k) >= base_n and max(k) not in born:
                    born.append(max(k))
                else:
                    closes.append(k)
            stage = None
            for t in moves(g, window, base_n):
                if t[-1] < len(g.incident):                       # a close
                    tally['closes'] += 1
                    if all(v >= base_n for v in t) and len(closes) >= 2:
                        key = (canonical(seq, base_n), renamed(seq, t, base_n))
                        if key in tested:
                            continue
                        tested.add(key)
                        tally[f'candidates_d{depth}'] += 1
                        if stage is None:
                            stage = Stage(window, born, allowed)
                        res = conditions2(stage, list(seq), t)
                        tally[f'A_d{depth}'] += any(v[0] for v in res.values())
                        tally[f'B_d{depth}'] += any(v[1] for v in res.values())
                        tally[f'AB_d{depth}'] += any(v[0] and v[1] for v in res.values())
                        tally[f'ABC_d{depth}'] += any(v[2] for v in res.values())
                        tally[f'ABE_d{depth}'] += any(v[3] for v in res.values())
                        hit = [f for f, v in res.items() if v[2]]
                        if hit:
                            survivors.append({'continuation': list(seq), 'close': t, 'free': hit,
                                              'e': {str(f): res[f][3] for f in hit}})
                            print(json.dumps({'SURVIVOR': True, **survivors[-1]}, default=list), flush=True)
                if last:
                    continue
                child = seq + (t,)
                ck = canonical(child, base_n)
                if ck not in seen:
                    seen.add(ck)
                    nxt.append(child)
        frontier = nxt
        states_at.append(len(frontier))
        print(json.dumps({'depth': depth, 'states': len(frontier),
                          'candidates': tally[f'candidates_d{depth}'], 'A': tally[f'A_d{depth}'],
                          'B': tally[f'B_d{depth}'], 'AB': tally[f'AB_d{depth}'], 'ABC': tally[f'ABC_d{depth}'],
                          'ABE': tally[f'ABE_d{depth}'],
                          'survivors': len(survivors), 'seconds': round(perf_counter() - start, 1)}), flush=True)
        if not frontier and not last:
            break
    return {'base_names': base_n, 'window': list(window), 'births': births, 'allowed_patterns': int(allowed.sum()),
            'states_at_depth': states_at, 'tally': dict(tally), 'survivors': survivors,
            'seconds': round(perf_counter() - start, 1)}


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--names', type=int, default=60)
    p.add_argument('--stretch', type=int, default=6)
    p.add_argument('--births', type=int, default=9)
    p.add_argument('--window', type=int, required=True)
    a = p.parse_args()
    base = prefix_at(sample(a.seed), a.names)
    w = windows(Growth.replay(base), a.stretch)[a.window]
    print('window', w, flush=True)
    res = search_exact(base, w, a.births)
    path = HERE / 'exact2' / f's{a.seed}_n{a.names}_k{a.stretch}_b{a.births}_w{a.window}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'seed': a.seed, 'names': a.names, 'stretch': a.stretch, 'births': a.births,
                                'windows': [res]}, indent=1, default=list) + '\n')
    print('wrote', path.name, flush=True)


if __name__ == '__main__':
    main()
