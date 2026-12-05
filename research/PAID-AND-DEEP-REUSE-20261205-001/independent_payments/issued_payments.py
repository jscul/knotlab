"""Bind the independent payment checker to the registered cohort artifacts."""

import argparse
from collections import Counter
import gzip
from itertools import combinations
import json
from time import perf_counter

from payment_audit import (HERE, archived_payers, baseline_arms, baseline_reader, exact,
                           check_tables_at_use, held, need, neutral_at_J, previous, rebuild_enrollment, repair_pair,
                           replay_suffix, word_table)


TICKET = HERE.parent.name
FAMILY = f"artifacts/{TICKET}/{TICKET}-E001_two_arms"
DECLARATION = f"research/{TICKET}/preregistration.md"
DESIGN = "360999ea067b8600305d8593a3e2b07616526e8a"
SOURCE_FIELDS = ("source_birth", "source_knot", "quartet", "old_excluded", "starting_index", "starting_knot")


def canonical(value):
    return json.loads(previous.encode(value))


def source_id(issued):
    return {key: issued[key] for key in SOURCE_FIELDS}


def read(seal, stem, tag=None, compressed=False):
    path = f"{FAMILY}/{stem}"
    if tag is not None:
        path += f"/{tag}"
    path += ".json.gz" if compressed else ".json"
    return previous.git_record(seal, path)


def comparable_baseline(report, m):
    choice = report["selected"]
    names = ("h", "t", "c", "sponsors", "substitute", "private_names")
    replaced, = set(m) - {choice["h"], choice["t"]}
    return {"replaced": replaced, **{k: choice[k] for k in names}}


def comparable_repair(choice):
    if choice is None:
        return None
    result = {k: choice[k] for k in ("x", "y", "c", "z", "laws")}
    x, c, z = (result[k] for k in ("x", "c", "z"))
    result["required_pairs"] = (tuple(sorted((x, c))), (x, z))
    return result


def comparable_j(receipt):
    chosen = receipt["selected"]
    if chosen is None:
        return None
    a, b = receipt["drawn_pair"]
    return {"a": a, "b": b, "companion": chosen["companion"], "r": receipt["first_private"],
            "p": receipt["second_private"], "mapped_g": receipt["mapped_g"],
            "template": [row["offer"] for row in chosen["steps"]]}


