"""Literal small branch tests of two nonordinary ways to replace a loss."""

import argparse
import json
from dataclasses import dataclass
from functools import cache
from itertools import combinations, count

from eight import watch_at_exterior
from replay import BASE, R, READER, Cut, legal, literal_watch, lost_pairs, pair, plan, two_live


@dataclass(frozen=True)
class Loss:
    name: str
    parent: str
    watch: tuple[int, ...]
    side: tuple[int, ...]
    singleton: int
    five: tuple[int, ...]
    receipt: tuple[int, ...]
    first_restored: int


class Tape:
    def __init__(self):
        earlier, _, _ = plan(0)
        self.rows = list(earlier[:14])
        self.starts = count(93, 6)

    def pay(self, name, inputs):
        row = R.step(name, inputs, next(self.starts))
        self.rows.append(row)
        return row.output

    def retire(self, loss):
        self.pay(f"expire {loss.name}", loss.receipt[:2])

    def opening(self, name, parent, q):
        a = self.pay(f"{name} first double", q[:2])
        b = self.pay(f"{name} second double", q[2:4])
        w = self.pay(name, (q[4], a[0]))
        return Loss(name, parent, pair(a[1], b[0]), b, q[5], a[1:], w, q[4])

    def principal(self, name, parent, z, v):
        x = self.pay(f"{name} cross", (v[0], z))
        u = self.pay(f"{name} double", v[1:3])
        f = self.pay(name, (v[3], x[0]))
        return Loss(name, parent, pair(u[0], x[1]), u, v[4], x[1:], f, v[3])

    def children(self, p):
        start = len(self.rows)
        side = self.opening(f"{p.name}.S", p.name, p.side)
        middle = len(self.rows)
        principal = self.principal(f"{p.name}.P", p.name, p.singleton, p.five)
        return side, principal, (start, middle, len(self.rows))


def layout():
    tape = Tape()
    root = tape.opening("G", "h", tuple(range(45, 51)))
    tape.pay("expire h", tape.rows[13].output[:2])
    side, principal, block = tape.children(root)
    tape.retire(root)
    leaves = []
    splits = {root.name: (side, principal)}
    for child in (side, principal):
        a, b, _ = tape.children(child)
        leaves.extend((a, b))
        splits[child.name] = (a, b)
        tape.retire(child)
    return tuple(tape.rows), (root, side, principal, *leaves), splits, block


def pair_only():
    tape = Tape()
    q = tuple(range(45, 51))
    a = tape.pay("first Q double", q[:2])
    b = tape.pay("second Q double", q[2:4])
    d = tape.pay("G", (a[0], b[0]))
    tape.pay("expire h", tape.rows[13].output[:2])
    x = tape.pay("A2 B2", (a[1], b[1]))
    u = tape.pay("A3 A4", a[2:4])
    tape.pay("e", (u[0], x[0]))
    tape.pay("expire G", d[:2])
    f = tape.principal("f", "e", x[1], u[1:])
    g = tape.opening("g", "f", f.side)
    return tuple(tape.rows), (f, g), (q, a, b, u, x)


def legal_or_stop(seed, rows, omissions=()):
    return BASE.turn(seed, rows, omissions)


def odd_section(state, six, pins=()):
    d, missing = R.missing_diagram(state)
    odd = d.both(missing, d.weight(six, (1, 3, 5)))
    pinned = dict(pins)
    for n, bit in pinned.items():
        odd = d.fix(odd, n, bit)
    assert odd, (six, pins)
    for n in sorted(state.live - set(six) - pinned.keys()):
        low = d.fix(odd, n, 0)
        pinned[n] = int(not low)
        odd = low or d.fix(odd, n, 1)
    fixed = missing
    for n, bit in pinned.items():
        fixed = d.fix(fixed, n, bit)
    assert fixed == d.weight(six, (1, 3, 5))
    return dict(sorted(pinned.items()))


