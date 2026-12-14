"""Price one family preparation producing two, four or six fresh copies."""

import argparse
import json
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import count
from math import prod
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("offered_census_for_parallel", HERE / "check.py")
C = module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def recipe(labels, source, issue):
    def next_birth(role, inputs):
        return C.R.step(f"{labels} {role}", inputs, next(issue))

    old_pair, = [tuple(sorted(part.names)) for part in source.children if len(part.names) == 2]
    redeem = next_birth("redeem", old_pair)
    q = redeem.output
    b = next_birth("B", q[:2])
    d = next_birth("D", q[2:4])
    c = next_birth("C", q[4:])
    i = next_birth("I", b.output[:2])
    s = next_birth("S", b.output[2:4])
    t = next_birth("T", i.output[:2])
    w = next_birth("W", (b.output[4], i.output[2]))
    j = next_birth("J", (t.output[0], w.output[0]))
    h = next_birth("high", (s.output[0], i.output[3]))
    early = (redeem, b, d, c, i, s, t, w, j)
    double_pairs, final = [], []
    for side, six in (("D", d.output), ("C", c.output)):
        a = next_birth(f"{side} first double", six[:2])
        b = next_birth(f"{side} second double", six[2:4])
        x = next_birth(f"{side} cross", (a.output[0], b.output[0]))
        double_pairs.extend((a, b))
        final.append((x, (six[4], a.output[1]), (a.output, b.output)))
    return early, h, (d.output[4], c.output[4]), tuple(double_pairs), tuple(final)


class Local:
    def __init__(self, source):
        self.parts = source.children
        self.without_source = source.acting
        self.without_high = None

    def pay(self, row, watch=None, omission=None, charge=None):
        acting = next(p for p in self.parts if set(row.pair) <= p.names)
        after = acting.advance(row)
        assert after is not None
        resulting = C.split(after)
        if watch is not None:
            assert tuple(sorted(watch)) in C.birth_loss(acting, row, resulting)
            withheld = getattr(self, omission)
            later = withheld.advance(row)
            assert withheld.offers(watch) and later is not None and later.offers(watch), row
        if charge is not None:
            charge(row, len(acting.names))
        self.parts = tuple(p for p in self.parts if p is not acting) + resulting
        if self.without_source is not None:
            self.without_source = self.without_source.advance(row)
        if self.without_high is not None:
            self.without_high = self.without_high.advance(row)
        return acting, resulting


def prepare(source, number, issue, charge):
    local = Local(source)
    early, high, watched, prep, final = recipe(f"fork {number}", source, issue)
    for row in early:
        local.pay(row, charge=charge)
    without_high = C.joined(local.parts)
    local.pay(high, watch=watched, omission="without_source", charge=charge)
    local.without_source = None
    local.without_high = without_high
    for row in prep:
        local.pay(row, charge=charge)
    return local, final, {"high": C.serial(high), "high_watch": watched}


def pay_copy(local, plan, reference, charge):
    row, watch, groups = plan
    actual = next(p for p in local.parts if set(row.pair) <= p.names)
    withheld = local.without_high
    for reading in (actual, withheld):
        for group in groups:
            assert set(group) <= reading.names
            assert all(C.READER.exchangeable(reading.diagram, reading.missing, group[0], n) for n in group[1:])
    before, children = local.pay(row, watch=watch, omission="without_high", charge=charge)
    mapping = C.matching(before, row.pair, reference.acting, reference.paid.pair)
    assert mapping is not None
    assert sorted((len(p.names), p.count) for p in children) == [(2, 2), (16, 27900)]
    return C.Candidate(0, before, row, children, (), ()), {"paid": C.serial(row), "watch": watch,
                                                          "type_name_match_to_35": mapping, "possible_pairs": 36}


def check_orders(local, final, reference):
    for order in (final, final[::-1]):
        other = Local(reference)
        other.parts = local.parts
        other.without_source = None
        other.without_high = local.without_high
        for row in order:
            pay_copy(other, row, reference, None)


def run(reference, first_new_name, prepared_roots):
    issued_names = count(first_new_name, 6)
    tape, forks = [], []

    def charge(row, acting_size):
        family_size = len(reference.acting.names)+4+4*len(tape)
        tape.append({**C.serial(row), "role": row.role, "acting_size": acting_size,
                     "specified_pair_probability": Fraction(2, family_size*(acting_size-1))})

    pool = [reference]
    for i in range(1, prepared_roots):
        local, final, certificate = prepare(pool.pop(), i, issued_names, charge)
        copies = []
        for plan in final:
            new, checked = pay_copy(local, plan, reference, charge)
            pool.append(new)
            copies.append(checked)
        forks.append({**certificate, "copies": copies})
        assert len(tape) == 16*i
    assert len(pool) == prepared_roots
    ready = []
    for i, root in enumerate(pool, prepared_roots):
        local, final, certificate = prepare(root, i, issued_names, charge)
        check_orders(local, final, reference)
        ready.append((local, final, certificate))

    before_crosses = len(tape)
    size = len(reference.acting.names)+4+4*before_crosses
    assert before_crosses == 30*prepared_roots-16
    prefix_chance = prod(row["specified_pair_probability"] for row in tape)
    copies, found = [], []
    for local, final, certificate in ready:
        local_copies = []
        for plan in final:
            new, checked = pay_copy(local, plan, reference, charge)
            copies.append(new)
            local_copies.append(checked)
        found.append({**certificate, "copies": local_copies})
    kept = [frozenset().union(*(p.names for p in copy.children)) for copy in copies]
    assert len(kept) == 2*prepared_roots and len(set().union(*kept)) == sum(map(len, kept))
    for family, checked in zip(kept, (c for f in found for c in f["copies"]), strict=True):
        row = next(i for i, step in enumerate(tape) if step["issued"] == checked["paid"]["issued"])
        assert all(family.isdisjoint(step["paid"]) for step in tape[row+1:])

    # Each unfinished marked fourteen contributes 36 pairs, each with the same probability.
    continuation_probability = prod(Fraction(72*(2*prepared_roots-i), 13*(size+4*i))
                                    for i in range(2*prepared_roots))
    event_probability = prefix_chance*continuation_probability
    return {"prepared_roots": prepared_roots, "preparation_service": before_crosses,
            "available_pairs_at_preparation": 72*prepared_roots,
            "common_final_service": len(tape), "fresh_copies_on_event": 2*prepared_roots,
            "preparation_probability": prefix_chance, "conditional_completion_probability": continuation_probability,
            "unconditional_event_probability": event_probability,
            "fixed_rank_mean_lower_bound": 2*prepared_roots*event_probability,
            "forks_making_prepared_roots": forks, "final_copies": found, "named_family_tape": tape}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepared", type=int, nargs="+", default=(1, 2, 3), choices=range(1, 4))
    args = parser.parse_args()
    base, catalogue = C.seed()
    first = base[-1].output[-1] + 1
    print(json.dumps({m: run(catalogue.entries[0], first, m) for m in args.prepared}, indent=2, default=str))


if __name__ == "__main__":
    main()
