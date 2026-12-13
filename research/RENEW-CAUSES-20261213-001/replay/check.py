"""Exact next-payment comparisons on both sides of the second loss."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path


PRIOR = Path(__file__).resolve().parents[2] / "REMEMBER-CAUSES-20261213-001/replay"
current_check = sys.modules.pop("check", None)
sys.path.insert(0, str(PRIOR))
try:
    import two_live
finally:
    sys.path.pop(0)
    sys.modules.pop("check", None)
    if current_check is not None:
        sys.modules["check"] = current_check
BASE, R = two_live.BASE, two_live.R
READER = R.FIRST.READER


def pair(a, b):
    return tuple(sorted((a, b)))


def menu(state):
    diagram, missing = R.missing_diagram(state)
    return READER.meeting_pairs(diagram, missing, state.live)


@dataclass
class Cut:
    state: object
    offers: set

    @classmethod
    def of(cls, state):
        return cls(state, menu(state))


def fixture():
    seed = R.POLICY.seed()
    rows, names = two_live.setup()
    actual = two_live.legal_tape(seed, rows)
    no_g = two_live.legal_tape(seed, rows, ("G",))
    no_e = two_live.legal_tape(seed, rows, ("e",))
    assert len(rows) == 15
    assert actual[-2].live == no_e[-1].live
    assert actual[-2].roster == no_e[-1].roster
    return seed, rows, names, actual, no_g, no_e


def original_losses(rows, names, actual, no_g):
    g = names["g_slot"]
    first = two_live.watch(actual, g, names["first_watch"], "refused")
    second = two_live.watch(actual, len(rows), names["later_watch"], "refused")
    restored = two_live.watch(no_g, len(rows), names["later_watch"], "written")
    return {"G": first, "e": second, "e_with_G_omitted": restored,
            "actual_physical_rows": [birth.row for birth in rows]}


def lost_pairs(before, after):
    return {x for x in before.offers - after.offers if set(x) <= after.state.live}


def try_birth(cut, birth):
    result, receipt = BASE.BASE.try_write(cut.state, birth)
    assert (result is not None) == (pair(*birth.pair) in cut.offers), receipt
    return (Cut.of(result) if result is not None else None), receipt


def score(before, omissions, birth):
    after, physical = try_birth(before, birth)
    assert after is not None
    lost = lost_pairs(before, after)
    comparisons = {}
    for label, (old, omitted_birth) in omissions.items():
        other, receipt = try_birth(old, birth)
        if other is not None:
            BASE.row_correspondence(after.state, other.state, (omitted_birth,))
            present = {x for x in lost if set(x) <= other.state.live}
            restored = present & old.offers & other.offers
            comparisons[label] = {"target_status": "written", "K1_K2_K3": receipt["whole_K1_K2_K3"],
                                  "absent_watch": sorted(lost - present),
                                  "already_refused": sorted(present - old.offers),
                                  "restored": sorted(restored)}
        else:
            comparisons[label] = {"target_status": receipt["status"], "restored": [],
                                  "detail": receipt.get("unavailable_names", receipt.get("whole_K1_K2_K3"))}
    return {"payment": pair(*birth.pair), "K1_K2_K3": physical["whole_K1_K2_K3"],
            "after_parts": sorted(map(len, READER.components(after.state.live, after.offers))),
            "lost": sorted(lost), "omissions": comparisons}


def supplier_sets(cut, omissions):
    groups = []
    for row in cut.state.roster:
        names = tuple(sorted(set(row) & cut.state.live))
        if not names:
            continue
        sets = (cut, *(other for other, _ in omissions.values()))
        for side in sets:
            present = set(names) & side.state.live
            assert present == set(names) or not present
            if present:
                assert all(present.isdisjoint(k) for k in side.state.roster if k != row)
                assert row in side.state.roster
        groups.append(names)
    assert sum(map(len, groups)) == len(cut.state.live)
    assert set().union(*map(set, groups)) == cut.state.live
    return tuple(groups)


def pair_classes(cut, groups):
    seen = set()
    for i, j in combinations_with_replacement(range(len(groups)), 2):
        a, b = groups[i], groups[j]
        names = sorted(pair(*x) for x in (combinations(a, 2) if i == j else product(a, b)))
        available = cut.offers.intersection(names)
        assert not available or available == set(names)
        if available:
            seen.update(available)
            yield ((a,) if a == b else (a, b)), names
    assert seen == cut.offers


def transport(record, proposed, groups):
    renamed = {}
    for group in groups:
        have = tuple(n for n in record["payment"] if n in group)
        want = tuple(n for n in proposed if n in group)
        renamed.update(zip(have, want, strict=True))
        rest = (tuple(n for n in group if n not in used) for used in (have, want))
        renamed.update(zip(*rest, strict=True))

    def move(watches):
        return sorted(pair(*(renamed.get(n, n) for n in watch)) for watch in watches)

    omitted = {}
    for label, row in record["omissions"].items():
        new = dict(row)
        if row["target_status"] == "written":
            new.update({key: move(row[key]) for key in ("absent_watch", "already_refused", "restored")})
        if row["target_status"] == "unavailable":
            new["detail"] = sorted(renamed.get(n, n) for n in row["detail"])
        omitted[label] = new
    return {**record, "payment": proposed, "lost": move(record["lost"]), "omissions": omitted}


def events(result):
    labels = result["omissions"]
    yield "all_legal"
    if not result["lost"]:
        yield "no_actual_loss"
    else:
        yield "actual_loss"
    restored = set()
    for label, row in labels.items():
        status = row["target_status"]
        yield f"omit_{label}:{status}"
        if row["restored"]:
            yield f"restored_by_{label}"
            restored.add(label)
        elif result["lost"]:
            if status != "written" or len(row["absent_watch"]) == len(result["lost"]):
                yield f"omit_{label}:loss_comparison_undefined"
            else:
                yield f"omit_{label}:loss_without_restoration"
    if len(labels) == 2:
        if len(restored) == 2:
            yield "restored_by_both"
            if set(labels["G"]["restored"]) & set(labels["e"]["restored"]):
                yield "one_watch_restored_by_both"
        elif restored:
            yield f"restored_only_by_{next(iter(restored))}"
        elif result["lost"]:
            if all(row["target_status"] == "written" and len(row["absent_watch"]) < len(result["lost"])
                   for row in labels.values()):
                yield "restored_by_neither_both_defined"
            else:
                yield "restored_by_neither_some_undefined"


def watch_counts(records):
    counts = Counter()
    for result in records.values():
        counts["lost"] += len(result["lost"])
        for cause, comparison in result["omissions"].items():
            counts[f"restored_by_{cause}"] += len(comparison["restored"])
        if len(result["omissions"]) == 2:
            omissions = result["omissions"]
            common = set(omissions["G"]["restored"]) & set(omissions["e"]["restored"])
            counts["restored_by_both"] += len(common)
    return dict(counts)


def weightings(cut, records, main, receipts):
    degrees = Counter(n for p in cut.offers for n in p)
    assert len(degrees) == len(cut.state.live)
    tables = defaultdict(lambda: defaultdict(lambda: [0, Fraction()]))
    for p, record in records.items():
        assert p == record["payment"]
        first = (Fraction(1, degrees[p[0]]) + Fraction(1, degrees[p[1]])) / len(degrees)
        inside = set(p) <= main
        assert inside or set(p).isdisjoint(main)
        touched = "+".join(k for k, r in receipts.items() if set(p) & r)
        groups = ["all", "main" if inside else "outside"]
        if inside:
            groups += [f"main_touch_{touched or 'neither'}"]
        for group in groups:
            for event in events(record):
                count, probability = tables[group][event]
                tables[group][event] = [count + 1, probability + first]
    assert tables["all"]["all_legal"] == [len(cut.offers), 1]
    for group in ("main", "outside"):
        assert tables[group]["all_legal"][0] > 0
    result = {}
    for group, values in tables.items():
        total, first = values["all_legal"]
        result[group] = {event: [count, str(weight), str(Fraction(count, len(cut.offers))),
                                 str(weight / first), str(Fraction(count, total))]
                         for event, (count, weight) in sorted(values.items())}
    return result


def full_cut(cut, omissions, main, receipts):
    groups = supplier_sets(cut, omissions)
    records, samples = {}, []
    direct_controls = []
    types_tested = set()
    for same_suppliers, names in pair_classes(cut, groups):
        first = names[0]
        root = score(cut, omissions, R.step("next payment", first, 201))
        samples.append({"supplier_sets": same_suppliers, "multiplicity": len(names), **root})
        for chosen in names:
            records[chosen] = transport(root, chosen, same_suppliers)
        result_type = tuple(events(root))
        if len(names) > 1 and result_type not in types_tested:
            last = names[-1]
            literal = score(cut, omissions, R.step("permuted payment", last, 201))
            assert literal == records[last], (literal, records[last])
            direct_controls.append({"representative": first, "again_on": last})
            types_tested.add(result_type)
    assert records.keys() == cut.offers
    return records, {"physical_representatives_with_all_named_losses": samples,
                     "direct_transport_controls": direct_controls,
                     "representatives": len(samples), "named_payments": len(records),
                     "global_part_sizes": sorted(map(len, READER.components(cut.state.live, cut.offers))),
                     "watch_instances": watch_counts(records),
                     "rates_columns": ["births", "uniform_first_global", "uniform_pair_global",
                                       "uniform_first_in_group", "uniform_pair_in_group"],
                     "rates": weightings(cut, records, main, receipts)}


def literal_watch(state, watched):
    return BASE.read(state, watched)


def use_e(rows, names, actual, no_g, no_e):
    z1, z2 = (birth.output for birth in rows[-3:-1])
    b = names["before_parts"][5]
    first = R.step("shorten Z1 once", (z1[1], z2[0]), 99)
    second = R.step("shorten Z1 twice", (z1[2], z2[1]), 105)
    f = R.step("f", (z1[3], b[0]), 111)
    f_watch = (z1[4], b[1])
    g_prep = R.step("shorten B once more", (b[1], first.output[0]), 117)
    g = R.step("h", (b[2], g_prep.output[0]), 123)
    g_watch = (b[3], first.output[1])
    tail = (first, second, f, g_prep, g)
    records = {}
    actual_tail = None
    actual_losses = []
    g_source = rows[names["g_slot"] - 1]
    for label, initial, omit, removed in (
            ("actual", actual[-1], (), None), ("G omitted", no_g[-1], (), g_source),
            ("e omitted", no_e[-1], (), rows[-1]), ("f omitted", actual[-1], ("f",), f),
            ("second Z1 shortening omitted", actual[-1], (second.role,), second)):
        cuts, receipts = BASE.turn(initial, tail, omit)
        assert len(cuts) == len(tail) + 1, (label, receipts[-1])
        if removed is None:
            actual_tail = cuts[-1]
            read_cuts = [Cut.of(state) for state in cuts]
            actual_losses = [len(lost_pairs(a, b)) for a, b in zip(read_cuts, read_cuts[1:])]
            assert actual_losses[0] == actual_losses[1] == actual_losses[3] == 0
        else:
            BASE.row_correspondence(actual_tail, cuts[-1], (removed,))
        watches = {"f": [literal_watch(c, f_watch) for c in cuts[2:4]],
                   "h": [literal_watch(c, g_watch) for c in cuts[4:6]]}
        records[label] = {"receipts": receipts, "watches": watches}
    assert records["actual"]["watches"]["f"] == ["written", "refused"]
    assert records["e omitted"]["watches"]["f"] == ["written", "written"]
    assert records["second Z1 shortening omitted"]["watches"]["f"] == ["written", "written"]
    assert records["actual"]["watches"]["h"] == ["written", "refused"]
    assert records["f omitted"]["watches"]["h"] == ["written", "written"]
    double = R.step("replace both shortenings by one double", z1[1:3], 99)
    shortcut, shortcut_receipts = BASE.turn(actual[-1], (double, f))
    shortcut_watch = [literal_watch(c, f_watch) for c in shortcut[1:]]
    assert shortcut_watch == ["written", "written"]
    return {"tail_rows": [x.row for x in tail], "f_watch": pair(*f_watch), "h_watch": pair(*g_watch),
            "actual_lost_meeting_counts": actual_losses, "comparisons": records,
            "shortcut_double_control": {"receipts": shortcut_receipts,
                                                                 "f_before_after": shortcut_watch}}


def run(pilot):
    _, rows, names, actual, no_g, no_e = fixture()
    controls = original_losses(rows, names, actual, no_g)
    old, new = set(names["old_receipt"]), set(names["new_receipt"])
    g_birth, e_birth = rows[names["g_slot"] - 1], rows[-1]
    before = Cut.of(actual[-2])
    after = Cut.of(actual[-1])
    before_omissions = {"G": (Cut.of(no_g[-2]), g_birth)}
    after_omissions = {"G": (Cut.of(no_g[-1]), g_birth), "e": (Cut.of(no_e[-1]), e_birth)}
    assert (len(before.offers), len(after.offers)) == (1012, 1094)
    assert len(lost_pairs(before, after)) == 72
    result = {"seed": two_live.seed_check(), "source_losses": controls}
    if pilot:
        result["pilot"] = [score(before, before_omissions, e_birth),
                           score(after, after_omissions, R.step("both receipts", (min(old), min(new)), 201)),
                           score(after, after_omissions, R.step("redeem outside pair", names["original_pair"], 201)),
                           score(after, after_omissions, R.step("shortened Z1 double", rows[-3].output[1:3], 201))]
        return result
    full = []
    for label, cut, omissions, active, protected in (
            ("before_e", before, before_omissions, names["before_parts"], {"G": old}),
            ("after_e", after, after_omissions, names["after_parts"], {"G": old, "e": new})):
        records, report = full_cut(cut, omissions, set(sum(active, ())), protected)
        report["first_named_opportunity"] = {k: next((p for p in sorted(records)
                                                       if records[p]["omissions"][k]["restored"]), None)
                                              for k in omissions}
        result[label] = report
        full.append(records)
    assert len(full[0][e_birth.pair]["lost"]) == 72
    assert pair(*names["later_watch"]) in full[0][e_birth.pair]["omissions"]["G"]["restored"]
    result["further_use"] = use_e(rows, names, actual, no_g, no_e)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