class FormationAudit:
    """Check private formation eligibility on the physically audited source candidates."""

    def __init__(self, base, growth, arm):
        self.base = base
        self.births, self.payers = archived_payers(growth)
        self.arm = arm
        self.readers = {}
        self.j_at_source = {}
        self.j_through_m = {}
        self.release_tables = {}
        self.age, self.q, self.missing = None, None, None

    def at_age(self, row):
        self.age = row["source_birth"]
        self.q = tuple(row["quartet"])
        self.missing = tuple(row["old_excluded"])
        need(0 < self.age <= len(self.births) and tuple(row["source_knot"]) == self.births[self.age - 1],
             "A private formation trial refers to an untaken physical source")

    def ordinary(self, lower):
        if self.age not in self.readers:
            self.readers[self.age] = baseline_reader(self.base, self.births[:self.age], self.payers[:self.age])
        return self.readers[self.age].first_paid(self.q, lower)

    def found(self):
        appearances = []
        for g in self.births[self.age - 1]:
            if g < 27:
                continue
            j = next(i for i, law in enumerate(self.births[:self.age], 1) if g in law)
            if j == self.age:
                continue
            introducing_law = self.births[j - 1]
            need(g == max(introducing_law) and g not in self.payers[j - 1], "An earlier grown operand is not a fresh real introduction")
            key = (j, self.age, self.q)
            if key not in self.release_tables:
                cut = self.base + self.births[:j - 1] + self.births[j:self.age]
                self.release_tables[key] = word_table(cut, self.q)
            restored = all(word in self.release_tables[key] for word in self.missing)
            appearances.append({"grown_name": g, "founder_birth": j, "founder_knot": introducing_law,
                                "founder_payer": self.payers[j - 1], "raw_passes": restored})
        return appearances

    def neutral(self, j):
        if j not in self.j_at_source:
            before = self.base + self.births[:j - 1]
            self.j_at_source[j] = neutral_at_J(before, self.births[j - 1], self.payers[j - 1])
        arm, check = self.j_at_source[j]
        if arm is None:
            return "no_companion_passed_four_inserts", None, check, None
        key = (j, self.age)
        if key not in self.j_through_m:
            physical = self.base + self.births[:j]
            self.j_through_m[key] = replay_suffix(physical, {"omit_J": arm}, self.births[j:self.age], self.payers[j:self.age], j)
        _, _, chronology = self.j_through_m[key]
        status = "funded_through_M" if chronology["first_failure"] is None else "locked_companion_failed_before_M"
        return status, comparable_j(check), check, chronology

    def attempt(self, issued):
        self.at_age(issued)
        index = issued["starting_index"]
        removed = self.base[index]
        m = self.births[self.age - 1]
        need(tuple(issued["starting_knot"]) == removed, "The paid trial moves the starting omission to another law")
        record = {"source": source_id(issued)}
        if self.arm == "paid":
            bare = self.base[:index] + self.base[index + 1:] + self.births[:self.age]
            held_pairs = held(bare)
            missing = [pair for pair in combinations(removed, 2) if pair not in held_pairs]
            need(canonical(missing) == issued["missing_D_pairs"], "The proposed source skips a missing D pair")
            record["missing_D_pairs"] = missing
            if len(missing) != 1:
                return record | {"status": f"missing_D_pairs_{len(missing)}"}
        else:
            founders = self.found()
            records = [{k: row[k] for k in ("grown_name", "founder_birth", "founder_knot", "founder_payer", "raw_passes")}
                       for row in issued["founders"]]
            need(canonical(founders) == records, "The paid enrollment skips an earlier grown operand or gets its signed restoration wrong")
            record["founders"] = founders
            if not any(row["raw_passes"] for row in founders):
                return record | {"status": "J_not_essential" if founders else "no_earlier_grown_operand"}
        ordinary = self.ordinary(index)
        baseline = ordinary["status"]
        need(issued["baseline_status"] == baseline, "The original private enrollment changes a candidate's funding or gate status")
        record["baseline_status"] = baseline
        record["baseline_trials"] = [{k: desc[k] for k in ("h", "t", "c", "passes")} for desc in ordinary["trials"]]
        if not ordinary["passes"]:
            return record | {"status": baseline, "lower_chronology": ordinary["lower_chronology"]}
        record["baseline"] = comparable_baseline(ordinary, m)
        if self.arm == "paid":
            arm = baseline_arms(ordinary)
            fixed, trials = repair_pair(arm, missing[0], set(self.q) | set(m) | set(removed))
            record.update(revised_trials=trials, paid_choice=comparable_repair(fixed), J_choice=None, founder=None)
            return record | {"status": "selected" if fixed else "source_supplements_exhausted"}
        for local, received in zip(founders, issued["founders"], strict=True):
            if not local["raw_passes"]:
                need("status" not in received, "A raw introducing-birth miss was tried as a funded source")
                continue
            status, selection, source_receipt, retained = self.neutral(local["founder_birth"])
            need(status == received["status"] and canonical(selection) == received["selection"],
                 "The neutral companion was changed after the source-only choice")
            local.update(status=status, selection=selection, source_only_trials=source_receipt["attempts"], through_M=retained)
            if status == "funded_through_M":
                identity = {k: local[k] for k in ("grown_name", "founder_birth", "founder_knot", "founder_payer")}
                return record | {"status": "selected", "founder": identity, "J_choice": selection, "paid_choice": record["baseline"]}
        return record | {"status": "no_lawful_J_comparison"}


