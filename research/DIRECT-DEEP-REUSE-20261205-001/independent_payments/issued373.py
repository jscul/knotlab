"""Replay the prospective source rankings and the sealed actual-payer comparisons."""

import argparse
from collections import Counter
import gzip
import json
import sys
from time import perf_counter

from audit373 import (HERE, PRIOR, PRIOR_SEAL, audit, check_introducing_source, exact, from_seal, introduce, need,
                      previous, qualify, replay_actual_payers)


sys.path.insert(0, str(PRIOR / "independent_payments"))
try:
    old_issued = from_seal("_direct_prior_issued_payments", PRIOR / "independent_payments/issued_payments.py", PRIOR_SEAL)
finally:
    sys.path.pop(0)


TICKET = HERE.parent.name
FAMILY = f"artifacts/{TICKET}/{TICKET}-E001_direct"
DESIGN = "480ae3c608120f307caa37cc31348b387b278c50"
CODE = "3326d9ce261d3d8dd80feb9f83a74b0788b94cd3"
DECLARATION = f"research/{TICKET}/preregistration.md"


def read(seal, category, group=None, compressed=False):
    path = f"{FAMILY}/{category}"
    if group is not None:
        path += f"/group-{group}"
    path += ".json.gz" if compressed else ".json"
    return previous.git_record(seal, path)


def comparable(choice):
    a, b, g = choice["J"]
    return {"a": a, "b": b, "r": g, "g": g, "mapped_g": g + 1,
            "template": ((a, b, g), (a, g, g + 1)), "payers": ((a, b), (a, g))}


def failure_on_source(own, supplied):
    if own is None:
        return supplied is None
    if supplied is None:
        return False
    if (own["offer"], own["payer"], own["passes"]) != (tuple(supplied["knot"]), tuple(supplied["intended_payer"]), supplied["passes"]):
        return False
    if "birth" in own and own["birth"] != supplied.get("birth"):
        return False
    if own["reason"] == "unpaid":
        return not supplied["funding"]["original_pair_retained"] and "gate" not in supplied
    return supplied["gate"]["passes"] is False


class SourcePayments(old_issued.FormationAudit):
    """Leave the full physical source census to its separate referee."""

    def __init__(self, base, growth):
        super().__init__(base, growth, "deep")

    def actual_at_j(self, j):
        if j not in self.j_at_source:
            before = self.base + self.births[:j - 1]
            self.j_at_source[j] = introduce(before, self.births[j - 1], self.payers[j - 1])
        arm, choice = self.j_at_source[j]
        if arm is None:
            return "inserted_step_failed", comparable(choice), choice, None
        key = (j, self.age)
        if key not in self.j_through_m:
            self.j_through_m[key] = replay_actual_payers(self.base + self.births[:j], arm,
                                                       self.births[j:self.age], self.payers[j:self.age], j)
        _, _, retained = self.j_through_m[key]
        status = "funded_through_M" if retained["first_failure"] is None else "retained_real_step_failed"
        return status, comparable(choice), choice, retained

    def measure(self, issued):
        self.at_age(issued)
        source = old_issued.source_id(issued)
        index = source["starting_index"]
        need(tuple(source["starting_knot"]) == self.base[index], "A paid source trial omits a different lower law")
        founders = self.found()
        issued_founders = issued["founders"]
        m = self.births[self.age - 1]
        for own, recorded in zip(founders, issued_founders, strict=True):
            need(old_issued.canonical(own) == {k: recorded[k] for k in own}, "An earlier grown operand or raw J release disagrees")
        review = {"source": source, "founders": founders}
        if not any(row["raw_passes"] for row in founders):
            return review | {"status": "J_not_essential" if founders else "no_earlier_grown_operand"}
        ordinary = self.ordinary(index)
        baseline_status = "funded_comparison_source" if ordinary["passes"] else ordinary["status"]
        need(issued["baseline_status"] == baseline_status, "The old chronological M/D comparison changes source eligibility")
        review["baseline_status"] = baseline_status
        review["baseline_trials"] = [{k: trial[k] for k in ("h", "t", "c", "passes")} for trial in ordinary["trials"]]
        if not ordinary["passes"]:
            return review | {"status": ordinary["status"], "payment_boundary": ordinary["lower_chronology"]}
        review["baseline"] = old_issued.comparable_baseline(ordinary, m)
        for i, (own, recorded) in enumerate(zip(founders, issued_founders, strict=True)):
            if not own["raw_passes"]:
                need("status" not in recorded, "A raw J miss was entered as a private source candidate")
                continue
            status, selection, choice, retained = self.actual_at_j(own["founder_birth"])
            need(status == recorded["status"] and old_issued.canonical(selection) == recorded["selection"],
                 "The producer changes the pre-J orientation, switches payer, or misstates private eligibility")
            failure = (retained or {}).get("first_failure")
            if status == "inserted_step_failed":
                failure = choice["writes"][-1] | {"birth": own["founder_birth"], "insert": choice["first_failed_write"]}
            need(failure_on_source(failure, recorded.get("first_failure")), "A historical source comparison payment boundary differs")
            own.update(status=status, selection=selection, source_writes=choice["writes"], first_failure=failure)
            if status == "funded_through_M":
                need(all("status" not in row for row in issued_founders[i+1:]), "The source continued past its first selected founder")
                return review | {"status": "selected", "J_choice": selection,
                                 "founder": {k: own[k] for k in ("grown_name", "founder_birth", "founder_knot", "founder_payer")}}
        return review | {"status": "no_lawful_actual_payer_J_comparison"}


