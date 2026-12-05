"""Intersect the separately replayed signed-source, chronology, payer, and reading counts."""

from collections import Counter
import gzip
import json

from physical import BRANCHES, CURRENT, HERE, LATER, blob, require


def uploaded_targets(group):
    """Cross-check the independent direct census against the immutable nominated cases."""
    published = blob(CURRENT, LATER, f"summary/group-{group['group']}.json", {})
    rows = group["prefixes"][1:]
    require(sum(row["direct_readings"] for row in rows) == published["coverage"]["direct_readings"], "direct count")
    def key(age, axes, signs):
        return age, tuple(axes), tuple(signs)
    fresh = {key(row["birth"], c["axes"], c["lost"]): c for row in rows for c in row["full_to_fourteen"]}
    reported = {key(c["birth"], c["axes"], c["signs"]): c for c in published["losses"] if c["direct"] and c["exact_16_to_14"]}
    require(fresh.keys() == reported.keys(), "16-to-14 direct target identities")
    for identity, c in fresh.items():
        known = reported[identity]
        require(c["complete_survival"] == known["all_survive"] and c["full_raw"] == known["full_raw"], "cohort / raw status")
        for i, word in enumerate(c["lost"]):
            r = c["inputs"][word]
            require(known["survivors_and_supports"][i] == [r["surviving_same_input"], r["before_inputs"]], "original cohort")
        require(set(known["restoring_cuts"]) & set(BRANCHES) == {a for a, t in c["cuts"].items() if t["literal"]}, "restored cuts")
        require(set(known["exclusive"]) & set(BRANCHES) ==
                {a for a, t in c["cuts"].items() if t["literal"] and not t["Q_reimposed"]}, "exclusive cuts")
    return len(fresh)


def tally(rows):
    """The denominators here count reached births. Target rows within a birth remain separately visible."""
    tests = {"direct_16_to_14": lambda c: True,
             "direct_some_survival": lambda c: c["any_survival"],
             "direct_every_input_survives": lambda c: c["complete_survival"],
             "every_raw_cut_gate_including_single_omissions": lambda c: c["all_raw_except_survival"],
             "every_raw_cut_gate_and_every_input_survives": lambda c: c["full_raw"],
             "has_any_signed_target_bypass": lambda c: any(t["Q_reimposed"] for t in c["cuts"].values())}
    keys = ["births", "births_with_direct_opportunity", "direct_holders", "direct_readings",
            "all_old_births_with_direct_opportunity", "all_old_direct_readings"]
    keys.extend(label + suffix for label in tests for suffix in ("_births", "_readings"))
    totals = Counter(dict.fromkeys(keys, 0))
    for row in rows:
        h = row["old_direct_holders"]
        cs = row["full_to_fourteen"]
        totals["births"] += 1
        totals["births_with_direct_opportunity"] += bool(h)
        totals["direct_holders"] += len(h)
        totals["direct_readings"] += row["direct_readings"]
        totals["all_old_births_with_direct_opportunity"] += bool(h) and not row["fresh"]
        totals["all_old_direct_readings"] += row["direct_readings"] if not row["fresh"] else 0
        for label, test in tests.items():
            hits = sum(bool(test(c)) for c in cs)
            totals[label + "_readings"] += hits
            totals[label + "_births"] += bool(hits)
    return totals


def intervals(ages):
    result = []
    for age in ages:
        if result and age == result[-1][1] + 1:
            result[-1][1] = age
        else:
            result.append([age, age])
    return result


def join(group, funding):
    """funding maps age to (lawful_through, every_arm_uses_drawn_pair_now), null for the K payer."""
    rows = group["prefixes"]
    require(set(funding) == {v["birth"] for v in rows}, "different payment and literal windows")
    k = rows[0]["birth"]
    require(funding[k][1] is None, "K has no N payer")
    k_snapshot = {"birth": k, "both_Q_signs_by_branch": {s: v[0] is not None for s, v in rows[0]["original_Q_in_cuts"].items()},
                  "all_three_raw": rows[0]["all_three_raw"], "all_six_lawful": funding[k][0],
                  "all_three_and_all_six": rows[0]["all_three_raw"] and funding[k][0]}
    later = rows[1:]
    def raw(r):
        return r["all_three_raw"]
    def lawful(r):
        return funding[r["birth"]][0]
    def common(r):
        return bool(funding[r["birth"]][1])
    for row in later:
        if not funding[row["birth"] - 1][0]:
            require(not lawful(row), "a failed fixed chronology was reopened")
        require(not common(row) or lawful(row), "no through history pays at this birth")
    layers = {"all_reached": later, "all_three_source_omissions": [r for r in later if raw(r)],
              "six_histories_lawful": [r for r in later if lawful(r)],
              "six_histories_lawful_and_actual_pair": [r for r in later if lawful(r) and common(r)],
              "all_three_and_all_six": [r for r in later if raw(r) and lawful(r)],
              "all_three_all_six_and_actual_pair": [r for r in later if raw(r) and lawful(r) and common(r)]}
    counts = {name: tally(items) for name, items in layers.items()}
    return {"group": group["group"], "K": k_snapshot, "end": group["end"],
            "first_original_Q_cut_closure": {name: row["birth"] for name, row in group["first_original_Q_cut_closure"].items()},
            "post_K_intervals": {name: intervals([r["birth"] for r in items]) for name, items in layers.items()},
            "post_K_counts": counts}