def sum_support(state, names, number_of_draws):
    d, missing = R.missing_diagram(state)
    return [p for p in (0, 1) if d.both(missing, d.parity(names, p ^ (number_of_draws % 2)))]


def component(cut, name):
    return next(p for p in READER.components(cut.state.live, cut.offers) if name in p)


def no_mixed_triple(cut, inputs):
    sites = component(cut, inputs[0])
    assert set(inputs) <= set(sites)
    d, missing = R.missing_diagram(cut.state)
    count_zero = 0
    for triplet in combinations(sites, 3):
        if not set(triplet).isdisjoint(inputs):
            @cache
            def contains_zeroes(test):
                if test in (0, 1):
                    return bool(test)
                n, low, high = d.nodes[test]
                if n > triplet[-1]:
                    return True
                return contains_zeroes(low) or (n not in triplet and contains_zeroes(high))

            assert contains_zeroes(missing), (inputs, triplet)
            contains_zeroes.cache_clear()
            count_zero += 1
    return count_zero


def principal_factor(cut, node):
    tracked = (node.singleton,) + node.five + node.receipt
    whole = component(cut, node.singleton)
    assert set(tracked) <= set(whole)
    local, words = BASE.FAN.local_factor(cut.state, whole)
    support = [p for p in (0, 1) if local.both(words, local.parity(whole, p))]
    assert len(support) == 1
    spectators = words
    for n in tracked:
        spectators = local.hide(spectators, n)
    condition = local.all((spectators, local.parity(whole, support[0]),
                           local.weight(node.five, (1, 2, 3, 4)), local.weight(node.receipt, (1, 2, 3, 4, 5))))
    assert condition == words
    return {"size": len(whole), "parity": support[0]}


def descendant_group(rows, before, after, group):
    live = set(group)
    for r in rows[before:after]:
        touched = set(r.pair) & live
        if touched:
            assert touched == set(r.pair)
            live.difference_update(touched)
            live.update(r.output)
    return live


def watches(cuts, idx, watched):
    return [literal_watch(s, watched) for s in cuts[idx-1:idx+1]]


def check_link(actual, other, idx, watch, expected=True):
    assert len(actual) > idx and len(other) > idx
    assert watches(actual, idx, watch) == ["written", "refused"]
    verdict = watches(other, idx, watch)
    assert verdict == ["written", "written" if expected else "refused"], (idx, watch, verdict)
    return {"slot": idx, "watch": watch, "omission_before_after": verdict}


