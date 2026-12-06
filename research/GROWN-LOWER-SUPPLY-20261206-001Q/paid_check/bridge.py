"""Replay just one fixed, payable cross-parent knot on the closed supplied copies."""

from argparse import ArgumentParser
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import sys

from pysat.solvers import Minisat22

from calibration import ROOT, REFERENCE, cooccurrence_steps, project, remove, strict_returns


sys.path.insert(0, str(REFERENCE))
import paid


BRIDGE = (11, 21, 47)
OFFER = ((11, 21), 47, False)


def separation(rows, left, right):
    routes = {
        "all_original_names": cooccurrence_steps(rows, left, right),
        "excluding_11_as_an_intermediate": cooccurrence_steps(rows, left, right, (11,)),
        "deleting_every_original_knot_containing_11": cooccurrence_steps(
            tuple(knot for knot in rows if 11 not in knot), left, right
        ),
    }
    return {label: {"names": names, "steps": None if names is None else len(names) - 1}
            for label, names in routes.items()}


def tripartite_possible(rows):
    names = sorted({name for knot in rows for name in knot})
    assignments = {name: tuple(3 * name + mark + 1 for mark in range(3)) for name in names}
    one_type = [list(assignments[name]) for name in names]
    one_type.extend([-a, -b] for name in names for a, b in combinations(assignments[name], 2))
    different = [[-a, -b] for knot in rows for u, v in combinations(knot, 2)
                 for a, b in zip(assignments[u], assignments[v], strict=True)]
    with Minisat22(bootstrap_with=one_type + different) as board:
        return board.solve()