def assemble(base, growth, source_receipt=None):
    decision = growth["decision"]
    births, payers = audit.archived_payers(growth)
    source = decision["source"]
    q = tuple(source["quartet"])
    forbidden = tuple(source["old_excluded"])
    m, d = tuple(source["source_knot"]), tuple(source["starting_knot"])
    j_age = decision["founder"]["founder_birth"]
    need(births[-1] == m and len(births) == source["source_birth"] and base[source["starting_index"]] == d
         and tuple(audit.word_table(base + births[:-1], q)) == exact.ALL4, "The issued formation label points to a different loss")
    independent = audit.read_baseline(base, births, payers, q, source["starting_index"])
    need(independent["passes"] and old_issued.canonical(old_issued.comparable_baseline(independent, m)) == decision["baseline"],
         "The archived three-arm control differs from its own first legal template")
    j, observed = check_introducing_source(base, births, payers, q, forbidden, j_age)
    need(j is not None and observed["g"] == decision["founder"]["grown_name"]
         and old_issued.canonical(comparable(observed["fixed_choice"])) == decision["J_choice"],
         "The frozen two-write comparison cannot independently reach M")
    baseline = audit.baseline_arms(independent)
    if source_receipt is not None:
        claimed = source_receipt["J"]["source"]
        need(claimed["selection"] == decision["J_choice"] and claimed["passes"], "The issued source receipt changes the chosen template")
        issued_attempt, = claimed["attempts"]
        for old, own in zip(issued_attempt["inserted_steps"], observed["fixed_choice"]["writes"], strict=True):
            need(tuple(old["knot"]) == own["offer"] and tuple(old["intended_payer"]) == own["payer"]
                 and old["passes"] and own["passes"], "A source insert does not use its prescribed paid pair and gate")
        exact_steps = observed["retained_to_M"]["steps"]
        for old, own in zip(issued_attempt["retained_steps"], exact_steps, strict=True):
            need(old["birth"] == own["birth"] and tuple(old["intended_payer"]) == own["introducing_comparison"]["payer"]
                 and old["passes"] == own["introducing_comparison"]["passes"], "A sealed older actual payer or gate differs")
    source_families = audit.check_source_tables({**baseline, "omit_J": j}, q, forbidden)
    return baseline, j, {"q": q, "forbidden": forbidden, "m": m, "d": d, "j": observed["J"],
                          "retained_private_source": observed, "source_families": source_families}