def audit_tree(pilot):
    seed = R.POLICY.seed()
    rows, nodes, splits, (left, middle, right) = layout()
    root, s, p, *_ = nodes
    if pilot:
        actual, _ = legal(seed, rows[:right])
        other, _ = legal_or_stop(seed, rows[:right], ("G",))
        return {n.name: check_link(actual, other, i+1, n.watch) for i, r in enumerate(rows[:right])
                for n in (s, p) if r.role == n.name}

    indices = {row.role: i for i, row in enumerate(rows, 1)}
    actual, _ = legal(seed, rows)
    cuts = [Cut.of(c) for c in actual]
    actual_lost = {r.role: lost_pairs(cuts[i-1], cuts[i]) for i, r in enumerate(rows, 1)}
    assert {r for r, pairs in actual_lost.items() if pairs} == {"h"} | {n.name for n in nodes}
    omitted = {source: legal_or_stop(seed, rows, (source,)) for source in ("h", root.name, s.name, p.name)}
    h_spend = indices["expire h"]
    h_receipt = rows[indices["h"]-1].output
    assert indices[root.name] < h_spend and set(h_receipt) <= actual[h_spend-1].live
    assert set(rows[h_spend-1].pair) <= set(h_receipt)
    h_stop = omitted["h"][1][-1]
    assert h_stop["status"] == "unavailable" and h_stop["role"] == "expire h"
    reports = {}
    for node in nodes:
        n = indices[node.name]
        before, after = cuts[n-1:n+1]
        assert node.watch in actual_lost[node.name]
        assert BASE.FAN.mixed_factor(after.state, (node.side,), 0) == 30
        reports[node.name] = {"row": rows[n-1].row, "lost_survivor_meetings": len(actual_lost[node.name]),
                              "prepaid_nonordinary_zero_triples": no_mixed_triple(before, rows[n-1].pair),
                              "new_even_six": node.side, "principal": principal_factor(after, node)}
        alt, _ = omitted[node.parent]
        BASE.row_correspondence(actual[n], alt[n], (rows[indices[node.parent]-1],))
        reports[node.name].update(check_link(actual, alt, n, node.watch))
        marker = indices[f"{node.name} first double"]-1 if not node.name.endswith(".P") else None
        if marker is not None:
            parent_q = tuple(range(45, 51)) if node.parent == "h" else next(x.side for x in nodes if x.name == node.parent)
            pinned = odd_section(alt[marker], parent_q)
            assert all(watch_at_exterior(alt[i], node.watch, pinned) for i in (n-1, n))
            reports[node.name]["fixed_exterior_through_watch"] = pinned
        else:
            ancestor = next(x for x in nodes if x.name == node.parent)
            pins = {ancestor.five[-1]: 1, rows[indices[ancestor.name]-1].pair[1]: 0}
            assert all(set(pins) <= alt[i].live for i in (n-1, n))
            assert watch_at_exterior(alt[n-1], node.watch, pins)
            assert watch_at_exterior(alt[n], node.watch, pins)
            reports[node.name]["partial_pins_through_watch"] = pins
    common = {}
    for parent, (side, principal) in splits.items():
        n_side, n_principal = (indices[x.name] for x in (side, principal))
        ancestor = next(x for x in nodes if x.name == parent)
        alt, receipts = omitted[parent]
        current = descendant_group(rows, indices[parent], n_side, ancestor.side)
        time_first_cross = indices[f"{principal.name} cross"]
        after_side = sum_support(alt[n_side], current, 3)
        after_principal_first = sum_support(alt[time_first_cross], current, 3)
        assert after_side == [0, 1] and after_principal_first == [0]
        assert literal_watch(alt[n_principal], side.watch) == "refused"
        retired = indices[f"expire {parent}"]
        assert (n_side < n_principal < retired) and not actual_lost[f"expire {parent}"]
        assert set(ancestor.receipt) <= actual[retired-1].live
        assert set(rows[retired-1].pair) <= set(ancestor.receipt)
        blocked = receipts[-1]
        assert len(alt) == retired and blocked["role"] == f"expire {parent}" and blocked["status"] == "unavailable"
        common[parent] = {"side_parity_after_side_paid": after_side, "side_parity_after_first_principal_use": after_principal_first,
                          "side_watch_after_principal_paid": "refused", "retirement": rows[retired-1].row,
                          "stop_in_parent_omission": blocked}

    reverse_rows = rows[:left] + rows[middle:right] + rows[left:middle] + rows[right:]
    rev, _ = legal(seed, reverse_rows)
    equivalence = READER.REPLAY.compare_whole(actual[right], rev[right])
    rev_omitted, _ = legal_or_stop(seed, reverse_rows, (root.name,))
    reversed_watches = {s.name: check_link(rev, rev_omitted, right, s.watch, False),
                        p.name: check_link(rev, rev_omitted, left+3, p.watch)}

    retire_side, retire_main = (f"expire {n.name}" for n in (s, p))
    commute_rows = tuple(r for r in rows if r.role not in (retire_side, retire_main)) + (
        rows[indices[retire_side]-1], rows[indices[retire_main]-1])
    commute_actual, _ = legal(seed, commute_rows)
    deferred_equal = READER.REPLAY.compare_whole(actual[-1], commute_actual[-1])
    joint, joint_receipts = legal_or_stop(seed, commute_rows, (s.name, p.name))
    joint_results = {}
    common_indices = {row.role: i for i, row in enumerate(commute_rows, 1)}
    erased = {rows[indices[n.name]-1].row for n in (s, p)}
    for child in (s, p):
        for grandchild in splits[child.name]:
            slot = common_indices[grandchild.name]
            assert joint[slot].roster == tuple(row for row in commute_actual[slot].roster if row not in erased)
            joint_results[grandchild.name] = check_link(commute_actual, joint, slot, grandchild.watch)
    assert joint_receipts[-1]["role"] == retire_side and joint_receipts[-1]["status"] == "unavailable"
    return {"rows": [r.row for r in rows], "losses": reports, "one_order": common, "expiry_of_h": h_stop,
            "reverse_order_actual_equality": equivalence, "reverse_order_omission_watches": reversed_watches,
            "deferred_retirement_actual_equality": deferred_equal, "joint_sibling_omission": joint_results,
            "joint_sibling_omission_stop": joint_receipts[-1]}


