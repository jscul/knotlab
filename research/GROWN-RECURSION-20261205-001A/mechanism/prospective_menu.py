"""Build the two fixed pre-offer menus before opening next-write records."""

import argparse
import gzip
import hashlib
import json
import subprocess
from collections import defaultdict
from contextlib import ExitStack
from copy import deepcopy
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from math import comb
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECEIPT = Path(__file__).with_suffix(".json")
B387 = "FREE-READING-FROM-58-20261205-001"
B389 = "FREE-READING-AFTER-65-20261205-001"
SOURCES = {
    B387: ("da45a66aab45f7ddc8043217a3207efe41bd1021", 3, 58, 64),
    B389: ("87dabfb2345147d5e59880035831f36cfa614038", 7, 65, 98),
}
R, S, Q = (3, 4, 44, 25), (46, 4, 44, 25), (3, 4, 18, 25)
R_WORDS, S_WORDS = ("0110", "1001"), ("1110", "0001")
R_CUT, S_CUT, D, J = (6, 15, 44), (3, 44, 46), (4, 13, 21), (14, 23, 28)
ALL_WORDS = tuple(f"{value:04b}" for value in range(16))
LICENSES = {
    B387: "9c284ecc62146285fcd59cdba6e9a185b75b12e8",
    B389: "37aa693842fab169300917b263a9c8ff4891fb8b",
}