def reconcile_sources(donor_seal, enrollment_seal):
    need(previous.git_bytes(DESIGN, DECLARATION) == previous.git_bytes(enrollment_seal, DECLARATION), "The source seal changes its plan")
    grouped, grouped_ref = read(enrollment_seal, "enrollment-summary")
    result = []
    for given in grouped["groups"]:
        g = given["group"]
        donor, donor_ref = read(donor_seal, "donors", g)
        if donor["outcome"] != "selected":
            need(not given.get("selected"), "An exhausted donor is used by a comparison")
            result.append({"group": g, "donor_ref": donor_ref, "status": "unavailable_donor"})
            continue
        physical, physical_ref = read(enrollment_seal, "enrollment", g)
        formed, formation_ref = read(enrollment_seal, "formation-readings", g, True)
        source, source_ref = read(enrollment_seal, "source-control", g, True)
        base = tuple(map(tuple, donor["base"]))
        need(source["enrollment"] == physical_ref and source["formation_readings"] == formation_ref
             and source.get("source_decision") == physical["decision"] == given["selected"]
             and source["stage_sha256"] == physical["stage_sha256"] == previous.stamp(base + tuple(map(tuple, physical["births"]))),
             "The private source and lower donor do not match the enrollment seal")
        checker = SourcePayments(base, physical)
        attempts = []
        for row in formed["attempts"]:
            own = checker.measure(row)
            need(own["status"] == row["status"] and (not attempts or attempts[-1]["status"] != "selected"),
                 f"An independently reached private formation rank differs in group {g}")
            attempts.append(own)
        keys = [(r["source"]["source_birth"], r["source"]["quartet"], r["source"]["old_excluded"], r["source"]["starting_index"])
                for r in attempts]
        need(keys == sorted(keys) and len(keys) == len(set((age, tuple(q), tuple(words), d) for age, q, words, d in keys)),
             "The formed source roster repeats or reorders a registered candidate")
        accepted = physical["decision"]
        if accepted:
            need(attempts and attempts[-1]["status"] == "selected" and
                 all(old_issued.canonical(attempts[-1][key]) == accepted[key] for key in ("source", "founder", "baseline", "J_choice")),
                 "The emitted first source differs from the independent one")
            _, _, receipt = assemble(base, physical, source)
        else:
            need(not any(row["status"] == "selected" for row in attempts), "The formation clock skips a valid independent choice")
            receipt = None
        result.append({"group": g, "donor": donor_ref, "enrollment": physical_ref, "source": source_ref, "formation": formation_ref,
                       "attempts": attempts, "selected": accepted, "source_private_receipts": receipt,
                       "source_statuses": dict(Counter(r["status"] for r in attempts))})
    return {"donor_seal": donor_seal, "enrollment_seal": enrollment_seal, "registered": DESIGN, "rollup": grouped_ref,
            "code_seal": CODE, "groups": result}


def emit(name, report):
    with (HERE / f"{name}.json.gz").open("xb") as out:
        out.write(gzip.compress(previous.encode(report), mtime=0))


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--donors", required=True)
    options.add_argument("--enrollment", required=True)
    args = options.parse_args()
    started = perf_counter()
    report = reconcile_sources(args.donors, args.enrollment)
    emit("source_replay", report)
    early = Counter(r["first_failure"]["reason"] for g in report["groups"] for a in g.get("attempts", ())
                    for r in a["founders"] if r.get("first_failure"))
    result = {g["group"]: {"trials": g.get("source_statuses"), "source": (g.get("selected") or {}).get("source")}
              for g in report["groups"]}
    print(json.dumps({"sources": result, "earlier_J_failure_reasons": early, "seconds": perf_counter() - started}, indent=2))


if __name__ == "__main__":
    main()
