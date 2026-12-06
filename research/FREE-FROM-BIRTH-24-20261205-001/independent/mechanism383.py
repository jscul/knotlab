"""Check the registered flip-28 explanation on fixed literal omitted rosters."""

from functools import cache

from fixed383 import MARK, fixed, require
from relations370 import Project, held, literal_state, mask, obeys, word


HOLDER = 28


@cache
def fixed_pair_table():
    root = fixed()
    q, signs = root["source"]["axes"], root["source"]["forbidden"]
    names = (8, 21, 14, 23)
    both = root["base"] + tuple(k for age, k in enumerate(root["births"], 1) if age not in (20, MARK))
    table = {}
    with Project(both) as state:
        for s, expected in zip(signs, ("0011", "1100"), strict=True):
            words = state.table(names, complement=False, more=held(q, s))
            require(list(words) == [expected], "The two preceding written pairs lack their expected opposing values")
            table[s] = {"ordered_pair_values": expected, "complete_old_state_hex": literal_state(words[expected], both, q, s),
                        "holder_28_with_M_omitted": 1 - int(expected[2]), "holder_28_with_J_omitted": 1 - int(expected[0])}
    return {"old_roster_has_both_20_and_24_omitted": True, "axes_in_M_then_J_order": names, "signed": table}


def modes(base, births):
    root = fixed()
    picked = root["source"]
    j, m = picked["prior_introduction"]["birth"], picked["birth"]
    actual = base + births
    return {"omit_M": actual[:len(base) + m - 1] + actual[len(base) + m:],
            "omit_J": actual[:len(base) + j - 1] + actual[len(base) + j:]}


def flip_bridge(base, births):
    root = fixed()
    q, signs = root["source"]["axes"], root["source"]["forbidden"]
    rosters = modes(base, births)
    result = {}
    for cut, dest in (("omit_M", "omit_J"), ("omit_J", "omit_M")):
        common = set(rosters[cut]).intersection(rosters[dest])
        threatened = {law for law in rosters[dest] if law not in common or HOLDER in law}
        cells = {}
        with Project(rosters[cut]) as query:
            for s in signs:
                before = query.obtain(q, s)
                counterexamples = []
                for law in threatened:
                    for bit in "01":
                        forcing = "".join(str(1 - int(bit)) if v == HOLDER else bit for v in law)
                        witness = query.obtain(q, s, held(law, forcing))
                        if witness is None:
                            continue
                        flipped = witness ^ (1 << HOLDER)
                        require(not obeys(flipped, (mask(law),)) and word(flipped, q) == s,
                                "The counterexample does not violate its recorded Hamming-flip target")
                        counterexamples.append({"violated_law_after_flip": law, "state_before_hex": hex(witness),
                                                "flipped_state_hex": hex(flipped)})
                cells[s] = {"sign_available": before is not None, "any_lawful_state": (literal_state(before, rosters[cut], q, s)
                            if before is not None else None), "every_state_flips_into_other_omission": not counterexamples,
                            "counterexamples": counterexamples}
        result[cut] = cells
    return result


def through_K(births, choice):
    root = fixed()
    base = root["base"]
    require(births[:MARK] == root["births"], "The flip comparison uses a different physical source")
    incidents = [i for i, law in enumerate(births[:MARK], 1) if HOLDER in law]
    require(incidents == [20, 24], "The inherited name has a different pre-mark incident list")
    first = next((i for i, law in enumerate(births[MARK:], MARK + 1) if HOLDER in law), None)
    initial = flip_bridge(base, births[:MARK])
    require(all(row["sign_available"] and row["every_state_flips_into_other_omission"] for c in initial.values() for row in c.values()),
            "Flipping only 28 does not map the two live root omissions exactly")
    boundary = None
    if first:
        early = flip_bridge(base, births[:first - 1])
        require(all(row["every_state_flips_into_other_omission"] for c in early.values() for row in c.values()),
                "An intervening write without 28 breaks the exact paired-state property")
        boundary = {"birth": first, "physical_knot": births[first - 1], "full_pair_before": early,
                    "full_pair_after": flip_bridge(base, births[:first])}
    end = flip_bridge(base, births)
    if choice and first is None:
        require(all(not row["sign_available"] for c in end.values() for row in c.values()),
                "A K with no intervening use of 28 distinguishes the literal paired histories")
    return {"old_incident_births": incidents, "paired_before_new_draws": initial, "first_later_incidence": boundary,
            "terminal_age": len(births), "terminal_source_omissions": end, "fixed_pair_rule": fixed_pair_table()}
