"""Independent source-only lock and matched payment on the first actual request."""

import argparse
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = ROOT / "research/PAIRED-SOURCE-GROWTH-20261205-001/payment_audit"
PRIOR_SEAL = "b0532cfeeceda5b346c14f76332eba23f3329cbe"
LOCK = HERE / "source_replay.json.gz"
GROUP, TARGET = 1, 51


for name in ("audit374", "issued374", "birth51"):
    path = PRIOR / f"{name}.py"
    frozen = subprocess.check_output(["git", "show", f"{PRIOR_SEAL}:{path.relative_to(ROOT)}"], cwd=ROOT)
    if path.read_bytes() != frozen:
        raise ValueError(f"The prior independent checker changed: {path}")
sys.path.insert(0, str(PRIOR))
try:
    from audit374 import (archive, audit, comparison_histories, exact, need, original_payers,
                          previous, read_endpoint, replay_branch, table_pair)
    from birth51 import DONORS, OUTCOME, REPEATS, SOURCES, originals
    from issued374 import check_k, m_record, read
finally:
    sys.path.pop(0)


def source_candidates(ordinary, baseline, j, source, missing):
    """Apply the same B371 ordered companion trials independently to each nominated pair."""
    reports, prepared = [], {}
    excluded = set(source["q"]) | set(source["m"]) | set(source["d"])
    for pair in missing:
        unassisted = audit.held(baseline["omit_starting"].paid)
        need(pair not in unassisted and all(pair in audit.held(baseline[name].paid) for name in ("actual", "omit_M")),
             "The source-paid preparation disagrees with the literal unavailable lower pair")
        choice, trials = audit.repair_pair(baseline, pair, excluded)
        receipt = {"pair": pair, "selection": choice, "trials": trials,
                   "status": "source_paid" if choice else "source_supplements_exhausted"}
        if choice is not None:
            revised = audit.baseline_arms(ordinary, (choice,))
            need(all(arm.bare == baseline[name].bare and pair in audit.held(arm.paid) for name, arm in revised.items()),
                 "A supplement changes a retained real law or leaves its pair unavailable")
            need(all(other == pair or other not in audit.held(revised["omit_starting"].paid) for other in missing),
                 "A one-pair supplement also pays the other missing source pair")
            receipt["source_tables"] = audit.check_source_tables(revised | {"omit_J": j}, source["q"], source["forbidden"])
            receipt["stages"] = {name: previous.stamp(arm.paid) for name, arm in revised.items()}
            prepared[pair] = revised
        reports.append(receipt)
    return reports, prepared


def source_only(registration, plan):
    design = previous.git_bytes(registration, plan)
    base, formation, source_record, refs = m_record(DONORS, SOURCES, GROUP)
    unmodified, j, source = archive.assemble(base, formation, source_record)
    births, draws = audit.archived_payers(formation)
    m, d = formation["terminal_birth"], formation["decision"]["source"]["starting_index"]
    need(m == 22 and len(births) == m and tuple(base[d]) == source["d"], "The source lock extends beyond the original M prefix")
    funded = unmodified["omit_starting"].bare
    donors = {pair: [law for law in funded if set(pair) <= set(law)] for pair in combinations(base[d], 2)}
    missing = sorted(pair for pair, hosts in donors.items() if not hosts)
    need(len(missing) == 2, "The preceding one-pair refusal has a different original missing-pair count")
    ordinary = audit.read_baseline(base, births, draws, source["q"], d)
    choices, prepared = source_candidates(ordinary, unmodified, j, source, missing)
    lock = {"registration": registration, "plan": plan, "plan_sha256": sha256(design).hexdigest(), "source_refs": refs,
            "M": m, "D": source["d"], "Q": source["q"], "source_stage_sha256": formation["stage_sha256"],
            "missing_D_pairs": missing, "old_source_status": "requires_exactly_one_missing_D_pair",
            "literal_pair_donors": [{"pair": pair, "knots": hosts} for pair, hosts in donors.items()], "candidates": choices}
    return lock, (base, formation, source, j, unmodified, prepared)


