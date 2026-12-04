"""First later use in the two archived lower-dependent histories at b=0.6."""

import argparse
from collections import Counter
import gzip
from itertools import combinations
import json
from time import perf_counter

from pysat.solvers import Solver

from growth import faithful
from job import ARTIFACTS, unpack
import off_catalogue as off
from starts import starts


CASES = ("h1097", "h1227")
OUT = ARTIFACTS / "alternate_weight"


def save(name, data):
    OUT.mkdir(exist_ok=True)
    dest = OUT / (name + ".json")
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n")
    tmp.replace(dest)


def case_data(case):
    row = json.loads((ARTIFACTS / "candidates" / (case + ".json")).read_text())
    if row["old_probability"] != .6 or row["weighting"] != "pair":
        raise ValueError("unexpected weighting")
    detail, = [d for d in row["determination"]["determined"] if d["uses_with_lower_dependent_determination"]]
    first = detail["later_uses"][0]
    assert first == detail["uses_with_lower_dependent_determination"][0]
    start = starts()[row["start"]]
    births = [tuple(k) for k in unpack(row["births_zlib"], row["births_sha256"])]
    return row, start, births, detail, first


def preselect():
    """Freeze both directions for both first uses before reading any deletion."""
    result = {}
    for case in CASES:
        row, start, births, detail, first = case_data(case)
        before = start + births[:first - 1]
        event = {"start": row["start"], "cadence": row["cadence"], "births_sha256": row["births_sha256"],
                 "output": detail["output"], "first_seen": detail["first_seen"],
                 "determined_at": detail["determined_at"], "birth": first, "joining": births[first - 1],
                 "supports": {}}
        for order in ("ascending", "descending"):
            support, cert = off.choose_support(before, detail["output"], order == "descending")
            table = off.support_table(before, detail["output"], support)
            event["supports"][order] = {"names": support, "minimality_witness_pairs": cert, "table": table}
        result[case] = event
    save("supports", {"rule": off.RULE, "cases": result})


def panels():
    selected = json.loads((OUT / "supports.json").read_text())["cases"]
    result = {}
    for case in CASES:
        row, start, births, detail, first = case_data(case)
        event = selected[case]
        assert row["births_sha256"] == event["births_sha256"]
        by_order = {}
        for order, reading in event["supports"].items():
            by_order[order] = off.deletion_panel(start, births[:first - 1], births[first - 1],
                                                  detail["output"], reading["names"], reading["table"])
        result[case] = {"birth": first, "starting_deletions": len(start), "by_order": by_order}
    save("panels", {"cases": result})


def prefix_verdicts(base, extras):
    """Prove every intermediate prefix faithful from a faithful endpoint."""
    end = base + extras
    if not faithful(end):
        return {"end_gate": False, "prefixes_tested": 0}
    n = max(max(k) for k in end) + 1
    literals = tuple(range(1, n + 1))
    bad = []
    with Solver(name="m22", bootstrap_with=off.clauses(base, literals)) as solver:
        first = {x: 0 for knot in base for x in knot}
        for step, law in enumerate(extras, 1):
            for x in law:
                first.setdefault(x, step)
            if max(first[x] for x in law) < step:
                # At this last prefix before the law is listed, if the law
                # can still be all zero, every earlier prefix permits it too.
                if not solver.solve(assumptions=[-literals[x] for x in law]):
                    bad.append(step - 1)
            for clause in off.clauses([law], literals):
                solver.add_clause(clause)
    return {"end_gate": True, "prefixes_certified": len(extras) if not bad else None,
            "unlaid_just_before_birth_at": bad}


def join_pairs(knots, joining):
    held = {pair for t in knots for pair in combinations(sorted(t), 2)}
    return sorted(held.intersection(combinations(sorted(joining), 2)))


