"""Exact projections and menu components for the frozen literal word engine."""

import hashlib
import resource
import sys
import time
from functools import cache
from pathlib import Path


REPLAY = Path(__file__).resolve().parents[2] / "NEEDED-CHOICES-20261219-001/replay"
sys.path.insert(0, str(REPLAY))
from replay import (
    State, WORDS_SHA256, check_twelve, count, demand, live_menu,
    named_price, parity_counts, read, words,
)


def fixed_word(root, assignments):
    return words.fixes(root, tuple(sorted(assignments, reverse=True)))


def witness(root, assignments=()):
    chosen = set(name for name, bit in assignments if bit)
    root = fixed_word(root, assignments)
    if not root:
        return None
    while root > 1:
        name, zero, one = words.nodes[root]
        if not zero:
            chosen.add(name)
        root = zero or one
    return chosen


def project_counts(root, names):
    """Count the exact existential projection by even and odd total."""
    names = set(names)
    nodes = [None, None]

    @cache
    def make(name, zero, one):
        if not zero and not one:
            return 0
        nodes.append((name, zero, one))
        return len(nodes)-1

    @cache
    def combine(left, right):
        if not left or left == right:
            return right
        if not right:
            return left
        a, l0, l1 = nodes[left]
        b, r0, r1 = nodes[right]
        assert a == b
        return make(a, combine(l0, r0), combine(l1, r1))

    @cache
    def project(node):
        if node < 2:
            return node
        n, zero, one = words.nodes[node]
        z, o = project(zero), project(one)
        return make(n, z, o) if n in names else combine(z, o)

    @cache
    def total(node):
        if node < 2:
            return node, 0
        _, zero, one = nodes[node]
        ze, zo = total(zero)
        oe, oo = total(one)
        return ze+oo, zo+oe

    return total(project(root))


def parts(root):
    adj = words.menu(root)[0]
    remaining = set(adj)
    answer = []
    while remaining:
        first = min(remaining)
        pending = [first]
        seen = {first}
        for name in pending:
            new = set(words.positions(adj[name])) - seen
            pending.extend(new)
            seen.update(new)
        answer.append(seen)
        remaining.difference_update(seen)
    return answer


def factors(root):
    """Check the complete missing table against the product of its projections."""
    records = []
    size = 1
    for names in parts(root):
        even, odd = project_counts(root, names)
        size *= even + odd
        records.append({"names": sorted(names), "even": even, "odd": odd})
    return {"parts": records, "missing": count(root), "is_product": size == count(root)}


def mixed_reference(groups):
    even, odd = 1, 0
    for names in groups:
        half = 2**(len(names)-1)
        e = half - 1 - (len(names) % 2 == 0)
        o = half - (len(names) % 2 != 0)
        even, odd = even*e + odd*o, even*o + odd*e
    return even, odd


def exact_mixed_product(root, groups):
    """Certify the product reference after conditioning each actual part's total."""
    named = [n for group in groups for n in group]
    assert len(named) == len(set(named)) and set(named) == set(words.labels(root))
    for group in groups:
        for value in (0, 1):
            assert not fixed_word(root, tuple((name, value) for name in group))
    ledger = factors(root)
    assert ledger["is_product"]
    for part in ledger["parts"]:
        names = set(part["names"])
        inside = [group for group in groups if names.issuperset(group)]
        assert set(n for group in inside for n in group) == names
        reference = mixed_reference(inside)
        supported = (part["even"], part["odd"])
        assert sum(n > 0 for n in supported) == 1
        sign = int(part["odd"] > 0)
        assert supported[sign] == reference[sign]
        part["mixed"] = inside
        part["total"] = sign
    return ledger


def read_named(start, issue):
    cut = start.copy()
    steps = []
    pays = read(cut, issue, steps)
    return cut, {"steps": steps, "price": named_price(steps), "pays": pays}


def seed(isolated=False):
    start = State(words.seed(), 9)
    steps = []
    opening = demand(start, (1, 2), steps, "seed birth")
    checked = check_twelve(start.root)
    if isolated:
        for i in range(4):
            demand(start, (3+i, 9+i), steps, "four crosses")
        opening = demand(start, (7, 8), steps, "isolated six birth")
        adj = words.menu(start.root)[0]
        assert all(set(words.positions(adj[name])) == set(opening) - {name} for name in opening)
        assert project_counts(start.root, opening) == (30, 0)
    return start, opening, {"steps": steps, "price": named_price(steps),
                            "menu": live_menu(start.root), "twelve": checked}


def resources(started):
    return {
        "wall_seconds": round(time.monotonic() - started, 4),
        "max_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "words_sha256": WORDS_SHA256,
        "replay_helpers_sha256": hashlib.sha256((REPLAY / "replay.py").read_bytes()).hexdigest(),
    }
