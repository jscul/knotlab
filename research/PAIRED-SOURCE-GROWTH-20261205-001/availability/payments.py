"""Rebuild the six paid histories from the sealed M enrollment through the later cap."""

import argparse
from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
SCOPE = "PAIRED-SOURCE-GROWTH-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_free"
DESIGN = "28a624135df28ececc62a16b935475b630a71b5f"
DONORS = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
M_SEAL = "beb10acf04e50b442364660be9ece2a5e0d7a828"
K_SEAL = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
FINAL = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
GROUPS = (1, 2, 4, 7)
REFERENCES = {"omit_K": "keep_M_K", "omit_M_K": "omit_M"}
INITIAL = ("keep_M_K", "omit_M", "omit_D", "omit_J")
ARMS = (*INITIAL, *REFERENCES)
COVERAGE = Path("experiments/FRESH-SPONSOR-446-20261204-001/"
                "FRESH-SPONSOR-446-20261204-001-E001_fresh_sponsor/gate/coverage.py")
OLD = "research/DIRECT-DEEP-REUSE-20261205-001/independent_payments/paired_source_replay.json.gz"
OLD_SEAL = "1892d54410f291b4dda81eb3b2bc5326ce3a0267"
OLD_REPLAY_SHA = "9d6935057eed0ed727adc0ef53234eefedf4e89549ca91779185c377ff8e2fe4"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def root_file(revision, relative):
    return subprocess.check_output(["git", "show", f"{revision}:{relative}"], cwd=ROOT)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("ascii")).hexdigest()


def archive(revision, category, group, refs, *, compressed=False):
    path = f"artifacts/{FAMILY}/{category}/group-{group}.json" + (".gz" if compressed else "")
    raw = root_file(revision, path)
    refs[category] = {"revision": revision, "path": path, "sha256": sha256(raw).hexdigest()}
    return json.loads(gzip.decompress(raw) if compressed else raw)


