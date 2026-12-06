"""Paired signed diagnostic replacing 29 on the accepted post-46 tapes."""

from argparse import ArgumentParser
from collections import Counter
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent.name
ARCHIVE = ROOT / "research/FREE-FROM-BIRTH-24-20261205-001"
spec = spec_from_file_location("_boundary_archived_minisat", ARCHIVE / "near58" / "replay.py")
archived = module_from_spec(spec)
spec.loader.exec_module(archived)
FULL_FLIP, ORIGINALS, ORIGINAL_MASK = archived.FULL_FLIP, archived.ORIGINALS, archived.ORIGINAL_MASK
Q, SIGNS, WORDS = archived.Q, archived.SIGNS, archived.WORDS
archive, ban, canonical_hash, cohort = archived.archive, archived.ban, archived.canonical_hash, archived.cohort
model, pins, read_inputs, without = archived.model, archived.pins, archived.read_inputs, archived.without


MARK, UPPER_CAP, OLD_NAME = 46, 47, 29
R = (3, 4, OLD_NAME, 25)
PAIRS = tuple("".join(bits) for bits in product("01", repeat=2))
PAYMENT = {"physical": "intact", "bare_K": "K", "framed_true": "intact", "framed_neutral": "K",
           "omit_D": "D", "omit_J": "J", "requested_intact": "intact"}
REQUIRED = tuple(PAYMENT)


@cache
def fixed_origin():
    sys.path.insert(0, str(HERE.parent / "independent"))
    from origin385 import origin
    fixed = origin()
    assert fixed["stage"] == fixed["base"] + fixed["births"] and len(fixed["births"]) == MARK
    assert set(REQUIRED) <= fixed["roots"].keys() and fixed["R"] == R and fixed["R_words"] == SIGNS
    return fixed


def values(state, distinctions):
    return "".join(str((state >> name) & 1) for name in distinctions)


def witness(board, units):
    if not board.solve(assumptions=units):
        return None
    return sum(1 << (literal - 1) for literal in board.get_model() if literal > 0)


def signed_models(roster, axes, word, clauses=()):
    """Save one complete state per original assignment, forgetting all grown names for counting."""
    rows = {}
    with model(roster, clauses) as board:
        while (state := witness(board, pins(axes, word))) is not None:
            original = state & ORIGINAL_MASK
            assert original not in rows and values(state, axes) == word
            rows[original] = state
            board.add_clause([-v for v in pins(ORIGINALS, values(original, ORIGINALS))])
    return rows


def raw_cuts(base, stage):
    repeat, first, introduction = (len(base) + age - 1 for age in (46, 24, 20))
    omit = {"intact": (), "K": (repeat,), "D": (13,), "J": (introduction,), "M": (first,), "MK": (first, repeat)}
    assert stage[omit["K"][0]] == (4, 13, 29) and stage[omit["D"][0]] == (4, 13, 21) and stage[omit["J"][0]] == (14, 23, 28)
    return {name: without(stage, skipped) for name, skipped in omit.items()}


def signed_cuts(cuts, axes, signs):
    results = {}
    for label, filter_axes in (("K", R), ("D", Q), ("J", Q), ("M", Q), ("MK", Q)):
        other = Q if filter_axes == R else R
        roster = cuts[label]
        by_word = {}
        for word in signs:
            opened = signed_models(roster, axes, word)
            bypass = signed_models(roster, axes, word, ban(filter_axes, SIGNS))
            assert bypass.keys() <= opened.keys()
            baseline = signed_models(roster, axes, word, ban(other, SIGNS))
            by_word[word] = {"open": opened, "reimposed": bypass, "other_reimposed": baseline}
        for mode in ("open", "reimposed", "other_reimposed"):
            assert {v ^ ORIGINAL_MASK for v in by_word[signs[0]][mode]} == set(by_word[signs[1]][mode])
        results[label] = by_word
    return results


