"""Independently reconcile the complete G last root with sealed D and G evidence."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
import resource
from subprocess import run
from time import perf_counter

from source397 import (
    D_FINISHED, D_SEAL, G, ROOT, already_scanned, digest, equal, exact_fraction, git_bytes, load, names,
    native_pairs, origin, read_at, require, save,
)
from pilot394 import raw_mass
from score385 import born_clock
from six_replay394 import INVERT, age62_source, compare_menu, witness_proof
from sweep394 import native_static_introduction, offered
from third394 import examine_menu


def bound_inputs(folder, seal, design):
    result = read_at(seal, f"{folder}/result.json")
    binding = read_at(seal, f"{folder}/binding.json")
    equal(binding, result["binding"], "sealed G root, implementation and archived context")
    refs = (binding["design"], binding["code"])
    require(refs[0]["commit"] == design and binding["D_stop"]["commit"] == D_SEAL,
            "The sealed G evidence changes its approved design or preceding D science")
    known = {"design": design, "code": refs[1]["commit"], "science": seal}
    for a, b in ((D_SEAL, design), (design, known["code"]), (known["code"], seal)):
        run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, check=True)
    from hashlib import sha256
    for ref in refs:
        require(sha256(git_bytes(ref["commit"], ref["path"])).hexdigest() == ref["sha256"],
                "A G executing module or stated contract changed after its freeze")
    journal = [json.loads(line) for line in gzip.decompress(git_bytes(seal, f"{folder}/new-introductions.jsonl.gz")).splitlines()]
    equal([r["ordinal"] for r in journal], list(range(17, 185)), "the exact unscored remainder of D's last root")
    require(len(journal) == 168 and result["complete"] and not result["reported_histories_are_observed"] and result["new_draws"] == 0,
            "The G evidence distinguishes an analytic sequence from an observed draw")
    return result, journal, known


def path_events(case, header, raw_i, raw_k, full):
    events = [*header["licensed_offers"], raw_i, raw_k]
    trace, knots, prices = [], [], []
    stage = case["stage"]
    for age, e in enumerate(events, 59):
        law, p, s = tuple(e["knot"]), tuple(e["held_pair"]), e["third"]
        price = raw_mass(stage, p, s)
        require(price["sponsors"] == e["payer_roster_indices"] and age == e["birth"] == e["absolute_birth"]
                and e["local_birth"] == age - 58 and e["birth_offset"] == 58 and not e["drawn"]
                and e["raw_draw"] is None and law not in stage and tuple(sorted((*p, s))) == law
                and (s == len(names(stage)) if age % 2 else s in names(stage)),
                "A qualified physical path changes its fresh-name order, history or raw price")
        prices.append({"birth": age, "payer": p, "third": s, "knot": law, "distinct_pairs": price["held_pairs"],
                       "present_names": price["width"], "exact_raw_mass": price["raw_mass"]})
        trace.append((p, s))
        knots.append(law)
        stage += (law,)
        require(digest(stage) == e["stage_sha256"], "A winning order changes the physical prefix")
    require(stage == full and len(trace) == 6, "A result counts a different shortest six-birth physical history")
    product = Fraction(1)
    for factor in prices:
        product *= Fraction(*factor["exact_raw_mass"])
    return trace, knots, product, prices


def check_qualifier(case, stage, prepared, settings, header, ordinal, row, verified, menu, k, emitted):
    law, payer, third = k
    candidate_key = offered({"knot": emitted["closing_offer"]["knot"], "payer": emitted["closing_offer"]["held_pair"],
                             "third": emitted["closing_offer"]["third"]})
    require(k == candidate_key, "A paid full receipt belongs to a different raw spelling")
    raw_intro, close = row["introduction"]["offer"], emitted["closing_offer"]
    intro = tuple(raw_intro["knot"])
    before = stage + (intro,)
    raw_p, laws, product, factors = path_events(case, header, raw_intro, close, before + (law,))
    narrowed = {"next_use_menu": {"qualified": [menu]}, "witness": emitted, "introduction": row["introduction"],
                "certified_stop_path_raw_mass": exact_fraction(product)}
    mark, signed, checked, weight = witness_proof(stage, before, prepared, intro, narrowed, verified, settings,
                                                  Fraction(*header["path_raw_mass_through_four"]))
    require(weight == product and not set(mark["axes"]) & set(names(case["base"])),
            "Analytic winning spelling fails the path probability or includes an original in the reading")
    originals = names(case["base"])
    ages = born_clock(case["base"], case["births"] + tuple(laws))
    require(set(ages) | originals == names(before + (law,)) and ages[mark["holder"]] == 63 and mark["holder"] in law and
            all(ages[v] < 64 for v in law if v not in originals), "A supposed grown member has no recorded upper introduction before its use")
    points = [{"name": v, "kind": "lower_original"} if v in originals else {"name": v, "kind": "upper_grown", "first_upper_birth": ages[v]}
              for v in law]
    signed_counts = {w: {"complete_intact_siblings": row["intact_siblings"]["cohort"],
                         "literal_return_counts": {label: len(pane["originals"]) for label, pane in row["restorations"].items()},
                         "fixed_original_reversals": {label: pane["count"] for label, pane in row["fixed"].items()}}
                     for w, row in signed["signed"].items()}
    return {"prefix_rank": 109, "fresh_intro_rank": ordinal, "from_D_seal": ordinal <= 16, "spelling_identity": raw_p, "steps": factors,
            "raw_mass": exact_fraction(weight), "law": law, "payer": payer, "third": third, "mark": mark, "participant_origins": points,
            "upper_grown_participants": sum(v in ages for v in law), "upper_grown_payer_participants": sum(v in ages for v in payer),
            "qualifying_panels": [(mark["holder"], mark["slot"], tuple(mark["axes"]), tuple(sorted(mark["words"])))],
            "checked": checked, "signed_counts": signed_counts, "full_signed_proof": signed}


def totals(rows):
    def distinct(rows):
        full_spells = {tuple((tuple(p), t) for p, t in r["spelling_identity"]) for r in rows}
        complete_knots = {tuple(tuple(x["knot"]) for x in r["steps"]) for r in rows}
        fins = {(tuple(r["law"]), tuple(r["payer"]), r["third"]) for r in rows}
        unique_fins = {tuple(r["law"]) for r in rows}
        require(len(full_spells) == len(rows), "Several signed panels or aliased objects count the same full raw sequence")
        return {"payer_labelled_routes": len(full_spells), "law_only_routes": len(complete_knots),
                "extra_payer_alias_routes": len(full_spells) - len(complete_knots), "distinct_final_spellings": len(fins),
                "distinct_final_laws": len(unique_fins)}
    summary, final = {}, defaultdict(list)
    for category in range(4):
        group = [r for r in rows if r["upper_grown_participants"] == category]
        summary[category] = distinct(group) | {"raw_mass": exact_fraction(sum((Fraction(*r["raw_mass"]) for r in group), Fraction())),
                                              "payer_origin_counts": dict(Counter(r["upper_grown_payer_participants"] for r in group))}
    for r in rows:
        final[(tuple(r["law"]), tuple(r["payer"]), r["third"])].append(Fraction(*r["raw_mass"]))
    return distinct(rows) | {"by_number_of_upper_grown_final_participants": summary,
                             "total_exact_raw_mass": exact_fraction(sum((Fraction(*r["raw_mass"]) for r in rows), Fraction())),
                             "by_final_spelling": [{"law": law, "payer": p, "third": t, "path_count": len(xs),
                                                    "raw_mass": exact_fraction(sum(xs, Fraction()))} for (law, p, t), xs in sorted(final.items())],
                             "fully_grown_knot_and_reading": any(r["upper_grown_participants"] == 3 for r in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design", required=True)
    parser.add_argument("--seal", required=True)
    parser.add_argument("--folder", required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    start = perf_counter()
    issue, last_rows, seals = bound_inputs(args.folder, args.seal, args.design)
    previous, d_stop, branches, _, watched = load()
    case = origin()
    before = perf_counter()
    saved_old = already_scanned(d_stop, branches, case)
    old_path = saved_old["old_qualified"][0]
    equal((old_path["all_grown"], old_path["original_members"], old_path["raw_path_mass"]),
          (False, [4, 26], d_stop["verified_first_stop_raw_mass"]), "the original membership of D's only declared prior qualification")
    old = saved_old["last_root"]
    key, q1, q2 = branches[-1]
    stage, arms, settings, base_mass = age62_source(case, previous, key, q1, q2, old["header"])
    roster = sorted(native_pairs(stage))
    equal(len(roster), 184, "the independently reconstructed last-root available pairs")
    rows = old["rows"] + last_rows
    known, file_rows = [], []
    counters = Counter()
    for i, (payer, row) in enumerate(zip(roster, rows, strict=True), 1):
        start_one = perf_counter()
        require(row["ordinal"] == i, "G's full last root has an unrecorded or reordered row")
        issue_intro = dict(row["introduction"])
        issue_intro["payments"] = {INVERT.get(k, k): v for k, v in issue_intro["payments"].items()}
        k, raw, flags, prep, sat = native_static_introduction(stage, arms, 63, payer, issue_intro, crosscheck_all=True)
        all_paid = all(flags.values())
        counters.update(replayed_introductions=1, physical_fresh=flags["physical"], fully_paid_fresh=all_paid, paid_arm_matches=len(flags),
                        paid_intro_SAT_gates=sat)
        if i > 16:
            counters.update(new_physically_legal=flags["physical"], new_fully_paid=all_paid)
        exact = row["next_use_menu"]
        new = []
        if all_paid:
            before_knot = stage + (k,)
            expect = examine_menu(before_knot, prep, settings, k[-1])
            n, p = len(names(before_knot)), len(native_pairs(before_knot))
            equal((exact["width"], exact["distinct_held_pairs"], exact["pre_stage_sha256"], exact["old_payable_aliases"]),
                  (n, p, digest(before_knot), p * (n - 2) - 3 * len(before_knot)), "each paid predecessor and old pair/third denominator")
            compare_menu(expect, exact)
            source_qualified = sorted(exact["qualified"], key=offered)
            recorded = row["witnesses"] if i > 16 else ([row["witness"]] if row["witness"] is not None else [])
            equal(sorted(offered({"knot": w["closing_offer"]["knot"], "payer": w["closing_offer"]["held_pair"],
                                  "third": w["closing_offer"]["third"]}) for w in recorded),
                  sorted(offered(q) for q in source_qualified), "one detailed native witness per qualified spelling")
            lookup = {(tuple(w["closing_offer"]["knot"]), tuple(w["closing_offer"]["held_pair"]), w["closing_offer"]["third"]): w for w in recorded}
            for q in source_qualified:
                key0 = offered(q)
                new.append(check_qualifier(case, stage, prep, settings, old["header"], i, row, expect, q, key0, lookup[key0]))
            weighted = sum((Fraction(*w["raw_mass"]) for w in new), Fraction())
            check = base_mass * Fraction(*raw["raw_mass"]) * Fraction(*expect["raw_mass"])
            equal(exact_fraction(weighted), exact_fraction(check), "exact weighted sum of the independently capped menu")
            if i <= 16:
                equal(row["qualified_menu_raw_mass"], exact_fraction(weighted), "agreement with the old D prefix")
            known.extend(new)
        else:
            require(exact is None and not row.get("witnesses") and not row.get("witness"), "An already unpaid comparison gains a qualifying history")
        file_rows.append({"ordinal": i, "payer": payer, "physical": flags["physical"], "all_paid": all_paid,
                          "paid_closings": [(r["law"], r["payer"], r["third"]) for r in new], "seconds": round(perf_counter() - start_one, 4)})
    new_def = [r for r in known if not r["from_D_seal"]]
    summary = totals(known)
    equal((issue["total_introductions"], issue["archived_introductions"], issue["new_introductions"], issue["archived_qualifiers"],
           issue["new_qualifiers"], issue["new_physically_legal_introductions"], issue["new_fully_paid_introductions"], issue["originals"]),
          (19862 + len(last_rows), 19862, len(last_rows), 1, len(new_def), counters["new_physically_legal"],
           counters["new_fully_paid"], sorted(names(case["base"]))), "all window denominators and physical original identities")
    equal(issue["summary"], summary, "full six-path exact raw mass and native classification")
    keys = [tuple((tuple(x), v) for x, v in r["spelling_identity"]) for r in known]
    reports = {tuple((tuple(x), v) for x, v in r["spelling_identity"]): r for r in issue["qualifiers"]}
    equal(sorted(keys), sorted(reports), "every exact six-birth spelling and no extra posterior conditioning")
    for key, detailed in zip(keys, known, strict=True):
        q = reports[key]
        equal({k: detailed[k] for k in q}, q, "first upper births, actual final payer, law identity and word selection in every claimed positive")
    compact = {"seals": seals, "prior_scientific_status_of_first_108": saved_old["earlier_science_authority"],
               "known_prior_qualified": old_path, "full_last_root_counters": counters, "all_routes": known,
               "summary": summary, "order": file_rows, "old_science_before_last_tail": watched["earlier_complete_roots"],
               "new_random_draws": 0, "seconds": {"start_rebuild": before - start, "whole": perf_counter() - start}}
    print(save("replay_referee.json.gz", compact, compress=True))
    print(dict(counters), summary)


if __name__ == "__main__":
    main()
