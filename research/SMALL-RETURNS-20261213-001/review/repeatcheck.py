"""Check matched loss watches on literal physical rosters for two small-part repeats."""

import argparse
from pathlib import Path
import sys

previous = Path(__file__).resolve().parents[2] / "COMPETING-RETURNS-20261213-001" / "review"
sys.path.insert(0, str(previous))
from occurrence_control import Birth, MissingQuery


class Tape:
    def __init__(self):
        self.rows = []

    def pay(self, first, second):
        start = 9 + 6 * len(self.rows)
        output = tuple(range(start, start + 6))
        self.rows.append(Birth((first, second), output))
        return output

    def odd(self, group):
        i = self.pay(*group[:2])
        j = self.pay(*group[2:4])
        self.pay(i[0], j[0])
        self.pay(group[4], i[1])

    def reduce(self, group):
        private = self.pay(*group[:2])
        self.odd(private)
        return group[2:]

    def singleton(self, group):
        triple = self.reduce(group)
        self.pay(*triple[:2])
        return triple[2:]

    def six(self):
        self.pay(1, 2)
        for x, y in zip(range(3, 7), range(9, 13)):
            self.pay(x, y)
        return self.pay(7, 8)

    def odd_four(self):
        sixes = [tuple(range(3, 9)), self.pay(1, 2)]
        triples = []
        for _ in range(2):
            first, second = sixes[:2]
            triples.extend((first[3:], second[3:]))
            sixes = sixes[2:] + [self.pay(x, y) for x, y in zip(first[:3], second[:3])]
        for group in sixes:
            self.odd(group)
        for group in triples:
            self.pay(*group[:2])
        return tuple(group[2] for group in triples)

    def repeat_step(self, q, size):
        a = self.pay(*q[:2])
        f = self.pay(q[2], a[0])
        c = self.reduce(f)
        b = a[1:]
        if size == 8:
            b = self.singleton(b)
        if size == 10:
            b = self.reduce(b)
        menu = q[3:] + c + b
        assert len(menu) == size
        index = len(self.rows)
        self.pay(q[3], c[0])
        next_q = self.pay(*c[1:3])
        return next_q, (index, (q[4], c[1]), menu)

    def six_source(self):
        before = self.odd_four()
        c = self.pay(*before[:2])
        s = before[2:]
        a = self.pay(*c[:2])
        b = self.pay(*c[2:4])
        v = self.pay(a[0], b[0])
        self.odd(v)
        z = self.singleton(a[1:]) + self.singleton(b[1:])
        index = len(self.rows)
        self.pay(s[0], z[0])
        return self.pay(*c[4:]), (index, (c[4], s[1]), s + c[4:] + z)


def actual_watch(rows, item, omitted=None):
    when, watched, _ = item
    results = []
    for end in (when, when + 1):
        retained = [row for i, row in enumerate(rows[:end]) if i != omitted]
        results.append(MissingQuery(retained).offered(watched))
    return tuple(results)


def run(size, exhaustive):
    tape = Tape()
    if size == 6:
        q, first = tape.six_source()
        repeat_size = 8
    else:
        q, first = tape.repeat_step(tape.six(), size)
        repeat_size = size
    _, second = tape.repeat_step(q, repeat_size)
    for item in (first, second):
        assert actual_watch(tape.rows, item) == (True, False)
        cut, _, menu = item
        query = MissingQuery(tape.rows[:cut])
        for name in menu[1:]:
            assert query.offered((menu[0], name))
        if exhaustive:
            for name in sorted(query.live - set(menu)):
                assert not query.offered((menu[0], name))
    assert actual_watch(tape.rows, second, omitted=first[0]) == (True, True)
    for omit in (None, first[0]):
        retained = []
        for i, row in enumerate(tape.rows[:second[0] + 1]):
            if i != omit:
                query = MissingQuery(retained)
                assert set(row.pair) <= query.live and query.offered(row.pair)
                retained.append(row)
    print(f"{size} to {repeat_size}, watches {first[0]+1} and {second[0]+1}, verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", choices=(6, 8, 10, 12), type=int)
    parser.add_argument("--outside", action="store_true")
    args = parser.parse_args()
    run(args.size, args.outside)
