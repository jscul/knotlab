"""Literal independent replay of the registered two-introduction frontier."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
import os
from pathlib import Path
import resource
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = TICKET + "-E001_two_slots"
RESULTS = ROOT / "artifacts" / TICKET / FAMILY / "census.json"
PILOT = HERE.parent / "pilot.json"
PRODUCER = ROOT / "experiments" / TICKET / FAMILY / "search.py"
BASE = "GROWN-RECURSION-20261205-001L"
BOUNDARIES = ROOT / "research/CHANGING-READINGS-20261206-001/advisor/boundaries.json"
WORDS = tuple(product((0, 1), repeat=4))
TRIPLES = tuple(product((0, 1), repeat=3))


def require(test, why):
    if not test:
        raise ValueError(why)


def read(path, digest=None):
    raw = path.read_bytes()
    found = sha256(raw).hexdigest()
    require(digest is None or found == digest, f"Input bytes changed: {path}")
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw), found


def origin(group, reference):
    path = ROOT / "artifacts" / BASE / (BASE + "-E001_free_marks") / "sources" / f"group-{group}.json.gz"
    record, digest = read(path, reference["source_sha256"])
    data = record["origin"]
    stage = tuple(tuple(law) for law in data["stage"])
    require(data["marker"] == reference["marker"] and len(stage) == reference["stage_length"]
            and tuple(sorted(set().union(*stage))) == tuple(range(reference["width"])),
            "Origin and registered stage differ")
    return stage, data["marker"], digest


def term(names, vals):
    return tuple((n + 1) if bit else (-n - 1) for n, bit in zip(names, vals, strict=True))


def clauses(roster):
    return [term(law, (bit,) * 3) for law in roster for bit in (0, 1)]


def actual_held(laws):
    return tuple(sorted({(x, y) for law in laws for x, y in combinations(law, 2)}))


@contextmanager
def solver(roster, extra=()):
    with Minisat22(bootstrap_with=[*clauses(roster), *extra]) as board:
        yield board


def witnessed(board, assumptions):
    if not board.solve(assumptions=assumptions):
        return None
    return sum(1 << (v - 1) for v in board.get_model() if v > 0)


def value(state, n):
    return (state >> n) & 1


def word(state, names):
    return tuple(value(state, n) for n in names)


def table(board, axes):
    # Read both signs independently to avoid relying on the production table builder.
    return {w for w in WORDS if board.solve(assumptions=term(axes, w))}


def common_mixed(board, keep, p, r):
    """Use only literal old assignments, without introducing mixed-pair indicators."""
    return any(board.solve(assumptions=keep + term(p, (a, 1-a)) + term(r, (b, 1-b)))
               for a, b in product((0, 1), repeat=2))


def closed_offers(held, old_width, existing):
    first, second = old_width, old_width + 1
    all_thirds = tuple(range(second + 1))
    offers = {}
    for pair in held:
        possible = all_thirds if pair[-1] >= first else (first, second)
        for third in possible:
            if third in pair:
                continue
            law = tuple(sorted((*pair, third)))
            if law not in existing:
                offers.setdefault(law, []).append({"payer": pair, "third": third})
    return offers


def no_state_after(board, assumptions, law, chosen):
    """Check the literal NAE close using its two possible opposite-operand witnesses."""
    return all(not board.solve(assumptions=assumptions + term((operand,), (1 - chosen,))) for operand in law)


def canonical_missing(f, g):
    # The displayed state and both polarities of the supplied loss are checked in the after-table.
    invert = lambda w: tuple(1 - v for v in w)
    return {f, g, invert(f), invert(g)}


def audit_frontier(stage, mark, *, cap=None, extra=()):
    old = actual_held(stage)
    width = max(map(max, stage)) + 1
    new = width, width + 1
    old_syntax = set(stage)
    first_menu = old if cap is None else old[:cap]
    stats, survivors, two_pairs, support = Counter(), [], [], []
    for slots in combinations(range(4), 2):
        kept = tuple(mark["axes"][i] for i in slots)
        pattern = tuple(int(mark["words"][0][i]) for i in slots)
        fixed = term(kept, pattern)
        axes = (*kept, *new)
        intersections = {}
        with solver(stage, extra) as old_board:
            for p in first_menu:
                for r in old:
                    key = tuple(sorted((p, r)))
                    if key not in intersections:
                        intersections[key] = common_mixed(old_board, fixed, p, r)
        for p in first_menu:
            intro = tuple(sorted((*p, new[0])))
            second_payers = (*old, (p[0], new[0]), (p[1], new[0]))
            for r in second_payers:
                stats["ordered_introduction_pairs_times_retained_set"] += 1
                mixed = intersections[tuple(sorted((p, r)))] if r[-1] < width else intersections[p, p]
                admissible_diagonals = tuple(bit for bit in (0, 1)
                                             if not mixed or (r[-1] == width and bit == 0))
                stats["common_old_state_eliminates_masks"] += 2 - len(admissible_diagonals)
                if not admissible_diagonals:
                    continue
                follow = tuple(sorted((*r, new[1])))
                pre = stage + (intro, follow)
                with solver(pre, extra) as board:
                    before = table(board, axes)
                    if len(before) != 16:
                        stats["already_restricted_prefix_retained_settings"] += 1
                        continue
                    payers = tuple(sorted(set(old) | set(combinations(intro, 2)) | set(combinations(follow, 2))))
                    roster = closed_offers(payers, width, old_syntax | {intro, follow})
                    for bit in admissible_diagonals:
                        stats["target_masks_examined_after_filter"] += 1
                        f, g = (*pattern, 0, bit), (*pattern, 1, 1 - bit)
                        units = term(axes, f), term(axes, g)
                        x, y = (witnessed(board, u) for u in units)
                        require(x is not None and y is not None, "An open target lost a witness before the close")
                        for law, spellings in roster.items():
                            observed = word(x, law), word(y, law)
                            if len(set(observed[0])) != 1 or len(set(observed[1])) != 1:
                                continue
                            if not (no_state_after(board, units[0], law, observed[0][0])
                                    and no_state_after(board, units[1], law, observed[1][0])):
                                continue
                            stats["closing_triples_before_full_table"] += 1
                            with solver(pre + (law,), extra) as post:
                                after = table(post, axes)
                            absent = sorted(before - after)
                            reply = {"intro": intro, "second": follow, "first_payer": p, "second_payer": r, "axes": axes,
                                     "retained_positions": slots, "retained_sign": pattern, "old_state_mixed": mixed,
                                     "diagonal": "opposite" if bit else "equal", "closing": law, "spellers": spellings,
                                     "initial_target_states": (hex(x), hex(y)), "after_mask": sorted(after),
                                     "absent": absent, "exact_16_to_12": len(after) == 12 and set(absent) == canonical_missing(f, g)}
                            survivors.append(reply)
                            if reply["exact_16_to_12"]:
                                two_pairs.append(reply)
    return {"counts": stats, "raw": survivors, "exact_16_to_12": two_pairs}


def gate(stage, extra=()):
    names = tuple(sorted(set().union(*stage))) if not extra else tuple(range(max(map(max, stage)) + 1))
    written = set(stage)
    with solver(stage, extra) as board:
        for ns in combinations(names, 3):
            for bits in TRIPLES:
                expected = ns not in written or len(set(bits)) > 1
                if board.solve(assumptions=term(ns, bits)) != expected:
                    return {"passes": False, "triple": ns, "word": bits, "should_be_allowed": expected}
    return {"passes": True}


def annotate_raw(stage, report):
    cache = {}
    for row in report["raw"]:
        trace = []
        for i, addition in enumerate((row["intro"], row["second"], row["closing"]), 1):
            trace.append(addition)
            key = tuple(trace)
            if key not in cache:
                cache[key] = gate(stage + key)
            if not cache[key]["passes"]:
                row["first_native_refusal"] = {"step": i, **cache[key]}
                break
        else:
            row["all_native_gates_pass"] = True
    return dict(Counter("all_pass" if row.get("all_native_gates_pass") else f"step_{row['first_native_refusal']['step']}"
                        for row in report["raw"]))


def run(pilot):
    candidate_file = PILOT if pilot else RESULTS
    reference, digest = read(candidate_file)
    rows = {}
    for group, saved in reference.items():
        start = perf_counter()
        stage, mark, source_digest = origin(group, saved)
        report = audit_frontier(stage, mark, cap=saved["first_payers_completed"] if pilot else None)
        compared = ("ordered_introduction_pairs_times_retained_set", "common_old_state_eliminates_masks",
                    "already_restricted_prefix_retained_settings", "target_masks_examined_after_filter",
                    "closing_triples_before_full_table")
        require(all(report["counts"][k] == saved["counts"].get(k, 0) for k in compared),
                f"Group {group} failed independent counts: {report['counts']}")
        require(not report["exact_16_to_12"] and not saved["physical_cases"], "Unexpected exact different-kind candidate")
        if not pilot:
            report["raw_chronological_gate_first_failure_counts"] = annotate_raw(stage, report)
        report.update(source_sha256=source_digest, wall_seconds=perf_counter()-start,
                      distinct_physical_paths_with_raw_survivors=len({(x["intro"], x["second"], x["closing"])
                                                                     for x in report["raw"]}))
        rows[group] = report
        print(group, report["counts"], round(report["wall_seconds"], 3), flush=True)
    return {"method": "Independent Minisat22 literal pair pins and chronological paid-spelling enumeration",
            "source_receipt": str(candidate_file.relative_to(ROOT)), "source_receipt_sha256": digest,
            "new_physical_draws": 0, "groups": rows}


def encoded_names(names, letter_index):
    return tuple(letter_index[c] for c in names)


def calibration():
    """Feed the same external old relation to both detectors and verify literal cuts."""
    advisory, digest = read(BOUNDARIES)
    bare = advisory["two_slot_abstract_boundary"]
    old_names = "rszwmcyuvp"
    letters = {name: i for i, name in enumerate(old_names + "hk")}
    base = tuple(tuple(sorted(encoded_names(s, letters))) for s in bare["prefixes"][0]["roster"])
    three = tuple((tuple(sorted(encoded_names(law, letters))), tuple(sorted(encoded_names(pair, letters))))
                  for law, pair in bare["scheduled_written_relations_and_payers"])
    mark_law = three[0][0]
    stage = base + (mark_law,)
    old_axes = encoded_names("rszw", letters)
    target = encoded_names("rshk", letters)
    h, k = encoded_names("hk", letters)
    extra = [tuple(-p for p in term(encoded_names("rscy" + out, letters), (r, r, c, c, r)))
             for r, c, out in product((0, 1), (0, 1), "zw")]
    with solver(stage, extra) as board:
        initial = table(board, old_axes)
    missing = sorted(set(WORDS) - initial)
    mark = {"axes": old_axes, "words": tuple("".join(map(str, w)) for w in missing)}
    require(len(initial) == 14, "Advisor's supplied earlier relation is not a 14-word source")
    paid = []
    grown = base
    for law, pair in three:
        require(pair in actual_held(grown), "An advisor fixture write lost its declared payer")
        grown += (law,)
        paid.append({"law": law, "payer": pair, "gate": gate(grown, extra)})
    require(all(x["gate"]["passes"] for x in paid), "The conditional counterexample failed a physical whole-stage gate")
    with solver(grown[:-1], extra) as board:
        before = table(board, target)
    with solver(grown, extra) as board:
        after = table(board, target)
    lost = before - after
    require(before == set(WORDS) and lost == {(0,0,0,0),(0,0,1,1),(1,1,0,0),(1,1,1,1)},
            "The supplied relation did not reproduce its exact 16->12")
    roles = {"omit_D": (0,), "bare_R": (len(base),), "omit_J": (), "omit_M": ()}
    cuts = {}
    for name in ("omit_D", "bare_R"):
        edited = tuple(law for i, law in enumerate(grown) if i not in roles[name])
        with solver(edited, extra) as board:
            restored = lost & table(board, target)
            for w in missing:
                board.add_clause(tuple(-x for x in term(old_axes, w)))
            remains = lost & table(board, target)
        require(restored == lost and not remains, "A specified counterexample cut fails sole-source mediation")
        cuts[name] = {"restored": sorted(restored), "after_reimposing_source": sorted(remains)}

    verify = audit_frontier(stage, mark, extra=extra)
    chosen = tuple(row[0] for row in three[1:])
    exact = [row for row in verify["exact_16_to_12"] if (row["intro"], row["second"], row["closing"]) == chosen
             and row["axes"] == target]
    require(len(exact) == 1 and exact[0]["old_state_mixed"] and exact[0]["diagonal"] == "equal",
            "Independent detector pruned the mixed-first, second-on-h equal-diagonal control")
    require(exact[0]["spellers"] == [{"payer": (h, k), "third": letters["y"]}], "Unexpected final payer in advisor fixture")

    # Apply the exact frozen candidate generator to the same fixed extra clauses.
    # These clauses specify the advisor's externally supplied old relation, not a native growth witness.
    spec = spec_from_file_location("audited_d_detector", PRODUCER)
    producer = module_from_spec(spec)
    spec.loader.exec_module(producer)
    producer.cnf = lambda laws: clauses(laws) + extra
    producer.native_gate = lambda laws: gate(laws, extra)
    recorded = producer.primary({"stage": stage, "marker": mark, "cuts": roles}, 0, None)
    recovered = [row for row in recorded["physical_cases"] if tuple(row["introductions"]) + (row["closing"],) == chosen
                 and row["axes"] == target]
    require(len(recovered) == 1 and set(recovered[0]["lost"]) == lost
            and all(len(recovered[0]["upstream"][role]["returns"]) == 4
                    and not recovered[0]["upstream"][role]["returns_with_old_reading_reimposed"] for role in cuts),
            "Production detector missed the advisor's supplied positive")
    require(not recovered[0]["full_controls_needed"], "An abstract old relation has no verified introducing ancestor")

    native = advisory["native_endpoint_with_inherited_holes"]
    n = {name: i for i, name in enumerate("abcdx")}
    rosters = [tuple(tuple(sorted(encoded_names(law, n))) for law in row["written"]) for row in native["prefixes"]]
    require(all(gate(stage)["passes"] for stage in rosters), "Cumulative native fixture violates whole-stage legality")
    with solver(rosters[-2]) as a, solver(rosters[-1]) as b:
        a_count, b_count = len(table(a, (0,1,2,3))), len(table(b, (0,1,2,3)))
    require((a_count, b_count) == (14,12), "The prior-hole detector misclassifies the native example")
    return {"advisor_source": str(BOUNDARIES.relative_to(ROOT)), "advisor_sha256": digest,
            "synthetic_old_relation_requires_external_clauses": len(extra), "source_missing": missing,
            "target_before": sorted(before), "target_after": sorted(after), "chronological_paid_gates": paid,
            "old_mixed_and_equal_diagonal_detected": True, "confirmed_cut_signs": cuts,
            "independent_target_positive": exact[0], "production_target_positive": recovered[0],
            "native_prior_hole_fixture_allowed_counts": [a_count, b_count],
            "producer_code_sha256": sha256(PRODUCER.read_bytes()).hexdigest(), "new_physical_draws": 0}


if __name__ == "__main__":
    app = ArgumentParser(description=__doc__)
    app.add_argument("action", choices=("pilot", "registered", "fixture"))
    app.add_argument("--output", type=Path)
    args = app.parse_args()
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (min(v for v in (soft, hard, 3 * 1024**3) if v >= 0), hard))
    t = perf_counter()
    result = calibration() if args.action == "fixture" else run(args.action == "pilot")
    result.update(total_seconds=perf_counter() - t, peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    text = json.dumps(result, separators=(",", ":"), allow_nan=False)
    if args.output:
        with args.output.open("x") as file:
            file.write(text + "\n")
    print(text, flush=True)