def first_request(base, births, drawn, m, d):
    """Find the first actual payer absent from the literal unsupplemented D cut."""
    full = base + births[:m]
    bare = base[:d] + base[d+1:] + births[:m]
    trials = []
    for birth, (law, pair) in enumerate(zip(births[m:], drawn[m:], strict=True), m+1):
        real = tuple(i for i, candidate in enumerate(full) if set(pair) <= set(candidate))
        cut = tuple(i for i, candidate in enumerate(bare) if set(pair) <= set(candidate))
        need(real and set(pair) < set(law), "A proposed request is not the exact physical payer")
        record = {"birth": birth, "physical_knot": law, "drawn_pair": pair, "actual_donors": real,
                  "unsupplemented_raw_D_donors": cut, "cut_prefix_sha256": previous.stamp(bare)}
        trials.append(record)
        if not cut:
            return record, trials
        full += (law,)
        bare += (law,)
    return None, trials


def after_m(arm, births, drawn, m, actual_at=()):
    choices = original_payers(arm, births[m:], drawn[m:])
    for age in actual_at:
        choices[age-m-1] = arm.names(drawn[age-1])
    return replay_branch(arm, births[m:], drawn[m:], choices, m)


def held_and_used(trace, m, age):
    if age-m-1 >= len(trace["steps"]):
        return None
    row = trace["steps"][age-m-1]
    return {key: row[key] for key in ("birth", "actual_drawn_pair", "mapped_actual_drawn_pair", "actual_pair_held", "actual_pair_used",
                                      "fixed_payer", "physical_aliases", "check")}


def restored_originals(base, births, endpoint, old_stages, new_d, erased):
    """Match the complete old raw cohorts to the same cohorts in the reached paid arms."""
    cohorts = {}
    for label, laws in erased.items():
        raw = tuple(law for law in base + births if law not in laws)
        paid = new_d if label == "omit_D" else old_stages[label].get(len(births))
        cohorts[label] = {}
        for word in endpoint["signs"]:
            real = originals(raw, endpoint["axes"], word)
            lifted = originals(paid.paid, paid.names(endpoint["axes"]), word) if paid else None
            need(len(real) == 20 and (lifted is None or lifted == real), "Adding the requested pair changes a complete restored input set")
            cohorts[label][word] = {"count": len(real), "digest": previous.stamp(sorted(real)), "paid_matched": lifted is not None}
    return cohorts


def matched_intact_at_use(matched, endpoint, q, forbidden, width):
    """Independently check the second intact arm and both D switches against it."""
    if matched is None:
        return None
    axes = endpoint["axes"]
    intact = {}
    for phase, bare in (("before", matched.bare[:-1]), ("after", matched.bare)):
        intact[phase] = {kind: table_pair(bare, matched, names, q, forbidden, phase == "before")
                         for kind, names in (("target", axes), ("Q", q))}
    census = audit.exact_input_counts(matched.paid[:-1], matched.paid, 27, matched.names(axes), endpoint["signs"], axes.index(endpoint["holder"]))
    need(census == endpoint["original_support"], "The newly matched intact arm changes the original cohort")
    for state in endpoint["comparisons"]["omit_D"]["restored"].values():
        pins = exact.read(int(state["raw"], 16), range(width))
        for stage in (matched.paid[:-1], matched.paid):
            with exact.Projection(stage) as intact_cut:
                need(intact_cut.witness(matched.names(range(width)), pins) is None, "Restoring D in the matched intact arm accepts the same real state")
    return intact | {"original_inputs": census}


class SupplementalJ:
    """Keep the old J name map and add the same neutral two writes at its own new name."""

    def __init__(self, original, paid, reserved, x):
        self.original = original
        self.bare = original.bare
        self.paid = paid
        self.reserved = reserved
        self.x = x
        self.offset = original.offset + 1

    def names(self, values):
        return tuple(n if n < self.reserved else n + 1 for n in self.original.names(values))

    def lift(self, state):
        prior = self.original.lift(state)
        lower = (1 << self.reserved) - 1
        return ((prior & lower) | ((prior & ~lower) << 1) | ((1 - ((state >> self.x) & 1)) << self.reserved))

    def append(self, law):
        return SupplementalJ(self.original.append(law), self.paid + (self.names(law),), self.reserved, self.x)


def supplement_j(j, choice):
    z = 1 + max(exact.names(j.paid))
    x, y, c = (choice[n] for n in ("x", "y", "c"))
    xj, yj, cj = j.names((x, y, c))
    before, steps = j.paid, []
    for i, (law, payer) in enumerate(((tuple(sorted((xj, cj, z))), tuple(sorted((xj, cj)))),
                                     (tuple(sorted((xj, yj, z))), (xj, z)))):
        result = audit.step(before, law, z+i, payer)
        steps.append(result)
        if not result["passes"]:
            return None, steps
        before += (law,)
    return SupplementalJ(j, before, z, x), steps


