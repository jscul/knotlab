"""Run paired prospective upper streams on frozen independently selected lower rosters."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import resource
from subprocess import check_output
import sys
from time import perf_counter
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARTIFACTS = ROOT / "artifacts" / HERE.parent.name / HERE.name
J = "GROWN-RECURSION-20261205-001J"
J_FAMILY = Path(J) / f"{J}-E001_unselected"
J_CODE = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"
J_RESULTS = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
GROUPS = tuple(range(8))
PHASES = ("M", "R", "use")


def load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pricing = load("grown_q_pricing", HERE / "pricing.py")
require, ARMS = pricing.require, pricing.ARMS


def sealed(revision, path):
    return check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)


@cache
def physical_module():
    return load("grown_q_physical", HERE / "physical.py")


@cache
def readers():
    paths = {name: Path("experiments") / J_FAMILY / f"{name}.py" for name in ("physical", "source", "receiving")}
    for name, relative in paths.items():
        require((ROOT / relative).read_bytes() == sealed(J_CODE, relative), f"The inherited J {name} code changed")
    physical = load("grown_q_bound_j_physical", ROOT / paths["physical"])
    source = load("grown_q_bound_j_source", ROOT / paths["source"])
    with patch.dict(sys.modules, {"physical": physical}):
        receiving = load("grown_q_bound_j_receiving", ROOT / paths["receiving"])
    return physical, source, receiving


def file_reference(path, payload):
    return {"path": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
            "file_sha256": sha256(payload).hexdigest()}


def write(path, value):
    encoded = json.dumps(value, separators=(",", ":"), allow_nan=False).encode()
    payload = gzip.compress(encoded, mtime=0) if path.suffix == ".gz" else encoded
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as dest:
        dest.write(payload)
    return file_reference(path, payload)


def donor_path(output, group):
    return output / "donors" / f"group-{group}.json"


def stop_path(output, group, arm):
    return output / "streams" / f"group-{group}" / arm / "stop.json"


def enforce_budget():
    current, hard = resource.getrlimit(resource.RLIMIT_AS)
    soft = min(x for x in (current, hard, 3 * 1024**3) if x >= 0)
    resource.setrlimit(resource.RLIMIT_AS, (soft, hard))
    cpu = os.sched_getaffinity(0)
    if len(cpu) > 1:
        os.sched_setaffinity(0, {min(cpu)})


def mark_summary(mark, offer, before):
    pair, third, law = offer["held_pair"], offer["third"], offer["knot"]
    distribution = pricing.Distribution(before)
    donor_indices = [i for i, k in enumerate(before) if set(pair) < set(k)]
    require(donor_indices and donor_indices == list(offer["payer_roster_indices"])
            and offer["birth"] == mark["birth"] and tuple(law) == tuple(mark["knot"]), "A marked payer lacks its recorded donors")
    grown = [name for name in mark.get("axes", mark.get("Q")) if name >= pricing.ORIGINAL_WIDTH]
    return {**mark, "payer": pair, "third": third, "raw_draw": offer["raw_draw"],
            "real_payer_donors": [{"roster_index": i, "knot": before[i]} for i in donor_indices],
            "raw_roster": distribution.metadata(), "actual_spelling_prices_both_kernels": pricing.as_prices(distribution.price(pair, third)),
            "grown_in_reading": grown, "grown_in_knot": [v for v in law if v >= pricing.ORIGINAL_WIDTH],
            "three_or_four_grown_reading": len(grown) >= 3}


def initial_phase(tape, base, mark):
    """Price each realized pre-M spelling. The initial J search has no full menu."""
    stage = tuple(map(tuple, base))
    prices, links, contexts = None, [], {}
    for draw, age, pair, third, knot, disposition, *_ in tape["raw"]:
        if age not in contexts:
            require(age == len(contexts) + 1 and len(stage) == len(base) + age - 1, "The pre-M physical age changed")
            contexts[age] = pricing.Distribution(stage)
        values = pricing.as_prices(contexts[age].price(pair, third))
        links.append({"raw_draw": draw, "next_birth": age, "prices": values})
        if disposition == "accepted":
            stage += (tuple(knot),)
            if mark and age == mark["birth"]:
                prices = values
    end = tape["terminal_birth"]
    require(len(stage) - len(base) == end, "The pre-M raw trace misses an accepted birth")
    totals = {"phase": "M", "raw_offers": len(links), "accepted_births": end, "refused_or_repeated_offers": len(links) - end,
              "entered": True, "starting_birth": 0, "ending_birth": end, "complete_pre_offer_menu_measured": False,
              "sum_raw_mass_across_stages": None, "sum_raw_mass_across_draws": None}
    return {"phase": "M", "scope": "native_J_source_observation_actual_raw_prices_only", "totals": totals,
            "actual_M_spelling_price": prices, "offers": links,
            "rosters": [{"next_birth": age, **context.metadata()} for age, context in contexts.items()], "raw_sha256": tape["raw_sha256"]}


def empty_phase(phase):
    zero = {arm: [0, 1] for arm in ARMS} if phase != "M" else None
    return pricing.phase_totals(phase, entered=False, starting_birth=None, ending_birth=None, first_qualified_menu=None,
                                sum_raw_mass_across_stages=zero, sum_raw_mass_across_draws=zero,
                                sum_missing_pair_marginal_mass_across_measured_draws=zero if phase == "use" else None)


def source_payment(reader):
    core = reader.core
    md = core.comparison.base.receipts()
    j = core.introducing.lock()
    chronology = md["source"]["chronology"]
    observed = tuple(core.events[-1]["held_pair"])
    analog = tuple(chronology["cut_M_funding"]["chosen"])
    changes = [{"role": "lower_cut_retained_pre_M", **row} for row in chronology["changed_prior_payers"]]
    if analog != observed:
        changes.append({"role": "lower_cut_at_M", "birth": reader.M["birth"], "knot": reader.M["knot"],
                        "drawn": observed, "chosen": analog})
    return {"baseline_M_D": md, "J_actual_payer": j, "known_historical_alternates_through_M": changes}


def historical_payments(source, evidence):
    if not evidence:
        return None
    core = source.core
    changes = evidence["known_historical_alternates_through_M"]
    references = core.switches.reference_alternates
    locked = tuple(core.request_seen["payer"]) if core.request_seen else None
    selected = core.shadows.get(locked, {}) if locked else {}
    shadow_changes = [{"role": role, "birth": row["birth"], "drawn": row["drawn"],
                       "mapped_drawn": row["mapped_drawn"], "chosen": row["required_payer"]}
                      for role, arm in selected.items() for row in arm.steps if row.get("passes") and not row.get("drawn_used")]
    used = [{**row, "mapped_alternates": {role: p for role, p in row["mapped_alternates"].items() if role != "omit_D" or locked is None}}
            for row in references]
    used = [row for row in used if row["mapped_alternates"]]
    return {"through_M": changes, "post_M_reference_alternates_all_examined_roles": references,
            "post_M_reference_alternates_in_required_baseline_roles": used, "post_M_selected_shadow_alternates": shadow_changes,
            "lower_request": core.request_seen, "no_alternate_in_listed_historical_retained_real_steps": not (changes or used or shadow_changes)}


def irreversible_conditions(phase, reader):
    """Give named roles and signs at a terminal stage without opening another offer."""
    if phase == "R":
        core = reader.core
        failures = [role for role in ("keep_M_K", "omit_M", "omit_J") if role in core.switches.first_failure]
        if core.request_seen:
            _, errors = reader.arms(tuple(core.request_seen["payer"]))
            failures += [error["role"] for error in errors]
        signs = sorted(set(core.first_Q_closures) & {"omit_D", "omit_J"})
        return {"failed_fixed_roles": sorted(set(failures)), "closed_signed_Q_roles": signs,
                "first_Q_closures": {role: core.first_Q_closures[role] for role in signs},
                "first_fixed_payment_failures": {role: core.switches.first_failure[role]
                                                  for role in failures if role in core.switches.first_failure}} if failures or signs else None
    _, _, receiving = readers()
    sat, spec = receiving.sat, reader.spec
    failures = [role for role, arm in reader.arms.items() if arm.first_failure is not None]
    signs = {}
    with ExitStack() as stack:
        for role in receiving.RESTORING:
            board = sat.solver(stack, reader.cut(reader.stage, role))
            signs[role] = [w for w in spec["missing"] if not board.solve(assumptions=sat.pins(spec["relations"][role], spec["aligned"][w][role]))]
    signs = {role: w for role, w in signs.items() if w}
    return {"already_unpaid": failures, "closed_aligned_signs": signs,
            "first_paid_failures": {role: reader.arms[role].first_failure for role in failures}} if signs or failures else None


def price_phase(phase, reader, donor, authority, destination, parent, physical):
    engine = physical.registered()
    prospective = pricing.DualMenus(phase, reader, reader.age + physical.CAPS[phase], engine.digest)
    if prospective.terminal:
        tape, decision = None, prospective.terminal["decision"]
    else:
        tape = physical.phase(phase, donor, authority, prospective.observe, destination / f"{phase}.json", parent=parent)
        decision = tape["decision"]
    receipt = prospective.receipt(tape)
    if receipt["disagreements"]:
        disposition = {"status": "menu_audit_error", "birth": reader.age, "phase": phase}
    elif decision and decision.get("status") == "irreversible":
        disposition = {**decision, "named_conditions": irreversible_conditions(phase, reader)}
    elif decision:
        disposition = {"status": "complete_actual_mark", "birth": reader.age, "phase": phase}
    else:
        require(reader.age == prospective.cap, "A live phase stopped short of its declared cap")
        disposition = {"status": "cap", "birth": reader.age, "phase": phase,
                       "irreversible_at_same_birth": irreversible_conditions(phase, reader)}
    receipt["disposition"] = disposition
    ref = write(destination / f"{phase}-menus.json.gz", receipt)
    return tape, receipt["totals"] | {"disposition": disposition, "menu_receipt": ref}, disposition


PREFIX_FILES = ("M.json", "M-prices.json.gz", "M-payment.json.gz", "R.json", "R-menus.json.gz")


def rehydrate(engine, reader, destination, prefix_seal, expected_authority=None):
    """Rebuild the exact already-issued reader from sealed physical marks, with no draws."""
    paths = {name: destination / name for name in PREFIX_FILES}
    engine.check_seal(prefix_seal, tuple(paths.values()))
    require(set(path.name for path in destination.iterdir()) == set(PREFIX_FILES),
            "Recovery is limited to the sealed initial and higher marks with no receiving tape")
    refs, records = {}, {}
    for name, path in paths.items():
        body = path.read_bytes()
        refs[name] = file_reference(path, body)
        records[name] = json.loads(gzip.decompress(body) if path.suffix == ".gz" else body)
    m, r = (records[name] for name in ("M.json", "R.json"))
    authority = m["authority"]
    if expected_authority:
        require({k: v for k, v in authority.items() if k != "upper_code"} ==
                {k: v for k, v in expected_authority.items() if k != "upper_code"}, "The recovered prefix has a different native authority")
    check_output(["git", "merge-base", "--is-ancestor", authority["upper_code"], prefix_seal], cwd=ROOT)
    require(r["authority"] == authority and r["parent_sha256"] == engine.digest(m) and r["seed"] == m["seed"] == authority["upper_seed"]
            and r["donor_sha256"] == m["donor_sha256"] and r["raw"][:len(m["raw"])] == m["raw"]
            and r["accepted_events"][:m["terminal_birth"]] == m["accepted_events"], "The issued R tape lacks its original M checkpoint")
    before = reader.stage
    decision = None
    for knot, offer in zip(m["births"], m["accepted_events"], strict=True):
        require(decision is None, "A second offer followed the first recovered M")
        law = tuple(knot)
        before += (law,)
        decision = reader.observe(offer["birth"], law, before, offer=offer)
    initial = initial_phase(m, reader.core.base, m["decision"])
    evidence = source_payment(reader)
    require(engine.digest(decision) == engine.digest(m["decision"]) and engine.digest(reader.stage) == m["stage_sha256"]
            and engine.digest(initial) == engine.digest(records["M-prices.json.gz"])
            and engine.digest(evidence) == engine.digest(records["M-payment.json.gz"]), "The recovered M reader, pricing or payment changed")

    prospective = pricing.DualMenus("R", reader, reader.age + 64, engine.digest)
    decision = None
    for knot, offer in zip(r["births"][reader.age:], r["accepted_events"][reader.age:], strict=True):
        require(decision is None, "A second offer followed the first recovered R")
        law = tuple(knot)
        before += (law,)
        decision = prospective.observe(offer["birth"], law, before, offer=offer)
    replayed = prospective.receipt(r)
    issued = records["R-menus.json.gz"]
    for receipt in (replayed, issued):
        for menu in receipt["menus"]:
            del menu["menu_elapsed_seconds"]
    keys = ("phase", "menus", "raw_to_menu", "totals", "irreversible", "disagreements", "raw_sha256")
    require(engine.digest(decision) == engine.digest(r["decision"]) and engine.digest(reader.stage) == r["stage_sha256"]
            and issued["disposition"]["status"] == "complete_actual_mark" and not replayed["disagreements"]
            and all(engine.digest(replayed[k]) == engine.digest(issued[k]) for k in keys),
            "The recovered R changed its complete pre-offer menus, prices, or signed comparisons")
    return {"M": m, "R": r, "M_prices": initial, "M_payment": evidence, "R_totals": issued["totals"],
            "R_disposition": issued["disposition"], "refs": refs, "prefix_seal": prefix_seal,
            "reader_origin_sha256": engine.digest(reader.origin()), "replayed_raw_draws": 0}


def upper(group, arm, design, code, donor_seal, output, *, prefix_seal=None):
    started = perf_counter()
    physical = physical_module()
    engine = physical.registered()
    _, j_source, j_receiving = readers()
    authority = physical.authorize(design, code, group, arm)
    engine.check_seal(code, tuple(HERE / name for name in ("physical.py", "job.py", "pricing.py")))
    engine.check_seal(donor_seal, tuple(donor_path(output, i) for i in GROUPS))
    donor = engine.read(donor_path(output, group))
    base = physical.checked_donor(donor, authority)
    destination = stop_path(output, group, arm).parent
    require(not destination.exists() or prefix_seal, "A prospective arm already has output; preserve its issued chronology")
    shared = {"group": group, "arm": arm, "authority": authority, "lower_donor_seal": donor_seal,
              "donor_sha256": engine.digest(donor), "enrolled_lower": base is not None, "inherited_science_code": J_CODE}
    marks = {"M": None, "R": None, "U": None}
    phases = {phase: empty_phase(phase) for phase in PHASES}
    if base is None:
        result = {**shared, "marks": marks, "phases": phases, "stop": {"status": "spent_lower_group", "phase": None, "birth": 0},
                  "raw_offers": 0, "accepted_births": 0, "historical_payers": None, "seconds": perf_counter() - started}
        write(destination / "stop.json", result)
        return result

    reader = j_source.Source(base)
    recovered = rehydrate(engine, reader, destination, prefix_seal, authority) if prefix_seal else None
    if recovered:
        tape = recovered["M"]
        require(engine.digest(donor) == tape["donor_sha256"], "The recovered upper tapes have a different lower input")
        authority = tape["authority"]
        shared.update(authority=authority, integrated_upper_code=code, recovered_prefix_seal=prefix_seal)
        recovery = {"prefix_seal": prefix_seal, "files": recovered["refs"], "new_raw_draws_to_recover": 0,
                    "last_raw_draw": tape["raw"][-1][0], "last_issued_R_raw_draw": recovered["R"]["raw"][-1][0],
                    "pending_receiving_origin_sha256": recovered["reader_origin_sha256"], "seconds": perf_counter() - started}
        recovery_ref = write(destination / "checkpoint-recovery.json", recovery)
    else:
        tape = physical.phase("M", donor, authority, reader.observe, destination / "M.json")
    m, ledger = tape["decision"], tape
    source_evidence = None
    initial = recovered["M_prices"] if recovered else initial_phase(tape, base, m)
    initial_ref = recovered["refs"]["M-prices.json.gz"] if recovered else write(destination / "M-prices.json.gz", initial)
    phases["M"] = initial["totals"] | {"price_receipt": initial_ref}
    disposition = {"status": "cap", "phase": "M", "birth": tape["terminal_birth"]}
    if m:
        age = m["birth"]
        require(m["phase"] == "M" and age == tape["terminal_birth"] and engine.digest(m) == engine.digest(reader.M),
                "The physical M differs from the J source")
        marks["M"] = mark_summary(m, tape["accepted_events"][-1], tuple(base) + tuple(map(tuple, tape["births"][:-1])))
        require(marks["M"]["actual_spelling_prices_both_kernels"] == initial["actual_M_spelling_price"], "The actual M price changed")
        source_evidence = recovered["M_payment"] if recovered else source_payment(reader)
        phases["M"]["source_payment"] = (recovered["refs"]["M-payment.json.gz"] if recovered
                                         else write(destination / "M-payment.json.gz", source_evidence))
        phases["M"]["disposition"] = {"status": "complete_actual_mark", "phase": "M", "birth": age}
        if recovered:
            candidate, disposition = recovered["R"], recovered["R_disposition"]
            phases["R"] = recovered["R_totals"] | {"disposition": disposition, "menu_receipt": recovered["refs"]["R-menus.json.gz"]}
        else:
            candidate, phases["R"], disposition = price_phase("R", reader, donor, authority, destination, tape, physical)
        ledger = candidate or ledger
        if disposition["status"] == "complete_actual_mark":
            r = candidate["decision"]
            require(engine.digest(r) == engine.digest(reader.R) and r["birth"] == candidate["terminal_birth"], "R differs from the issued native mark")
            marks["R"] = mark_summary(r, candidate["accepted_events"][-1], tuple(base) + tuple(map(tuple, candidate["births"][:-1])))
            origin = reader.origin()
            require(origin["birth"] == reader.age and engine.digest(origin["stage"]) == candidate["stage_sha256"],
                    "The paid receiving source has a different real roster")
            phases["R"]["receiving_source"] = write(destination / "receiving-source.json.gz", origin)
            receiving = j_receiving.Receiver(origin)
            last, phases["use"], disposition = price_phase("use", receiving, donor, authority, destination, candidate, physical)
            ledger = last or ledger
            phases["use"]["readings"] = write(destination / "use-readings.json.gz", receiving.receipts())
            if disposition["status"] == "complete_actual_mark":
                use = last["decision"]
                require(engine.digest(use) == engine.digest(receiving.decision)
                        and use["birth"] == last["terminal_birth"], "U differs from the issued native mark")
                marks["U"] = mark_summary(use, last["accepted_events"][-1], tuple(base) + tuple(map(tuple, last["births"][:-1])))
                disposition = {**disposition, "status": "provisional_complete_U_pending_independent_replay"}
                endpoint = {"origin": origin, "stage": receiving.stage, "cuts": receiving.cuts, "real_birth": receiving.age,
                            "paid": {role: layout.export() for role, layout in receiving.arms.items()},
                            "stop_checkpoint_in": str((destination / "use.json").relative_to(output)),
                            "native_tape_sha256": engine.digest(last), "decision": marks["U"]}
                phases["use"]["paid_endpoint"] = write(destination / "winning-paid-endpoint.json.gz", endpoint)
    else:
        require(tape["terminal_birth"] == physical.CAPS["M"], "Source observation stopped without an M or the cap")
        phases["M"]["disposition"] = disposition
    source_ref = write(destination / "source-readings.json.gz", reader.receipts())
    draws, end = len(ledger["raw"]), ledger["terminal_birth"]
    require(sum(row["raw_offers"] for row in phases.values()) == draws
            and sum(row["accepted_births"] for row in phases.values()) == end, "Cumulative native tape and phase denominators disagree")
    result = {**shared, "marks": marks, "phases": phases, "stop": disposition, "raw_offers": draws, "accepted_births": end,
              "stage_sha256": ledger["stage_sha256"], "source_receipt": source_ref, "historical_payers": historical_payments(reader, source_evidence),
              "three_or_four_grown_primary": any(row and row["three_or_four_grown_reading"] for row in marks.values()),
              "seconds": perf_counter() - started}
    if recovered:
        result["checkpoint_recovery"] = recovery_ref
    write(destination / "stop.json", result)
    return result


def aggregate(output):
    groups = [{arm: json.loads(stop_path(output, g, arm).read_bytes()) for arm in ARMS} for g in GROUPS]
    for group in groups:
        a, b = (group[arm] for arm in ARMS)
        require(a["donor_sha256"] == b["donor_sha256"] and a["enrolled_lower"] == b["enrolled_lower"],
                "The matched trajectories use different lower-layer enrollments")
    by_arm = {}
    for arm in ARMS:
        rows = [group[arm] for group in groups]
        by_phase = {}
        for phase in PHASES:
            parts = [row["phases"][phase] for row in rows]
            count_keys = ("accepted_births", "raw_offers", "refused_or_repeated_offers", "stages_with_qualified_offer",
                          "raw_offers_at_qualified_stage", "qualified_spellings_across_stages", "qualified_offers_accepted",
                          "physically_legal_missing_payer_stages", "physically_legal_missing_payer_spellings_across_stages")
            if phase == "M":
                count_keys = count_keys[:3]
            if phase == "use":
                count_keys += ("receiving_raw_offers_with_measured_pair_risk", "receiving_raw_offers_selecting_missing_pair",
                               "receiving_accepted_births_selecting_missing_pair", "receiving_stages_with_missing_newest_pair")
            counts = {key: sum(p[key] for p in parts) for key in count_keys}
            fields = ("sum_raw_mass_across_stages", "sum_raw_mass_across_draws")
            if phase == "use":
                fields += ("sum_missing_pair_marginal_mass_across_measured_draws",)
            masses = {field: (None if phase == "M" else pricing.as_prices({kernel: sum((Fraction(*p[field][kernel]) for p in parts), Fraction())
                                                                         for kernel in ARMS})) for field in fields}
            by_phase[phase] = {"entered": sum(p["entered"] for p in parts), **counts, **masses}
        by_arm[arm] = {"assigned": len(rows), "enrolled_lower": sum(row["enrolled_lower"] for row in rows),
                       "marks": {name: sum(row["marks"][name] is not None for row in rows) for name in ("M", "R", "U")},
                       "first_receiving_opportunity": sum(row["phases"]["use"]["first_qualified_menu"] is not None for row in rows),
                       "stops": dict(Counter(f"{row['stop']['phase']}:{row['stop']['status']}" for row in rows)), "phases": by_phase}
    outcomes = {m: dict(Counter("+".join(arm for arm in ARMS if g[arm]["marks"][m] is not None) or "neither" for g in groups))
                for m in ("M", "R", "U")}
    outcomes["first_receiving_opportunity"] = dict(Counter(
        "+".join(arm for arm in ARMS if g[arm]["phases"]["use"]["first_qualified_menu"] is not None) or "neither" for g in groups))
    return {"assigned_pairs": len(groups), "enrolled_pairs": sum(g[ARMS[0]]["enrolled_lower"] for g in groups),
            "by_arm": by_arm, "paired_outcomes_including_spent_lower_groups": outcomes, "groups": groups}


_RUN = None


def setup(params):
    global _RUN
    _RUN = (params["design"], params["code"], params["donors"], Path(params.get("output", ARTIFACTS)).resolve())


def cases():
    return ((f"paired-{group}", group) for group in GROUPS)


def run(case_id, group):
    require(_RUN is not None and case_id == f"paired-{group}" and group in GROUPS, "Missing paired-run authority")
    enforce_budget()
    results = {}
    for arm in ARMS:
        results[arm] = upper(group, arm, *_RUN)
        require(results[arm]["stop"]["status"] != "menu_audit_error", "Stop for a disagreement between the prospective menu and the actual reader")
    return results


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("lower", "upper", "pair", "cohort", "aggregate"))
    parser.add_argument("--group", type=int, choices=GROUPS)
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--design-seal")
    parser.add_argument("--code-seal")
    parser.add_argument("--donor-seal")
    parser.add_argument("--prefix-seal", help="Sealed already-issued M/R prefix for one explicit upper recovery")
    parser.add_argument("--output", type=Path, default=ARTIFACTS)
    args = parser.parse_args()
    require(args.prefix_seal is None or args.phase == "upper", "Only one named upper arm may recover an issued prefix")
    output = args.output.resolve()
    enforce_budget()
    if args.phase == "aggregate":
        result = aggregate(output)
        write(output / "summary.json", result)
        result = {k: v for k, v in result.items() if k != "groups"}
    elif args.phase == "lower":
        require(args.group in GROUPS and args.design_seal and args.code_seal, "Missing lower-group registration")
        value = physical_module().select_donor(args.group, args.design_seal, args.code_seal, donor_path(output, args.group))
        result = {key: value[key] for key in ("group", "outcome", "seed", "seed_count", "base_sha256")}
    else:
        require(args.design_seal and args.code_seal and args.donor_seal, "The complete lower cohort and both study seals are required")
        inputs = (args.design_seal, args.code_seal, args.donor_seal, output)
        if args.phase == "upper":
            require(args.group in GROUPS and args.arm in ARMS, "An upper arm will use only its registered seed")
            result = upper(args.group, args.arm, *inputs, prefix_seal=args.prefix_seal)
        else:
            require(args.phase == "cohort" or args.group in GROUPS, "Missing paired group")
            groups = GROUPS if args.phase == "cohort" else (args.group,)
            for group in groups:
                for arm in ARMS:
                    row = upper(group, arm, *inputs)
                    print(json.dumps({key: row[key] for key in ("group", "arm", "marks", "stop", "raw_offers", "accepted_births", "seconds")}), flush=True)
                    require(row["stop"]["status"] != "menu_audit_error", "Stop for a disagreement between the prospective menu and the actual reader")
            if args.phase == "pair":
                return
            result = aggregate(output)
            write(output / "summary.json", result)
            result = {k: v for k, v in result.items() if k != "groups"}
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
