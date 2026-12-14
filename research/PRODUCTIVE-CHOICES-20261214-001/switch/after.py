"""Next draw in the 38, keeping the actual issuance and the two omission controls."""
from collections import Counter
from fractions import Fraction as F
import json
import sys

import check as history


def measure(limit):
    rows, watches = history.tape()
    states, _ = history.original(rows, watches)
    state = states[49]
    part = state.part_of(238)
    assert len(part) == 38
    W = set(rows[49].fresh)
    controls = {}
    for source in (35, 49):
        path = rows[1:source] + rows[source + 1:50]
        replay = history.State.seed()
        for row in path:
            row.pay(replay)
        history.checked(replay, path)
        controls[source] = (replay, path, history.owners(replay))

    prices = {k: int(v) for k, v in (line.split() for line in history.PRICES.read_text().splitlines())}
    def bill(move, name):
        return sum((len(p) - (8 if name in p.names else 0)) if len(p) >= 36 else
                   F(prices[('V' if name in p.names else 'U') + str(len(p))], prices['C'])
                   for p in move.parts)

    counts = Counter()
    ordinary = earned = F()
    for x, y in sorted(part.pairs())[:limit]:
        new, = history.Row.read([(x, y, range(400, 406))])
        trial = state.copy()
        move = new.pay(trial)
        history.checked(trial, (*rows[1:50], new))
        sizes = tuple(sorted((len(p) for p in move.parts),
                             key=lambda size: size != len(trial.part_of(400))))
        losses = history.lost_pairs(move, new.fresh)
        hits = {}
        for key, (old, path, before) in controls.items():
            hits[key] = 0
            if history.status(before, (x, y)) == 'offered':
                replay = old.copy()
                new.pay(replay)
                history.checked(replay, (*path, new))
                hits[key] = len(history.restored(losses, before, history.owners(replay)))
        safe = not W.intersection((x, y))
        assert hits[35] == 0
        assert bool(hits[49]) == (safe and bool(losses))
        counts[sizes, safe, bool(hits[49])] += 1
        if safe:
            assert W <= trial.part_of(min(W)).names
            ordinary += bill(move, min(W))
            if hits[49]:
                earned += bill(move, 400) * F(1000, 999)
    n = sum(counts.values())
    answer = dict(pairs=n, outcomes=[dict(parts=s, safe=safe, needed=hit, count=num)
                                     for (s, safe, hit), num in sorted(counts.items())])
    if n == 703:
        paid = (ordinary + earned) / n
        slack = 30 - paid
        fresh = 30 + history.read_prices()(2) - F(38, 40) * paid
        assert slack == F(-1006688060350, 406721495709)
        assert fresh == F(-12729294907, 42812789022)
        answer.update(continuing=ordinary/n, new=earned/n, slack=slack, fresh_slack=fresh)
    return answer


if __name__ == '__main__':
    print(json.dumps(measure(12 if '--pilot' in sys.argv else 703), indent=2, default=str))
