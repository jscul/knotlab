"""Audit the formed source and signed compatibility at the fixed licensed tip."""

from itertools import combinations, product

from origin389 import MARK, OLD_MARK, PARENT_SEAL, Q, R, S, SLOTS, S_WORDS, TIP_RECEIPT, WORDS, origin, read_at, require, save
from original_domain import originals
from paired_reader import cut_rosters
from payment381 import exact_paid_read
from relations370 import FLIP, Project, blocked, held, literal_state, mask, obeys, word
from replay385 import equal
from transfer381 import ORIGINALS, ORIGINAL_MASK, reverse_at


ROUTES = {"remove_65": (S, S_WORDS), "remove_58": (R, WORDS), "omit_D": (Q, WORDS), "omit_J": (Q, WORDS)}
ROLE = {"physical": "intact", "bare_X": "remove_65", "framed_X_true": "intact", "framed_X_neutral": "remove_65",
        "bare_K": "remove_58", "framed_true": "intact", "framed_neutral": "remove_58", "intact_ancestor": "intact",
        "requested_intact": "intact", "omit_D": "omit_D", "omit_J": "omit_J", "omit_M": "omit_M",
        "older_omit_K": "omit_K", "omit_M_K": "omit_M_K"}


def omit(case, births):
    """Each arm removes only its own assigned knot or pair of marked knots."""
    base = case["base"]
    dropped = cut_rosters(base, births, len(births), case["source"], case["repeated"])
    for age in (OLD_MARK, MARK):
        dropped[f"remove_{age}"] = (base + births[:age - 1] + births[age:], (births[age - 1],))
    return base + births, dropped


def original_states(stage, measured, value, clauses=()):
    with Project(stage, clauses) as sat:
        return originals(sat, measured, value)


def pair_switches(stage, removed, target, s, switched, keep, returning):
    """Resolve named grown values on every complete returning original independently."""
    flipped = s[target.index(switched)].translate(FLIP)
    fixed_other = s[target.index(keep)]
    names = (switched, keep)
    result = {}
    with Project(stage) as post:
        for u, model in sorted(returning.items()):
            pins = held(ORIGINALS, word(u, ORIGINALS))
            allowed = {"".join(p): hex(v) for p in product("01", repeat=2)
                       if (v := post.obtain(names, "".join(p), pins)) is not None}
            solo = model ^ (1 << switched)
            require(flipped + fixed_other in allowed and obeys(solo, tuple(map(mask, stage))) and (solo ^ model).bit_count() == 1
                    and solo & ORIGINAL_MASK == u and not obeys(model, (mask(removed),)),
                    "The expected same-original mate does not merely reverse the source's grown distinction")
            result[hex(u)] = {"literal_omission_state": hex(model), "solo_intact_mate": hex(solo), "grown_pair_options_in_intact": allowed,
                              "forced_reverse_even_when_other_released": all(k[0] == flipped for k in allowed)}
    return result


def universal_solo(stage, cut, s, v):
    """A new law removes one equality and all other incident partner pairs allow either value."""
    others = tuple(tuple(n for n in k if n != v) for k in cut if v in k)
    checked = {}
    with Project(cut) as before:
        for pair in others:
            possible = [w for w in ("00", "11") if before.obtain(S, s, held(pair, w)) is not None]
            require(not possible, "A same-signed source state could block the published solo flip")
            checked[str(pair)] = possible
    require(sum(v in k for k in stage) == len(others) + 1, "The exact single-cut source loses more than one incidence")
    return {"retained_incident_partner_pairs": others, "equal_partner_words": checked}


