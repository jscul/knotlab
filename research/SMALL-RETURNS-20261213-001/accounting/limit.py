"""Check the residual signs and the size of this expression, NOT a return-rate lower bound."""
import sys
from stress import s

assert sys.argv[1:] in (["down"], ["up"])
down = sys.argv[1] == "down"
if down:
    s.upper = lambda a, b: a // b
original = s.future_rank
used = set()


def checked_rank(left, b, num, den, extra):
    assert sum(r <= 2 for r in left) >= extra
    used.add((tuple(left), b, num, den, extra))
    return original(left, b, num, den, extra)


def charge(c, receipt, others):
    if c == 12:
        return s.SCALE
    return s.intermediate.get((c, receipt, tuple(sorted(others))), 0)


s.future_rank = checked_rank
s.reward = charge
s.admit((8,14,16,18,20,22,24,26), 12)
s.source(10, 12)  # include both source tables in the residual check
fee, split = s.source(12, 12)
print(sys.argv[1], fee, split, len(used))
assert split == (8, (8,))
assert fee == (100291810 if down else 100291817)