def reconcile_sources(donor_seal, enrollment_seal):
    need(previous.git_bytes(DESIGN, DECLARATION) == previous.git_bytes(enrollment_seal, DECLARATION),
         "The enrollment seal changes the prospective source rules")
    rollup, ref = read(enrollment_seal, "enrollment-summary")
    summaries = []
    for group in rollup["groups"]:
        arm, index = group["arm"], group["group"]
        tag = f"{arm}-{index}"
        donor, donor_ref = read(donor_seal, "donors", tag)
        if donor["outcome"] != "selected":
            need(not group.get("selected"), "A group without an eligible donor still enrolls a source")
            summaries.append({"arm": arm, "group": index, "donor": donor_ref, "status": "no_donor"})
            continue
        growth, growth_ref = read(enrollment_seal, "enrollment", tag)
        source, source_ref = read(enrollment_seal, "source-control", tag, True)
        formed, formed_ref = read(enrollment_seal, "formation-readings", tag, True)
        base = tuple(map(tuple, donor["base"]))
        need(source["enrollment"] == growth_ref and source["readings"] == formed_ref
             and group["selected"] == growth["decision"] == source.get("source_decision")
             and growth["stage_sha256"] == source["stage_sha256"] == previous.stamp(base + tuple(map(tuple, growth["births"]))),
             "The private source and formation candidate files use a different frozen prefix")
        own = FormationAudit(base, growth, arm)
        attempts = []
        for issued in formed["attempts"]:
            need(not attempts or attempts[-1]["status"] != "selected", "The source scan continued beyond its first accepted private comparison")
            measured = own.attempt(issued)
            need(measured["status"] == issued["status"], f"Private source rank differs in {tag}: {source_id(issued)}")
            attempts.append(measured)
        selected = growth["decision"]
        if selected:
            need(attempts and attempts[-1]["status"] == "selected"
                 and all(canonical(attempts[-1][k]) == selected[k] for k in ("source", "founder", "baseline", "paid_choice", "J_choice")),
                 "The enrolled source differs from the first independent paid acceptance")
            panels, checked = rebuild_enrollment(base, growth, arm)
            projections = checked["source_projections"]
            ordinary = source["paid"]["source"]["baseline"]["selection"]
            need(ordinary == selected["baseline"], "The selected ordinary private receipt changes the initial template")
            if arm == "paid":
                issued_control = source["paid"]["source"]["revised"]
                own_control = checked["revised"]
                trials = lambda rows: [(r["x"], r["c"], r["passes"], r.get("pair_unheld_in")) for r in rows]
                need(trials(issued_control["attempts"]) == trials(own_control["trials"]), "The sealed supplemental ranks differ")
                need(issued_control["source_sha256"] == {name: previous.stamp(arm.paid) for name, arm in panels["revised"].items()},
                     "The revised source arms differ after the independent replay")
            else:
                issued_control = source["J"]["source"]
                own_control = checked["deep"]
                need(issued_control["selection"] == selected["J_choice"] and
                     [r["companion"] for r in issued_control["attempts"]] == [r["companion"] for r in own_control["selection_at_J"]["attempts"]],
                     "The sealed introducing control changes its source-only attempts")
        else:
            need(not attempts or attempts[-1]["status"] != "selected", "An exhausted enrollment omits a lawful earlier source")
            projections = None
        summaries.append({"arm": arm, "group": index, "donor": donor_ref, "enrollment": growth_ref, "paid_source": source_ref,
                          "formation_readings": formed_ref, "private_attempts": attempts, "selected": selected,
                          "source_projections": projections, "statuses": dict(Counter(row["status"] for row in attempts))})
    return {"design": DESIGN, "donor_seal": donor_seal, "enrollment_seal": enrollment_seal, "enrollment_summary": ref,
            "groups": summaries}