def pair_models(board, h, units):
    result = {}
    for word in PAIRS:
        state = witness(board, units + pins((OLD_NAME, h), word))
        if state is not None:
            result[word] = state
    return result


def same_original(cuts, signed, axes, signs):
    """First check intact with only the full original pinned, then read both grown values."""
    h = axes[2]
    results = {}
    with model(cuts["intact"]) as intact, model(cuts["K"]) as omitted:
        for word in signs:
            rows, counts = [], Counter()
            for x in sorted(signed["K"][word]["open"]):
                fixed = pins(ORIGINALS, values(x, ORIGINALS))
                old = pair_models(omitted, h, fixed + pins(axes, word))
                support = witness(intact, fixed)
                now = {} if support is None else pair_models(intact, h, fixed)
                assert old and bool(now) == (support is not None) and all(v & ORIGINAL_MASK == x for v in (*old.values(), *now.values()))
                if not now:
                    name = "original_absent_intact"
                elif len(old) == len(now) == 1 and next(iter(old)).translate(FULL_FLIP) == next(iter(now)):
                    name = "both_grown_values_forced_opposite"
                else:
                    name = "original_shared_without_two_forced_flips"
                counts[name] += 1
                rows.append({"original": x, "class": name, "omit_46_by_29_then_h": old, "intact_by_29_then_h": now})
            earlier = {name: sorted(set(signed[name][word]["open"]) & set(signed["K"][word]["open"])) for name in ("D", "J")}
            results[word] = {"returning": len(rows), "intact_shared": len(rows) - counts["original_absent_intact"],
                             "class_counts": dict(counts), "rows": rows, "overlap_with_older_cuts": earlier}
    first, second = (results[word]["rows"] for word in signs)
    for x, y in zip(first, reversed(second), strict=True):
        assert x["original"] ^ ORIGINAL_MASK == y["original"] and x["class"] == y["class"]
        for key in ("omit_46_by_29_then_h", "intact_by_29_then_h"):
            assert {word.translate(FULL_FLIP) for word in x[key]} == set(y[key])
    return results


def valid_lift(arm, state, real_width):
    lifted = arm.lift(state)
    native = tuple(range(real_width))
    assert values(lifted, arm.names(native)) == values(state, native)
    assert all(values(lifted, law) not in ("000", "111") for law in arm.paid)
    return lifted


def paid_endpoint(live, previous_true, cuts, signed, axes, signs, siblings, fixed):
    results, n = {}, max(set().union(*cuts["intact"])) + 1
    for name, label in PAYMENT.items():
        history = live[name]
        if history.first_failure is not None:
            results[name] = {"first_refusal": history.first_failure, "reached": False}
            continue
        arm = history.arm
        assert arm.bare == cuts[label]
        private_names = {v for v, *_ in arm.private_bits}
        assert sorted(law for law in arm.paid if private_names.isdisjoint(law)) == sorted(map(arm.names, arm.bare))
        paid = {}
        for word in signs:
            found = signed_models(arm.paid, arm.names(axes), word)
            expected = {} if label == "intact" else signed[label][word]["open"]
            assert found.keys() == expected.keys()
            row = {"originals": sorted(found), "witnesses": [valid_lift(arm, state, n) for state in expected.values()]}
            if label != "intact":
                restriction = R if label == "K" else Q
                remaining = signed_models(arm.paid, arm.names(axes), word, ban(arm.names(restriction), SIGNS))
                assert remaining.keys() == signed[label][word]["reimposed"].keys()
                row["after_reimpose"] = sorted(remaining)
            if name == "framed_true":
                ws = siblings[word]["sibling_word"]
                before = signed_models(previous_true.paid, previous_true.names(axes), word)
                after = signed_models(arm.paid, arm.names(axes), ws)
                assert before.keys() == set(siblings[word]["before"]) and before.keys() & after.keys() == set(siblings[word]["survived"])
            if name in ("framed_true", "framed_neutral", "bare_K"):
                key = "intact_by_29_then_h" if name == "framed_true" else "omit_46_by_29_then_h"
                row["shared_input_paid_lifts"] = [
                    {"input": item["original"], "paid_by_29_then_h": {pair: valid_lift(arm, state, n) for pair, state in item[key].items()}}
                    for item in fixed[word]["rows"] if item["class"] == "both_grown_values_forced_opposite"]
            paid[word] = row
        results[name] = {"reached": True, "stage_sha256": canonical_hash(arm.paid), "signed": paid}
    return results


