"""The search under a different order of births per stage, with a tally of what the reader credits along the way.

`search.py` keeps one continuation per stage (the first one its breadth-first walk reaches, with moves in sorted order),
and the reader (A464) reads births in that order; the reader's retention rule makes its credits depend on the order. Here
the moves are taken in reverse order, so the kept order of each stage changes, everything else unchanged. For every graded
close it also tallies the reader's credits along the continuation: how many earlier closings it credited (at any depth),
and at what depth it credited the close itself, to say where the depth-two credits stop.
Run from the repository root:
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/search_swap.py --seed 0 --names 60 --stretch 6 --births 7 --window 0 --reverse
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import search  # noqa: E402

TALLY = Counter()
_last = []


class Recording(search.Growing):
    def write(self, knot, fresh):
        out = super().write(knot, fresh)
        _last.append(out)
        return out


def graded(base, base_n, seq, t):
    _last.clear()
    rec = search_grade(base, base_n, seq, t)
    earlier = sum(1 for c in _last[:-1] if c and c['credited'])
    TALLY[f'earlier_credited_{min(earlier, 3)}'] += 1
    TALLY[f'close_depth_{rec["depth"] if rec["credited"] else "none"}'] += 1
    return rec


search_grade = search.grade_candidate
search.Growing = Recording
search.grade_candidate = graded


def main():
    p = ArgumentParser()
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--names', type=int, default=60)
    p.add_argument('--stretch', type=int, default=6)
    p.add_argument('--births', type=int, default=7)
    p.add_argument('--window', type=int, required=True)
    p.add_argument('--reverse', action='store_true')
    a = p.parse_args()
    if a.reverse:
        forward = search.moves
        search.moves = lambda g, window, base_n: forward(g, window, base_n)[::-1]
    base = search.prefix_at(search.sample(a.seed), a.names)
    w = search.windows(search.Growth.replay(base), a.stretch)[a.window]
    print('window', w, flush=True)
    res = search.search(base, w, a.births)
    res['reader_tally'] = dict(TALLY)
    tag = 'rev' if a.reverse else 'fwd'
    path = HERE / 'swap' / f's{a.seed}_n{a.names}_k{a.stretch}_b{a.births}_{tag}_w{a.window}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({'seed': a.seed, 'names': a.names, 'stretch': a.stretch, 'births': a.births,
                                'order': tag, 'windows': [res]}, indent=1, default=list) + '\n')
    print('wrote', path.name, dict(TALLY), flush=True)


if __name__ == '__main__':
    main()