def check_control(case, order):
    selected = json.loads((OUT / "supports.json").read_text())["cases"][case]["supports"][order]
    original = json.loads((OUT / "panels.json").read_text())["cases"][case]["by_order"][order]
    start_time = perf_counter()
    row, start, births, detail, first = case_data(case)
    kept = births[:first - 1]
    join = births[first - 1]
    output = detail["output"]
    support, table = selected["names"], selected["table"]
    assert table["exhaustive"]
    if not original["needed_start"] or original["before"] != off.WORDS or original["after"] != off.NAE:
        raise ValueError("matched comparator needs a positive actual panel")
    pre = start + kept
    # This is the original exact-domain control with the earliest original
    # sponsoring law retained if replacing the holder removes all offer pairs.
    core = off.private_part(pre, support, output, table, preserve_domain=True, reverse=True)
    fresh = 1 + max(max(k) for k in [*pre, join])
    hidden = sorted({x for i in core for x in pre[i]} - set(support) - {output})
    rename = {x: fresh + j for j, x in enumerate(hidden)}
    private = [tuple(sorted(rename.get(x, x) for x in pre[i])) for i in core]
    retained = [k for k in kept if output not in k]
    sponsor = None
    if not join_pairs(start + retained, join):
        sponsor = next(k for k in pre if len(set(k).intersection(join)) >= 2)
        retained.append(sponsor)
    before_private = start + retained
    private_new = [k for k in private if k not in before_private]
    added = retained + private_new
    before = start + added
    if len(set(before)) != len(before) or join in before:
        raise ValueError("a law is held twice in the comparator")
    gates = {"before": faithful(before), "after": faithful(before + [join])}
    actual_names = sorted({x for k in pre + [join] for x in k})
    changed = off.deletion_panel(start, added, join, output, support, table, reference=pre)
    matched = off.witness_extensions(start, added, join, [], output, actual_names, support,
                                     original["deletion_witnesses"])
    boundary = off.boundary_graph(private, output, support)
    context = off.boundary_graph(before, output, support)
    expected = {w: [v] for w, v in table["words"].items()}
    assert boundary == expected
    observed_prefix = prefix_verdicts(start, births[:first])
    pairs = join_pairs(before, join)
    raw_support = join_pairs(pre, join)
    verified = (all(gates.values()) and bool(raw_support) and bool(pairs) and
                original["before"] == changed["before"] == off.WORDS and
                original["after"] == changed["after"] == off.NAE and not changed["needed_start"] and
                context == expected and all(v["support_and_other_ports_without_join"] and
                                             not v["support_and_other_ports_with_join"] for v in matched.values())
                and observed_prefix["prefixes_certified"] == first)
    record = {"case": case, "order": order, "first_use": first, "output": output, "joining": join,
              "start": row["start"], "cadence": row["cadence"], "births_sha256": row["births_sha256"],
              "support": support, "realized_support_words": len(expected), "total_support_words": 2**len(support),
              "all_boundary_words_preserved_in_context": context == expected,
              "original_necessary": original["needed_start"], "comparator_necessary": changed["needed_start"],
              "comparator_panel": changed, "actual_witness_preservation": matched,
              "source_private_indices": core, "renaming": rename, "private_laws": private,
              "privately_repeated_pairs": [[*p, count] for p, count in _pair_counts(private, set(rename.values())).items()
                                           if count >= 2],
              "verbatim_lower_knots_in_private": [k for k in private if k in start],
              "original_pair_support": raw_support, "comparator_pair_support": pairs, "retained_sponsor": sponsor,
              "comparator_gates": gates, "original_prefixes": observed_prefix,
              "comparator_written_prefixes": prefix_verdicts(start, added + [join]) if all(gates.values()) else None,
              "meets_comparison": verified and not any(k in start for k in private),
              "seconds": round(perf_counter() - start_time, 4)}
    save(f"{case}_{order}", record)
    return record


def _pair_counts(laws, hidden):
    return Counter(p for k in laws for p in combinations(k, 2) if set(p) <= hidden)


