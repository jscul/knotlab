"""Trace unreduced physical blocks and independently verify the causal watches."""

from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FIRST-USE-20261215-001/replay"))
sys.path.insert(0, str(RESEARCH / "TWO-COUNTS-20261212-001/tree"))
from first import PREF_ROWS, R, RIVALS, SOURCE, WAIT, WATCHES
from first import checked, check_suffix, meeting, role_classes, row
from past import E_PREFIX, physical, rows_for
from replay import Diagram, Replay, Row, SEED, factor, pair_weight, word_filter
from fresh import verify_factor
from retired_guard import check_actual_parts, native_lost, parity_tests
from trees import birth as count_tree_birth


def holder(name):
    return 0 if name <= 8 else 1 + (name - 9) // 6


@dataclass(frozen=True)
class Block:
    holders: frozenset
    origins: frozenset


@dataclass(frozen=True)
class Incidence:
    blocks: dict

    def adjacency(self):
        adjacent = defaultdict(set)
        for key, block in self.blocks.items():
            for h in block.holders:
                adjacent[h].add(-key)
                adjacent[-key].add(h)
        return adjacent

    def path(self, a, b):
        adjacent = self.adjacency()
        previous = {a: None}
        queue = deque([a])
        while queue and b not in previous:
            v = queue.popleft()
            for w in adjacent[v]:
                if w not in previous:
                    previous[w] = v
                    queue.append(w)
        path = []
        while b is not None:
            path.append(b)
            b = previous[b]
        return tuple(reversed(path))

    def descendant(self, origin):
        block, = (b for b, desc in self.blocks.items() if origin in desc.origins)
        return block

    def update(self, payment):
        rank = holder(payment.fresh[0])
        a, b = holder(payment.x), holder(payment.y)
        path = self.path(a, b) if a != b else (a,)
        merged = frozenset(-step for step in path if step < 0)
        all_holders = frozenset((a, b, rank)).union(*(self.blocks[n].holders for n in merged))
        origins = frozenset((rank,)).union(*(self.blocks[n].origins for n in merged))
        new = {n: block for n, block in self.blocks.items() if n not in merged}
        new[rank] = Block(all_holders, origins)
        return Incidence(new), path, merged

    def partition_at(self, origin, names):
        root = self.descendant(origin)
        groups = defaultdict(list)
        for name in sorted(names):
            bearing = self.path(-root, holder(name))[1]
            groups[bearing].append(name)
        assert sum(map(len, groups.values())) == len(names)
        return groups


def trace(rows, *, follow=None):
    d = Diagram()
    snap = ((d.primitive(SEED), frozenset(SEED)), Replay.start())
    tree = Incidence({})
    frames, data = [(snap, tree)], []
    abstract = ((8,), ())
    for rank, payment in enumerate(rows, 1):
        assert holder(payment.fresh[0]) == rank
        updated = checked(d, snap, payment, reverse=True)
        new_tree, path, merged = tree.update(payment)
        abstract = count_tree_birth(abstract, holder(payment.x), holder(payment.y))
        assert sorted(abstract[1]) == sorted(tuple(sorted(b.holders)) for b in new_tree.blocks.values())
        counts = Counter(map(holder, updated[0][1]))
        assert tuple(counts[h] for h in range(rank + 1)) == abstract[0]
        old_part = snap[1].state.part_of(payment.x).names
        loss = native_lost(snap[1], updated[1], payment)
        earlier_anchor = tree.descendant(follow) if follow is not None and rank > follow else None
        later_anchor = new_tree.descendant(follow) if follow is not None and rank >= follow else None
        data.append({"rank": rank, "pair": (payment.x, payment.y), "issue": payment.fresh,
                     "payer_holders": (holder(payment.x), holder(payment.y)), "path": path,
                     "merged_physical_block_ids": sorted(merged), "new_block_id": rank,
                     "tracked_block_before": earlier_anchor, "tracked_block_after": later_anchor,
                     "payment_on_tracked_block": earlier_anchor in merged,
                     "all_part_sizes_before": sorted(map(len, snap[1].state.parts)),
                     "all_part_sizes_after": sorted(map(len, updated[1].state.parts)),
                     "paying_part_size": len(old_part), "eligible": len(snap[0][1]),
                     "issue_part_size": len(updated[1].state.part_of(payment.fresh[0])),
                     "price": pair_weight(snap[1].state, (payment.x, payment.y)), "lost_old_pairs": len(loss)})
        snap, tree = updated, new_tree
        frames.append((snap, tree))
    assert len(frames) == len(rows) + 1
    return d, frames, data