@cache
def cover_checker():
    path = ROOT / COVERAGE
    require(path.read_bytes() == root_file(K_SEAL, COVERAGE), "The whole-stage proof verifier changed")
    spec = spec_from_file_location("_availability_gate_checker", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Gates:
    def __init__(self, *books):
        self.proofs = {key: proof for book in books for key, proof in book.items()}
        self.checked = {}

    def check(self, stage, receipt):
        canonical = tuple(sorted(stage))
        key = digest(canonical)
        saved = self.proofs[key]
        require(receipt["gate_key"] == key and receipt["ordered_stage_sha256"] == digest(stage)
                and saved["stage_sha256"] == key and saved["passes"] == receipt["passes"],
                "A gate certificate is attached to a different ordered prefix")
        if not saved["passes"]:
            loss = saved["negative_certificate"]
            require(receipt["missing_triple"] == saved["missing_triple"] == loss["names"]
                    and receipt["missing_word"] == saved["missing_word"] == loss["word"]
                    and loss["required"], "A rejected gate lacks its required missing word")
        if key in self.checked:
            return self.checked[key]
        checker = cover_checker()
        if saved["passes"]:
            checker.verify_positive(canonical, saved)
            verdict = "cover"
        else:
            check = checker.verify_negative(canonical, loss)
            verdict = "rup"
            if not check["proof_verified"]:
                from pysat.solvers import Minisat22
                clauses = [knotted for law in canonical for knotted in (tuple(n + 1 for n in law), tuple(-n - 1 for n in law))]
                with Minisat22(bootstrap_with=clauses) as solver:
                    require(not solver.solve(assumptions=loss["unit_literals"]), "A supposedly missing word has a model")
                verdict = "minisat22"
        self.checked[key] = verdict
        return verdict

    def initial(self, stage):
        self.check(stage, {"gate_key": digest(sorted(stage)), "ordered_stage_sha256": digest(stage), "passes": True})


def rename(names, border, offset):
    return tuple(n + offset if n >= border else n for n in names)


def tuple_pair(value):
    return tuple(value) if value is not None else None


def held(roster, law, width):
    require(law not in roster and max(law) <= width, "A paid knot is repeated or skips a declared name")
    result = []
    for pair in combinations(law, 2):
        if max(pair) >= width:
            continue
        donors = [{"index": i, "knot": list(k)} for i, k in enumerate(roster) if pair[0] in k and pair[1] in k]
        if donors:
            third, = set(law) - set(pair)
            result.append({"held_pair": list(pair), "third": third, "donors": donors})
    return result


def chosen(aliases, preferred):
    return preferred if preferred in aliases else next(iter(aliases), None)


def initial(base, births, source):
    decision = source["source_decision"]
    md = source["paid"]["source"]["baseline"]
    j = source["J"]["source"]
    require(source["paid"]["source"]["passes"] and md["passes"] and j["passes"]
            and md["selection"] == decision["baseline"] and j["selection"] == decision["J_choice"],
            "The starting paid rosters differ from their enrolled source choices")
    m, d = decision["source"]["source_birth"], decision["source"]["starting_index"]
    law, lower = births[m - 1], base[d]
    layout = md["selection"]
    border = layout["private_names"][0]
    require(layout["private_names"] == list(range(border, border + 3))
            and border == max(map(max, base + births[:m - 1])) + 1 and max(law) < border,
            "The three private source distinctions were renamed incorrectly")
    reduced = base[:d] + base[d + 1:] + births[:m - 1]
    fixed = tuple(map(tuple, layout["sponsors"]))
    repaid = reduced + (lower,) + fixed
    j_at = j["founder"]["founder_birth"]
    a, b, g = births[j_at - 1]
    j_layout = j["selection"]
    replacement = ((a, b, g), (a, g, g + 1))
    require(0 < j_at < m and (a, b, g) == tuple(j["founder"]["founder_knot"])
            and j_layout["g"] == g and tuple(map(tuple, j_layout["template"])) == replacement,
            "The selected J precursor differs from the paid two-write substitution")
    paid_j = base + births[:j_at - 1] + replacement + tuple(rename(k, g, 1) for k in births[j_at:m])
    rosters = {"keep_M_K": repaid + (law,), "omit_M": repaid + (tuple(layout["substitute"]),),
               "omit_D": reduced + fixed + (law,), "omit_J": paid_j}
    return rosters, {arm: (g, 1) if arm == "omit_J" else (border, 3) for arm in ARMS}


def inspect_step(arm, stage, law, width, mapped_payer, row, fixed, gates):
    proof = row["proof"] if arm == "omit_J" else row
    require(tuple(proof["knot"] if arm == "omit_J" else proof["mapped_knot"]) == law
            and proof["before_sha256"] == digest(stage), "The paid append uses a different knot or before-stage")
    funding = proof["funding"]
    options = held(stage, law, width)
    require(options == funding["aliases"] and funding["width_before"] == width,
            "The recorded payer donors differ from the literal preceding knots")
    aliases = [tuple(o["held_pair"]) for o in options]
    if arm == "omit_J":
        require(tuple_pair(proof["intended_payer"]) == fixed == mapped_payer, "The J arm changed the drawn payer")
    else:
        require(tuple_pair(row["mapped_drawn_payer"]) == mapped_payer and tuple_pair(row["reference_payer"]) == fixed,
                "The reference chose a different payer")
    preference = fixed if arm in REFERENCES else mapped_payer
    require(tuple_pair(funding["chosen"]) == chosen(aliases, preference), "The recorded payer nomination differs")
    prefix_paid = fixed is not None and fixed in aliases
    passed = False
    if prefix_paid:
        gates.check(stage + (law,), proof["gate"])
        passed = proof["gate"]["passes"]
    actual_held, actual_used = mapped_payer in aliases, passed and fixed == mapped_payer
    require((row["passes"], row["actual_pair_held"], row["actual_pair_used"]) == (passed, actual_held, actual_used),
            "A recorded gate, pair presence or pair use disagrees with the reconstructed history")
    status = ("paid" if passed else "whole_stage_gate_failed" if prefix_paid else
              "specified_pair_unavailable" if arm == "omit_J" else "reference_payer_unavailable")
    require(row["status"] == status, "A retained write has a different obstruction")
    return {"lawful_before": True, "lawful_through": passed, "skipped_K": False, "status": status,
            "fixed_pair": fixed, "fixed_pair_held": prefix_paid, "actual_pair_held": actual_held,
            "actual_pair_used": actual_used, "mapped_drawn_pair": mapped_payer}


def snapshots(stages):
    return {name: digest(stage) if stage is not None else None for name, stage in stages.items()}


def age_row(age, k, law, payer, arms):
    available_before = all(v["lawful_before"] for v in arms.values())
    lawful_through = all(v["lawful_through"] for v in arms.values())
    at_k = age == k
    return {"birth": age, "knot": law, "drawn_pair": payer, "is_K": at_k,
            "all_six_lawful_before": available_before, "all_six_lawful_through": lawful_through,
            "all_six_actual_pair_held": (all(v["actual_pair_held"] for v in arms.values())
                                         if not at_k and available_before else None),
            "all_six_actual_pair_used": None if at_k else all(v["actual_pair_used"] for v in arms.values()),
            "arms": arms}


def run(group):
    """Return payments by birth, keeping the K enrollment distinct from N availability."""
    require(group in GROUPS, "Only the four sealed later windows are in scope")
    refs = {}
    for label, revision, path in (("design", DESIGN, f"research/{SCOPE}/preregistration.md"),
                                  ("producer_schema", K_SEAL, f"experiments/{FAMILY}/paired.py")):
        refs[label] = {"revision": revision, "path": path, "sha256": sha256(root_file(revision, path)).hexdigest()}
    donor = archive(DONORS, "donors", group, refs)
    formation = archive(M_SEAL, "enrollment", group, refs)
    source = archive(M_SEAL, "source-control", group, refs, compressed=True)
    repeat = archive(K_SEAL, "repeat", group, refs)
    repeat_report = archive(K_SEAL, "repeat-control", group, refs, compressed=True)
    physical = archive(FINAL, "later", group, refs)
    later = archive(FINAL, "later-readings", group, refs, compressed=True)
    pair = later["pair"]
    m, k, end = formation["terminal_birth"], repeat["terminal_birth"], physical["terminal_birth"]
    base, births = tuple(map(tuple, donor["base"])), tuple(map(tuple, physical["births"]))
    events = physical["accepted_events"]
    require(0 < m < k < end == len(events) == len(births) and physical["group"] == later["summary"]["group"] == group
            and physical["donor_sha256"] == digest(donor) and physical["enrollment_sha256"] == digest(formation)
            and physical["repeat_sha256"] == digest(repeat) and physical["repeat_decision"] == repeat["decision"] == pair["first_repeat"]
            and physical["births"][:m] == formation["births"] and physical["births"][:k] == repeat["births"]
            and events[:m] == formation["accepted_events"] and events[:k] == repeat["accepted_events"]
            and physical["stage_sha256"] == digest(base + births), "The physical stage does not preserve the phase seals")
    require(pair["source"] == source["source"] and source["stage_sha256"] == digest(base + births[:m])
            and repeat_report["stage_sha256"] == digest(base + births[:k])
            and pair["steps"][:k-m] == repeat_report["pair"]["steps"]
            and pair["initial_paid"] == repeat_report["pair"]["initial_paid"]
            and tuple(map(tuple, pair["initial_raw"])) == base + births[:m], "The continued payment ledger changes M or K")
    stages, mappings = initial(base, births, source)
    require(stages == {arm: tuple(map(tuple, laws)) for arm, laws in pair["initial_paid"].items()},
            "The reconstructed paid source rosters differ")
    gates = Gates(source["paid"]["baseline_source_evidence"]["gate_proofs"], source["J"]["gate_proofs"],
                  pair["gate_proofs"], later["J"]["gate_proofs"])
    for stage in stages.values():
        gates.initial(stage)

    rows, failed, alternates = {}, {}, []
    width = max(map(max, base + births[:m])) + 1
    for age, row in enumerate(pair["steps"], m + 1):
        law, event = births[age - 1], events[age - 1]
        drawn = tuple(event["held_pair"])
        require(age == row["birth"] == event["birth"] and tuple(row["knot"]) == law == tuple(event["knot"])
                and tuple(row["drawn_pair"]) == drawn and event["verdict"] == "accepted"
                and digest(base + births[:age]) == event["stage_sha256"], "A paid row does not match the physical accepted draw")
        actual_donors = [i for i, older in enumerate(base + births[:age - 1]) if set(drawn) <= set(older)]
        require(actual_donors and actual_donors == event["payer_roster_indices"], "The physical draw's original donors differ")
        if age == k:
            for arm, ref in REFERENCES.items():
                stages[arm] = stages[ref]
                if ref in failed:
                    failed[arm] = {**failed[ref], "inherited_from": ref}
        require(row["before"]["paid"] == snapshots(stages) and set(row["arms"]) == set(stages),
                "The paid receipt does not match the preceding lawful stages")
        states = {}
        for arm, stage in stages.items():
            step = row["arms"][arm]
            if stage is None:
                require(step == {"passes": False, "stopped_at": failed[arm]["birth"]}, "A stopped arm resumes or changes its stop")
                states[arm] = {"lawful_before": False, "lawful_through": False, "fixed_pair": None, "fixed_pair_held": None,
                               "actual_pair_held": None,
                               "actual_pair_used": None, "status": "stopped", "stopped_at": failed[arm]["birth"]}
                continue
            if arm in REFERENCES and age == k:
                require(step["skips_K"] and step["passes"] and step["before_sha256"] == digest(stage)
                        and tuple_pair(step["reference_payer"]) == states[REFERENCES[arm]].get("fixed_pair"),
                        "A live omitted-K history wrote K or recorded a different reference payer")
                states[arm] = {"lawful_before": True, "lawful_through": True, "skipped_K": True,
                               "fixed_pair": None, "fixed_pair_held": None,
                               "actual_pair_held": None, "actual_pair_used": None, "status": "skipped_K"}
                continue
            border, offset = mappings[arm]
            mapped, mapped_drawn = rename(law, border, offset), rename(drawn, border, offset)
            if arm in REFERENCES:
                fixed = states[REFERENCES[arm]]["fixed_pair"]
            elif arm == "omit_J":
                fixed = mapped_drawn
            else:
                options = [tuple(o["held_pair"]) for o in held(stage, mapped, width + offset)]
                fixed = chosen(options, mapped_drawn)
            state = inspect_step(arm, stage, mapped, width + offset, mapped_drawn, step, fixed, gates)
            states[arm] = state
            if state["lawful_through"]:
                stages[arm] = stage + (mapped,)
                if not state["actual_pair_used"]:
                    alternates.append({"birth": age, "arm": arm, "drawn_pair": drawn, "fixed_pair": fixed})
            else:
                stages[arm] = None
                failed[arm] = {"birth": age, "layer": "before_K" if age < k else "K" if age == k else "after_K",
                               "knot": law, "drawn_pair": drawn, **state}
                gate = (step["proof"] if arm == "omit_J" else step).get("gate")
                if gate and not gate["passes"]:
                    failed[arm].update(missing_triple=gate["missing_triple"], missing_word=gate["missing_word"])
        require(row["after"]["paid"] == snapshots(stages), "The append produces a different paid after-stage")
        if age >= k:
            rows[age] = age_row(age, k, law, drawn, states)
        width += int(max(law) == width)
    require(tuple(rows) == tuple(range(k, end + 1)) and {a: r["birth"] for a, r in failed.items()} ==
            {a: r["birth"] for a, r in pair["first_failure"].items()}, "A recorded prefix failure or terminal birth differs")
    return {"group": group, "M": m, "K": k, "end": end, "sources": refs, "K_snapshot": rows[k],
            "rows": rows, "first_obstruction": failed,
            "successful_alternative_payments": alternates,
            "verified_gate_certificates": dict(sorted(Counter(gates.checked.values()).items()))}


def archived():
    """Check the enrolled K snapshot and the full paid suffix of the sealed birth-99 positive."""
    raw = root_file(OLD_SEAL, OLD)
    require(sha256(raw).hexdigest() == OLD_REPLAY_SHA, "The archived receipt differs")
    report = json.loads(gzip.decompress(raw))
    by_age = {}
    for age in range(22, 100):
        states = {}
        for arm, trace in report["chronologies"].items():
            require(trace["first_failure"] is None, "An archived paid history stopped")
            if arm == "omit_J":
                step = trace["steps"][age - 19]
                cert = step["introducing_comparison"]
                actual = rename(step["physical"]["payer"], 28, 1)
                actual_held = list(actual) in cert["funding"]["all"]
                actual_used = list(actual) == cert["payer"]
                passed = cert["passes"]
            else:
                step = trace["reached"][age - 19]
                skip = step.get("skips_exact_K", False)
                actual_held, actual_used = step.get("actual_pair_held"), step.get("actual_pair_used")
                passed = skip or step["check"]["passes"]
                require(skip == (age == 22 and arm in REFERENCES), "The archived comparator skips a different write")
            require(step["birth"] == age and passed and actual_held == actual_used, "The archived suffix flags differ")
            states[arm] = {"lawful_before": True, "lawful_through": passed, "actual_pair_held": actual_held, "actual_pair_used": actual_used}
        by_age[age] = age_row(age, 22, None, None, states)
    require(by_age[22]["all_six_lawful_through"] and by_age[22]["all_six_actual_pair_held"] is None
            and all(by_age[age]["all_six_actual_pair_used"] for age in range(23, 100)), "The archive loses a paid post-K birth")
    return {"receipt": {"revision": OLD_SEAL, "path": OLD, "sha256": OLD_REPLAY_SHA}, "M": 18, "K": 22, "end": 99,
            "all_six_lawful_at_K": True, "K_actual_pair_measurement": None, "post_K_actual_pair_births": [23, 99],
            "post_K_actual_pair_count": 77, "final_drawn_pair": report["actual_final_pair"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", type=int, choices=GROUPS)
    args = parser.parse_args()
    result = archived() if args.group is None else run(args.group)
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
