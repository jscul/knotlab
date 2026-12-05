"""Retrospective two-law check on the single sealed group-6 direct near case."""

from itertools import combinations

from actual_comparison import taken_step
from audit_later import read_selected_source
from chronology370 import names, native_pairs
from direct_inputs import path, read_at, require, write
from paid370 import gate
from relations370 import Project, blocked, digest, literal_state, mask, obeys, word


DONORS = "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b"
SOURCES = "ffce4f21f5d5a473a8d9edc598561c3afd1c6fc2"
OUTCOMES = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"


def cut(base, births, through, skipped=()):
    return base + tuple(law for i, law in enumerate(births[:through], 1) if i not in skipped)


def sign_table(roster, axes, words, errors=()):
    with Project(roster, errors) as solver:
        return {w: solver.obtain(axes, w) for w in words}


def first_ladder_exclusion(base, births, m, q, signs):
    earlier = []
    for age in range(m, 23):
        roster = cut(base, births, age, [m])
        rows = sign_table(roster, q, signs)
        require(len({s is None for s in rows.values()}) == 1, "The two complementary Q words disagree on an unpinned deleted prefix")
        earlier.append({"age": age, "law_entering_age": births[age - 1] if age > m else None,
                        "both_excluded": all(s is None for s in rows.values()),
                        "states": {w: literal_state(s, roster, q, w) if s is not None else None for w, s in rows.items()}})
        if earlier[-1]["both_excluded"]:
            break
    require(earlier[-1]["age"] == 22 and earlier[-1]["both_excluded"], "The first replacement loss is not the registered fixed near-case explanation")
    return earlier


def later_signed(base, births, q, excluded, observed, lost):
    rows = {}
    for label, omitted in (("actual", ()), ("omit_18_only", (18,)), ("omit_22_only", (22,)), ("omit_both", (18, 22))):
        raw = cut(base, births, 99, omitted)
        after = sign_table(raw, observed, lost)
        reimposed = sign_table(raw, observed, lost, blocked(q, excluded))
        rows[label] = {"removed_physical_births": omitted, "physical_witnesses": {},
                       "with_old_Q_exclusions": {w: s is not None for w, s in reimposed.items()}, "roster_sha256": digest(raw)}
        for w, s in after.items():
            require((s is not None) == (label == "omit_both"), "The static target words do not need both omitted births")
            require(reimposed[w] is None, "A restored target sign survives the exact earlier Q reimposition")
            if s is not None:
                require(word(s, q) in excluded and not obeys(s, (mask(births[17]),)) and not obeys(s, (mask(births[21]),)),
                        "The signed joint release bypasses one of the required single laws or old Q")
                rows[label]["physical_witnesses"][w] = {"complete_state_hex": literal_state(s, raw, observed, w), "old_Q_word": word(s, q),
                                                         "both_removed_laws_are_equal": [word(s, births[17]), word(s, births[21])]}
    return rows


def omitted_replay(base, births, payers):
    prior = base
    require(gate(prior)["passes"], "The retained starting layer fails its independent whole-stage gate")
    reports = []
    for age, (law, drawn) in enumerate(zip(births[:99], payers[:99], strict=True), 1):
        if age in (18, 22):
            require(set(law) <= names(prior), "An omitted birth changes the fresh-name clock")
            continue
        options = sorted(native_pairs(prior) & set(combinations(law, 2)))
        replayed = taken_step(prior, law, drawn)
        true_prior = base + births[:age - 1]
        true_donors = [{"knot": k, "starting_index": slot if slot < len(base) else None,
                       "real_birth": slot - len(base) + 1 if slot >= len(base) else None}
                      for slot, k in enumerate(true_prior) if set(drawn) < set(k)]
        require(true_donors, "The reported actual payer does not have its claimed original source")
        report = {"real_birth": age, "all_available_real_payers": options, "drawn_payer_donors_in_actual": true_donors, **replayed}
        reports.append(report)
        if not replayed["passes"]:
            break
        prior += (law,)
    failure = None if reports[-1]["passes"] else reports[-1]
    require(failure is None or failure["real_birth"] == 20 and not failure["all_available_real_payers"]
            and [(v["real_birth"], v["knot"]) for v in failure["drawn_payer_donors_in_actual"]] == [(18, births[17])],
            "The actual earlier donor or absence of alternatives in the first payment failure differs")
    return {"required_retained_births": 97, "attempted_retained_births": len(reports), "lawfully_replayed_births": sum(r["passes"] for r in reports),
            "first_failure": failure, "terminal_after_last_lawful_stage_sha256": digest(prior), "all_reached_steps": reports}


def audit():
    base = tuple(map(tuple, read_at(DONORS, path("donors", 6))["base"]))
    formed = read_at(SOURCES, path("enrollment", 6))
    source = read_selected_source(formed)
    issued = read_at(OUTCOMES, path("later", 6))
    births = tuple(map(tuple, issued["births"][:99]))
    payers = tuple(tuple(e["held_pair"]) for e in issued["accepted_events"][:99])
    require(source["birth"] == 18 and births[21] == (6, 13, 21) and tuple(map(tuple, formed["births"])) == births[:18],
            "The static diagnostic changes the fixed source or replacement birth")
    q, excluded = source["axes"], source["forbidden"]
    measured = (0, 1, 45, 10)
    lost = ("0111", "1000")
    return {"scope": "Retrospective on the sealed group-6 near case. Separate from the registered eight-history verdict.",
            "seals": {"donor": DONORS, "source": SOURCES, "outcome": OUTCOMES}, "source_Q": q, "excluded": excluded,
            "actual_M": [18, births[17]], "actual_replacing_birth": [22, births[21]], "N": [99, births[-1]],
            "measured_target": measured, "lost_target_words": lost,
            "unchanged": {"D": source["lower_law"], "J": source["prior_introduction"]["erased"], "actual_N": births[-1]},
            "omit_18_earliest_Q_exclusion": first_ladder_exclusion(base, births, source["birth"], q, excluded),
            "static_keep_N_endpoints": later_signed(base, births, q, excluded, measured, lost),
            "joint_omission_same_drawn_payment_replay": omitted_replay(base, births, payers)}


if __name__ == "__main__":
    result = audit()
    print(write("joint_omissions_diagnostic.json", result))
    print(result["joint_omission_same_drawn_payment_replay"]["first_failure"])
