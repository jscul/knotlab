"""Paid guard entrance from one fresh even six, and actual cheap consequences."""

import argparse
import json
import sys
from fractions import Fraction as F
from functools import cache
from math import prod
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001" / "code"))
import law3 as law


SEED_TO_EVEN = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))


def phase(k, kind):
    tape = list(SEED_TO_EVEN)

    def pay(pair):
        tape.append(tuple(pair))
        return law.six(len(tape))

    start = law.six(len(tape))
    a = pay(start[:2])
    b = pay((start[2], a[0]))
    x = start[3:]
    left = pay((a[1], b[0]))
    right = pay((a[2], b[1]))
    old = (x, a[3:], b[2:])
    guards = []
    for _ in range(k):
        c, d = pay((left[0], right[0])), pay((left[1], right[1]))
        for full in (left, right):
            guards.append((full[4:], pay(full[2:4])))
        left, right = c, d
    ordinary = (*old, left, right)
    prepared = len(tape)
    watches, rivals, released = {}, [], {}
    if kind == "chain":
        previous = pay((x[0], left[0]))
        watches[len(tape)] = (x[1], b[2])
        for i in range(k):
            ri, ui = guards[2*i]
            rj, uj = guards[2*i+1]
            index = len(tape)
            previous = pay((ri[0], rj[0]))
            watches[len(tape)] = (ui[2], law.six(index)[0])
            rivals.append((index, len(tape), ui[:2]))
            released[len(tape)] = (ui, uj)
    elif kind == "release":
        helper = left
        for r, u in guards:
            helper = pay((r[0], helper[0]))
            watches[len(tape)] = (u[0], b[2])
            released[len(tape)] = (u,)
    elif kind == "roles":
        pay((x[0], left[0]))
        watches[len(tape)] = (x[1], b[2])
    else:
        assert kind == "opening"
    return tape, watches, rivals, ordinary, tuple(guards), prepared, released


def part(state, name):
    return next((p for p in state if name in p.varof), None)


def meets(state, pair):
    p = part(state, pair[0])
    return p is not None and pair[1] in p.varof and law.meets(p, *pair)


def pay(state, pair, rank):
    assert meets(state, pair), (rank, pair)
    p = part(state, pair[0])
    return tuple(q for q in state if q is not p) + tuple(law.birth(p, *pair, law.six(rank)))


def verify_words(tape, watches, rivals, ordinary, guards, prepared, released, main_parity):
    sys.path.insert(0, str(RESEARCH / "OLDER-CAUSES-20261215-001" / "menus"))
    from replay import Diagram, Row, SEED, factor, literal_play, names_mask, reverse_payment, word_filter

    d = Diagram()
    states = [(d.primitive(SEED), frozenset(SEED))]

    def advance(state, pair, rank, check_reverse=False):
        assert set(pair) <= state[1] and d.meet(state[0], pair), (pair, rank)
        fresh = law.six(rank)
        row = Row(*pair, fresh, names_mask(fresh))
        updated = literal_play(d, *state, (row,))
        if check_reverse:
            reverse_payment(d, state, updated, row)
        return updated

    for rank, payment in enumerate(tape, 1):
        before = states[-1]
        states.append(advance(before, payment, rank))
        if rank in watches:
            assert d.meet(before[0], watches[rank]) and not d.meet(states[-1][0], watches[rank])
        for u in released.get(rank, ()):
            factor(d, states[-1], u, {2, 4})

    names = tuple(sorted(sum(ordinary, ()) + sum((r+u for r,u in guards), ())))

    @cache
    def parity(left, bit):
        if not left:
            return int(bit == 0)
        return d.node(left[0], parity(left[1:], bit), parity(left[1:], bit^1))

    predicate = parity(names, main_parity)
    for group in ordinary:
        predicate = d.and_(predicate, word_filter(d, group, set(range(1, len(group)))))
    for r, u in guards:
        e = parity(u, 0)
        split = word_filter(d, r, set(range(1,len(r))))
        condition = d.negate(d.and_(d.negate(e), d.negate(split)))
        predicate = d.and_(d.and_(predicate, condition), word_filter(d, u, {1, 2, 3, 4, 5}))
    truth = d.negate(states[prepared][0])
    outside = d.exists(truth, frozenset(names))
    assert d.and_(predicate, outside) == truth
    for source, target, rival in rivals:
        before = advance(states[source-1], rival, source, check_reverse=True)
        assert d.meet(before[0], watches[source])
        assert d.meet(before[0], watches[target])
        after = advance(before, tape[target-1], target, check_reverse=True)
        assert d.meet(after[0], watches[target])
    return {"exact_stock_formula": True, "literal_restored_links": len(rivals),
            "literally_checked_even_releases": sum(map(len, released.values()))}