def analyze(base, births, events):
    start = monotonic()
    fixed_origin_record = fixed_origin()
    assert base == fixed_origin_record["base"] and 0 <= len(births) == len(events) <= UPPER_CAP
    stage = fixed_origin_record["stage"]
    live = {name: fixed_origin_record["roots"][name].clone() for name in REQUIRED}
    growth_first, panels, candidate_rows, epochs = {}, [], [], []
    for age, (law, event) in enumerate(zip(births, events, strict=True), MARK + 1):
        before = stage
        assert event["birth"] == age and event.get("absolute_birth", age) == age and tuple(event["knot"]) == law
        payer = tuple(event["held_pair"])
        assert event["payer_roster_indices"] == [i for i, older in enumerate(before) if set(payer) < set(older)]
        assert event["payer_roster_indices"] and tuple(sorted((*payer, event["third"]))) == law and event["verdict"] == "accepted"
        stage += (law,)
        assert canonical_hash(stage) == event["stage_sha256"]
        previous_true = live["framed_true"].arm
        checks = {name: arm.write(age, law, payer, exact=True) for name, arm in live.items()}
        assert checks["physical"]["passes"] and all(not v["passes"] or v["uses_recorded_payer"] for v in checks.values())
        epochs.append({"birth": age, "knot": law, "payer": payer, "passes": {name: row["passes"] for name, row in checks.items()}})
        holders = sorted(set(law) & growth_first.keys())
        introduced = set(law) - set().union(*before)
        growth_first.update({v: age for v in introduced})
        with model(before) as first, model(stage) as last:
            for h in holders:
                axes = (3, 4, h, 25)
                old = [w for w in WORDS if first.solve(assumptions=pins(axes, w))]
                new = [w for w in WORDS if last.solve(assumptions=pins(axes, w))]
                assert set(new) <= set(old)
                panels.append({"birth": age, "holder": h, "before_count": len(old), "after_count": len(new)})
                if len(old) != 16 or len(new) != 14:
                    continue
                signs = tuple(sorted(set(old) - set(new)))
                assert signs[0].translate(FULL_FLIP) == signs[1] and all(len({w[:i] + w[i + 1:] for w in new}) == 8 for i in range(4))
                candidate_rows.append(evaluate(base, before, stage, live, previous_true, axes, signs, event, growth_first[h]))
    tally = Counter({"panels": len(panels), "changed": sum(p["before_count"] != p["after_count"] for p in panels), "exact": len(candidate_rows)})
    for row in candidate_rows:
        tally.update({k: int(v) for k, v in row["criteria"].items()})
        tally.update(joint_raw=int(row["joint_raw"]), qualified=int(row["qualified"]))
        tally.update({"first_failure:" + row["first_failure"]: 1} if row["first_failure"] else {})
    return {"terminal_birth": MARK + len(births), "physical_stage_sha256": canonical_hash(stage),
            "introduced": growth_first, "panels": panels, "candidates": candidate_rows, "counts": dict(tally), "payment_prefixes": epochs,
            "first_paid_refusals": {n: a.first_failure for n, a in live.items()}, "seconds": round(monotonic() - start, 4)}