def tripartite_report(origin, tape, maps):
    left, right = maps
    types = {left[name]: name // 9 for name in range(27)}
    mirrored = {right[name]: 2 - name // 9 for name in range(27)}
    assert types[11] == mirrored[11] == 1
    types.update(mirrored)
    assert {types[name] for name in BRIDGE} == {0, 1, 2}
    groups = [sorted(name for name, tag in types.items() if tag == i) for i in range(3)]
    width = max(map(len, groups))
    recode = {name: i * width + j for i, group in enumerate(groups) for j, name in enumerate(group)}
    typed_lower = tuple(tuple(sorted(recode[name] for name in row)) for row in origin)
    verifier_path = ROOT / "research/PAIR-GROW-20261203-001/referee-R1/replay.py"
    spec = spec_from_file_location("q_archived_typed_gate", verifier_path)
    verifier = module_from_spec(spec)
    spec.loader.exec_module(verifier)
    gate = verifier.gate(typed_lower, width)
    assert gate["faithful"]

    # The prior upper was already impossible to type strictly at this birth.
    upper_before = paid.laws(tape[:9])
    upper_after = paid.laws(tape[:10])
    baseline = origin[:-1]
    assert tripartite_possible(origin + upper_before) and tripartite_possible(baseline + upper_before)
    assert not tripartite_possible(origin + upper_after) and not tripartite_possible(baseline + upper_after)
    return {"type_groups_using_physical_names": groups, "compact_group_width": width,
            "bridge_types": [types[name] for name in BRIDGE], "typed_whole_lower_gate": gate,
            "first_untypable_upper_birth_baseline_and_augmented": 10,
            "unaltered_word_growth_gate": "untyped held-pair/faithful ternary",
            "native_pair_grow_provenance": False}


def replay(origin, tape, role, omitted_birth):
    stage = origin
    rows = []
    for birth, offer in enumerate(tape, 1):
        if birth == omitted_birth:
            continue
        try:
            stage, row = paid.advance(stage, offer, birth, role, private=())
        except paid.Refused as failure:
            return None, {"rows": rows, "first_refusal": failure.row}
        rows.append(row)
    return stage, {"rows": rows, "first_refusal": None}


def fork_entry(info):
    arms = {}
    for name, arm in info.get("arms", {}).items():
        chronology = arm["chronology"]
        arms[name] = {key: item for key, item in arm.items() if key != "chronology"} | {
            "chronological_writes": len(chronology),
            "chosen_payers": [row["payer"] for row in chronology],
            "checked_each_private_projection": all(row["native"]["passes"] for row in chronology),
        }
    return {key: item for key, item in info.items() if key not in ("endpoints", "arms")} | {"arms": arms}


def paid_comparisons(doc, inputs, base, tape, axes, lower_cuts, roles, final_stages):
    real, donor, maps = inputs
    signed = real["signed"]
    tables = paid.Tables()
    end = len(tape)
    terminal, earlier, nested = {}, {}, {}
    doc["matched"] = {"final": terminal, "earlier": earlier, "nested": nested}

    for role, full in final_stages.items():
        models = {kind: paid.sample_rows(signed, role, kind == "true") for kind in ("true", "fresh")}
        expected = {"true": full, "fresh": full[:-1]}
        result = paid.compare(full[:-1], tape[-1], end, (), paid.FINAL_ANCHOR, axes, expected, tables, models)
        terminal[role] = fork_entry(result)
        if not result["passes"]:
            return {"comparison": "final", "role": role}

    for role, (lower_cut, upper_cut) in roles.items():
        if role == "intact":
            continue
        expected = {"true": final_stages["intact"], "fresh": final_stages[role]}
        variants = {"true": "intact", "fresh": role}
        models = {kind: paid.sample_rows(signed, target, True) for kind, target in variants.items()}
        if lower_cut is not None:
            prefix = remove(base, lower_cut)
            anchor, offer = paid.lower_candidate(lower_cut, base, donor, maps)
            age = 0
        else:
            age = upper_cut
            side = int(role == "parent_1")
            anchor = tuple(sorted(maps[side][name] for name in donor["matched_top"]["common_anchor"]))
            prefix = base + paid.laws(tape[:age - 1])
            offer = tape[age - 1]
        tail = tuple(enumerate(tape[age:], age + 1))
        result = paid.compare(prefix, offer, age, tail, anchor, axes, expected, tables, models)
        earlier[role] = fork_entry(result)
        if not result["passes"]:
            return {"comparison": "earlier", "role": role}
        close = paid.shifted(tape[-1], result["private"][0])
        for kind, stage in result["endpoints"].items():
            model_roles = variants[kind]
            models = {label: paid.sample_rows(signed, model_roles, label == "true") for label in ("true", "fresh")}
            expected = {"true": stage, "fresh": stage[:-1]}
            outcome = paid.compare(stage[:-1], close, end, (), paid.FINAL_ANCHOR, result["encoded_axes"],
                                   expected, tables, models, earlier_lifts=(result,))
            nested[f"{role}_{kind}"] = fork_entry(outcome)
            if not outcome["passes"]:
                return {"comparison": "nested", "role": role, "kind": kind}

    assert len(earlier) == len(lower_cuts) + 2
    doc["matched_counts"] = {name: len(data) for name, data in doc["matched"].items()}
    doc["matched_table_compares"] = tables.comparisons
    doc["matched_table_hashes"] = tables.unique
    return None


def measure():
    refs, real, donor, base, tape, axes, signs, lower_cuts, _, maps = paid.source_snapshot()
    doc = {"source_hashes": refs, "scope": "one fixed knot on the two supplied copies",
           "new_draws": 0, "bridge": BRIDGE, "payer": OFFER[0], "third": OFFER[1], "lower": {}}
    cuts = {"intact": None} | {f"lower_{i}": i for i in lower_cuts}
    for role, erased in cuts.items():
        origin = base if erased is None else remove(base, erased)
        try:
            _, receipt = paid.advance(origin, OFFER, 0, role, private=())
        except paid.Refused as failure:
            doc["first_failure"] = {"scope": "lower_gate", "role": role, "reason": failure.row}
            return doc
        doc["lower"][role] = receipt
    origin = base + (BRIDGE,)
    hidden = tuple(next(name for name in base[i] if name not in axes) for i in lower_cuts)
    left, right = hidden[:4], hidden[4:]
    doc["cooccurrence"] = {"baseline": separation(base, left, right), "augmented": separation(origin, left, right)}
    assert doc["cooccurrence"]["baseline"]["all_original_names"]["steps"] == 2
    assert doc["cooccurrence"]["baseline"]["excluding_11_as_an_intermediate"]["steps"] is None
    assert doc["cooccurrence"]["augmented"]["excluding_11_as_an_intermediate"]["names"] == [21, 47]
    doc["tripartite_recoding"] = tripartite_report(origin, tape, maps)
    measured = project(origin, axes[:-1])
    doc["retained_original_projection"] = measured
    if measured != {"count": 2048, "missing": []}:
        doc["first_failure"] = {"scope": "original_projection"}
        return doc
    doc["strict_signed_lower_returns"] = strict_returns(origin, axes[:-1], tuple(w[:-1] for w in signs),
                                                      lower_cuts, hidden)
    roles = {"intact": (None, None), "parent_0": (None, 10), "parent_1": (None, 20)}
    roles.update((key, (value, None)) for key, value in cuts.items() if value is not None)
    stages = {}
    doc["literal"] = {}
    for role, (erased, omitted_birth) in roles.items():
        lower = origin if erased is None else remove(origin, erased)
        full, row = replay(lower, tape, role, omitted_birth)
        doc["literal"][role] = row
        if full is None:
            doc["first_failure"] = {"scope": "literal_upper", "role": role, "reason": row["first_refusal"]}
            return doc
        stages[role] = full
        before, after = project(full[:-1], axes), project(full, axes)
        row["before"], row["after"] = before, after
        expected = {"count": 4094, "missing": sorted(signs)} if role == "intact" else {"count": 4096, "missing": []}
        if before != {"count": 4096, "missing": []} or after != expected:
            doc["first_failure"] = {"scope": "literal_projection", "role": role}
            return doc
        row["fixed_signed_original_and_returns"] = {
            kind: paid.sample_rows(real["signed"], role, kind == "true") for kind in ("true", "fresh")
        }
        for sample in row["fixed_signed_original_and_returns"]["true"]:
            assert paid.satisfies(sample["state"], full)
        for sample in row["fixed_signed_original_and_returns"]["fresh"]:
            assert paid.satisfies(sample["state"], full[:-1])
    failure = paid_comparisons(doc, (real, donor, maps), origin, tape, axes, lower_cuts, roles, stages)
    doc["first_failure"] = failure
    doc["passes"] = failure is None
    return doc


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    receipt = measure()
    args.output.write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    output_keys = ("passes", "first_failure", "retained_original_projection", "matched_counts", "matched_table_compares")
    print(json.dumps({key: receipt[key] for key in output_keys if key in receipt}))
