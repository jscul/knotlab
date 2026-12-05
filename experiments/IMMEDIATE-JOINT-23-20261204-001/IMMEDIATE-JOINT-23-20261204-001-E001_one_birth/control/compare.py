"""Paid private comparison for one counterfactual offer at the sealed prefix after birth 23."""
import argparse
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "control"
PREVIOUS = (ROOT / "experiments/REUSE-JOINT-23-20261204-001"
            / "REUSE-JOINT-23-20261204-001-E001_later_free_use/control")


def import_file(name, path):
    spec = spec_from_file_location(name, path)
    mod = module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# The archived reader imports its own gate module by a short name. Isolate that
# import so an enclosing driver can use another module with the same name.
gates = import_file("b354_archived_gate_replay", PREVIOUS / "replay_gates.py")
previous_binding = sys.modules.get("replay_gates")
try:
    sys.modules["replay_gates"] = gates
    archived = import_file("b354_archived_paid_comparison", PREVIOUS / "compare.py")
finally:
    if previous_binding is None:
        del sys.modules["replay_gates"]
    else:
        sys.modules["replay_gates"] = previous_binding


def actual_aliases(stage, knot):
    """Find every pairing channel, including its distinct donor knots, in the supplied stage."""
    knot = tuple(knot)
    stage = tuple(map(tuple, stage))
    names = gates.members(stage)
    if len(set(knot)) != 3 or tuple(sorted(knot)) != knot or knot in stage:
        raise ValueError("An offered knot must be a new, sorted triple of distinct names")
    new = set(knot) - names
    if new and new != {max(names) + 1}:
        return []
    result = []
    for pair in combinations(knot, 2):
        third, = set(knot) - set(pair)
        donors = tuple(law for law in stage if set(pair) <= set(law))
        if donors and (not new or new == {third}):
            result.append({"held_pair": pair, "third": third, "donor_knots": donors})
    return result


def check_reported_aliases(aliases, supplied):
    if supplied is None:
        return
    seen = []
    for row in supplied:
        pair = tuple(row["held_pair"]) if isinstance(row, dict) else tuple(row)
        if isinstance(row, dict) and "third" in row:
            expected = next((a for a in aliases if a["held_pair"] == pair), None)
            if expected is None or expected["third"] != row["third"]:
                raise ValueError("The claimed third is not issued by that payer")
        seen.append(pair)
    if sorted(seen) != [a["held_pair"] for a in aliases]:
        raise ValueError("The supplied paying pairs differ from the complete actual roster")


def decide(aliases, chronological_pass_by_alias, endpoint_pass=None):
    """All native channels at this candidate precede the single static endpoint comparison."""
    if len(aliases) != len(chronological_pass_by_alias) or not aliases:
        raise ValueError("One chronological verdict is required for each actual paying pair")
    if list(aliases) != sorted(aliases, key=lambda a: a["held_pair"]):
        raise ValueError("Payers must be in increasing numeric order")
    first = next((i for i, passes in enumerate(chronological_pass_by_alias) if passes is True), None)
    if any((v is not None if first is not None and i > first else type(v) is not bool)
           for i, v in enumerate(chronological_pass_by_alias)):
        raise ValueError("The registered order tests exactly through the first qualifying payer")
    placement = None
    if first is not None:
        if endpoint_pass is not None:
            raise ValueError("The endpoint placement is reached only after every chronological alias fails")
        placement = "chronological"
    elif endpoint_pass is True:
        first, placement = 0, "fixed_endpoint"
    result = []
    for alias, native_ok in zip(aliases, chronological_pass_by_alias, strict=True):
        result.append({"held_pair": list(alias["held_pair"]), "third": alias["third"],
                       "chronological_qualified": native_ok, "endpoint_qualified": endpoint_pass})
    return {"qualified": first is not None, "qualified_placement": placement,
            "selected_paying_pair": list(aliases[first]["held_pair"]) if first is not None else None,
            "aliases": result}


def observable_conditions(case, actual):
    target, *others = case.observable
    if target not in (27, 28, 29) or (others and others[0] in (27, 28, 29) and target > others[0]):
        return False
    for before, after, lost in zip(actual["intact"]["pre"]["bins"], actual["intact"]["post"]["bins"],
                                   case.lost, strict=True):
        prior, post = before["observable"], after["observable"]
        if not archived.loss_outcome(prior, post, lost)["new_loss"]:
            return False
        if others:
            if any({w[j] for w in words} != {"0","1"} for words in (prior,post) for j in (0,1)):
                return False
    return True


def semantics(ctx, case, layout, actual, witnesses):
    priv = archived.private_tables(case, ctx, layout)
    proofs = archived.check_semantics(case, layout, {**actual, **priv})
    exact_states = archived.check_issued_states(case, ctx, layout, witnesses)
    source = archived.source_extension(case, layout)
    reasons = []
    if not proofs["actual_registered_loss_and_two_restorations"]:
        reasons.append("the identical new loss does not return exclusively through 5=24=t under both actual cuts")
    if not proofs["private_reproduces_new_loss"]:
        reasons.append("the signed private switches do not reproduce the same new loss and both restitutions")
    if not all(row["matches"] for row in exact_states):
        reasons.append("a restored raw and reference state fails its literal private before/after comparison")
    return {"passes": not reasons, "failure_reasons": reasons, "private_q": layout.q, "private_h": layout.h,
            "paid_knots": layout.paid, "private_tables": priv, "checks": proofs, "full_states": exact_states,
            "universal_signed_extension": source}