def template_failure(trace, final_arms):
    if trace["first_failure"] is None:
        return None
    row = trace["steps"][-1]
    failures = {}
    for label, receipt in row["arms"].items():
        if receipt["passes"]:
            continue
        details = {"payer": receipt["funding"]["chosen"], "offer": receipt["offer"], "reason": receipt["reason"]}
        if receipt.get("gate") is not None:
            gate = receipt["gate"]
            triple, missing = gate["missing_triple"], gate["missing_word"]
            predecessor = final_arms[label].paid
            offer = receipt["offer"]
            with exact.Projection(predecessor) as before, exact.Projection(predecessor + (offer,)) as after:
                signed = {}
                for word in (missing, missing.translate(previous.FLIP)):
                    state = before.witness(triple, word)
                    need(state is not None and after.witness(triple, word) is None,
                         "A refused required word does not disappear at the identified offer")
                    signed[word] = hex(state)
            details["missing_triple"] = triple
            details["before_signed_witnesses"] = signed
        failures[label] = details
    return {"birth": row["birth"], "real_offer": row["real"]["offer"], "real_drawn_pair": row["real"]["payer"],
            "same_real_payers": row["common_real_payers"], "failures": failures}


def earlier_paid_failure(terminal):
    return min((row["birth"] for row in terminal["first_failure"].values()), default=None)


def use_states(loss):
    synonyms = {"omit_source": "omit_M", "omit_lower": "omit_starting", "omit_M": "omit_M", "omit_starting": "omit_starting"}
    saved = {"omit_M": {}, "omit_starting": {}}
    for row in loss["actual_witnesses"]:
        name = synonyms[row.get("cut", row.get("omitted"))]
        sign = row["reading_word"]
        need(sign not in saved[name], "A sealed full-state reception is duplicated")
        saved[name][sign] = row["actual_state_hex"]
    return saved


def check_raw_j(physical, source, loss, deep_use):
    age = source["deep"]["founder_birth"]
    i = len(physical) - loss["birth"] + age - 1
    j = physical[i]
    need(j == source["deep"]["j"], "The raw third cut deletes a different introducing law")
    raw = physical[:i] + physical[i + 1:]
    q = source["q"]
    axes = tuple(loss["axes"])
    clauses = [[-lit for lit in exact.literals(q, word)] for word in source["forbidden"]]
    observed = {}
    with exact.Projection(raw) as cut, exact.Projection(raw, clauses) as reimposed:
        for row in deep_use["J_raw_signs"]:
            word = row["word"]
            returned = cut.witness(axes, word) is not None
            bypass = reimposed.witness(axes, word) is not None
            need(returned == row["restores"] and bypass == row["still_possible_with_Q_reimposed"],
                 "The sealed J restoration or bypass differs from direct exact SAT")
            if returned:
                state = int(row["restored"]["actual_state_hex"], 16)
                need(exact.read(state, axes) == word and exact.read(state, q) == row["restored"]["old_quartet_word"]
                     and all(exact.mixed(state, rule) for rule in raw) and not exact.mixed(state, j),
                     "The sealed J-cut restoration cannot replay as a complete real state")
            observed[word] = {"restores": returned, "bypass": bypass, "state": row["restored"]["actual_state_hex"] if returned else None}
    need(set(observed) == {loss["word"], loss["complement"]}, "The raw J panel omits a complementary sign")
    return observed


def at_birth(source_arms, trace, suffix, age, source_age):
    n = age - source_age
    armed = trace["first_failure"] is None or trace["first_failure"] > age
    if not armed:
        return None, None
    need(0 < n <= len(trace["steps"]), "The sealed use extends beyond its funded prefixes")
    snapshots = dict(source_arms)
    for law in suffix[:n]:
        snapshots = {name: arm.append(law) for name, arm in snapshots.items()}
    rows = trace["steps"][:n]
    return snapshots, {"steps": rows, "first_failure": None,
                       "world_width": max(exact.names(snapshots["actual"].bare)) + 1 if "actual" in snapshots else None}


