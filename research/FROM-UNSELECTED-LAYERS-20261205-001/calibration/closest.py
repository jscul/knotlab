"""Independently replay the named later readings on the three released repeat histories."""

import argparse
from itertools import product
import json

from pysat.solvers import Minisat22

from eligibility import HERE, data, methods, require


SEAL = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
TICKET = "FROM-UNSELECTED-LAYERS-20261205-001"
FAMILY = f"artifacts/{TICKET}/{TICKET}-E001_free"
CELLS = tuple("".join(v) for v in product("01", repeat=3))
SELECTED = {0: (38, 53), 1: (91,), 2: (121,)}


def table(s, stage, units, axes):
    with Minisat22(bootstrap_with=s.cnf(stage)) as solver:
        result = {}
        for w in CELLS:
            model = s.state(solver, units + s.pins(axes, w), stage)
            if model is not None:
                result[w] = hex(model)
        return result


def signed_cut(s, stage, q, signs, target, tword, qword, law):
    units = s.pins(target, tword)
    outcomes = {}
    for label, extra_units, extra_clauses in (
            ("raw", (), ()), ("forbidden_Q", s.pins(q, qword), ()), ("Q_reimposed", (), s.forbid(q, signs))):
        models = s.projected(stage, units + extra_units, extra_clauses)
        first = None
        if models:
            u = min(models)
            first = {"original": hex(u), "state": hex(models[u]), "Q": s.word(models[u], q),
                     "operands": s.word(models[u], law)}
        outcomes[label] = {"originals": [hex(u) for u in sorted(models)], "example": first}
    support = lambda k: set(outcomes[k]["originals"])
    require(support("raw") == support("forbidden_Q") | support("Q_reimposed"), "input partition differs")
    return {"operands": table(s, stage, units, law), "target_originals": outcomes}


def solo_survival(s, before, after, target, tword, holder):
    pre = s.cnf(before)
    flipped = s.flipped_cnf(s.cnf(after), (holder,))
    allowed = s.projected(before, s.pins(target, tword))
    slot = target.index(holder)
    opposite = s.complement(tword[slot])
    solo_exists, all_solo, example = [], [], None
    with (Minisat22(bootstrap_with=pre + flipped) as one, Minisat22(bootstrap_with=pre) as raw):
        for u in sorted(allowed):
            assumptions = s.pins(s.O, s.word(u, s.O)) + s.pins(target, tword)
            hit = s.state(one, assumptions, before)
            if hit is not None:
                require(s.valid(hit ^ (1 << holder), after), "single change fails literal replay")
                solo_exists.append(u)
            blocked = False
            for law in before:
                if holder not in law:
                    continue
                mates = tuple(v for v in law if v != holder)
                witness = s.state(raw, assumptions + s.pins(mates, opposite * 2), before)
                if witness is not None:
                    blocked = True
                    if example is None:
                        example = {"original": hex(u), "before": hex(witness), "blocking_knot": law}
            if not blocked:
                require(hit is not None, "unblocked state lacks its solo sibling")
                all_solo.append(u)
    return {"originals": len(allowed), "some_solo": len(solo_exists), "all_states_solo": len(all_solo),
            "one_blocked_state": example}


def holder_lineage(s, base, births, selections, reading, arm):
    q, words, index, source_age = selections
    axes, signs, holder, slot, age = reading
    born = next(i for i, k in enumerate(births, 1) if holder in k)
    founder = births[born - 1]
    stages = {u: s.rosters(base, births[:u], index)[arm] for u in (source_age, born - 1, born, age - 1, age)}
    signs_at_source = {}
    for w in signs:
        qword, = (a for a in words if all(a[j] == w[j] for j in range(4) if j != slot))
        fixed = s.pins(q, qword)
        with Minisat22(bootstrap_with=s.cnf(stages[born - 1])) as raw:
            mates = tuple(v for v in founder if v != holder)
            before_mates = ["".join(bits) for bits in product("01", repeat=2)
                            if s.state(raw, fixed + s.pins(mates, bits), stages[born - 1]) is not None]
        seen = None
        changes = []
        for u in range(born, age + 1):
            stage = s.rosters(base, births[:u], index)[arm]
            with Minisat22(bootstrap_with=s.cnf(stage)) as solver:
                possible = [digit for digit in "01" if s.state(solver, fixed + s.pins((holder,), digit), stage) is not None]
            if possible != seen:
                require(seen is None or set(possible) <= set(seen), "an old Q/holder pair reappeared")
                changes.append({"birth": u, "values": possible})
                seen = possible
        support = {i: sorted(s.projected(stage, fixed)) for i, stage in stages.items()}
        signs_at_source[w] = {"Q": qword, "originals_allowing_Q": {i: [hex(u) for u in us] for i, us in support.items()},
                              "founder_other_two": mates, "other_two_before_introduction": before_mates,
                              "founder_signed_words": table(s, stages[born], fixed, founder),
                              "holder_sign_changes_until_candidate": changes}
    return {"arm": arm, "holder_birth": born, "holder_knot": founder, "signs": signs_at_source}