def compare_source(case):
    full, cuts = omit(case, case["births"])
    references = read_at(PARENT_SEAL, TIP_RECEIPT)["evidence"]
    require(all(arm.arm.bare == (full if ROLE[name] == "intact" else cuts[ROLE[name]][0]) for name, arm in case["roots"].items()),
            "A fork comparison retains a different physical law from its literal counterpart")
    filt = {"open": None, "S_only": (S, S_WORDS), "R_only": (R, WORDS), "Q_only": (Q, WORDS)}
    paid = exact_paid_read({k: a.arm for k, a in case["roots"].items()}, S, S_WORDS, filt, only_states=False)
    for role, result in paid.items():
        expected = full if ROLE[role] == "intact" else cuts[ROLE[role]][0]
        for key, blocked_source in filt.items():
            with Project(expected, blocked(*blocked_source) if blocked_source else ()) as tree:
                equal(sorted(tree.table(S)), result["results"][key]["possible"], "each paid fork's full old/new signed projections")
    signed = {}
    for s in S_WORDS:
        each = {}
        for label, (axis, pairs) in ROUTES.items():
            stage, erased = cuts[label]
            returns = original_states(stage, S, s)
            again = original_states(stage, S, s, blocked(axis, pairs))
            require(returns and not again, "A source-restoring state bypasses the named missing relation")
            each[label] = {hex(u): literal_state(v, stage, S, s, erased[0]) for u, v in sorted(returns.items())}
        require(all(set(each[label]).isdisjoint(each[other]) for label, other in combinations(each, 2)),
                "Source restorations overlap on one complete original")
        n = references["signed_original_counts"][s]
        proper = dict(new_immediate=len(each["remove_65"]), new_intact_sibling=len(each["remove_65"]),
                      omit_58=len(each["remove_58"]), omit_D=len(each["omit_D"]), omit_J=len(each["omit_J"]),
                      omit_58_keeps_46_flips_44=len(each["remove_58"]))
        equal(n, proper, "the four signed original source cohorts")
        present = {k: {int(u, 16): int(v, 16) for u, v in cohort.items()} for k, cohort in each.items()}
        immediate = pair_switches(full, cuts["remove_65"][1][0], S, s, 46, 44, present["remove_65"])
        older = pair_switches(full, cuts["remove_58"][1][0], S, s, 44, 46, present["remove_58"])
        forced = sum(v["forced_reverse_even_when_other_released"] for v in immediate.values())
        require(forced == 19 and len(immediate) == 137 and len(older) == 12
                and all(v["forced_reverse_even_when_other_released"] for v in older.values()),
                "Freeing the other grown distinction changes the signed source comparison")
        signed[s] = {"counts": proper, "literal_originals": each, "65_solo_46_mates": immediate,
                     "65_forces_46_even_with_44_released": forced, "58_solo_44_mates": older,
                     "65_all_full_states_allow_solo_46": universal_solo(full, cuts["remove_65"][0], s, 46),
                     "58_all_full_states_allow_solo_44": universal_solo(full, cuts["remove_58"][0], s, 44)}
    return signed, paid


def fork_compatibility(case):
    _, cuts = omit(case, case["births"])
    views = {}
    for slot in SLOTS:
        retained = S[:slot] + S[slot + 1:]
        roles = {}
        possible = {}
        for label, (old, words) in ROUTES.items():
            row = {}
            with Project(cuts[label][0]) as query:
                for old_sign in words:
                    found = {}
                    for w in product("01", repeat=3):
                        code = "".join(w)
                        x = query.obtain(retained, code, held(old, old_sign))
                        if x is not None:
                            found[code] = {"state": hex(x), "original": hex(x & ORIGINAL_MASK), "S": word(x, S)}
                    row[old_sign] = found
            roles[label] = row
            possible[label] = set().union(*(set(s) for s in row.values()))
        joint = sorted(set.intersection(*(possible[k] for k in ROUTES)))
        require(len(joint) == 2, "The held pairs of grown values have no common complementary source pattern")
        scopes = {}
        for k in ("remove_58", "omit_D", "omit_J"):
            old, restricted = ROUTES[k]
            cut = cuts[k][0]
            scopes[k] = {}
            for w in joint:
                checks = {}
                for mode, permitted in (("S", S_WORDS), ("S_bypass", tuple(f"{i:04b}" for i in range(16) if f"{i:04b}" not in S_WORDS))):
                    with Project(cut) as sat:
                        checks[mode] = sum(sat.obtain(retained, w, held(old, a) + held(S, s)) is not None
                                           for a, s in product(restricted, permitted))
                scopes[k][w] = checks
                require(checks["S"] and not checks["S_bypass"], "A retained slot admits an older exclusion without a matching S sign")
        views[slot] = {"retained_names": retained, "signed_source_witnesses": roles, "common_words": joint,
                       "S_bypass_on_older_exclusion_at_common_words": scopes,
                       "possible_h_words": sorted(w[:slot] + bit + w[slot:] for w, bit in product(joint, "01"))}
    return views


if __name__ == "__main__":
    case = origin()
    signed, paid = compare_source(case)
    support = fork_compatibility(case)
    print(save("source65_referee.json.gz", {"source": case["source_evidence"], "exact_originals": signed, "all_paid_projections": paid,
                                             "source_retained_compatibility": support, "earliest_possible_new_holder_use": MARK + 2,
                                             "proposal_draws": 0}, compressed=True))
    print("signed cohorts:", {s: v["counts"] for s, v in signed.items()})
    print("retained words:", {k: v["common_words"] for k, v in support.items()})
