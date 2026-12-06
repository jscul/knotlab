"""Rebuild the independent compressed U source and its complete old-state fibers."""

from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "GROWN-RECURSION-20261205-001"
DESIGN = "42f109facf660b858ab10fb7f527cfeb2ecdf64a"
U_SEAL = "aec7d426c17903902204fac3f81470f8c8ba6cb4"
U_CERTIFICATE = f"proofs/{PARENT}U/{PARENT}U-P001_grown_pair/result.json"
A, START_HOLDER = 36, 44
ODD_PARTNERS, EVEN_PARTNERS = (40, 42), (28, 32, 35)
RETAINED = EVEN_PARTNERS
OLD_AXES = (28, 29, 32, 35)
OLD_MISSING = ("0100", "1011")
SOURCE_AXES = RETAINED + (START_HOLDER,)
OMITTED = (55, 57)
ROLES = ("physical", "omit_D", "omit_J", "omit_54", "fresh_true_54", "fresh_null_54", "omit_58", "fresh_true_58", "fresh_null_58")
LITERAL_ROLES = ("omit_D", "omit_J", "omit_54", "omit_58")
sys.path.insert(0, str(ROOT / "research" / (PARENT + "T") / "independent"))

from science_t import (L_SEAL, N_SEAL, ORIGINALS, artifact, check_layout, checked_append, cohort, digest,
                       equal, fits, gate, knots, layout_names, literal, pairs_in, pins, read, require, sat,
                       state_of, table, width, word)


def save(filename, answer):
    path = HERE / filename
    blob = (json.dumps(answer, separators=(",", ":"), sort_keys=True) + "\n").encode()
    if path.suffix == ".gz":
        blob = gzip.compress(blob, mtime=0)
    path.write_bytes(blob)
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(blob).hexdigest()}


def compressed_rows():
    earlier, ref_l = read(L_SEAL, artifact("L", "free_marks", "sources/group-5.json.gz"))
    later, ref_n = read(N_SEAL, artifact("N", "strict", "suffixes/rep-7/physical.json.gz"))
    end = earlier["origin"]
    base = knots(end["base"])
    events = end["events"] + later["absolute_accepted_events"][:9]
    require(end["birth"] == 49 and len(base) == 32 and len(events) == 58 and base[11] == (4, 12, 23), "The fixed beginning or archived clocks changed")
    rows = {}
    for age, event in enumerate(events, 1):
        require(event["birth"] == age, "The two previously sealed streams do not join in actual age order")
        raw = earlier["raw_through_R"] if age <= 49 else later["raw"]
        local = age if age <= 49 else age - 49
        equal(raw[event["raw_draw"] - 1][:6], (event["raw_draw"], local, event["held_pair"], event["third"], event["knot"], "accepted"),
              "the observed payer, rule and old raw clock before shortening")
        if age in OMITTED:
            continue
        require(44 not in event["knot"], "A retained archived write uses the removed genuinely fresh distinction")
        new = lambda vals: tuple(v - int(v > 44) for v in vals)
        rows[age] = (new(event["knot"]), new(event["held_pair"]), new((event["third"],))[0])
    require(rows[8] == ((12, 24, 28), (12, 24), 28) and rows[54][0] == (23, 28, 35)
            and rows[56] == ((35, 36, 44), (35, 36), 44) and rows[58] == ((29, 35, 44), (35, 44), 29),
            "The archived compressed paying sequence differs")
    return base, rows, (ref_l, ref_n)


