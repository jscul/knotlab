"""Named histories for the parity site with two interchangeable four-group arms."""
import argparse
from collections import defaultdict
import json
from itertools import chain


def part(parity, mixed=(), free=()):
    return {"parity": parity, "mixed": list(mixed), "free": list(free)}


def balanced(offset, mixed=(), free=()):
    return {"port_offset": offset, "mixed": list(mixed), "free": list(free)}


class History:
    def __init__(self):
        self.pairs = []
        self.spectators = []
        self.seed = list(range(1, 9))

    def pay(self, a, b):
        x, y = a.pop(0), b.pop(0)
        start = 9 + 6 * len(self.pairs)
        self.pairs.append([x, y])
        return list(range(start, start + 6))

    def odd_filter(self, six):
        p = self.pay(six, six)
        s = self.pay(six, six)
        t = self.pay(p, p)
        w = self.pay(six, p)
        v = self.pay(s, t)
        assert [len(g) for g in (six, p, s, t, w, v)] == [1, 3, 5, 5, 6, 6]
        self.spectators.append(part(0, [p, s, t, w, v], six))

    def double_triple(self, triple):
        assert len(triple) == 3
        self.spectators.append(part(0, [self.pay(triple, triple)]))
        return triple[0]

    def four_groups(self, source, length):
        if length not in (1, 3, 5):
            raise ValueError("A four-group arm has length 1, 3, or 5 per group.")
        d = self.pay(source, source)
        a = self.pay(source, d)
        b = self.pay(source, d)
        c = self.pay(d, a)
        e = self.pay(d, b)
        f = self.pay(c, e)
        assert len(d) == 2
        self.spectators.append(part(1, free=d))
        self.odd_filter(f)
        groups = [a, b, c, e]
        assert all(len(group) == 5 for group in groups)
        if length < 5:
            for first, second in [(a, b), (c, e)]:
                for _ in range(2):
                    six = self.pay(first, second)
                    self.odd_filter(six)
        if length == 1:
            return balanced(0, free=[self.double_triple(g) for g in groups])
        return balanced(0, groups)

    def high_arms(self, source, count, free):
        if count < 2:
            raise ValueError("A rooted chain contributes at least two outward arms.")
        arms = []
        for j in range(count - 1):
            d = self.pay(source, source)
            k = self.pay(source, d)
            l = self.pay(source, k)
            if free:
                sixes = [l, self.pay(d, k), self.pay(d, k)]
                for six in sixes:
                    self.odd_filter(six)
                arms.append(balanced(0, free=[self.double_triple(d), self.double_triple(k)]))
            else:
                arms.append(balanced(1, [d, k, l]))
            if j + 2 < count:
                source = self.pay(source, source)
        assert len(source) == 2
        arms.append(balanced(0, free=source))
        return arms

    def child(self, six, spec):
        if spec in (4, 6):
            if spec == 4:
                self.odd_filter(self.pay(six, six))
            return {"type": "mixed", "names": six}
        if isinstance(spec, (tuple, list)):
            args = tuple(spec)
            if args and args[0] == "T":
                args = args[1:]
            if len(args) == 3:
                return {"type": "T", "children": [self.child(self.pay(six, six), a) for a in args]}
        raise ValueError(f"Unknown child specification {spec!r}")

    def side(self, source, group_length, terminal):
        large = self.four_groups(source, group_length)
        assert len(source) == 2
        if terminal == "loose":
            end = {"type": "loose", "names": source}
        else:
            end = self.child(self.pay(source, source), terminal)
        return {"balanced": large, "terminal": end}


def terminal_names(t):
    if t["type"] == "T":
        return list(chain.from_iterable(terminal_names(c) for c in t["children"]))
    return t["names"]


def present(part):
    return part["free"] + list(chain.from_iterable(part["mixed"]))