def uniform_diagnostic(base, births, drawn, m, k, trigger, choice, arms, j, d, j_age, source, reading):
    padded_j, j_source = supplement_j(j, choice)
    if padded_j is None:
        return {"status": "J_source_refused", "supplement_J_source_steps": j_source}
    suffix, pairs = births[m:], drawn[m:]
    names = {"keep_M_K": "actual", "omit_M": "omit_M", "omit_D": "omit_starting"}
    preferred = {name: original_payers(arm, suffix, pairs) for name, arm in arms.items()}
    for origin, arm in arms.items():
        preferred[origin][-1] = arm.names(pairs[-1])
        if origin in ("actual", "omit_starting"):
            preferred[origin][trigger-m-1] = arm.names(drawn[trigger-1])
    histories, snapshots = {}, {}
    for name, label in names.items():
        histories[name], snapshots[name] = replay_branch(arms[label], suffix, pairs, preferred[label], m)
    for child, parent in (("omit_K", "keep_M_K"), ("omit_M_K", "omit_M")):
        label = names[parent]
        schedule = preferred[label]
        failure = histories[parent]["first_failure"]
        if failure is not None and failure["birth"] < k:
            histories[child], snapshots[child] = histories[parent], snapshots[parent]
            continue
        if failure is not None:
            i = failure["birth"] - m - 1
            schedule = schedule[:i] + [None] * (len(schedule) - i)
        histories[child], snapshots[child] = replay_branch(arms[label], suffix, pairs, schedule, m, k)
    actual_j = tuple(padded_j.names(pair) for pair in pairs)
    j_trace, snapshots["omit_J"] = replay_branch(padded_j, suffix, pairs, actual_j, m)
    histories["omit_J"] = j_trace | {"steps": [row | {"introducing_comparison": row["check"]} for row in j_trace["steps"]]}
    endpoint = read_endpoint(base, births, m, k, j_age, d, source, reading, histories, snapshots)
    return {"status": "replayed", "supplement_J_source_steps": j_source, "chronology": histories, "endpoint": endpoint,
            "source_tables": audit.check_source_tables(arms | {"omit_J": padded_j}, source["q"], source["forbidden"])}


