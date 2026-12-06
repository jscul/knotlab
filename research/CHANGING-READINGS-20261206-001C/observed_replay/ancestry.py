"""Independently rederive the exact chosen raw path in a split family."""

from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, product
import json
from math import lcm
from random import Random

from physical import payers, require, ternary_gate


def fraction(value):
    return Fraction(*value)


def ratio(value):
    return value.numerator, value.denominator


def digest(document):
    return sha256(json.dumps(document, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def seed_for(seed, *names):
    material = json.dumps((seed, *names), separators=(",", ":")).encode()
    return int.from_bytes(sha256(b"weighted-passing-particles-v1\x00" + material).digest(), "big")


def pair_name(row):
    return tuple(row["payer"]), row["third"]


def find_line(ledger, target):
    """Find ancestral links from the recorded forks and resampling pool, not names."""
    parents = {}
    children = defaultdict(list)
    menus = {}
    for row in ledger:
        kind = row["kind"]
        if kind == "stratify":
            for ordinal, child in enumerate(row["children"]):
                require(child["path"] not in parents, "Duplicate branch identity")
                parents[child["path"]] = (row["path"], row, ordinal)
        elif kind == "resample":
            for ordinal, child in enumerate(row["children"]):
                require(child["child"] not in parents, "A resample repeats a branch identity")
                parents[child["child"]] = (child["parent"], row, ordinal)
        elif kind in ("initial_probe_panel", "prospective_menu_readout"):
            menus[row["path"], row["next_raw"]] = row
        elif kind in ("raw", "first_hit"):
            children[row["path"]].append(row)
    chain = [(target, None, None)]
    while target != "root":
        previous, link, index = parents[target]
        chain.append((previous, link, index))
        target = previous
    return chain[::-1], children, menus


def resampling(family_seed, row, index, parent, mass):
    ancestry = row["parent_masses"]
    weights = [fraction(r["mass"]) for r in ancestry]
    subtotal = sum(weights, Fraction())
    scale = lcm(*(w.denominator for w in weights))
    cumul = list(accumulate(w.numerator * (scale // w.denominator) for w in weights))
    rng = Random(seed_for(family_seed, row["after_phase"], "resampling"))
    picks = [bisect_right(cumul, rng.randrange(cumul[-1])) for _ in row["children"]]
    require(len(weights) == row["ready_count"] and subtotal == fraction(row["ready_mass"]), "The recorded resampling pool changes mass")
    for child, pick in zip(row["children"], picks, strict=True):
        require(child["parent"] == ancestry[pick]["path"] and fraction(child["parent_selection_probability"]) == weights[pick]/subtotal
                and fraction(child["mass"]) == subtotal/len(picks), "An archived resample does not reproduce from its seed")
    choice = row["children"][index]
    require(choice["parent"] == parent and weights[picks[index]] == mass, "Resampling takes another actual parent")
    return fraction(choice["mass"])


def stratified_selection(rng, stage, menu, child, mass):
    alphabet = tuple(sorted(payers(stage)))
    width = max(max(law) for law in stage) + 1
    if menu["kind"] == "initial_probe_panel":
        qualified = tuple(sorted(pair_name(law) for law in menu["verified_qualified"]))
        require(set(qualified) == {pair_name(law) for law in menu["nominees"] if law["actual_qualifier"]},
                "The initial split guide differs from its issued panel")
    else:
        qualified = tuple(sorted(pair_name(law) for law in menu["qualified_spellings_in_raw_order"]))
        require(len(qualified) == menu["qualified"], "The higher split count differs from its exact menu")
    inside = child["path"].endswith("in")
    guide = set(qualified)
    require(len(guide) == len(qualified) and all(p in alphabet and 0 <= name <= width for p, name in guide),
            "The old guide has repeated or unavailable entries")
    denominator = 10 * width * len(alphabet)
    def amount(spelling):
        return width if spelling[1] == width else 9

    guide_mass = Fraction(sum(map(amount, qualified)), denominator)
    branch_mass = guide_mass if inside else 1 - guide_mass
    require(guide_mass == fraction(menu["guide_mass"]) and branch_mass == fraction(child["fraction"]) and branch_mass > 0,
            "The actual stratification changes its exact native mass")
    choices = qualified if inside else tuple(s for s in product(alphabet, range(width+1)) if s not in guide)
    cumulative = list(accumulate(map(amount, choices)))
    chosen = choices[bisect_right(cumulative, rng.randrange(cumulative[-1]))]
    return chosen, inside, guide_mass, branch_mass, len(guide)


def replay(document, target, last_raw):
    start = tuple(tuple(k) for k in document["real_start"])
    require(ternary_gate(start)["passes"], "The saved lower fails its full native law")
    family_seed = document["family_seed"]
    line, traces, menus = find_line(document["ledger"], target)
    stage, mass, pending = start, Fraction(1), None
    raw, events, ancestry, marks, fresh_ages = [], [], [], [], set()
    for path, next_link, next_child in line:
        rng = Random(seed_for(family_seed, path, "native"))
        for row in traces[path]:
            if row["kind"] == "first_hit":
                if row["raw_clock"] <= last_raw:
                    require(row["raw_clock"] == len(raw) and row["mark"]["birth"] == len(events) and fraction(row["mass"]) == mass,
                            "A legacy mark differs from its actual inherited accepted chronology")
                    marks.append({k: row[k] for k in ("phase", "path", "raw_clock", "mark", "mass")})
                continue
            raw_row = row["raw"]
            raw_id, age, raw_pair, third, raw_knot, verdict, legacy_reason = raw_row
            if raw_id > last_raw:
                break
            donors = payers(stage)
            held = tuple(sorted(donors))
            width = max(max(law) for law in stage)+1
            pair, knot = tuple(raw_pair), tuple(raw_knot)
            proposal = row["proposal"]
            native_mass = Fraction(width if third == width else 9, 10 * width * len(held))
            conditioned = None
            if pending:
                menu, child, split = pending
                chosen, inside, guide_mass, branch_mass, count = stratified_selection(rng, stage, menu, child, mass)
                require(proposal["kernel"] == "stratified_once" and proposal["inside_stratum"] == inside
                        and fraction(split["stratum_mass"]) == fraction(proposal["stratum_mass"]) == guide_mass and proposal["stratum_spellings"] == count,
                        "A selected raw spelling uses a different conditional component")
                expected_mass = native_mass / branch_mass
                conditioned = {"inside_legacy_target_guide": inside, "guide_mass": ratio(guide_mass), "conditional_mass": ratio(expected_mass)}
                pending = None
            else:
                drawn = held[rng.randrange(len(held))]
                drawn_third = rng.randrange(width) if rng.randrange(10) < 9 else width
                chosen = drawn, drawn_third
                expected_mass = native_mass
                require(proposal["kernel"] == "baseline", "An unlogged old guide affected this draw")
            require(chosen == (pair, third) and pair in donors and 0 <= third <= width and knot == tuple(sorted((*pair, third)))
                    and raw_id == len(raw)+1 and age == len(events)+1, "The replayed proposal loses its exact seed, stage, or parity")
            require(fraction(proposal["baseline_mass"]) == native_mass and fraction(proposal["proposal_mass"]) == expected_mass
                    and fraction(row["prior_mass"]) == fraction(row["mass"]) == mass and fraction(row["multiplier"]) == 1,
                    "A displayed old proposal probability or branch mass is wrong")
            gate = None
            if third in pair or knot in stage:
                expected = "repeat"
            else:
                gate = ternary_gate(stage + (knot,))
                expected = "accepted" if gate["passes"] else "rejected"
            require(verdict == expected, "The saved raw acceptance fails independent whole-stage verification")
            event = row["accepted_event"]
            if expected == "accepted":
                if third == width:
                    fresh_ages.add(age)
                stage += (knot,)
                require([event["raw_draw"], event["birth"], event["held_pair"], event["third"], event["knot"], event["verdict"], event["gate_reason"]] == raw_row
                        and donors[pair] == event["payer_roster_indices"] and digest(stage) == event["stage_sha256"],
                        "A real accepted event changes its whole stage or its actual paying donor indices")
                events.append(event)
            else:
                require(event is None, "A physical refusal has a birth receipt")
            raw.append({"path": path, "phase": row["phase"], "raw": raw_row, "proposal": proposal,
                        "observed_mass": row["mass"], "physical_gate": gate, "stratification": conditioned})
        if next_link:
            tag = next_link["kind"]
            if tag == "stratify":
                old = fraction(next_link["mass"])
                child = next_link["children"][next_child]
                require((next_link["raw_before"], next_link["birth"], old) == (len(raw), len(events), mass),
                        "The split uses a different accepted/raw predecessor")
                menu = menus[path, len(raw)+1]
                require(menu["held_pair_count"] == len(payers(stage)) and menu["present_names"] == max(max(k) for k in stage)+1,
                        "The old guide measures a different physical stage")
                if "stage_sha256" in menu:
                    require(menu["stage_sha256"] == digest(stage), "A higher menu changes the actual pre-stage")
                pending = menu, child, next_link
                mass *= fraction(child["fraction"])
            else:
                mass = resampling(family_seed, next_link, next_child, path, mass)
            ancestry.append({"parent": path, "kind": tag, "after_raw": len(raw), "after_birth": len(events),
                             "child_mass": ratio(mass), "selected_child": next_child, "record": next_link})
    require(len(raw) == last_raw and not pending, "The replay ends before the sealed closing clock")
    return {"raw": raw, "events": events, "legacy_marks": marks, "lineage": ancestry, "fresh_ages": tuple(sorted(fresh_ages)),
            "terminal_mass": ratio(mass), "stage": stage, "source_family_seed": family_seed}