def row_series(pairs, initial_rank=1):
    return tuple(row(i, pair) for i, pair in enumerate(pairs, initial_rank))


def rival_test(d, frames, rows, source_rank, target_rank, rival, source_watch, watch, *, omission=False):
    before = frames[source_rank - 1][0]
    after = frames[source_rank][0]
    assert meeting(d, before, source_watch) and not meeting(d, after, source_watch)
    assert meeting(d, frames[target_rank - 1][0], watch) and not meeting(d, frames[target_rank][0], watch)
    old = rows[source_rank - 1]
    changed = checked(d, before, Row(*rival, old.fresh, old.fresh_mask), reverse=True)
    result = check_suffix(d, changed, rows[source_rank:target_rank], watch)
    result["source_watch_saved"] = meeting(d, changed, source_watch)
    if omission:
        result["literal_omission"] = check_suffix(d, before, rows[source_rank:target_rank], watch)
    return result


def exact_pair_product(d, snap, a, b, parity):
    names = tuple(sorted(a + b))
    raw = parity_tests(d, names)[parity]
    for group in (a, b):
        raw = d.and_(raw, word_filter(d, group, set(range(1, len(group)))))
    verify_factor(d, snap[0], names, raw)


def seven():
    local = ((1, 2), (3, 7), (8, 13), (9, 14), (15, 16), (10, 19), (17, 25))
    rows = rows_for(local)
    parent, target = len(E_PREFIX) + 6, len(E_PREFIX) + 7
    d, frames, data = trace(rows, follow=parent)
    r, u, y = physical((17, 18)), physical(tuple(range(31, 37))), physical(tuple(range(37, 43)))
    factor(d, frames[target][0][0], u, {2, 4})
    rival = physical((32, 33))
    old_watch, watch = physical((11, 20)), (u[0], y[0])
    ret = rival_test(d, frames, rows, parent, target, rival, old_watch, watch, omission=True)
    assert ret["source_watch_saved"] and ret["status"] == "saved"
    assert ret["literal_omission"]["status"] == "watch missing"
    assert data[target - 1]["payment_on_tracked_block"]
    tree = frames[target][1]
    assert tree.descendant(holder(u[0])) != tree.descendant(parent)
    validate_cut(d, frames, target)
    return {"trace": data, "local_seed_start": E_PREFIX, "R": r, "U": u, "issued_by_e": y,
            "e_rival": rival, "source_watch": old_watch, "watch": watch, "e_to_R_release": ret,
            "path_probability_from_seed": prod(entry["price"] for entry in data)}


OFF_PREFIX = ((1, 2), (3, 9), (4, 10), (5, 11), (15, 16), (17, 33), (34, 39), (35, 40), (41, 42), (12, 21))
OFF_R = (43, 44)
OFF_U = tuple(range(57, 63))
OFF_E = tuple(range(63, 69))
OFF_WATCH = (57, 63)
OFF_SOURCE_WATCH = (13, 22)
OFF_RIVAL = (58, 59)


def validate_cut(d, frames, rank):
    check_actual_parts(d, *frames[rank][0])


def missed_block():
    rows = row_series((*OFF_PREFIX, (43, 45), (46, 51), (47, 75), (48, 81)))
    d, frames, data = trace(rows, follow=10)
    ret = rival_test(d, frames, rows, 10, 11, OFF_RIVAL, OFF_SOURCE_WATCH, OFF_WATCH, omission=True)
    assert ret["source_watch_saved"] and ret["status"] == "saved"
    assert ret["literal_omission"]["status"] == "watch missing"
    assert not data[10]["payment_on_tracked_block"]
    assert df_origin(frames[11], 11) != df_origin(frames[11], 10)
    factor(d, frames[11][0][0], OFF_U, {2, 4})
    rival = (23, 27)
    continued = rival_test(d, frames, rows, 11, 14, rival, OFF_WATCH, (49, 22), omission=True)
    assert continued["source_watch_saved"] and continued["status"] == "saved"
    assert continued["literal_omission"]["status"] == "saved"
    assert df_origin(frames[14], 11) == df_origin(frames[14], 14) != df_origin(frames[14], 10)
    validate_cut(d, frames, 10)
    validate_cut(d, frames, 11)
    return d, frames, rows, {"trace": data, "e_to_missed_older_R_exit": ret,
                             "f_to_private_companion_fourth": continued, "f_rival": rival}


