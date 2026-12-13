"""Paid causal returns through fresh even sixes, with real receipt expiry."""

import argparse
import json
import sys
from dataclasses import dataclass
from fractions import Fraction
from math import comb, prod
from pathlib import Path


PRIOR = Path(__file__).resolve().parents[2] / "RENEW-CAUSES-20261213-001/replay"
sys.path.insert(0, str(PRIOR))
try:
    from check import BASE, R, READER, Cut, literal_watch, lost_pairs, pair, two_live
    from renew import price_path
finally:
    sys.path.pop(0)


@dataclass(frozen=True)
class Loss:
    name: str
    watch: tuple[int, int]
    fresh_offered: tuple[int, int]
    fresh_refused: tuple[int, int]
    receipt: tuple[int, ...]


def plan(extra):
    add = BASE.birth_factory()
    rows, marks, entrances = [], [], []

    def emit(role, inputs):
        birth = add(role, inputs)
        rows.append(birth)
        return birth.output

    for j, inputs in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"opening {j}", inputs)
    b = emit("high B", q[:2])
    d = emit("high D", q[2:4])
    c = emit("high C", q[4:])
    i = emit("high I", b[:2])
    s = emit("high S", b[2:4])
    t = emit("high T", i[:2])
    w = emit("high W", (b[4], i[2]))
    emit("high J", (t[0], w[0]))
    h = emit("h", (s[0], i[3]))
    marks.append(Loss("h", pair(c[0], d[0]), pair(*h[:2]), pair(h[0], d[0]), h))
    q = d
    assert len(rows) == 14 and q == tuple(range(45, 51))

    for name in ("f", "g", "k"):
        entrances.append((name, rows[-1].role, q))
        a = emit(f"{name} first double", q[:2])
        b = emit(f"{name} second double", q[2:4])
        for j in range(extra):
            a = emit(f"{name} advance {j+1}", a[:2])
        r = emit(name, (a[0], b[0]))
        p = q[4:]
        m = Loss(name, pair(p[0], a[1]), pair(r[0], a[1]), pair(p[0], r[0]), r)
        if name != "k":
            old = marks[-1]
            emit(f"expire {old.name} before {name}'s return", old.receipt[:2])
            q = emit(f"redeem {name}'s pair", p)
        marks.append(m)
    return tuple(rows), tuple(marks), tuple(entrances)


def legal(seed, rows):
    cuts, receipts = BASE.turn(seed, rows)
    assert len(cuts) == len(rows) + 1, receipts[-1]
    return cuts, receipts


def omitted_tape(actual, rows, slot):
    source = rows[slot - 1]
    tail, receipts = BASE.turn(actual[slot - 1], rows[slot - 1:], (source.role,))
    return actual[:slot - 1] + tail, receipts


def audit_loss(actual, rows, slot, other, receipts, target, lost):
    target_slot, watch = target
    if len(other) <= target_slot:
        failed = receipts[-1]
        assert failed["status"] in ("unavailable", "refused")
        return {"last_aligned_slot": len(other) - 1, "blocked": failed}
    assert other[target_slot].roster[-1] == actual[target_slot].roster[-1]
    BASE.row_correspondence(actual[target_slot], other[target_slot], (rows[slot-1],))
    before, after = (Cut.of(c) for c in other[target_slot-1:target_slot+1])
    restored = lost & before.offers & after.offers
    return {"watch_before_after": [literal_watch(c.state, watch) for c in (before, after)],
            "restored_survivor_meetings": sorted(restored),
            "watched_meeting_restored": watch in restored}


def verify_releases(actual, indices, entrances):
    result = {}
    for name, producer, group in entrances:
        slot = indices[producer]
        words = BASE.FAN.mixed_factor(actual[slot], (group,), 0)
        assert words == 30
        result[name] = {"slot": slot, "producer": producer, "even_six": group, "missing_words": words}
    return result


def odd_support(state, names):
    d, missing = R.missing_diagram(state)
    local, words = R.FIRST.project(d, missing, names)
    assert words == local.weight(names, (1, 2, 3, 4, 5))
    return {"names": names, "mixed_words": local.count(words, names), "parities": [0, 1]}


def verify_expiry(cuts, rows, marks, indices):
    result = {}
    for j in (0, 1):
        marked = marks[j]
        key = f"expire {marked.name} before {marks[j+1].name}'s return"
        slot = indices[key]
        assert indices[marks[j+1].name] < slot < indices[marks[j+2].name]
        previous_uses = rows[indices[marked.name]:slot-1]
        assert all(set(row.pair).isdisjoint(marked.receipt) for row in previous_uses)
        assert set(rows[slot-1].pair) == set(marked.receipt[:2])
        assert set(marked.receipt) - cuts[slot].state.live == set(rows[slot-1].pair)
        upcoming_pair = rows[slot].pair
        parts = READER.components(cuts[slot-1].state.live, cuts[slot-1].offers)
        expiry_part = next(p for p in parts if marked.receipt[0] in p)
        assert set(marked.receipt) <= set(expiry_part) and set(upcoming_pair).isdisjoint(expiry_part)
        result[marked.name] = {"slot": slot, "payment": rows[slot-1].row,
                              "part_size": len(expiry_part), "other_part_next_redeems": upcoming_pair}
    return result