def audit_and_index():
    """Read the same words from an explicit partial-function table in MinisatGH."""
    import off_witness_check as independent
    from referee import _knotlab, _proposal_scan
    chosen = json.loads((OUT / "supports.json").read_text())["cases"]
    panels = json.loads((OUT / "panels.json").read_text())["cases"]
    with gzip.open(ARTIFACTS / "histories.jsonl.gz", "rt") as archive:
        records = {r["case"]: r["result"] for line in archive if (r := json.loads(line))["case"] in CASES}
    result = {}
    for case in CASES:
        row, start, births, detail, first = case_data(case)
        assert records[case] == row
        _, failures, _ = _proposal_scan(start, births[:first], "pair")
        assert not failures
        output = detail["output"]
        base, kept, join = tuple(start), tuple(births[:first - 1]), births[first - 1]
        event = {"start": row["start"], "cadence": row["cadence"], "output": output, "first_use": first,
                 "join": join, "born": detail["first_seen"], "determined_by_all_start": detail["determined_at"],
                 "saved_candidates_match_main_archive": True, "actual_pair_proposal_failures": failures,
                 "actual_gate_prefixes": prefix_verdicts(start, births[:first]), "by_order": {}}
        for order, choice in chosen[case]["supports"].items():
            observed = panels[case]["by_order"][order]
            support, table, intact = independent.verify_support(base, kept, output, choice)
            canonical = independent.panel(base, kept, join, output, support, table, intact)
            independent.compare_panel(canonical, observed)
            rowpart = {"support": support, "actual_necessary": canonical["needed_start"],
                       "single_start_deletions": canonical["deletions_checked"],
                       "input_words": len(table), "possible_input_words": 2 ** len(support),
                       "first_determined_by_support": independent.first_determined(base, kept, support, output),
                       "other_join_names_in_reading_support": sorted(set(join).intersection(support)),
                       "before": canonical["before"], "after": canonical["after"],
                       "recorded_deletion_words": independent.recorded_agreements(base, kept, join, output, support,
                                                                                     table, observed)}
            file = OUT / f"{case}_{order}.json"
            if file.exists():
                control = json.loads(file.read_text())
                sponsor = control["retained_sponsor"]
                retained = tuple(k for k in kept if output not in k)
                if sponsor:
                    retained += (tuple(sponsor),)
                private = tuple(tuple(k) for k in control["private_laws"])
                extra = tuple(k for k in private if k not in set(base + retained))
                added = retained + extra
                control_panel = independent.panel(base, added, join, output, support, table, intact)
                independent.compare_panel(control_panel, control["comparator_panel"])
                lost = independent.pair_reachability(base, added + (join,))
                witnesses = control["actual_witness_preservation"]
                occupied = {v for k in base + kept + (join,) for v in k}
                for key, original in observed["deletion_witnesses"].items():
                    i = int(key)
                    raw = int(original["current_hex"], 16)
                    reduced = base[:i] + base[i + 1:] + added
                    checks = witnesses[key]
                    for fixed, labels in ((occupied - {output}, ("matched_without_join", "matched_with_join")),
                                          ((set(support) | set(join)) - {output},
                                           ("support_and_other_ports_without_join", "support_and_other_ports_with_join"))):
                        pins = [v + 1 if raw & (1 << v) else -v - 1 for v in sorted(fixed)] + [-output - 1]
                        with independent.MinisatGH(bootstrap_with=list(independent.laws_as_clauses(reduced))) as solver:
                            assert solver.solve(assumptions=pins) == checks[labels[0]]
                            for clause in independent.laws_as_clauses((join,)):
                                solver.add_clause(clause)
                            assert solver.solve(assumptions=pins) == checks[labels[1]]
                    if checks["matched_without_join"]:
                        extended = int(checks["extension_hex"], 16)
                        assert all(not ((extended ^ raw) & (1 << v)) for v in occupied - {output})
                        assert independent.valid_state(extended, reduced) and not independent.valid_state(extended, (join,))
                rowpart["private"] = {
                    "matched": control["meets_comparison"], "source_file": file.name,
                    "before": control_panel["before"], "after": control_panel["after"],
                    "single_start_deletions": len(base), "necessary": control_panel["needed_start"],
                    "gates_before_after": control["comparator_gates"],
                    "all_written_gate_prefixes": control["comparator_written_prefixes"],
                    "join_offered_by_pairs": control["comparator_pair_support"],
                    "unreachable_control_laws_by_pair_within_roster": len(lost),
                    "unreachable_after_granting_retained_births": len(independent.pair_reachability(base + retained, extra + (join,))),
                    "control_support_words_realized_before_join":
                        sum(w["support_and_other_ports_without_join"] for w in witnesses.values()),
                    "control_support_words_realized_after_join":
                        sum(w["support_and_other_ports_with_join"] for w in witnesses.values()),
                    "control_extensions_matching_all_other_names_before_join":
                        sum(w["matched_without_join"] for w in witnesses.values()),
                    "deleted_witness_agreements_replayed_independently": len(witnesses),
                    "private_laws": len(private), "duplicated_archived_lower_laws": control["verbatim_lower_knots_in_private"],
                    "canonical_knot": _knotlab(tuple(canonical["after"])),
                }
            event["by_order"][order] = rowpart
        result[case] = event
    save("summary", {"weighting": "W_pair", "old_probability": .6,
                     "support_rule": off.RULE, "cases": result,
                     "stop": "first actual-use comparator preserving the deleted state's support word and other ports"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("supports", "panels", "control", "verify"))
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--order", choices=("ascending", "descending"))
    args = parser.parse_args()
    if args.mode == "supports":
        preselect()
    elif args.mode == "panels":
        panels()
    elif args.mode == "verify":
        audit_and_index()
    else:
        r = check_control(args.case, args.order)
        print(r["case"], r["order"], r["meets_comparison"], r["original_necessary"], r["comparator_necessary"],
              r["comparator_gates"], r["seconds"])