def reconcile_later(donor_seal, enrollment_seal, outcome_seal, arm, group):
    tag = f"{arm}-{group}"
    donor, donor_ref = read(donor_seal, "donors", tag)
    growth, enrolled_ref = read(enrollment_seal, "enrollment", tag)
    history, history_ref = read(outcome_seal, "later", tag)
    panels, panels_ref = read(outcome_seal, "later-readings", tag, True)
    summary, summary_ref = read(outcome_seal, "summary", tag)
    base = tuple(map(tuple, donor["base"]))
    init, source = rebuild_enrollment(base, growth, arm)
    born, pairs = archived_payers(history)
    source_age = growth["terminal_birth"]
    need(summary == panels["summary"] and summary["decision"] == history["decision"] and summary["selected"] == growth["decision"]
         and history["starting_accepted_position"] == source_age == source["birth"]
         and history["raw"][:len(growth["raw"])] == growth["raw"] and history["births"][:source_age] == growth["births"]
         and history["enrollment_sha256"] == previous.stamp(growth) and len(born) <= source_age + 96,
         "The completed comparison differs from its sealed source, accepted birth clock or stop")
    initial = {"baseline": init["baseline"]}
    if arm == "paid":
        initial["revised"] = init["revised"]
    else:
        initial["J"] = {"omit_J": init["deep"]["omit_J"]}
    starting = base + born[:source_age]
    suffix, suffix_pairs = born[source_age:], pairs[source_age:]
    histories = {}
    failures = {}
    for label, roster in initial.items():
        _, finish, raw = replay_suffix(starting, roster, suffix, suffix_pairs, source_age)
        histories[label] = raw
        failures[label] = template_failure(raw, finish)
        if label == "J":
            issued = panels["J"]["first_paid_failure"]
            already = issued["birth"] if issued is not None else None
        else:
            issued = panels["paid"]["terminal"]["comparisons"][label]
            already = earlier_paid_failure(issued)
        need(raw["first_failure"] == already, f"{tag} {label} first failure differs from independent funding and exact gates")
    results = []
    for reported in summary["uses"]:
        key = reported["use"]
        age, axes, word = (key[name] for name in ("birth", "axes", "word"))
        [reading] = [row for row in panels["readings"] if row["birth"] == age]
        [loss] = [row for row in reading["losses"] if row["axes"] == axes and row["word"] == word]
        signs = (word, key["complement"])
        need(tuple(loss["knot"]) == born[age-1] and loss["original_supports"] == key["original_supports"],
             "The private use is attached to another physical loss or set of original inputs")
        saved = use_states(loss)
        context = {"omit_M": source["m"], "omit_starting": source["d"]}
        results_by_type = {}
        latest = None
        for label in ("baseline", "revised"):
            if label not in histories:
                continue
            rosters, trace = at_birth(initial[label], histories[label], suffix, age, source_age)
            success = bool(trace and trace["steps"][-1]["common_real_payers"])
            need(success == reported[label + "_paid"], f"The full paid chronology disagrees at {tag} birth {age}")
            if success:
                measure = check_tables_at_use(rosters, trace, tuple(axes), source["q"], source["forbidden"], signs,
                                              saved, context, trace["world_width"], census=label == "revised" or arm == "deep",
                                              replaced=key["replaced_slot"])
                counts = measure["original_support"]
                if counts is not None:
                    expected = {row["word"]: (row["before_lost"], row["after_sibling_on_same_original"], row["sibling_word"])
                                for row in key["original_supports"]}
                    need({w: (r["support"], r["survives"], r["sibling"]) for w, r in counts.items()} == expected,
                         "The complete original input support and surviving sibling census differs")
                results_by_type[label] = measure
                latest = trace
        j_report = None
        matched_j = False
        if arm == "deep":
            [j_use] = [row for row in panels["J"]["uses"] if row["birth"] == age and row["axes"] == axes and row["word"] == word]
            physical = base + born[:age]
            actual_j = check_raw_j(physical, source, loss, j_use)
            strict_j = all(row["restores"] and not row["bypass"] for row in actual_j.values())
            j_rosters, replay = at_birth(initial["J"], histories["J"], suffix, age, source_age)
            common = ([] if latest is None or replay is None else
                      [x for x in latest["steps"][-1]["common_real_payers"] if x in replay["steps"][-1]["common_real_payers"]])
            matched_j = bool(common) and strict_j
            need(matched_j == bool(reported["J_paid"]), "The exact common N pair or the paid third comparison disagrees")
            j_report = {"raw": actual_j, "strict_raw": strict_j, "paid": matched_j, "common": common}
            if matched_j:
                baseline_arms_at_use, _ = at_birth(initial["baseline"], histories["baseline"], suffix, age, source_age)
                context["omit_J"] = source["deep"]["j"]
                saved["omit_J"] = {bits: row["state"] for bits, row in actual_j.items()}
                latest["steps"][-1] = {**latest["steps"][-1], "common_real_payers": common}
                results_by_type["deep"] = check_tables_at_use(baseline_arms_at_use | j_rosters, latest, tuple(axes), source["q"],
                                                            source["forbidden"], signs, saved, context, latest["world_width"])
        complete = results_by_type.get("revised" if arm == "paid" else "baseline")
        if complete:
            real = complete["tables"]["actual"]
            if key["exact_16_to_14"]:
                need(len(real["before"]["raw"]) == 16 and len(real["after"]["raw"]) == 14
                     and exact.check_knot(real["after"]["raw"]), "The asserted new canonical reading is a different relation")
                exact.canonical_cli(tuple(real["after"]["raw"]), key["replaced_slot"])
        direct = key["holder"] in born[age - 1]
        needs_all_original = complete and all(r["support"] == r["survives"] > 0 for r in complete["original_support"].values())
        qualifies = bool(complete and direct and key["exact_16_to_14"] and needs_all_original) if arm == "paid" else matched_j
        need(qualifies == reported["qualifies"], "The independent endpoint reaches a different stopping decision")
        results.append({"birth": age, "axes": axes, "lost": signs, "controls": results_by_type, "J": j_report,
                        "direct": direct, "passes": qualifies})
    hits = [r for r in results if r["passes"]]
    elected = summary["decision"]
    if hits:
        need(elected and hits[0]["birth"] == elected["use"]["birth"] and hits[0]["birth"] == len(born)
             and hits[0]["axes"] == elected["use"]["axes"] and hits[0]["lost"][0] == elected["use"]["word"],
             "The first independent paid match is not the sealed stopping case")
    else:
        need(elected is None and len(born) == source_age + 96, "The opened history ends early without a verified success")
    return {"arm": arm, "group": group, "donor": donor_ref, "enrollment": enrolled_ref, "later_history": history_ref,
            "later_readings": panels_ref, "summary": summary_ref, "private_histories": histories, "first_failures": failures,
            "uses": results, "terminal_birth": len(born), "matched_stop": hits[0] if hits else None}