def evaluate(base, before, stage, live, previous_true, axes, signs, event, introduction):
    siblings = cohort(before, stage, axes, signs, 2)
    cuts = raw_cuts(base, stage)
    restores = signed_cuts(cuts, axes, signs)
    shared = same_original(cuts, restores, axes, signs)
    paid = paid_endpoint(live, previous_true, cuts, restores, axes, signs, siblings, shared)
    criteria = {"every_intact_original_keeps_sibling": all(not row["lost"] for row in siblings.values()),
                "strict_R_local": all(row["open"] and not row["reimposed"] for row in restores["K"].values()),
                "strict_Q_D": all(row["open"] and not row["reimposed"] for row in restores["D"].values()),
                "strict_Q_J": all(row["open"] and not row["reimposed"] for row in restores["J"].values()),
                "same_complete_original_forces_both_flips": all(row["class_counts"].get("both_grown_values_forced_opposite", 0) for row in shared.values()),
                "all_exact_paid": all(paid[name]["reached"] for name in REQUIRED)}
    qualified = all(criteria.values())
    if qualified:
        for word, row in siblings.items():
            row["complete_before_states"] = signed_models(before, axes, word)
            after = signed_models(stage, axes, row["sibling_word"])
            row["complete_after_states"] = {x: after[x] for x in row["survived"]}
    return {"birth": event["birth"], "holder": axes[2], "introduction": introduction, "axes": axes, "signs": signs,
            "payer": event["held_pair"], "knot": event["knot"], "criteria": criteria, "qualified": qualified,
            "joint_raw": all(v for key, v in criteria.items() if key != "all_exact_paid"),
            "first_failure": next((k for k, success in criteria.items() if not success), None), "siblings": siblings,
            "signed_cuts": restores, "fixed_original": shared, "paid": paid}


def calibration():
    history, births, events, _, _, refs = read_inputs()
    assert history[MARK] == fixed_origin()["stage"]
    result = analyze(history[0], births[MARK:58], events[MARK:58])
    target, = [row for row in result["candidates"] if row["birth"] == 58 and row["holder"] == 44]
    for sign in SIGNS:
        assert len(target["siblings"][sign]["before"]) == len(target["siblings"][sign]["survived"]) == 12
        assert target["fixed_original"][sign]["returning"] == 7 and target["fixed_original"][sign]["intact_shared"] == 0
    assert target["criteria"] == {"every_intact_original_keeps_sibling": True, "strict_R_local": True, "strict_Q_D": True,
                                  "strict_Q_J": True, "same_complete_original_forces_both_flips": False, "all_exact_paid": True}
    return {"source": refs, "calibration": result, "new_draws": 0}


def sealed_tapes(revision, paths):
    fixed = fixed_origin()
    result = []
    seen = set()
    for path in paths:
        assert path.startswith(f"artifacts/{STUDY}/") and path.endswith(".json")
        tape, ref = archive(path, revision)
        group = tape["group"]
        assert group in range(8) and group not in seen and tape["seed"] == 202612052385000 + group
        seen.add(group)
        births = tuple(map(tuple, tape["births"]))
        events = tape["accepted_events"]
        assert tape["birth_offset"] == MARK and tape["requested_local_cap"] == UPPER_CAP
        assert tape["terminal_absolute_birth"] == MARK + len(births) and tape["whole_source_stage"] == canonical_hash(fixed["stage"])
        full = analyze(fixed["base"], births, events)
        assert full["physical_stage_sha256"] == tape["stage_sha256"]
        result.append({"group": group, "physical": ref, "result": full})
    return {"release": revision, "groups": result, "new_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--sealed-tapes", metavar="ARG", nargs="+", help="Released git revision followed by its physical tape paths")
    options = parser.parse_args()
    if options.sealed_tapes and len(options.sealed_tapes) < 2:
        parser.error("--sealed-tapes requires the release revision and at least one physical tape")
    output = sealed_tapes(options.sealed_tapes[0], options.sealed_tapes[1:]) if options.sealed_tapes else calibration()
    print(json.dumps(output, sort_keys=True, separators=(",", ":")))