def pack(groups):
    totals = {}
    for g in groups:
        for name, counts in g["post_K_counts"].items():
            totals.setdefault(name, Counter()).update(counts)
    return {"K_snapshots": {"reached": len(groups),
                            "all_three_raw": sum(g["K"]["all_three_raw"] for g in groups),
                            "all_six": sum(g["K"]["all_six_lawful"] for g in groups),
                            "both": sum(g["K"]["all_three_and_all_six"] for g in groups)},
            "post_K": totals, "groups": groups}


def get_physical(name):
    return json.loads(gzip.decompress((HERE / name).read_bytes()))


def main():
    import payments

    current = get_physical("physical.json.gz")
    predecessor = get_physical("archived_physical.json.gz")[0]
    old_paid = payments.archived()
    k = old_paid["K"]
    require(old_paid["post_K_actual_pair_births"] == [k + 1, old_paid["end"]]
            and old_paid["post_K_actual_pair_count"] == old_paid["end"] - k, "archived payment span")
    old_source = {k: (old_paid["all_six_lawful_at_K"], old_paid["K_actual_pair_measurement"])}
    old_source.update({age: (True, True) for age in range(k + 1, old_paid["end"] + 1)})
    archive = pack([join(predecessor, old_source)])
    archive["source_payment_check"] = old_paid
    by_age = {r["birth"]: r["full_to_fourteen"] for r in predecessor["prefixes"]}
    require(any(c["holder"] == 28 and c["cuts"]["omit_J"]["Q_reimposed"] and not c["any_survival"]
                for c in by_age[35]), "archived bypass no longer reproduced")
    require(any(c["holder"] == 45 and c["full_raw"] for c in by_age[99]), "archived fully paid positive differs")
    groups = []
    compact_paid = []
    for group in current:
        number = group["group"]
        verified = uploaded_targets(group)
        paid = payments.run(number)
        availability = {i: (r["all_six_lawful_through"], r["all_six_actual_pair_used"]) for i, r in paid["rows"].items()}
        fresh = join(group, availability)
        fresh["matched_producer_direct_16_to_14"] = verified
        before_held = []
        for row in group["prefixes"]:
            r = paid["rows"][row["birth"]]
            require(tuple(r["knot"]) == tuple(row["knot"]) and tuple(r["drawn_pair"]) == tuple(row["drawn_pair"]),
                    "paid and physical birth identities differ")
            if r["all_six_actual_pair_used"]:
                require(r["all_six_actual_pair_held"], "not every paid use held its drawn payer")
            if r["all_six_actual_pair_held"]:
                before_held.append(row["birth"])
        fresh["actual_pair_held_in_all_six_before_birth_intervals"] = intervals(before_held)
        fresh["first_paid_obstruction_by_arm"] = {a: {"birth": f["birth"], "status": f["status"], "knot": f["knot"],
                                                   "fixed_pair": f["fixed_pair"], "drawn_pair": f["drawn_pair"],
                                                   **{c: f[c] for c in ("missing_triple", "missing_word") if c in f}}
                                                  for a, f in paid["first_obstruction"].items()}
        failed = sorted((v["birth"], a, v["status"]) for a, v in fresh["first_paid_obstruction_by_arm"].items())
        fresh["first_lost_paid_comparison"] = [v for v in failed if v[0] == failed[0][0]] if failed else []
        fresh["verified_gate_certificates"] = paid["verified_gate_certificates"]
        known = ["birth", "all_six_lawful_before", "all_six_lawful_through", "all_six_actual_pair_held", "all_six_actual_pair_used"]
        compact_paid.append({"group": number, "sources": paid["sources"], "columns": known,
                             "rows": [[row[field] for field in known] for row in paid["rows"].values()],
                             "first_obstruction": paid["first_obstruction"],
                             "successful_alternative_payments": paid["successful_alternative_payments"]})
        groups.append(fresh)
    record = {"scope": "Fixed reached post-K windows. K is counted separately.",
              "prospective": pack(groups), "archived": archive}
    (HERE / "counts.json").write_text(json.dumps(record, indent=2) + "\n")
    (HERE / "payments.json.gz").write_bytes(gzip.compress((json.dumps(compact_paid, separators=(",", ":")) + "\n").encode(), mtime=0))
    for name in ("prospective", "archived"):
        print(name, record[name]["K_snapshots"])
        for layer, counts in record[name]["post_K"].items():
            print(layer, *(counts.get(k, 0) for k in ("births", "births_with_direct_opportunity", "direct_readings",
                                                     "direct_16_to_14_readings", "direct_every_input_survives_readings")))


if __name__ == "__main__":
    main()