def df_origin(frame, origin):
    return frame[1].descendant(origin)


def price_older_menu(d, frames):
    """Every next draw, with both kinds of older-R contacts separated."""
    before, tree = frames[10]
    actual = before[1].state
    s = len(actual.part_of(43))
    roster = actual.part_of(43).names
    branch_sets = tree.partition_at(10, roster)
    branch, = (names for names in branch_sets.values() if set(OFF_R) <= set(names))
    a, b = len(branch) - len(OFF_R + OFF_U), s - len(branch)
    assert (len(roster), len(branch), a, b) == (46, 26, 18, 20)
    old = row(10, OFF_PREFIX[-1])
    rival = checked(d, frames[9][0], Row(*OFF_RIVAL, old.fresh, old.fresh_mask))
    counts = Counter()
    masses = defaultdict(Fraction)
    successes = defaultdict(Counter)
    for part in actual.parts:
        for pair in combinations(sorted(part.names), 2):
            r_payers = set(pair).intersection(OFF_R)
            is_release = len(r_payers) == 1 and not set(pair).intersection(OFF_U)
            if is_release:
                mate, = set(pair).difference(r_payers)
                label = "same branch older R" if mate in branch else "other branch older R"
                assert (tree.descendant(10) not in {-step for step in tree.path(*map(holder, pair)) if step < 0}) == (mate in branch)
                birth = row(11, pair)
                now = checked(d, before, birth)
                factor(d, now[0], OFF_U, {2, 4})
                success = check_suffix(d, rival, (birth,), OFF_WATCH)["status"]
                successes[label][success] += 1
            else:
                label = "other draw"
            counts[label] += 1
            masses[label] += pair_weight(actual, pair)
    assert sum(counts.values()) == sum(comb(len(part), 2) for part in actual.parts)
    assert sum(masses.values()) == 1
    n = len(before[0][1])
    assert masses["same branch older R"] == Fraction(4 * a, n * (s - 1))
    assert masses["other branch older R"] == Fraction(4 * b, n * (s - 1))
    return {"eligible_names": n, "paying_part": s, "branch_by_incident_holder": branch_sets,
            "guard_branch_names": branch, "exterior_payers_in_guard_branch": a, "other_branch_exterior_payers": b,
            "counts": counts, "global_draw_masses": masses, "fixed_rival_outcomes": successes,
            "first_name_clock_rates": {label: n * mass for label, mass in masses.items()}}


def mixed_rival(d, frames, rows):
    """The same mixed e rival cannot reach an old exterior from its twelve."""
    parent = rows[9]
    change = (44, 58)
    before_e = frames[9][0]
    after = checked(d, before_e, Row(*change, parent.fresh, parent.fresh_mask))
    u_tail = tuple(n for n in OFF_U if n != 58)
    twelve = (43, *u_tail, *OFF_E)
    missing = parity_tests(d, twelve)[1]
    for group in (u_tail, OFF_E):
        missing = d.and_(missing, word_filter(d, group, set(range(1, len(group)))))
    verify_factor(d, after[0], twelve, missing)
    assert meeting(d, after, OFF_SOURCE_WATCH)
    payment = rows[10]
    rejected = check_suffix(d, after, (payment,), OFF_WATCH)
    assert rejected["status"] == "refused payment"
    alternate = row(11, (43, 64))
    actual = check_suffix(d, frames[10][0], (alternate,), OFF_WATCH)
    rival = check_suffix(d, after, (alternate,), OFF_WATCH)
    assert actual["status"] == "lost at target" and rival["status"] == "saved"
    pure_double = checked(d, before_e, Row(*OFF_RIVAL, parent.fresh, parent.fresh_mask))
    superseded = checked(d, pure_double, payment)
    v = tuple(n for n in OFF_U if n not in OFF_RIVAL)
    exact_pair_product(d, superseded, v, OFF_E, 1)
    return {"changed_e": change, "whole_independent_odd_twelve": twelve, "source_watch_saved": True,
            "older_same_branch_mate": rejected, "issue_mate": (alternate.x, alternate.y),
            "issue_mate_actual": actual, "issue_mate_rival": rival,
            "U_double_final_odd_ten": (v, OFF_E)}