def audit_pair_only():
    seed = R.POLICY.seed()
    rows, (f, g), (q, a, b, u, _) = pair_only()
    indices = {row.role: i for i, row in enumerate(rows, 1)}
    actual, _ = legal(seed, rows)
    cuts = [Cut.of(c) for c in actual]
    mismatches = {}
    watched = (("h", "G", pair(q[4], a[1])), ("G", "e", pair(a[4], b[2])),
               ("e", f.name, f.watch), (f.name, g.name, g.watch))
    for parent, target, watch in watched:
        omitted, received = legal_or_stop(seed, rows, (parent,))
        n = indices[target]
        BASE.row_correspondence(actual[n], omitted[n], (rows[indices[parent]-1],))
        mismatches[target] = check_link(actual, omitted, n, watch)
        mismatches[target]["prepaid_nonordinary_zero_triples"] = no_mixed_triple(cuts[n-1], rows[n-1].pair)
        if target == "e":
            pins = {a[0]: 0, a[5]: 1, q[4]: 0, q[5]: 1}
            assert all(watch_at_exterior(omitted[k], watch, pins) for k in (n-1, n))
        if target == f.name:
            pins = {u[0]: 0, u[-1]: 1, a[4]: 0, a[5]: 1}
            assert all(watch_at_exterior(omitted[k], watch, pins) for k in (n-1, n))
        if target == g.name:
            pins = odd_section(omitted[indices[f.name]], f.side, ((f.first_restored, 0), (f.singleton, 1)))
            assert all(watch_at_exterior(omitted[k], watch, pins) for k in (n-1, n))
        if parent in ("h", "G"):
            assert received[-1]["role"] == f"expire {parent}" and received[-1]["status"] == "unavailable"
            assert not lost_pairs(cuts[indices[f"expire {parent}"]-1], cuts[indices[f"expire {parent}"]])
    for name, group in (("G", q[4:]), ("e", a[4:])):
        assert BASE.FAN.mixed_factor(actual[indices[name]], (group,), 1) == 2
    assert BASE.FAN.mixed_factor(actual[indices[f.name]], (f.side,), 0) == 30
    family_parts = {}
    for n in range(indices["G"], indices[f.name]+1):
        family = descendant_group(rows, 14, n, q)
        parts = READER.components(actual[n].live, cuts[n].offers)
        sizes = sorted(len(p) for p in parts if set(p) <= family)
        assert sum(sizes) == len(family) and ((6 in sizes) == (n == indices[f.name]))
        family_parts[n] = sizes
    return {"rows": [r.row for r in rows], "links": mismatches, "sizes_of_initial_six_descendants": family_parts,
            "first_separate_six": f.side, "idle_pairs": [q[4:], a[4:]], "side_probe_afterwards": g.name}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = {"tree": audit_tree(args.pilot)}
    if not args.pilot:
        result["pair_only_beginning"] = audit_pair_only()
    print(json.dumps(result, indent=2))
