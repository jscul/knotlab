"""Check the equal-count example on the primitive permitted relations."""
from fixed import Decisions, seed, menu, pay, OPEN, status, cost
import json
import sys

BASE = OPEN[:-1] + [(59, 69)]
STEMS = [[(18, 51), (24, 81)], [(24, 75), (18, 81)]]
PROBES = [(27, 35), (27, 64)]


def replay(i):
    d = Decisions()
    s = seed(d)
    for p in BASE + STEMS[i]:
        s = pay(d, s, p)
    m = menu(d, s)
    watch = (6, (25, 19)[i])
    assert status(m, watch) == "open"
    probes = []
    for p in PROBES:
        value = pay(d, s, p)
        after = menu(d, value)
        kept = d.shares_word_after_flip(d.negate(value.allowed), watch)
        assert kept == (status(after, watch) == "open")
        assert kept == (i == PROBES.index(p))
        probes.append(dict(payment=p, price=str(cost(m, p)), kept=kept,
                           after=sorted(map(len, set(after.values())))))
    return dict(start=BASE, last=STEMS[i], parts=sorted(map(sorted, set(m.values()))),
                missing=d.word_count(d.negate(s.allowed), tuple(sorted(s.live))),
                watch=watch, probes=probes)


if __name__ == "__main__":
    rows = [replay(0)]
    if "--pilot" not in sys.argv:
        rows.append(replay(1))
        assert rows[0]["missing"] == rows[1]["missing"] == 735550371763200000
    print(json.dumps(rows, indent=2))