def quick_panels():
    base = (*PREF_ROWS, SOURCE)
    common = (46, 33)
    immediate = (*base, *row_series(((45, 51), common, (47, 63), (48, 69), (52, 75), (53, 81), (54, 87)), 9))
    redemption = (*base, *row_series(((45, 51), R, (63, 64), (65, 66), (69, 75)), 9))
    wait, = WAIT["earlier_double"]
    private_new = (*base, wait, *row_series(((45, 57), common, (47, 69), (48, 75), (58, 81), (59, 87), (60, 93)), 10))
    private_old = (*base, wait, *row_series(((45, 51), common, (47, 69), (48, 75), (54, 81), (55, 87),
                                            (57, 58), (59, 60), (99, 105)), 10))
    earlier = row_series(((1, 2), (3, 9), (4, 10), (5, 11), (12, 15), (16, 22), (17, 18), (45, 23)))
    items = (
        ("two_fives", immediate, 8, 9, 12, (49, 29), (34, 40), True),
        ("redeemed_R", redemption, 8, 9, 13, (67, 71), (34, 40), False),
        ("after_private_double_new_issue", private_new, 8, 10, 13, (49, 29), (34, 40), True),
        ("after_private_double_old_issue", private_old, 8, 10, 15, (57, 29), (34, 40), True),
        ("e_before_d", earlier, 5, 5, 8, (19, 27), (21, 28), True),
    )
    evidence = {}
    for label, rows, anchor, source, target, watch, rival, stays in items:
        d, frames, ledger = trace(rows, follow=anchor)
        old_watch = (13, 27) if label == "e_before_d" else WATCHES["old_exterior"]
        link = rival_test(d, frames, rows, source, target, rival, old_watch, watch, omission=True)
        assert link["status"] == "saved" and link["source_watch_saved"]
        assert link["literal_omission"]["status"] == "saved"
        assert ledger[target - 1]["payment_on_tracked_block"] == stays
        extras = []
        if label == "two_fives":
            outcome = rival_test(d, frames, rows, source, 15, rival, old_watch, (55, 29), omission=True)
            assert outcome["status"] == "saved" and ledger[14]["payment_on_tracked_block"]
            extras.append({"rank": 15, "watch": (55, 29), "replay": outcome})
        if label == "after_private_double_new_issue":
            outcome = rival_test(d, frames, rows, source, 16, rival, old_watch, (61, 29), omission=True)
            assert outcome["status"] == "saved" and ledger[15]["payment_on_tracked_block"]
            extras.append({"rank": 16, "watch": (61, 29), "replay": outcome})
        if label == "after_private_double_old_issue":
            outcome = rival_test(d, frames, rows, 15, 18, (35, 41), (57, 29), (61, 101), omission=True)
            assert outcome["status"] == "saved" and not ledger[17]["payment_on_tracked_block"]
            extras.append({"rank": 18, "watch": (61, 101), "replay": outcome})
        if label in ("two_fives", "redeemed_R", "after_private_double_new_issue", "after_private_double_old_issue"):
            predecessor = rival_test(d, frames, rows, 8, source, RIVALS["U_double"], (13, 29), old_watch, omission=True)
            assert predecessor["status"] == "saved" and predecessor["source_watch_saved"]
            extras.append({"source": 8, "rank": source, "watch": old_watch, "replay": predecessor})
        evidence[label] = {"trace": ledger, "source": source, "target": target, "source_watch": old_watch,
                           "watch": watch, "rival": rival, "link": link, "additional_checks": extras}
    return evidence