def encode(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode("ascii")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def stamp(stage):
    return digest(encode(stage))


def read(seal, path, refs, expected=None):
    raw = subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    received = digest(raw)
    assert expected is None or expected == received
    refs[path] = {"seal": seal, "sha256": received}
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def physical_path(scope, group):
    return f"artifacts/{scope}/{scope}-E001_free/streams/stream-{group}/physical.json"


def pre_stage(scope):
    seal, group, mark, birth = SOURCES[scope]
    refs = {}
    physical = read(seal, physical_path(scope, group), refs)
    assert (physical["group"], physical["birth_offset"]) == (group, mark)
    if scope == B387:
        origin = physical["origin"]
        parent = origin["parent"]
        starting = []
        for role, key in (("donor", "base"), ("formation", "births")):
            source = parent[role]
            starting += read(parent["seal"], source["path"], refs, source["sha256"])[key]
        assert len(starting) == 58 and stamp(starting) == parent["stage_sha256"]
        history = origin["history_tape"]
        starting += read(history["seal"], history["path"], refs, history["sha256"])["births"][:34]
        assert len(starting) == 92 and stamp(starting) == origin["stage_sha256"]
    else:
        fork = read(seal, f"research/{scope}/reader/fork.json", refs)
        starting = fork["stage"]
        assert len(starting) == 99 and stamp(starting) == fork["fork_stage_sha256"]
    assert stamp(starting) == physical["whole_source_stage"]

    stage = list(starting)
    seen = {name for knot in stage for name in knot}
    holders = {}
    last = birth - mark
    births = physical["births"][:last]
    events = physical["new_accepted_events"][:last]
    assert len(births) == len(events) == last
    for age, (knot, event) in enumerate(zip(births, events, strict=True), mark + 1):
        assert age == event["absolute_birth"] and knot == event["knot"] and event["verdict"] == "accepted"
        stage.append(knot)
        assert stamp(stage) == event["stage_sha256"]
        holders.update({name: age for name in set(knot) - seen})
        seen.update(knot)
    assert seen == set(range(len(seen)))
    return tuple(map(tuple, stage)), holders, refs


def literal(name, bit, shift=0):
    variable = name + 1 + (shift if name >= 27 else 0)
    return variable if int(bit) else -variable


def pins(axes, word, shift=0):
    return [literal(name, bit, shift) for name, bit in zip(axes, word, strict=True)]


def cnf(stage, shift=0):
    return [pins(knot, word, shift) for knot in stage for word in ("000", "111")]


def catalogue(stage, width):
    held = sorted({pair for knot in stage for pair in combinations(knot, 2)})
    written = set(stage)
    assert len(written) == len(stage)
    payable = defaultdict(list)
    for pair in held:
        for third in range(width):
            if third not in pair:
                knot = tuple(sorted((*pair, third)))
                if knot not in written:
                    payable[knot].append(pair)
    assert sum(map(len, payable.values())) == len(held) * (width - 2) - 3 * len(stage)
    return held, payable


def count_knots(knots, aliases):
    return {"knots": len(knots), "aliases": sum(len(aliases[knot]) for knot in knots)}


def read_controls(scope, stage, shift, stack):
    if scope == B387:
        cuts = {R_CUT: R, D: Q, J: Q}
    else:
        cuts = {S_CUT: S, R_CUT: R, D: Q, J: Q}
    cut_stages = {cut: tuple(knot for knot in stage if knot != cut) for cut in cuts}
    assert all(len(other) == len(stage) - 1 for other in cut_stages.values())
    raw = {cut: stack.enter_context(Minisat22(bootstrap_with=cnf(other))) for cut, other in cut_stages.items()}
    immediate = next(iter(cuts))
    twins = stack.enter_context(Minisat22(bootstrap_with=cnf(cut_stages[immediate]) + cnf(stage, shift)))
    return cuts, raw, twins


def prior_controls(scope, controls, target_axes, word, orientation, shift):
    cuts, raw, twins = controls
    old_sign = orientation if scope == B387 else R_WORDS[S_WORDS.index(orientation)]
    units = pins(target_axes, word)
    by_cut = []
    for cut, axes in cuts.items():
        sign = orientation if axes == S else old_sign
        by_cut.append(raw[cut].solve(assumptions=units + pins(axes, sign)))
    moved = 44 if scope == B387 else 46
    opposite = list(word)
    position = target_axes.index(moved)
    opposite[position] = str(1 - int(word[position]))
    immediate_axes = next(iter(cuts.values()))
    same_original = twins.solve(assumptions=units + pins(immediate_axes, orientation) + pins(target_axes, opposite, shift))
    assert not same_original or by_cut[0]
    return by_cut, same_original


def naive_scan(stage, signed, by_holder):
    """Evaluate both forced partners for each payable old triple directly on the pre-stage."""
    counts = {"triple_checks": 0, "sat_queries": 0, "wall_seconds": 0.0}
    start = perf_counter()
    with Minisat22(bootstrap_with=cnf(stage)) as solver:
        for row in signed:
            if not row["realized_before"]:
                continue
            h, word, axes, slot = (row[key] for key in ("holder", "word", "axes", "slot"))
            assumption = pins(axes, word)
            opposite = 1 - int(word[slot])
            survivors = []
            for knot in by_holder[h]:
                counts["triple_checks"] += 1
                counts["sat_queries"] += 1
                a, b = (name for name in knot if name != h)
                if solver.solve(assumptions=assumption + [literal(a, opposite)]):
                    continue
                counts["sat_queries"] += 1
                if not solver.solve(assumptions=assumption + [literal(b, opposite)]):
                    survivors.append(knot)
            assert survivors == row["knots"]
    counts["wall_seconds"] = round(perf_counter() - start, 6)
    return counts


def blind_menu(scope, benchmark):
    stage, holders, refs = pre_stage(scope)
    _, group, mark, birth = SOURCES[scope]
    width = 1 + max(name for knot in stage for name in knot)
    source_axes, orientations, slots = (R, R_WORDS, (0, 1, 3)) if scope == B387 else (S, S_WORDS, (1, 3))
    held, payable = catalogue(stage, width)
    by_holder = {h: sorted(knot for knot in payable if h in knot) for h in holders}
    touching = set().union(*by_holder.values())
    fresh = {pair for pair in held if any(name in holders for name in pair)}
    signed, panels = [], []
    matches = defaultdict(list)
    exact_queries = 0

    start = perf_counter()
    with ExitStack() as stack:
        solver = stack.enter_context(Minisat22(bootstrap_with=cnf(stage)))
        controls = read_controls(scope, stage, width, stack)
        for h, slot in product(sorted(holders), slots):
            axes = list(source_axes)
            axes[slot] = h
            realized = {word for word in ALL_WORDS if solver.solve(assumptions=pins(axes, word))}
            panels.append({"holder": h, "slot": slot, "axes": axes, "realized_words": sorted(realized)})
            for orientation, bit in product(orientations, "01"):
                word = orientation[:slot] + bit + orientation[slot + 1:]
                forced, survivors = [], []
                row = {"holder": h, "slot": slot, "axes": axes, "orientation": orientation, "word": word,
                       "realized_before": word in realized, "full16": len(realized) == 16}
                if row["realized_before"]:
                    units = pins(axes, word)
                    assert solver.solve(assumptions=units)
                    model = set(solver.get_model())
                    for name in range(width):
                        if name == h or literal(name, bit) not in model:
                            continue
                        exact_queries += 1
                        if not solver.solve(assumptions=units + [-literal(name, bit)]):
                            forced.append(name)
                    survivors = sorted(knot for a, b in combinations(forced, 2)
                                       if (knot := tuple(sorted((h, a, b)))) in payable)
                row.update(forced_partners=forced, knots=survivors)
                row["raw_early_returns"], row["same_original_mate"] = prior_controls(
                    scope, controls, axes, word, orientation, width
                )
                signed.append(row)
                for knot in survivors:
                    matches[knot].append(len(signed) - 1)
    fast_seconds = round(perf_counter() - start, 6)

    index = {(row["holder"], row["slot"], row["word"]): row for row in signed}
    for row in signed:
        opposite = row["word"].translate(str.maketrans("01", "10"))
        mate = index[row["holder"], row["slot"], opposite]
        for key in ("realized_before", "forced_partners", "knots", "raw_early_returns", "same_original_mate"):
            assert row[key] == mate[key]
    full = {knot for knot, indices in matches.items() if any(signed[i]["full16"] for i in indices)}
    early = {knot for knot in full if any(signed[i]["full16"] and all(signed[i]["raw_early_returns"])
                                       and signed[i]["same_original_mate"] for i in matches[knot])}
    if benchmark:
        elapsed = {"forced_partner_wall_seconds_including_early_controls": fast_seconds,
                   "forced_partner_sat_queries": exact_queries, "naive": naive_scan(stage, signed, by_holder)}
    else:
        elapsed = None
    return {
        "scope": scope, "stream": group, "mark": mark, "stage_through_birth": birth,
        "stage_sha256": stamp(stage), "width": width, "law_count": len(stage), "prestage_sources": refs,
        "holders": sorted(holders.items()), "slots": slots,
        "raw_early_cut_order": list(controls[0]),
        "held_pairs": len(held), "all_old_triples": comb(width, 3), "all_one_fresh_triples": comb(width, 2),
        "payable_old_nonrepeat": count_knots(payable, payable),
        "payable_old_nonrepeat_with_holder": count_knots(touching, payable),
        "payable_fresh": len(held), "payable_fresh_with_holder": len(fresh),
        "panels": panels, "signed_cells": signed,
        "candidates": [{"knot": knot, "payers": payable[knot], "matched_cells": matches[knot]} for knot in sorted(matches)],
        "aligned_realized_word_closers": count_knots(matches, payable),
        "full16_aligned_word_closers": count_knots(full, payable),
        "also_early_raw_returns_and_same_original": count_knots(early, payable),
    }, elapsed


def build(benchmark):
    rows = [blind_menu(scope, benchmark) for scope in SOURCES]
    menus = [menu for menu, _ in rows]
    return {"menu_sha256": digest(encode(menus)), "menus": menus,
            "benchmark": {menu["scope"]: elapsed for menu, elapsed in rows} if benchmark else None}


def sealed_module(scope, relative, seal, refs):
    path = f"research/{scope}/{relative}"
    raw = subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    local = ROOT / path
    assert local.read_bytes() == raw
    refs[path] = {"seal": seal, "sha256": digest(raw)}
    module = spec_from_file_location(f"_prospective_closed_{scope}_{local.parent.name}", local)
    instance = module_from_spec(module)
    module.loader.exec_module(instance)
    return instance


def signed_controls(scope, reading, stages, width, axes, word, slot, orientation):
    """Check the separate literal cuts before paying for a candidate."""
    old_sign = orientation if scope == B387 else R_WORDS[S_WORDS.index(orientation)]
    moved = 44 if scope == B387 else 46
    moved_position = axes.index(moved)
    opposite = word[:moved_position] + str(1 - int(word[moved_position])) + word[moved_position + 1:]
    before, after, raw = stages
    units = pins(axes, word)
    cuts = {}
    with ExitStack() as stack:
        boards = {cut: stack.enter_context(reading.solver(roster, width)) for cut, roster in raw.items()}
        for cut, board in boards.items():
            source_axes = S if cut == S_CUT else R if cut == R_CUT else Q
            expected = pins(source_axes, orientation if cut == S_CUT else old_sign)
            example = reading.witness(board, units + expected)
            with reading.solver(raw[cut], width, ([-lit for lit in expected],)) as reimposed:
                bypass = reading.witness(reimposed, units)
            cuts[",".join(map(str, cut))] = {"return": None if example is None else hex(example),
                                          "bypass": None if bypass is None else hex(bypass)}
        strict = all(case["return"] is not None and case["bypass"] is None for case in cuts.values())
        controls = next(iter(raw.values()))
        twins = stack.enter_context(Minisat22(bootstrap_with=cnf(controls) + cnf(after, width)))
        same_original = twins.solve(assumptions=units + pins(axes, opposite, width))
        if not (strict and same_original):
            return {"strict_cuts": cuts, "same_original_mate": same_original, "all_siblings": None, "passes": False}

        support = reading.original_cohort(before, width, units)
        post = stack.enter_context(reading.solver(after, width))
        preserved = reading.input_mates(post, support, axes, word, slot)
        return {"strict_cuts": cuts, "same_original_mate": same_original,
                "original_support": preserved["count"], "sibling_support": preserved["sibling_count"],
                "first_erased_original": next(iter(preserved["erased_originals"]), None),
                "first_retained_value_change": next(iter(preserved["survive_with_retained_change"]), None),
                "all_siblings": preserved["all_keep_sibling"], "passes": preserved["all_keep_sibling"]}


def raw_screen(scope, menu, stage, reading):
    cut_order = tuple(map(tuple, menu["raw_early_cut_order"]))
    before = {cut: tuple(law for law in stage if law != cut) for cut in cut_order}
    width = menu["width"]
    output = []
    for candidate in menu["candidates"]:
        knot = tuple(candidate["knot"])
        after = stage + (knot,)
        raw_after = {cut: laws + (knot,) for cut, laws in before.items()}
        signed_matching = defaultdict(dict)
        for i in candidate["matched_cells"]:
            row = menu["signed_cells"][i]
            if row["full16"]:
                signed_matching[row["holder"], row["slot"]][row["word"]] = row
        panels = []
        with reading.solver(after, width) as board:
            for (h, slot), cells in sorted(signed_matching.items()):
                axes = next(iter(cells.values()))["axes"]
                actual = reading.read_words(board, axes)
                lost = sorted(set(ALL_WORDS) - set(actual))
                assert set(cells) <= set(lost)
                exact = len(lost) == 2 and all(word in cells for word in lost)
                control = {"holder": h, "slot": slot, "axes": axes, "missing": lost,
                           "exact_aligned_loss": exact, "literal_primary": False}
                if exact:
                    assert all(len({word[:i] + word[i + 1:] for word in actual}) == 8 for i in range(4))
                    result = {word: signed_controls(scope, reading, (stage, after, raw_after), width, axes, word, slot,
                                                     cells[word]["orientation"]) for word in lost}
                    assert len({tuple((value["same_original_mate"], value["all_siblings"], value["passes"]))
                                for value in result.values()}) == 1
                    assert all(not value["passes"] or (all(cells[word]["raw_early_returns"])
                                                       and cells[word]["same_original_mate"])
                               for word, value in result.items())
                    control.update(signed=result, literal_primary=all(row["passes"] for row in result.values()))
                panels.append(control)
        output.append({"knot": knot, "panels": panels, "literal_primary": any(row["literal_primary"] for row in panels)})
    return output


def paid_context(scope, stage, refs):
    old = sealed_module(scope, "next_payment/check.py", LICENSES[scope], refs)
    if scope == B387:
        reader, reader_ref = old.module("reading")
        physical, physical_ref = old.module("physical")
        replay = old.through_64
    else:
        reader, reader_ref = old.module("reading", Path("experiments") / old.FAMILY / "reading.py")
        physical, physical_ref = old.module("physical", Path("experiments") / old.FAMILY / "physical.py")
        replay = old.through_98
    for ref in (reader_ref, physical_ref):
        refs[ref["path"]] = {"seal": ref["revision"], "sha256": ref["sha256"]}
    pre, _, arms, book, fork, verified = replay(physical.fixed(), reader, physical.registered())
    assert pre == stage and len(arms) == (11 if scope == B387 else 14)
    assert all(arm.first_failure is None for arm in arms.values())
    for name, arm in arms.items():
        cuts = set(fork["cuts"][name])
        literal = tuple(law for i, law in enumerate(pre) if i not in cuts)
        assert reader.transfer.layout_proof(arm, pre, literal)["full_projection_exact"]
    for label in ("tape", "payments", "fork"):
        ref = verified[label]
        refs[ref["path"]] = {"seal": ref["revision"], "sha256": ref["sha256"]}
    return reader, arms, book, fork


def pay_alias(before, candidate, pair, menu, context):
    reader, arms, book, fork = context
    after = before + (candidate,)
    per_arm = {}
    for name, initial in arms.items():
        arm = deepcopy(initial)
        step = arm.retain(book, menu["stage_through_birth"] + 1, candidate, pair, menu["width"], require_drawn=True)
        assert step is not None and step["passes"] == step["drawn_used"]
        assert tuple(step["required_payer"]) == arm.names(pair)
        projection = False
        if step["passes"]:
            cuts = set(fork["cuts"][name])
            literal_after = tuple(law for i, law in enumerate(after) if i not in cuts)
            projection = reader.transfer.layout_proof(arm, after, literal_after)["full_projection_exact"]
        per_arm[name] = {"passes": step["passes"], "drawn_used": step["drawn_used"],
                         "mapped_payer": step["mapped_drawn"], "reason": step["reason"],
                         "gate": step.get("gate"), "full_projection_exact": projection}
    return {"knot": candidate, "payer": pair, "all_paid_and_exact": all(row["full_projection_exact"] for row in per_arm.values()),
            "arms": per_arm}


def known_comparison(scope, menu, refs):
    seal, group, mark, before = SOURCES[scope]
    path = physical_path(scope, group)
    physical = read(seal, path, refs)
    actual = physical["new_accepted_events"][before - mark]
    assert actual["absolute_birth"] == before + 1
    paid_path = str(Path(path).with_name("readings.json.gz"))
    observed = read(seal, paid_path, refs)["prefixes"][before - mark]
    assert observed["birth"] == actual["absolute_birth"] and observed["knot"] == actual["knot"]
    if scope == B387:
        known = read(LICENSES[scope], f"research/{scope}/one_birth/intersection.json", refs)["all_eleven_and_full_signed"]
        tip, = [row for row in known if (row["stream"], row["before_actual_birth"]) == (group, before + 1)]
        verified = [(tip["knot"], row["payer"]) for row in tip["payment_options"] if row["all_eleven"]]
    else:
        known = read(LICENSES[scope], f"research/{scope}/one_birth/result.json", refs)["passing"]
        verified = [(row["knot"], row["payer"]) for row in known
                    if (row["stream"], row["birth"]) == (group, before + 1) and row["primary"]]
    assert verified
    return {"actual": {"knot": actual["knot"], "payer": actual["held_pair"], "holders": observed["eligible_holders"],
                       "panel_masks": [[p["holder"], p["slot"], p["before_mask"], p["after_mask"]] for p in observed["panels"]],
                       "in_necessary_menu": tuple(actual["knot"]) in {tuple(row["knot"]) for row in menu["candidates"]}},
            "already_verified": [{"knot": knot, "payer": payer} for knot, payer in verified]}


def raw_mass(how_many, menu):
    probability = Fraction(9 * how_many, 10 * menu["held_pairs"] * menu["width"])
    return {"aliases": how_many, "numerator": probability.numerator, "denominator": probability.denominator}


def qualify(menus):
    refs = {}
    signed = sealed_module(B389, "signed_options/check.py", LICENSES[B389], refs)
    results = []
    for menu in menus:
        scope = menu["scope"]
        started = perf_counter()
        stage, _, _ = pre_stage(scope)
        assert stamp(stage) == menu["stage_sha256"]
        raw = raw_screen(scope, menu, stage, signed)
        literal = {row["knot"] for row in raw if row["literal_primary"]}
        raw_seconds = perf_counter() - started
        started = perf_counter()
        context = paid_context(scope, stage, refs)
        paid_prefix_seconds = perf_counter() - started
        started = perf_counter()
        attempts = [pay_alias(stage, tuple(row["knot"]), tuple(pair), menu, context)
                    for row in menu["candidates"] if tuple(row["knot"]) in literal for pair in row["payers"]]
        candidate_seconds = perf_counter() - started
        chosen = {(row["knot"], row["payer"]) for row in attempts if row["all_paid_and_exact"]}
        known = known_comparison(scope, menu, refs)
        assert all((tuple(row["knot"]), tuple(row["payer"])) in chosen for row in known["already_verified"])
        assert not known["actual"]["in_necessary_menu"]
        assert all(row[2] == row[3] for row in known["actual"]["panel_masks"])
        print(f"{scope}: {len(literal)} literal positives, {len(chosen)} aliases qualified; "
              f"raw {raw_seconds:.3f}s, prepayment {paid_prefix_seconds:.3f}s, candidate payments {candidate_seconds:.3f}s", flush=True)
        results.append({"scope": scope, "raw_trials": raw, "paid_trials": attempts, "known_comparison": known,
                        "raw_signed_knots": sorted(literal), "registered_qualified_aliases": sorted(chosen),
                        "exact_qualified_idealized_raw_mass": raw_mass(len(chosen), menu),
                        "preverified_idealized_raw_mass_lower_bound": raw_mass(len(known["already_verified"]), menu),
                        "complete_for_snapshot": True})
    return {"results": results, "qualification_sources": refs,
            "mass_rule": "W_pair, exact 9/10 old branch, uniform held pair and uniform third on all old names"}


def save(receipt):
    RECEIPT.write_bytes(encode(receipt) + b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("blind", "qualify", "verify"), nargs="?", default="verify")
    args = parser.parse_args()
    result = build(benchmark=args.phase == "blind")
    if args.phase == "blind":
        assert not RECEIPT.exists(), "The outcome-blind menu is already fixed"
        save(result)
    else:
        record = json.loads(RECEIPT.read_bytes())
        assert record["menu_sha256"] == result["menu_sha256"]
        assert digest(encode(record["menus"])) == result["menu_sha256"]
        if args.phase == "qualify":
            record["qualification"] = qualify(result["menus"])
            save(record)
        elif "qualification" in record:
            assert encode(record["qualification"]) == encode(qualify(result["menus"]))
    print(json.dumps({"menu_sha256": result["menu_sha256"], "benchmark": result["benchmark"], "counts": {
        menu["scope"]: {key: menu[key] for key in ("full16_aligned_word_closers", "also_early_raw_returns_and_same_original")}
        for menu in result["menus"]}}, indent=2))


if __name__ == "__main__":
    main()
