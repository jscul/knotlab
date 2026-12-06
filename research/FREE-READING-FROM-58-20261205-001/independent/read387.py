"""Read only the supplied continuation on the independently authenticated birth-58 fork."""

from collections import Counter

from origin387 import CAP, require, source_cohorts
from score385 import REQUIRED, scan


def measured(case, suffix, payers, *, collect_source=True):
    ordinary = scan(case, suffix, payers, cap=CAP, enforce_stop=False)
    eleven = set(case["roots"])
    require(len(eleven) == 11 and set(REQUIRED) <= eleven, "The declared complete paid comparison is missing a history")
    first = None
    seven_only = []
    for row in ordinary["exact_rows"]:
        all_paid = all(row["all_paid_at_candidate"].values())
        row["B385_seven_primary"] = row["conditions"]["joint_paid"]
        row["B387_eleven_primary"] = row["conditions"]["joint_raw"] and all_paid
        row["all_eleven_paid"] = all_paid
        row["extra_unpaid_roles"] = sorted(role for role, live in row["all_paid_at_candidate"].items() if not live and role not in REQUIRED)
        if row["B387_eleven_primary"] and first is None:
            first = {k: row[k] for k in ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "lost")}
        if row["B385_seven_primary"] and not row["B387_eleven_primary"]:
            seven_only.append({k: row[k] for k in ("birth", "axes", "lost", "extra_unpaid_roles")})
    require(first is None or first["birth"] == len(case["births"]) + len(suffix), "An issued continuation extends past its earliest verified eleven-arm primary")
    paid_tally = Counter()
    for row in ordinary["same_actual_payer_by_birth"]:
        eleven_ok = all(arm.get("uses_recorded_payer", False) for arm in row["paid"].values())
        row["all_eleven_paid"] = eleven_ok
        source = all(row["source_words"][label] for label in ("immediate_R", "D_Q", "J_Q"))
        paid_tally.update(physically_reached=1, all_eleven=eleven_ok, governing_seven=row["all_required_paid"], all_source_words=source,
                          eleven_and_source_words=eleven_ok and source, seven_and_source_words=row["all_required_paid"] and source)
    if collect_source:
        fixed = case["births"]
        ordinary["separate_source_cohorts_by_birth"] = []
        old = None
        for i in range(len(suffix) + 1):
            stage = fixed + suffix[:i]
            cohorts = source_cohorts(case, stage)
            identities = {label: {s: {dest: sorted(data[key]) for dest, key in
                                      (("R", "restores_R"), ("R_with_Q", "restores_R_and_Q"), ("Q", "all_Q_originals"),
                                       ("intact_sibling", "same_original_intact_R_sibling"))}
                                  for s, data in by_sign.items()} for label, by_sign in cohorts.items()}
            if old is not None:
                require(all(set(values) <= set(old[label][sign][mode]) for label, signs in identities.items()
                            for sign, modes in signs.items() for mode, values in modes.items()),
                        "A frozen signed complete-original domain reopens after an appended knot")
            ordinary["separate_source_cohorts_by_birth"].append({"birth": len(stage), "originals": identities})
            old = identities
    return ordinary | {"first_eleven_winner": first, "seven_only_candidates": seven_only, "payment_denominators": paid_tally}


def candidate_histogram(result):
    counts = Counter()
    for prefix in result["same_actual_payer_by_birth"]:
        counts.update((x["before_mask"].bit_count(), x["after_mask"].bit_count()) for x in prefix["panels"])
    return {f"{a}->{b}": n for (a, b), n in sorted(counts.items())}