def examine(s, group, receipts):
    donor = data(SEAL, f"{FAMILY}/donors/group-{group}.json", receipts)
    physical = data(SEAL, f"{FAMILY}/intermediate/group-{group}.json", receipts)
    sources = data(SEAL, f"{FAMILY}/sources/group-{group}.json.gz", receipts)
    stop = data(SEAL, f"{FAMILY}/stops/group-{group}.json", receipts)
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, physical["births"]))
    m, k = sources["M"], sources["K"]
    q, qbad = m["Q"], m["Q_words"]
    d, j = m["D_index"], m["J"]
    require(stop["stop"] == "no_N" and sources["N"] is None and stop["end"] == len(births) == k["birth"] + 96,
            "different group or unreleased intermediate study")
    require(donor["base_sha256"] == physical["whole_source_stage"] == s.digest(base), "wrong lower donor")
    events = physical["accepted_events"]
    require(len(births) == len(events) and all(e["birth"] == i and e["knot"] == list(births[i - 1])
            and e["stage_sha256"] == s.digest(base + births[:i]) for i, e in enumerate(events, 1)), "stage SHA mismatch")
    index = s.cut_indices(base, len(births), m["birth"], k["birth"], d, j)
    del index["immediate"]
    result = []
    for age in SELECTED[group]:
        issued, = [a for a in sources["N_attempts"] if a["birth"] == age]
        t, ts, h, slot = issued["axes"], issued["words"], issued["holder"], issued["slot"]
        law = births[age - 1]
        require(tuple(issued["knot"]) == law and h in law and h == t[slot] and h in {v for b in births[:age - 1] for v in b}
                and issued["payer"] == events[age - 1]["held_pair"], "not the exact old-holder draw")
        before = s.rosters(base, births[:age - 1], index)
        after = s.rosters(base, births[:age], index)
        require(s.full_table(before["intact"], t) == list(s.WORDS)
                and sorted(set(s.WORDS) - set(s.full_table(after["intact"], t))) == ts, "wrong physical target change")
        survivors = s.same_input(before["intact"], after["intact"], t, slot, ts)
        cases = {}
        for w in ts:
            qword, = (a for a in qbad if all(a[i] == w[i] for i in range(4) if i != slot))
            cases[w] = {"compatible_Q": qword, "physical_pre_originals": [hex(u) for u in sorted(survivors[w][0])],
                        "physical_siblings": [hex(u) for u in sorted(survivors[w][1])],
                        "physical_solo": solo_survival(s, before["intact"], after["intact"], t, w, h)}
            arms = {}
            for arm in index:
                cells = {key: signed_cut(s, pair[arm], q, qbad, t, w, qword, law)
                         for key, pair in (("before", before), ("after", after))}
                postop = cells["after"]["target_originals"]
                if arm != "intact":
                    prior = issued["cuts"]["omit_M_K" if arm == "MK" else "omit_" + arm]["modes"]
                    require(bool(postop["raw"]["originals"]) == (w in prior["open"]["signed"])
                            and bool(postop["Q_reimposed"]["originals"]) == (w in prior["Q_only"]["signed"]),
                            "sealed verdict contradicts independent solver")
                arms[arm] = cells
            cases[w]["arms"] = arms
        for arm in index:
            for when in ("before", "after"):
                a, b = [cases[w]["arms"][arm][when] for w in ts]
                require({s.complement(v) for v in a["operands"]} == b["operands"].keys(), "signed operand cells differ")
                for kind in ("raw", "forbidden_Q", "Q_reimposed"):
                    lo, hi = [z["target_originals"][kind]["originals"] for z in (a, b)]
                    require({s.ORIGINAL_MASK ^ int(u, 16) for u in lo} == {int(u, 16) for u in hi},
                            "signed original-input projections differ")
        pay = set(issued["payer"])
        donors = [i for i, knot in enumerate(base + births[:age - 1]) if pay <= set(knot)]
        require(donors == events[age - 1]["payer_roster_indices"], "actual payer donors differ")
        result.append({"age": age, "knot": law, "payer": issued["payer"], "payer_roster_indices": donors,
                       "target": t, "words": ts, "holder": h,
                       "issued_paid_arms": {name: {"passes": v["passes"], "used_drawn_pair": v.get("actual_pair_used"),
                                                   "status": v.get("status")} for name, v in issued["payments"]["steps"].items()},
                       "issued_D_route": issued["payments"]["route"], "source_panels": cases})
        if group in (1, 2):
            expl = holder_lineage(s, base, births, (q, qbad, index, m["birth"]), (t, ts, h, slot, age),
                                  "MK" if group == 1 else "D")
            result[-1]["holder_compatibility"] = expl
    return {"group": group, "base_sha256": donor["base_sha256"], "source": m, "repeat": k,
            "starting_knot": base[d], "introducing_knot": births[j - 1],
            "paid_path_first_failures": {arm: {k: row.get(k) for k in ("birth", "knot", "status")}
                                         for arm, row in sources["ancestral_chronology"]["first_failure"].items()},
            "cases": result}


def run():
    refs = {}
    s = methods(refs)
    return {"outcome_seal": SEAL, "groups": [examine(s, g, refs) for g in SELECTED], "receipts": refs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = run()
    encoded = json.dumps(result, separators=(",", ":"), sort_keys=True) + "\n"
    if args.write:
        receipt = HERE / "closest.json"
        if receipt.exists():
            require(receipt.read_text() == encoded, "existing close-case receipt differs")
        else:
            receipt.write_text(encoded)
    print("Verified 38 and 53 on layer 0, 91 on layer 1 and 121 on layer 2 against the eight-group seal.")
