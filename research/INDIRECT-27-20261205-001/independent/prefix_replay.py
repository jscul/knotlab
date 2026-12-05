"""Replay the issued birth-26 prefix without looking past its stopping rank."""

import argparse
from hashlib import sha256
from itertools import product
import json
from subprocess import run
import sys
from time import perf_counter

from physical import (B, H, HERE, J, ORIGINAL_MASK, PREVIOUS, ROOT, ExactGate, Project,
                      archive, build_menu, direct_case, reconstruct_cohort, require)
from private_control import IndependentControls, isolated_fixture

sys.path.insert(0, str(PREVIOUS))
from readings import canonical
from replay import digest, git_bytes, read_at
sys.path.pop(0)

SCOPE = "INDIRECT-27-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_next_birth"
RESULT = f"artifacts/{FAMILY}/result.json"
FREEZE = "b60503278d36329b51db537a27f8b577aea90136"


def inputs(freeze, implementation, science):
    require(freeze == FREEZE, "The expected design seal changed")
    for before, after in ((freeze, implementation), (implementation, science)):
        run(["git", "merge-base", "--is-ancestor", before, after], cwd=ROOT, check=True)
    contract = read_at(freeze, f"experiments/{FAMILY}/contract.json")
    observed = {}
    for p, expected in contract["input_sha256"].items():
        encoded = git_bytes(freeze if p == f"research/{SCOPE}/preregistration.md" else contract["input_revision"], p)
        observed[p] = sha256(encoded).hexdigest()
        require(observed[p] == expected, f"A frozen input changed at {p}")
    return observed


def planted():
    result = {}
    for x in (0, 1):
        raw = list(product((0, 1), repeat=2))
        pre = [p for p in raw if p != (x, x)]
        for mode in ("force_partner_to_5", "physical_5_is_also_a_partner"):
            allowed_30 = ({x} if mode == "force_partner_to_5" else {0, 1})
            actual = [p for p in pre if p[1] in allowed_30]
            cut = [p for p in raw if p[1] in allowed_30]
            if mode == "force_partner_to_5":
                require(actual == [(1 - x, x)] and set(cut) == {(1 - x, x), (x, x)}, "The planted indirect positive fails")
            else:
                require({p[0] for p in actual} == {0, 1}, "A toy later law on physical 5 wrongly settles 27")
            result[f"{x}_{mode}"] = {"actual": actual, "omit_J": cut}
    return result


def after_stop_table(parent, offer):
    axes = (5, H, *(v for v in offer if v != B))
    if len(set(axes)) != 4:
        return {"eligible_uncharged_four_name_reading": False}
    states = {}
    for name, stage in (("before_both", parent), ("omit_L", parent + (J,)),
                        ("omit_J", parent + (offer,)), ("intact", parent + (J, offer))):
        with Project(stage) as check:
            values = check.table(axes)
        states[name] = {w: hex(s) for w, s in values.items()}
    local = []
    for five in product((0, 1), repeat=5):
        a, b, c, d, shared = five
        if len({a, b, shared}) > 1 and len({c, d, shared}) > 1:
            local.append("".join(map(str, five)))
    with Project(parent + (J, offer)) as check:
        quintet = check.table(axes + (B,), tuple("".join(v) for v in product("01", repeat=5)))
    local_projection = sorted({w[:4] for w in local})
    return {"eligible_uncharged_four_name_reading": True, "axes": axes, "eliminated": B, "before_after_and_single_omissions": states,
            "canonical": canonical(states["intact"]), "local_projection_of_J_and_L": local_projection,
            "intact_equals_local_projection": list(states["intact"]) == local_projection,
            "intact_five_name_words": list(quintet), "literal_J_L_five_name_words": local}


def replay(freeze, implementation, science, cap, result_sha):
    tick = perf_counter()
    require(1 <= cap <= 200, "A rank outside the approved prefix was requested")
    sealed = read_at(science, RESULT, result_sha)
    bound = inputs(freeze, implementation, science)
    base, births, parent, old_cohort = archive()
    cohort = reconstruct_cohort(parent, old_cohort)
    menu = build_menu(base, births)
    require(sum(len(row["intact_aliases"]) for row in menu) == 237, "The 237 paying aliases changed")
    gate = ExactGate(parent + (J,))
    controls = IndependentControls(parent)
    checked = []
    successor = None
    for candidate in menu[:cap]:
        law = candidate["knot"]
        admission = gate.probe(law)
        row = {**candidate, "gate": admission}
        checked.append(row)
        if not admission["passes"]:
            continue
        scored = direct_case(parent, candidate, cohort)
        row["physical"] = scored
        old_pair_inputs = {int(record["starting_input_hex"], 16): record for record in scored["resolved_inputs"]}
        for start, effect in sorted(old_pair_inputs.items()):
            opposite = start ^ ORIGINAL_MASK
            require(opposite in old_pair_inputs and old_pair_inputs[opposite]["lost"] == 1 - effect["lost"],
                    "A physical positive does not reproduce at the exact complemented original")
            if start > opposite:
                continue
            control = controls.check(candidate, (start, opposite))
            row.setdefault("paid", []).append(control)
            if control["passes"]:
                successor = {"rank": candidate["rank"], "knot": law, "starting_inputs": [start, opposite], "paid": control,
                             "selected_actual_states": [effect, old_pair_inputs[opposite]]}
                break
        if successor is not None:
            break
    total = {
        "ranks": len(checked), "lawful_original": sum(r["gate"]["passes"] for r in checked),
        "rejected_original": sum(not r["gate"]["passes"] for r in checked), "signed_original_inputs_per_lawful_rank": len(cohort),
        "total_paid_attempted_input_pairs": sum(len(r.get("paid", ())) for r in checked),
        "total_reached_anchor_orientations": sum(len(case["attempts"]) for row in checked for case in row.get("paid", ())),
    }
    receipt = {"freeze": freeze, "implementation": implementation, "science": science, "registered_inputs_sha256": bound,
               "issued_canonical_sha256": digest(sealed), "registered_prefix_stop": cap, "counts": total,
               "registered_starting_inputs": list(cohort), "actual_menu_sha256": digest(menu), "audited_cases": checked, "winner": successor,
               "historical_gate": gate.baseline, "isolated_paid_layout_calibration": isolated_fixture(), "planted_calibration": planted()}
    if successor is not None:
        receipt["winner_only_static_unconditioned_reading"] = after_stop_table(parent, successor["knot"])
    receipt["runtime_s"] = round(perf_counter() - tick, 3)
    return receipt


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze", required=True)
    cli.add_argument("--implementation", required=True)
    cli.add_argument("--seal", required=True)
    cli.add_argument("--rank", required=True, type=int)
    cli.add_argument("--sha256")
    opt = cli.parse_args()
    found = replay(opt.freeze, opt.implementation, opt.seal, opt.rank, opt.sha256)
    (HERE/"replay.json").write_text(json.dumps(found, separators=(",", ":")) + "\n")
    print(json.dumps({k: found[k] for k in ("counts", "runtime_s")}, indent=2))