def run(k, kind, literal):
    tape, watches, rivals, ordinary, guards, prepared, released = phase(k, kind)
    state = [(law.seed_part(),)]
    entries = []
    stock = frozenset(sum(ordinary, ()) + sum((r+u for r,u in guards), ()))
    family = None
    for rank, couple in enumerate(tape, 1):
        before = state[-1]
        p = part(before, couple[0])
        size, total = len(p.names), sum(len(q.names) for q in before)
        after = pay(before, couple, rank)
        state.append(after)
        spot = {"rank": rank, "pair": couple, "issued": law.six(rank), "paying_size": size,
                "global": F(2, total*(size-1))}
        if family is not None:
            assert set(couple) <= family and set(p.names) <= family
            spot["six_family_size"] = len(family)
            spot["six_family"] = F(2, len(family)*(size-1))
            family = family.difference(couple).union(law.six(rank))
        if rank == 6:
            family = frozenset(law.six(rank))
            starter = part(after, law.six(rank)[0])
            assert set(starter.names) == family and starter.parity == 0
        if rank == prepared:
            main = part(after, ordinary[0][0])
            assert set(main.names) == family == stock and len(stock) == 22+16*k
        if rank in watches:
            watch = watches[rank]
            assert meets(before, watch) and not meets(after, watch)
        for u in released.get(rank, ()):
            p_u = part(after, u[0])
            assert set(p_u.names) == set(u) and p_u.parity == 0
        entries.append(spot)
    for source, target, rival in rivals:
        changed = pay(state[source-1], rival, source)
        assert meets(changed, watches[source]) and meets(changed, watches[target])
        assert meets(pay(changed, tape[target-1], target), watches[target])
    counts = {"before_paying_source": len(stock), "guard_count": len(guards),
              "family_price_through_stock": prod(e["six_family"] for e in entries[6:prepared]),
              "family_price_all_specified": prod(e["six_family"] for e in entries[6:]),
              "global_price_through_seed": prod(e["global"] for e in entries[:6]),
              "global_price_consecutive": prod(e["global"] for e in entries)}
    if kind == "chain":
        s = len(stock)
        assert len(rivals) == k
        expect = [24+16*k-8*j for j in range(k)]
        assert [e["paying_size"] for e in entries[prepared+1:]] == expect
        counts["cumulative_continuing_reciprocal"] = sum(F(1, c-1) for c in expect)
        counts["all_RR_actual_weight_after_source"] = prod(F(4*(2*k-2*j)*(2*k-2*j-1),
                                                              (s+4+4*j)*(expect[j]-1)) for j in range(k))
    if kind == "release":
        assert all(len(u) == 6 for u, in released.values())
        assert len([p for p in state[-1] if set(p.names) <= family]) == 1 + 2*k
        for rank, (r, u) in enumerate(guards, prepared+1):
            paid = tape[rank-1]
            other = law.six(rank-1) if rank > prepared+1 else ordinary[-2]
            assert paid == (r[0], other[0])
            assert law.origin(r[0]) != law.origin(other[0])
            assert set(other) <= set(part(state[rank-1], other[0]).names)
        counts["parts_added_without_first_double_or_terminal_single"] = 2*k
    if kind == "roles":
        final = len(tape) + 1
        ri, ui = guards[0]
        rj, uj = guards[1]
        w0 = law.six(final-1)[0]
        roles = {}
        for left, right, parts, lost in ((ri, rj, (6, 6), True), (ri, uj, (6, 2), True),
                                        (ui, uj, (2, 2), False)):
            state_after = pay(state[-1], (left[0], right[0]), final)
            assert meets(state[-1], (ui[2], w0))
            assert (not meets(state_after, (ui[2], w0))) == lost
            sizes = [len(p.names) for p in state_after if set(p.names) <= family.union(law.six(final))]
            assert all(sizes.count(n) >= parts.count(n) for n in set(parts))
            roles[str(parts)] = {"paid_pair": (left[0], right[0]), "same_old_watch": (ui[2], w0),
                                 "lost_watch": lost, "sizes": sorted(sizes)}
        counts["first_payment_roles"] = roles
    if literal:
        counts.update(verify_words(tape, watches, rivals, ordinary, guards, prepared, released, main.parity))
    return {"batches": k, "kind": kind, "entries": entries, "counts": counts, "watches": watches,
            "replacements": rivals, "guards": guards}


def wide_stock(k):
    tape, _, _, ordinary, _, _, _ = phase(0,"opening")

    def append(pair):
        tape.append(tuple(pair))
        return law.six(len(tape))

    spare = list(ordinary[:3])
    pool = list(ordinary[-2:])
    while len(pool) < k+1:
        a,b = pool[:2]
        pool = pool[2:]+[append((a[i],b[i])) for i in range(3)]
        spare.extend((a[3:], b[3:]))
    guards = tuple((six[2:],append(six[:2])) for six in pool[:k])
    free = pool[k]
    prepared = len(tape)
    remaining_ordinary = tuple(spare + pool[k:])
    releases, watches = {}, {}
    for r,u in guards:
        for watched_r in r[:3]:
            free = append((watched_r,free[0]))
        releases[len(tape)] = (u,)
        watches[len(tape)] = (u[0],ordinary[2][0])

    states = [(law.seed_part(),)]
    group = set(law.six(6))
    count = []
    for rank,pair in enumerate(tape,1):
        before = states[-1]
        states.append(pay(before,pair,rank))
        if rank >= 7:
            assert set(pair) <= group
            group = group.difference(pair).union(law.six(rank))
        if rank == prepared:
            starting = part(states[-1],ordinary[2][0])
            assert set(starting.names) == group
        if rank > prepared:
            sizes = tuple(sorted(len(p.names) for p in states[-1] if set(p.names) <= group))
            assert 2 not in sizes and sizes.count(6) == (rank-prepared)//3
            count.append(sizes)
            if rank in watches:
                assert meets(before,watches[rank]) and not meets(states[-1],watches[rank])
    before_stock = part(states[prepared],ordinary[2][0])
    literal = verify_words(tape,watches,(),remaining_ordinary,guards,prepared,releases,before_stock.parity)
    return {"wide_guards": k, "sizes_in_diagnostic": count, "parts_added_without_terminal_single": k,
            "named_tape": tape, "prepared_at": prepared, "source_size": len(before_stock.names),
            "starting_ordinary_full_helper_choices": 6, **literal}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    batches = (1,) if args.pilot else (1, 2, 4)
    rows = [run(k, mode, True) for k in batches for mode in ("chain", "release")]
    rows.append(run(1, "roles", True))
    rows.extend(wide_stock(k) for k in ((1,) if args.pilot else (1, 4)))
    args.output.write_text(json.dumps(rows, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