def chronology(ctx, case, aliases, actual, witnessed):
    layout = archived.chronological(ctx)
    read = semantics(ctx, case, layout, actual, witnessed)
    coverage = []
    knot = case.births[-1]
    stopped = False
    for alias in aliases:
        if stopped:
            coverage.append({"held_pair": alias["held_pair"], "third": alias["third"],
                             "actual_donor_knots": alias["donor_knots"], "passes": None,
                             "reason_untested": "an earlier payer passed every criterion"})
            continue
        offer = {"birth": 24, "knot": knot, "held_pair": alias["held_pair"], "third": alias["third"],
                 "verdict": "accepted"}
        # Direct replay has no persistent file cache. Its in-memory SAT cache
        # keys by the entire starting stage AND the exact added law. Funding for
        # the offered pair is always rechecked independently in each cut.
        replay = {label: gates.check_gates(ctx, [offer], cut) for label, (cut, _) in layout.cut_worlds().items()}
        reasons = list(read["failure_reasons"])
        for label, g in replay.items():
            if not g["passes"]:
                kind = "held pair or fresh-third funding" if g["first_unfunded_offer"] else "whole-stage faithfulness"
                reasons.append(f"{label}: {kind}")
        stopped = not reasons
        coverage.append({"held_pair": alias["held_pair"], "third": alias["third"],
                         "actual_donor_knots": alias["donor_knots"], "passes": not reasons,
                         "failure_reasons": reasons, "gates_by_lower_context": replay})
    return {"placement": "chronological", "common_semantics": read, "aliases": coverage}


def endpoint(ctx, case, actual, witnessed):
    layout = archived.at_endpoint(ctx, case.births)
    read = semantics(ctx, case, layout, actual, witnessed)
    recs = {world: gates.check_endpoint_placement(ctx, case.births, cut, omit23=omit)
            for world, (cut, omit) in layout.cut_worlds().items()}
    reasons = list(read["failure_reasons"])
    for world, verdict in recs.items():
        if not verdict["passes"]:
            reasons.append(f"{world}: {verdict['first_failure']['phase']}")
    return {"placement": "fixed_endpoint", "passes": not reasons, "failure_reasons": reasons,
            "common_semantics": read, "gates_by_actual_context": recs,
            "lower13_retains_raw_birth23": True,
            "payer_scope": "Every listed payer belongs to the actual pre-offer stage. This static control "
                           "only pays for its own three private additions on each supplied actual endpoint."}


def compare(raw, payer_aliases=None):
    """Compare one raw-positive branch without drawing an offer or writing a result."""
    ctx = gates.source()
    case = archived.read_case(raw, ctx)
    if case.use != 24:
        raise ValueError("Only one independent proposed birth follows the common sealed prefix")
    if set(case.births[-1]) - gates.members(case.base + case.births[:-1]):
        raise ValueError("An independent fresh-third offer extends every old state and cannot be a raw loss")
    aliases = actual_aliases(case.base + case.births[:-1], case.births[-1])
    check_reported_aliases(aliases, payer_aliases if payer_aliases is not None else raw.get("aliases"))
    if not aliases:
        raise ValueError("The proposed new knot has no actual paying pair")
    actual = archived.actual_tables(case)
    if not observable_conditions(case,actual):
        raise ValueError("The nominated loss fails the registered old readout or availability conditions")
    # The physical 8->6 relation and whole-stage gate depend only on the proposed
    # law. Each alias above has also supplied one or more separately replayable donors.
    representative = aliases[0]
    gate = archived.physical_offer(case, [representative])
    if not gate["passes"]:
        raise ValueError("A raw-positive branch failed verification of its actual physical gate")
    native_path = chronology(ctx, case, aliases, actual, raw["actual_witnesses"])
    common = native_path["common_semantics"]["checks"]
    if not common["actual_registered_loss_and_two_restorations"]:
        raise ValueError("The raw nomination failed its independent same-loss/two-cut/no-bypass check")
    native_results = [r["passes"] for r in native_path["aliases"]]
    fallback = None
    if not any(native_results):
        fallback = endpoint(ctx, case, actual, raw["actual_witnesses"])
    decision = decide(aliases, native_results, fallback["passes"] if fallback is not None else None)
    return {**decision, "birth": 24, "actual_law": case.births[-1], "observable": case.observable,
            "lost_by_bin": case.lost, "support": archived.SUPPORT, "signed_bins": archived.SIGNS,
            "source": ctx["upstream"], "actual_alias_roster": aliases, "actual_signed_tables": actual,
            "actual_gate_representative": gate, "same_physical_gate_for_all_payers": True,
            "placements": {"chronological": native_path, "fixed_endpoint": fallback}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--sha", required=True)
    args = parser.parse_args()
    data = args.candidate.read_bytes()
    if sha256(data).hexdigest() != args.sha:
        raise ValueError("Candidate bytes differ from their issued digest")
    result = {"candidate_sha256": args.sha, **compare(json.loads(data))}
    name = "-".join(map(str,result["actual_law"]))
    path = OUT / f"knot-{name}-{args.sha}" / "comparison.json"
    payload = json.dumps(result, indent=2) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if json.loads(path.read_bytes()) != json.loads(payload):
            raise ValueError("The repeated same-branch comparison changed")
    else:
        with path.open("x") as f:
            f.write(payload)
    print(json.dumps({"file": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest(),
                      **{k: result[k] for k in ("qualified", "qualified_placement", "selected_paying_pair")}}))


if __name__ == "__main__":
    main()