def main():
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--donors", required=True)
    options.add_argument("--enrollment", required=True)
    options.add_argument("--outcome")
    options.add_argument("--arm", choices=("paid", "deep"))
    options.add_argument("--groups", nargs="+", type=int)
    args = options.parse_args()
    started = perf_counter()
    if args.outcome is None:
        need(args.arm is None and args.groups is None, "An arm and groups require the scientific outcome seal")
        report = reconcile_sources(args.donors, args.enrollment)
        name = "source_replay"
        summary = {a: dict(Counter(s for r in report["groups"] if r["arm"] == a for s in (q["status"] for q in r.get("private_attempts", ()))))
                   for a in ("paid", "deep")}
    else:
        need(args.arm and args.groups and args.groups == list(range(len(args.groups))), "Use the opened group prefix in its registered order")
        report = {"design": DESIGN, "donor_seal": args.donors, "enrollment_seal": args.enrollment, "outcome_seal": args.outcome,
                  "groups": [reconcile_later(args.donors, args.enrollment, args.outcome, args.arm, g) for g in args.groups]}
        name = f"{args.arm}_replay"
        summary = {"groups": [{"group": r["group"], "terminal": r["terminal_birth"], "uses": len(r["uses"]),
                               "matched_stop": bool(r["matched_stop"]),
                               "failures": {k: v["birth"] if v else None for k, v in r["first_failures"].items()}} for r in report["groups"]]}
    report["seconds"] = perf_counter() - started
    path = HERE / f"{name}.json.gz"
    with path.open("xb") as handle:
        handle.write(gzip.compress(previous.encode(report) + b"\n", mtime=0))
    print(json.dumps({"artifact": str(path.relative_to(HERE.parent)), "seconds": report["seconds"], **summary}, indent=2))


if __name__ == "__main__":
    main()