def path_weights(cuts, rows, first_slot):
    result = price_path(cuts, rows, first_slot)
    conditional = []
    for entry in result["births"]:
        size = entry["selected_part_names"]
        p = entry["input_names"]
        before = cuts[entry["slot"] - 1]
        group = next(part for part in READER.components(before.state.live, before.offers) if p[0] in part)
        assert sum(set(x) <= set(group) for x in before.offers) == comb(size, 2)
        local = Fraction(1, comb(size, 2))
        entry["given_service_of_selected_part"] = str(local)
        conditional.append(local)
    result["product_of_selected_part_conditional_factors"] = str(prod(conditional))
    return result


def inspect(seed, rows, marks, entrances, expire):
    actual, receipts = legal(seed, rows)
    cuts = [Cut.of(state) for state in actual]
    indices = {row.role: i for i, row in enumerate(rows, 1)}
    actual_lost = {i: lost_pairs(cuts[i-1], cuts[i]) for i in range(1, len(cuts))}
    actual_sources = {i: count for i, count in actual_lost.items() if count}
    result = {"named_rows": {row.role: row.row for row in rows},
              "all_rows_pass_K1_K2_K3": all(r["whole_K1_K2_K3"] == [True, True, True] for r in receipts),
              "real_loss_counts_by_ordinal": {i: len(count) for i, count in actual_sources.items()},
              "released_sixes": verify_releases(actual, indices, entrances)}
    if expire:
        result["first_actual_receipt_uses"] = verify_expiry(cuts, rows, marks, indices)
        result["named_path_after_h"] = path_weights(cuts, rows, indices["h"] + 1)

    targets = {mark.name: (indices[mark.name], mark.watch) for mark in marks}
    predecessors = {later.name: earlier.name for earlier, later in zip(marks, marks[1:])}
    loss_reports = {}
    for mark in marks:
        slot, watch = targets[mark.name]
        assert watch in actual_lost[slot]
        next_cut = actual[slot]
        assert literal_watch(next_cut, mark.fresh_offered) == "written"
        assert literal_watch(next_cut, mark.fresh_refused) == "refused"
        loss_reports[mark.name] = {"actual": two_live.watch(actual, slot, watch, "refused"),
                                   "actual_lost_meetings": sorted(actual_lost[slot]),
                                   "fresh_offered": mark.fresh_offered, "fresh_refused": mark.fresh_refused,
                                   "earlier_losses_omitted": {}}
    for slot in actual_sources:
        if not any(slot < ts for ts, _ in targets.values()):
            continue
        alternate, attempts = omitted_tape(actual, rows, slot)
        for name, target in targets.items():
            if slot >= target[0]:
                continue
            source = rows[slot-1].role
            answer = audit_loss(actual, rows, slot, alternate, attempts, target, actual_lost[target[0]])
            if source == predecessors.get(name):
                entrance = result["released_sixes"][name]
                answer["projected_entrance"] = odd_support(alternate[entrance["slot"]], entrance["even_six"])
            loss_reports[name]["earlier_losses_omitted"][source] = answer

    def restores(y):
        return bool(y.get("restored_survivor_meetings"))

    explained = {label: [source for source, omission in report["earlier_losses_omitted"].items() if restores(omission)]
                 for label, report in loss_reports.items()}
    result["losses"] = loss_reports
    result["A587"] = {"once_per_target_payment": sum(bool(sources) for sources in explained.values()),
                      "source_target_explanations": sum(map(len, explained.values())),
                      "source_target_watch_instances": sum(len(omission.get("restored_survivor_meetings", ()))
                                                          for report in loss_reports.values()
                                                          for omission in report["earlier_losses_omitted"].values()),
                      "sources_by_actual_target": explained}
    for earlier, later in zip(marks, marks[1:]):
        check = loss_reports[later.name]["earlier_losses_omitted"][earlier.name]
        assert check["watch_before_after"] == ["written", "written"] and check["watched_meeting_restored"]
    if expire:
        for old, later in (("h", "g"), ("h", "k"), ("f", "k")):
            answer = loss_reports[later]["earlier_losses_omitted"][old]
            assert answer["blocked"]["status"] == "unavailable"
            assert answer["blocked"]["role"].startswith(f"expire {old} ")
    return result


def run(pilot):
    seed = R.POLICY.seed()
    if pilot:
        rows, marks, _ = plan(0)
        prefix = rows[:17]
        actual, _ = legal(seed, prefix)
        omitted, receipts = omitted_tape(actual, prefix, 14)
        before, after = (Cut.of(c) for c in actual[-2:])
        comparison = audit_loss(actual, prefix, 14, omitted, receipts, (17, marks[1].watch), lost_pairs(before, after))
        assert comparison["watched_meeting_restored"]
        return {"h_then_f": comparison}

    result = {"seed": two_live.seed_check(), "returns": {}}
    for extra in (0, 1):
        rows, marks, entrances = plan(extra)
        kept = inspect(seed, rows, marks, entrances, True)
        control_rows = tuple(row for row in rows if not row.role.startswith("expire "))
        control = inspect(seed, control_rows, marks, entrances, False)
        for mark in marks:
            assert kept["losses"][mark.name]["actual_lost_meetings"] == control["losses"][mark.name]["actual_lost_meetings"]
        assert kept["A587"]["once_per_target_payment"] == control["A587"]["once_per_target_payment"] == 3
        assert kept["A587"]["sources_by_actual_target"] == {"h": [], "f": ["h"], "g": ["f"], "k": ["g"]}
        assert control["A587"]["sources_by_actual_target"] == {
            "h": [], "f": ["h"], "g": ["h", "f"], "k": ["h", "f", "g"]}
        result["returns"][f"{extra}_extra_tip_doubles"] = {"with_actual_expiries": kept, "no_expiry_control": control}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