def replay(registration, plan, source_seal=None):
    locked = LOCK.read_bytes() if source_seal is None else previous.git_bytes(source_seal, str(LOCK.relative_to(ROOT)))
    verified, (base, formation, source, j, unmodified, prepared) = source_only(registration, plan)
    need(previous.encode(verified) == gzip.decompress(locked), "The independent source-only dispositions differ from their lock")
    # No saved physical suffix is opened above this boundary.
    repeat, k_ref = read(REPEATS, "repeat", GROUP)
    later, n_ref = read(OUTCOME, "later", GROUP)
    summary, summary_ref = read(OUTCOME, "summary", GROUP)
    m = formation["terminal_birth"]
    k, _, _, _ = check_k(base, formation, repeat, m, source)
    d = formation["decision"]["source"]["starting_index"]
    j_age = formation["decision"]["founder"]["founder_birth"]
    events = later["accepted_events"][:TARGET]
    births, drawn = audit.archived_payers({"accepted_events": events, "births": later["births"][:TARGET],
                                           "raw": later["raw"][:events[-1]["raw_draw"]], "terminal_birth": TARGET})
    request, candidates = first_request(base, births, drawn, m, d)
    need(request is not None and request["drawn_pair"] in verified["missing_D_pairs"], "No eligible physical request routes this fixed test")
    requested_pair = request["drawn_pair"]
    report = {"registration": registration, "source_receipt_sha256": sha256(locked).hexdigest(), "source_seal": source_seal,
              "records": verified["source_refs"] | {"repeat": k_ref, "later": n_ref, "summary": summary_ref},
              "request": request, "request_prefix": candidates, "M": m, "K": k, "N": TARGET}
    trigger = request["birth"]
    shadow = {str(pair): {label: after_m(arms[label], births[:trigger-1], drawn[:trigger-1], m)[0]
                          for label in ("actual", "omit_starting")} for pair, arms in prepared.items()}
    report["before_request_shadows"] = shadow
    if requested_pair not in prepared:
        return report | {"status": "requested_source_candidate_refused"}
    chosen = prepared[requested_pair]
    regular, regular_stages = comparison_histories(base, births, drawn, m, k, unmodified, j)
    original_d = regular["omit_D"]["first_failure"]
    reading, = [row for row in summary["losses"] if row["birth"] == TARGET and row["full_raw"]]
    old_endpoint = read_endpoint(base, births, m, k, j_age, d, source, reading, regular, regular_stages)
    need(original_d and original_d["birth"] == 41 and not original_d["check"]["funding"]["all"] and not old_endpoint["primary"],
         "The original B374 paid D failure or its alias disposition changes")
    matched, matched_stages = after_m(chosen["actual"], births, drawn, m, (trigger, TARGET))
    repaired_d, repaired_d_stages = after_m(chosen["omit_starting"], births, drawn, m, (trigger, TARGET))
    for label, trace in (("actual", matched), ("omit_starting", repaired_d)):
        preceding = shadow[str(requested_pair)][label]["steps"]
        need(trace["steps"][:len(preceding)] == preceding, "Selecting the actual request changes a pre-request shadow prefix")
    paired_histories = regular | {"omit_D": repaired_d}
    paired_stages = regular_stages | {"omit_D": repaired_d_stages}
    rescued = read_endpoint(base, births, m, k, j_age, d, source, reading, paired_histories, paired_stages)
    width = 1 + max(exact.names(base + births))
    fixed = matched_intact_at_use(matched_stages.get(TARGET), rescued, source["q"], source["forbidden"], width)
    erased = {"omit_M_K": (births[m-1], births[k-1]), "omit_D": (base[d],), "omit_J": (births[j_age-1],)}
    cohorts = restored_originals(base, births, rescued, regular_stages, repaired_d_stages.get(TARGET), erased)
    phases = {age: {"matched_intact": held_and_used(matched, m, age), "matched_D": held_and_used(repaired_d, m, age)}
              for age in (request["birth"], TARGET)}
    matched_actual = all(row and row["actual_pair_used"] for pair in phases.values() for row in pair.values())
    choice, = [row["selection"] for row in verified["candidates"] if row["pair"] == requested_pair]
    diagnostic = uniform_diagnostic(base, births, drawn, m, k, trigger, choice, chosen, j, d, j_age, source, reading)
    uniform = diagnostic.get("endpoint", rescued)
    need(old_endpoint["original_support"] == rescued["original_support"] == uniform["original_support"],
         "A source supplement changes the intact supporting originals")
    return report | {"status": "paid_request" if rescued["primary"] and matched_actual else "requested_branch_failed",
                     "original_D_first_failure": original_d, "original_endpoint": old_endpoint, "paired_paid_endpoint": rescued,
                     "matched_intact": matched, "matched_D": repaired_d, "matched_intact_tables": fixed, "request_and_N_payers": phases,
                     "restored_original_inputs": cohorts, "fully_supplemented": diagnostic}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("source", "later", "pilot"))
    parser.add_argument("--registration")
    parser.add_argument("--plan", default=f"research/{HERE.parent.name}/preregistration.md")
    parser.add_argument("--source-seal")
    args = parser.parse_args()
    if args.phase == "pilot":
        request, seen = first_request(((0, 1, 2), (0, 1, 3)), ((0, 1, 4), (0, 2, 5)), ((0, 1), (0, 2)), 1, 0)
        need(request["birth"] == 2 and len(seen) == 1 and request["drawn_pair"] == (0, 2), "Failed to route the synthetic first missing pair")
        print(json.dumps(request))
        return
    start = perf_counter()
    need(args.registration is not None, "The historical test requires its own immutable registration")
    if args.phase == "source":
        result, _ = source_only(args.registration, args.plan)
        output = LOCK
        overview = {"missing": result["missing_D_pairs"], "candidates": [{"pair": c["pair"], "status": c["status"],
                     "trials": len(c["trials"]), "selection": {k: c["selection"][k] for k in ("x", "y", "c", "z", "laws")} if c["selection"] else None}
                     for c in result["candidates"]]}
    else:
        result = replay(args.registration, args.plan, args.source_seal)
        output = HERE / "later_replay.json.gz"
        overview = {k: result[k] for k in ("status", "request")}
        if "matched_D" in result:
            overview.update(matched_failures={name: (result[name]["first_failure"] or {}).get("birth") for name in ("matched_D", "matched_intact")},
                            all_supplemented_passes=result["fully_supplemented"].get("endpoint", {}).get("primary", False),
                            originals=result["restored_original_inputs"])
    with output.open("xb") as file:
        file.write(gzip.compress(previous.encode(result), mtime=0))
    print(json.dumps(overview | {"seconds": perf_counter() - start}, indent=2))


if __name__ == "__main__":
    main()