def audit_earlier(d, frames, rows, parent, target, source_watch, watch):
    earlier = frames[parent - 1][0]
    old = rows[parent - 1]
    suffix = rows[parent:target]
    fixed = set(source_watch + watch + (old.x, old.y))
    fixed.update(n for payment in suffix for n in (payment.x, payment.y))
    counts, passes = Counter(), []
    for part in earlier[1].state.parts:
        buckets = tuple(role_classes(part.names, fixed))
        different = [((a[0], b[0]), len(a) * len(b)) for a, b in combinations(buckets, 2)]
        same = [((a[0], a[1]), comb(len(a), 2)) for a in buckets if len(a) > 1]
        for rival, count in (*different, *same):
            if set(rival) == {old.x, old.y}:
                continue
            changed = checked(d, earlier, Row(*rival, old.fresh, old.fresh_mask))
            if not meeting(d, changed, source_watch):
                counts["source watch unavailable"] += count
                continue
            result = check_suffix(d, changed, suffix, watch)
            status = result["status"]
            counts[status] += count
            if status == "saved":
                passes.append({"rival": rival, "multiplicity": count})
    assert sum(counts.values()) == sum(comb(len(p), 2) for p in earlier[1].state.parts) - 1
    return {"alternative_outcomes": counts, "passing_representatives": passes}


def opening():
    suffix = ((43, 45), (57, 58), (59, 60), (75, 81))
    rows = row_series((*OFF_PREFIX, *suffix))
    d, frames, data = trace(rows, follow=10)
    w = (61, 77)
    ret = rival_test(d, frames, rows, 11, 14, (23, 27), OFF_WATCH, w, omission=True)
    assert ret["status"] == "saved" and ret["source_watch_saved"]
    assert ret["literal_omission"]["status"] == "saved"
    assert df_origin(frames[14], 14) != df_origin(frames[14], 10)
    assert df_origin(frames[14], 14) != df_origin(frames[14], 11)
    prior = audit_earlier(d, frames, rows, 10, 14, OFF_SOURCE_WATCH, w)
    assert not prior["passing_representatives"]
    return {"trace": data, "f_to_opening": ret, "watch": w, "earlier_e_bypass": prior}


def private_waits(pilot):
    cases = (
        (((61, 62),), OFF_RIVAL, (69, 63)),
        (((58, 59), (61, 62)), (57, 60), (69, 63)),
        (((57, 58), (59, 60), (61, 62)), OFF_RIVAL, (69, 63)),
    )
    results = []
    for private, rival, watch in cases[:1] if pilot else cases:
        rows = row_series((*OFF_PREFIX, *private, (43, 45)))
        d, frames, data = trace(rows, follow=10)
        f = len(rows)
        linked = rival_test(d, frames, rows, 10, f, rival, OFF_SOURCE_WATCH, watch, omission=True)
        assert linked["source_watch_saved"]
        assert linked["status"] == ("saved" if len(private) < 3 else "missing payer")
        assert all(not move["payment_on_tracked_block"] for move in data[10:])
        report = {"private_pairs": private, "trace": data, "watch": watch, "e_rival": rival, "test": linked,
                  "actual_suffix_probability": prod(move["price"] for move in data[10:])}
        if not pilot:
            report["all_e_rivals"] = audit_earlier(d, frames, rows, 10, f, OFF_SOURCE_WATCH, watch)
            if len(private) == 3:
                assert not report["all_e_rivals"]["passing_representatives"]
        results.append(report)
    return results


def run(pilot):
    simple = seven()
    d, frames, rows, missed = missed_block()
    result = {"older_seven_service_control": simple, "missed_older_guard": missed}
    if not pilot:
        missed["full_draw_menu"] = price_older_menu(d, frames)
        missed["matched_R_and_U_rival"] = mixed_rival(d, frames, rows)
        missed["e_bypass_to_private_fourth"] = audit_earlier(d, frames, rows, 10, 14, OFF_SOURCE_WATCH, (49, 22))
    result["quick_first_uses"] = quick_panels()
    result["private_work_before_older_R"] = private_waits(pilot)
    if not pilot:
        result["independent_opening_after_off_block_exit"] = opening()
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(run(args.pilot), indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