def rebuild_paid(base, actual_rows):
    before = base
    positions = {}
    historical_forks = {}
    reserved = set(base[11]) | set(actual_rows[8][0]) | set(OLD_AXES)
    for age, (law, pay, third) in actual_rows.items():
        positions[age] = len(before)
        if age in (54, 58):
            reserved |= set(law)
            if age == 58:
                reserved.add(START_HOLDER)
            anchors = tuple(p for p in sorted(pairs_in(before)) if p[-1] < 27 and reserved.isdisjoint(p))
            d, e = anchors[0]
            require((d, e) == (0, 9), "An inherited private fork has an earlier anchor")
            p, q = width(before), width(before) + 1
            frame = (((d, e, p), (d, e)), ((d, p, q), (d, p)))
            null = (tuple(sorted((third, p, q))), (p, q))
            historical_forks[age] = {"shifts": ((p, 2),), "private_bits": ((p, d, 1), (q, third, 1)), "prep": frame, "neutral": null}
        before += (law,)
    real = before
    cuts = {role: () for role in ROLES} | {"omit_D": (11,), "omit_J": (positions[8],),
            "omit_54": (positions[54],), "fresh_null_54": (positions[54],), "omit_58": (positions[58],), "fresh_null_58": (positions[58],)}
    paid, receipts = {}, {}
    for role, removed in cuts.items():
        stage = literal(base, removed)
        require(gate(stage)["passes"], "An inherited lower comparison fails its independent whole-stage gate")
        intro = role == "omit_J"
        tier = int(role[-2:]) if role.startswith("fresh_") else None
        shifts, private = (((28, 1),), ((28, 12, 1),)) if intro else ((), ())
        if tier:
            shifts = historical_forks[tier]["shifts"]
            private = historical_forks[tier]["private_bits"]
        ledger = []
        for age, (law, payer, _) in actual_rows.items():
            supply = ()
            if intro and age == 8:
                supply = (((12, 24, 28), (12, 24)), ((12, 28, 29), (12, 28)))
            if age == tier:
                fork = historical_forks[tier]
                supply = fork["prep"] + ((fork["neutral"],) if role.startswith("fresh_null") else ())
            if positions[age] not in removed:
                supply += ((layout_names(law, shifts), layout_names(payer, shifts)),)
            for translated, charged in supply:
                stage, check = checked_append(stage, translated, charged)
                require(check["passes"], f"The inherited compressed U comparison {role} fails at archived age {age}")
                ledger.append({"archived_birth": age, "written": translated, "payer": charged, "positions": check["donors"]})
        universal = check_layout(stage, real, removed, shifts, private)
        paid[role] = {"roster": stage, "shifts": shifts, "private_bits": private}
        receipts[role] = {"gate_checks": 1 + len(ledger), "real_roster_sha256": digest(literal(real, removed)),
                          "ordered_paid_sha256": digest(stage), "universal_private_rows": universal, "writes": ledger}
    return real, cuts, paid, historical_forks, receipts


@cache
def source():
    base, rows, inputs = compressed_rows()
    real, cuts, layouts, forks, checks = rebuild_paid(base, rows)
    receipt, ref_u = read(U_SEAL, U_CERTIFICATE)
    expected = [case for case in receipt["cases"] if case["omitted_actual_ages"] == list(OMITTED)]
    require(len(expected) == 1, "The immutable U certificate lacks its two-write case")
    equal(expected[0]["complete_paid_layouts"], layouts, "all nine exact inherited compressed paid rosters, shifts and lifts")
    require(digest(real) == expected[0]["physical_stage_sha256"] == "0d12352dc0b8347fe7c603ab2e340b322945d23cc6cfb3ecd821c6b3acb19cb8"
            and width(real) == 45 and len(real) == 88 and min(A, *RETAINED, *ODD_PARTNERS, START_HOLDER) >= 27,
            "The upper-grown tail or its beginning roster uses different old names")
    require(set(table(real, SOURCE_AXES)) == {f"{i:04b}" for i in range(1, 15)}, "The certified beginning has different signed exclusions")
    return {"real": real, "base": base, "comparison_cuts": cuts, "layouts": layouts, "source_receipts": checks,
            "forks": forks, "archived_rows": rows, "bindings": (*inputs, ref_u)}


def allowed_gate_words_for_new_holder(stage, a, u, odd):
    """Check the first step's projected gate with old-name queries only."""
    current = [(a, u)] if odd is None else [(a, u), (odd, u)]
    written_pairs = {tuple(sorted(p)) for p in current}
    faults = []
    with sat(stage) as old:
        for p in combinations(range(width(stage)), 2):
            for v in ("00", "01", "10", "11"):
                if v == "00" and p in written_pairs:
                    continue
                query = pins(p, v)
                opposite_previous = old.solve(assumptions=query + pins((u,), "1"))
                opposite_partners = old.solve(assumptions=query + pins((a,) if odd is None else (a, odd), "1" if odd is None else "11"))
                if not (opposite_previous or opposite_partners):
                    faults.append({"old_pair": p, "missing_word_with_fresh": v + "0"})
    return faults


def align(role, sign):
    return (SOURCE_AXES, sign * 4) if role == "omit_58" else (OLD_AXES, OLD_MISSING[int(sign)])


def bad_old_state(board, units, axes, expected):
    return next((state_of(board) for bit in pins(axes, expected) if board.solve(assumptions=units + [-bit])), None)


