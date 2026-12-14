"""Named sources and competing returns from the original eight names."""

from dataclasses import dataclass
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


REFERENCE = Path(__file__).resolve().parents[2] / "OFFERED-RETURNS-20261214-001"


def load(stem, name):
    spec = spec_from_file_location(name, REFERENCE / stem)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RESERVE = load("horizons/reserve.py", "repeat_reservations")
FRESH = RESERVE.menu.fresh
C = FRESH.C
RAW = C.CHECK


class Tape:
    def __init__(self):
        prefix, _, detail = C.ADV.plan(3)
        self.rows = list(prefix)
        self.entrance = self.pay("redeem", detail["ten"]["remainder"][2:])

    def pay(self, label, pair):
        row = C.R.step(label, tuple(pair), 9 + 6*len(self.rows))
        self.rows.append(row)
        return row.output

    def slot(self, label):
        return next(i for i, r in enumerate(self.rows, 1) if r.role == label)


def fourteen(tape, entering, label):
    first = tape.pay(label + " I", entering[:2])
    second = tape.pay(label + " J", entering[2:4])
    issued = tape.pay(label, (entering[4], first[0]))
    return entering[5], first[1:], issued, second


def pin_odd(tape, group, label):
    left = tape.pay(label + " I", group[:2])
    right = tape.pay(label + " J", group[2:4])
    fresh = tape.pay(label + " N", (left[0], right[0]))
    tape.pay(label + " pin", (group[4], fresh[1]))


def divide(tape, group, label):
    first = tape.pay(label + " first", group[:2])
    second = tape.pay(label + " second", group[2:4])
    third = tape.pay(label + " third", group[4:])
    pin_odd(tape, first, label + " private")
    return second, third


@dataclass
class Core:
    old: tuple
    issuing: tuple
    neutral: tuple
    previous: tuple


def form(tape, single, five, old_receipt, label):
    neutral = tape.pay(label + " cross", (single, five[0]))
    issuing = tape.pay(label + " double", five[1:3])
    return Core(five[3:], issuing, neutral, old_receipt)


def mark(tape, core, kind, label):
    a = core.old[0]
    k = core.issuing[0]
    c = core.neutral[0]
    pair = {"G20": (a, k), "J20": (a, c), "P20": (k, c), "G24": (a, k)}[kind]
    return tape.pay(label, pair)


def guarded(tape, q, label):
    b = tape.pay(label + " B", q[:2])
    c = tape.pay(label + " C", (q[2], b[0]))
    other = tape.pay(label + " Q", (q[3], b[1]))
    k = tape.pay(label + " K", b[2:4])
    pin_odd(tape, c, label + " fix C")
    u, v = divide(tape, other, label + " divide Q")
    return b[4:], k, u, v


def source(kind):
    tape = Tape()
    q = tape.entrance
    if kind == "advance22":
        arms = [tape.pay("arm" + str(j), q[j:j+2]) for j in (0, 2, 4)]
        tape.pay("advance", arms[0][:2])
        tape.pay(kind, (arms[1][0], arms[2][0]))
        return tape, None
    if kind in ("guard20", "guardCross20"):
        old, k, u, v = guarded(tape, q, "opening")
        pair = (old[0], k[0]) if kind == "guard20" else (u[0], v[0])
        receipt = tape.pay(kind, pair)
        return tape, (old, k, u, v, receipt)
    a, b, w, _ = fourteen(tape, q, "p")
    core = form(tape, a, b, w, "first")
    if kind == "G24":
        tape.pay("advance neutral", core.neutral[:2])
    issued = mark(tape, core, kind, kind)
    return tape, (core, issued)


def candidate(kind):
    tape, _ = source(kind)
    _, catalogue = C.seed()
    start = catalogue.entries[0]
    factors, omissions = start.children, ((0, start.acting),)
    suffix = tuple(tape.rows[35:])
    last = None
    for i, row in enumerate(suffix, 1):
        prior, children, alternatives, restored = FRESH.successor(factors, omissions, row)
        if restored:
            alternatives.append((i, C.joined(factors)))
        factors = tuple(p for p in factors if p is not prior) + children
        omissions = alternatives
        last = C.Candidate(0, prior, row, children, suffix, restored)
    assert last.causes, kind
    return last


def two_copies(fast_first=False):
    tape, (core, issued) = source("G20")
    copies = {}

    def fast():
        new = form(tape, core.old[1], core.issuing[1:], issued, "fast")
        receipt = mark(tape, new, "G20", "fast")
        copies["fast"] = new, receipt

    def slow():
        pin_odd(tape, core.previous, "slow pin")
        a, b, w, _ = fourteen(tape, core.neutral, "slow p")
        new = form(tape, a, b, w, "slow")
        receipt = mark(tape, new, "G20", "slow")
        copies["slow"] = new, receipt

    for prepare in ((fast, slow) if fast_first else (slow, fast)):
        prepare()
    for label, (new, receipt) in copies.items():
        entire = {new.old[1], *new.issuing[1:], *new.neutral, *new.previous, *receipt}
        assert len(entire) == 24
        assert all(entire.isdisjoint(row.pair) for row in tape.rows[tape.slot(label):])
    return tape, copies


def two_direct(pair_first):
    kind = "guardCross20"
    tape, (old, k, _, _, _) = source(kind)
    order = ("pair", "six") if pair_first else ("six", "pair")
    watches, copies = {}, []
    for role in order:
        entering = tape.pay("redeem separated pair", old) if role == "pair" else k
        a, control, u, v = guarded(tape, entering, role)
        receipt = tape.pay(role, (u[0], v[0]))
        watches[role] = a[0], control[1]
        names = {*a, *control, *u[1:], *v[1:], *receipt}
        assert len(names) == 24
        copies.append((len(tape.rows), names))
    assert copies[0][1].isdisjoint(copies[1][1])
    for slot, names in copies:
        assert all(names.isdisjoint(row.pair) for row in tape.rows[slot:])
    return tape, watches