def build(left=3, right=5, left_terminal=(6, 6, 6), right_terminal=(6, 6, 6),
          high=(2, 2), free=False):
    """The two high chains have sum(high) arms. A free high arm has exactly two loose names."""
    h = History()
    z = h.seed
    k = h.pay(z, z)
    l = h.pay(z, k)
    r = h.pay(z, k)
    z_odd = h.pay(z, z)
    z_even = h.pay(z, z)
    h.odd_filter(z_odd)
    h.spectators.append(part(0, [z_even]))
    sources = [h.pay(k, k), h.pay(k, k)]
    high_arms = list(chain.from_iterable(h.high_arms(root, m, free)
                                         for root, m in zip(sources, high, strict=True)))
    left_side = h.side(l, left, left_terminal)
    right_side = h.side(r, right, right_terminal)
    groups = {"high": high_arms, "left": left_side, "right": right_side}
    all_names = list(chain.from_iterable(present(p) for p in high_arms + h.spectators))
    for side in (left_side, right_side):
        all_names.extend(present(side["balanced"]))
        all_names.extend(terminal_names(side["terminal"]))
    opened = set(range(1, 9))
    for j, (x, y) in enumerate(h.pairs):
        assert x != y and x in opened and y in opened
        opened.difference_update((x, y))
        opened.update(range(9 + 6*j, 15 + 6*j))
    assert len(all_names) == len(set(all_names)) and opened == set(all_names)
    return {"rank": len(h.pairs), "pairs": h.pairs, "groups": groups, "spectators": h.spectators}


def correspondence(first, second):
    """Pair equal arms after exchanging the two four-group arms, preserving all other roles."""
    pairs = []

    def match_parts(a, b):
        assert [len(g) for g in a["mixed"]] == [len(g) for g in b["mixed"]]
        assert len(a["free"]) == len(b["free"])
        pairs.extend(zip(present(a), present(b), strict=True))

    def match_terminals(a, b):
        assert a["type"] == b["type"]
        if a["type"] == "T":
            for x, y in zip(a["children"], b["children"], strict=True):
                match_terminals(x, y)
        else:
            pairs.extend(zip(a["names"], b["names"], strict=True))

    x, y = first["groups"], second["groups"]
    for a, b in zip(x["high"], y["high"], strict=True):
        assert a["port_offset"] == b["port_offset"]
        match_parts(a, b)
    for anchor, other in [("left", "right"), ("right", "left")]:
        match_parts(x[anchor]["balanced"], y[other]["balanced"])
        match_terminals(x[anchor]["terminal"], y[anchor]["terminal"])

    def grouped(parts):
        buckets = defaultdict(list)
        for p in parts:
            key = p["parity"], len(p["free"]), tuple(len(g) for g in p["mixed"])
            buckets[key].append(p)
        return buckets

    sx, sy = grouped(first["spectators"]), grouped(second["spectators"])
    assert sx.keys() == sy.keys()
    for key in sx:
        for a, b in zip(sx[key], sy[key], strict=True):
            match_parts(a, b)
    n = 8 + 4 * first["rank"]
    assert n == 8 + 4 * second["rank"]
    assert len(pairs) == len(set(i for i, _ in pairs)) == len(set(j for _, j in pairs)) == n
    return dict(sorted(pairs))


def candidate(high_count=20):
    deep = ("T",) + (("T", 6, 6, 6),) * 3
    options = {"left_terminal": "loose", "right_terminal": deep,
               "high": (10, high_count - 10), "free": True}
    first = build(3, 5, **options)
    second = build(5, 3, **options)
    return first, second, correspondence(first, second)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--swap", action="store_true", help="assign the five-groups to the left")
    parser.add_argument("--high", type=int, nargs=2, default=(10,10))
    parser.add_argument("--free", action="store_true", help="use only loose pairs at the high site")
    parser.add_argument("--candidate", action="store_true", help="loose versus two levels of T sites")
    parser.add_argument("--both", type=int, metavar="L", help="generate both candidate tapes and their correspondence")
    args = parser.parse_args()
    if args.both is not None:
        a, b, match = candidate(args.both)
        print(json.dumps({"A": a, "B": b, "correspondence": match}, separators=(",", ":")))
    else:
        left, right = (5, 3) if args.swap else (3, 5)
        deep = ("T",) + (("T", 6, 6, 6),) * 3
        options = {"left_terminal": "loose", "right_terminal": deep} if args.candidate else {}
        print(json.dumps(build(left, right, high=args.high, free=args.free, **options)))