@cache
def sign_fibers(odd):
    """Enumerate on the complete old mode before forgetting non-original values."""
    require(odd in ODD_PARTNERS, "Unknown registered odd partner")
    root = source()
    old = {r: literal(root["real"], root["comparison_cuts"][r]) for r in ("physical", *LITERAL_ROLES)}
    rows, no_bypasses, mates = {}, {}, {}
    for sign in "01":
        reverse = "1" if sign == "0" else "0"
        entries, gaps, mate_counts = {}, {}, {}
        for role, stage in old.items():
            axy = RETAINED + (START_HOLDER, A, odd)
            entries[role] = {m: cohort(stage, pins(axy, sign * 3 + m)) for m in map("".join, product("01", repeat=3))}
            if role == "physical":
                require(all(not states for mode, states in entries[role].items() if mode[0] == sign or mode == reverse + sign * 2),
                        "The intact old state admits a wrong initial value or an unlicensed odd departure")
                continue
            axes, expected = align(role, sign)
            with sat(stage) as board:
                bypass = [bad_old_state(board, pins(RETAINED + (START_HOLDER,), sign * 4), axes, expected),
                          bad_old_state(board, pins(axy, sign * 3 + reverse + sign * 2), axes, expected)]
            require(bypass == [None, None], "One fixed older omission allows a first unlicensed departure")
            gaps[role] = True
            inputs = cohort(stage, pins(SOURCE_AXES, sign * 4))
            require(len(inputs) == {"omit_D": 25, "omit_J": 240, "omit_54": 96, "omit_58": 609}[role], "The guaranteed full original cohort has changed")
            if role == "omit_58":
                require({k for k in root["real"] if START_HOLDER in k} == {(35, 36, 44), (29, 35, 44)}, "The beginning mate no longer follows by flipping only 44")
                certified = {u: (state, state ^ (1 << START_HOLDER)) for u, state in inputs.items()}
                require(all(fits(y, root["real"]) for _, y in certified.values()), "A same-complete-state 44 reversal fails the intact source")
                mate_counts[role] = len(certified)
            elif role in ("omit_54", "omit_J"):
                alternative = cohort(root["real"], pins(SOURCE_AXES, reverse + sign * 3))
                mate_counts[role] = len(inputs.keys() & alternative.keys())
                require(mate_counts[role] == len(inputs), "A designated older fixed-original reversal has no intact witness")
            else:
                mate_counts[role] = 0
        rows[sign], no_bypasses[sign], mates[sign] = entries, gaps, mate_counts
    return {"rows": rows, "verified_ancestral_bypass_exclusions": no_bypasses, "guaranteed_fixed_original_mates": mates}


def union_modes(modes, allowed):
    return set().union(*(modes[m].keys() for m in allowed))


def source_report():
    root = source()
    first = {}
    for role, layout in root["layouts"].items():
        a, u = layout_names((A, START_HOLDER), layout["shifts"])
        stage = layout["roster"]
        require((a, u) in pairs_in(stage), "The first exact tail payer is missing in an inherited comparison")
        pairs = {"introduction": allowed_gate_words_for_new_holder(stage, a, u, None)}
        for y in ODD_PARTNERS:
            pairs[str(y)] = allowed_gate_words_for_new_holder(stage, a, u, layout_names((y,), layout["shifts"])[0])
        require(all(not bad for bad in pairs.values()), "The first real introduction or close has a projected gate obstruction")
        first[role] = pairs
    examples = {}
    for odd in ODD_PARTNERS:
        f = sign_fibers(odd)
        cases = {}
        for sign, values in f["rows"].items():
            modes = values["physical"]
            groups = [union_modes(modes, [mode for mode in modes if mode[1] == x]) for x in "01"]
            on_both = groups[0] & groups[1]
            u = min(on_both)
            pair = [next(states[u] for mode, states in modes.items() if mode[1] == x and u in states) for x in "01"]
            require(len(on_both) == 609 and len(groups[0] | groups[1]) == 611, "The distinct old A values have a different original-input overlap")
            cases[sign] = {"A_cohort_sizes": list(map(len, groups)), "intersection": len(on_both), "union": len(groups[0] | groups[1]),
                           "witness_on_both": {"original": hex(u), "state_A0": hex(pair[0]), "state_A1": hex(pair[1])},
                           "cohorts": [sorted(g) for g in groups], "guaranteed_ancestral_mates": f["guaranteed_fixed_original_mates"][sign]}
        examples[odd] = cases
    with sat(root["real"]) as check:
        require(check.solve(assumptions=pins(RETAINED + (START_HOLDER, A, 43), "000100")), "The unfrozen negative control has no first unlicensed departure")
        invalid = hex(state_of(check))
    return {"design": DESIGN, "U_terminal": U_SEAL, "bindings": root["bindings"], "verified_inherited_paid_paths": root["source_receipts"],
            "first_projection_gate_obstructions": first, "source_complete_original_fibers": examples,
            "anti_control_unregistered_Y43": {"example": invalid, "initial_44": 1, "A_36": 0, "Y_43": 0}, "new_random_draws": 0}


if __name__ == "__main__":
    print(save("source_v.json.gz", source_report()))
