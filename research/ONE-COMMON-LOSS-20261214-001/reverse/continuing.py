"""Literal checks of returns through one pending condition from a seed growth."""

from argparse import ArgumentParser
from check import Decisions, Tape, offers, seed


class Growth(Tape):
    def __init__(self):
        self.diagram = Decisions()
        self.stage = seed(self.diagram)
        self.prices = []


def compare(size, original, changed):
    t = Growth()
    first = tuple(range(3, 9))
    second = t.pay(1, 2)
    a, b, target = [t.pay(first[j], second[j]) for j in range(3)]
    bank = [t.pay(a[j], b[j]) for j in range(3)]
    free = bank[0]
    if size == 3:
        t.pay(target[0], bank[2][0])
        target = target[1:]
    u = t.pay(*target[:2])
    residual = target[2:]
    source = first[3]
    earlier = (first[4], free[2])
    assert offers(t.diagram, t.stage, earlier)
    if changed:
        if original == "touch":
            w = t.pay(a[3], b[3])
        else:
            w = t.pay(*u[:2])
    elif original == "avoid":
        w = t.pay(source, second[3])
    elif original == "shorten":
        w = t.pay(source, residual[0])
    else:
        w = t.pay(source, u[0])
    assert offers(t.diagram, t.stage, earlier) == changed
    if original == "touch":
        watch = (residual[-1], w[1])
        shortening = residual[:-2]
        partner = w[0]
    else:
        watch = (u[2], w[0])
        shortening = residual[int(original == "shorten"):-1]
        partner = free[0]
    for j, name in enumerate(shortening, 1):
        if j == len(shortening):
            assert offers(t.diagram, t.stage, watch)
        fresh = t.pay(name, partner)
        partner = fresh[0]
    t.output(f"{size}-{original}", changed, watch, changed)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("sizes", nargs="*", type=int, default=(3, 4))
    args = parser.parse_args()
    for size in args.sizes:
        if size not in (3, 4):
            parser.error("expected 3 or 4")
        for action in ("avoid", "shorten", "touch"):
            for changed in (False, True):
                compare(size, action, changed)
