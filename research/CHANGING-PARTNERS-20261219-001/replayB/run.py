"""Named exact checks of the registered matched triple records."""

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import prod
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-BOTH-20261219-001/replayA"))
from literal_parts import fixed_word, ledger, project_counts, resources, seed_check_and_state


def birth(state, pair, label, paid=True):
    steps = []
    issued = state.birth(tuple(pair), steps, label)
    row = steps[0]
    row["first"] = pair[0]
    row["ordered_price"] = str(Fraction(1, row["eligible"]*row["degrees"][0]) if issued else Fraction(0))
    row["reverse_ordered_price"] = str(Fraction(1, row["eligible"]*row["degrees"][1]) if issued else Fraction(0))
    row["partner_given_first"] = str(Fraction(1, row["degrees"][0]) if issued else Fraction(0))
    assert Fraction(row["price"]) == Fraction(row["ordered_price"])+Fraction(row["reverse_ordered_price"])
    row["pays"] = bool(issued)
    if paid:
        assert issued, row
    return issued, row


def launch(k):
    state, checked = seed_check_and_state()
    q, start = birth(state, (1, 2), "seed birth")
    p = tuple(range(3, 9))
    triples, sixes = [], []
    receipts = [start]
    for _ in range(k):
        new = []
        for i in range(3):
            six, row = birth(state, (p[i], q[i]), "prepare mixed triple")
            new.append(six)
            receipts.append(row)
        triples.extend((p[3:], q[3:]))
        sixes.append(new[2])
        p, q = new[:2]
    sixes.extend((p, q))
    groups = triples+sixes
    assert len(state.factors) == 1
    quality = inspect_factor(state.factors[0], groups, (), len(receipts)&1)
    return state, {"seed_check": checked, "steps": receipts, "triples": triples, "sixes": sixes,
                   "launch_quality": quality}


@cache
def local_counts(width, linked_width=0):
    """Enumerate one mixed group or the four/six relation on literal words."""
    result = [0, 0]
    for a in range(1<<width):
        if not linked_width:
            if 0 < a < (1<<width)-1:
                result[a.bit_count()%2] += 1
            continue
        for b in range(1, (1<<linked_width)-1):
            if 0 < a < (1<<width)-1 or b.bit_count()%2 == 0:
                result[(a.bit_count()+b.bit_count())%2] += 1
    return tuple(result)


def inspect_factor(factor, mixed, linked, sign):
    constrained = list(mixed)+[p for pair in linked for p in pair]
    assert set(n for group in constrained for n in group) == factor.names
    assert sum(map(len, constrained)) == len(factor.names)
    tables = []
    for group in mixed:
        assert all(not fixed_word(factor.root, tuple((n, value) for n in group)) for value in (0, 1))
        tables.append(local_counts(len(group)))
    for r, d in linked:
        assert all(not fixed_word(factor.root, tuple((n, value) for n in d)) for value in (0, 1))
        for value in (0, 1):
            fixed = fixed_word(factor.root, tuple((n, value) for n in r))
            assert project_counts(fixed, d)[1] == 0
        tables.append(local_counts(len(r), len(d)))
    even, odd = 1, 0
    for e, o in tables:
        even, odd = even*e + odd*o, even*o + odd*e
    predicted = (even, odd)[sign]
    assert factor.words == predicted and factor.even_odd[sign] == predicted
    return {"mixed": mixed, "linked": linked, "parity": sign, "word_count": factor.words}


def certificate(state, outside, units, mask, processed, births):
    separate = []
    mixed = list(outside)
    linked = []
    for i, unit in enumerate(units):
        switch = bool(mask>>i&1)
        mixed.append(unit["E"])
        if processed and switch:
            linked.append((unit["R"], unit["D"]))
        else:
            mixed.append(unit["Y"] if switch else unit["X"])
        if switch:
            groups, sign = (unit["X"],), 0
        elif processed:
            groups, sign = (unit["R"], unit["D"]), 1
        else:
            groups, sign = (unit["Y"],), 0
        separate.append(inspect_factor(state.at(groups[0][0]), groups, (), sign))
    sign = ((births%2)+sum(r["parity"] for r in separate))%2
    continuing = inspect_factor(state.at(mixed[0][0]), mixed, linked, sign)
    assert len(state.factors) == len(separate)+1
    assert prod(x["word_count"] for x in [continuing,*separate]) == state.missing()
    return {"continuing": continuing, "separate": separate, "menu": ledger(state)}


def trial(state, a, b, expected):
    _, row = birth(state.copy(), (a, b), "probe", paid=False)
    assert row["pays"] == expected
    return row


def probes(state, units, mask, outside):
    active, first, five = [], [], []
    for i, unit in enumerate(units):
        switch = bool(mask>>i&1)
        x, e, d = [unit[key][0] for key in ("X", "E", "D")]
        first.append(trial(state, x, e, not switch))
        active.append(d if switch else x)
        five.append(e)
    pairs = []
    for i, j in combinations(range(len(units)), 2):
        x, y = units[i]["X"][0], units[j]["X"][0]
        pays = not (mask>>i&1 or mask>>j&1)
        main = trial(state, x, y, pays)
        after = []
        if pays:
            continued = state.copy()
            _, repeated = birth(continued, (x, y), "first-touch meeting")
            assert repeated["price"] == main["price"]
            for r, unit in enumerate(units):
                if r not in (i, j):
                    after.append({"record": r, "test": trial(continued, unit["X"][0], unit["E"][0], not mask>>r&1)})
        pairs.append({"records": (i,j), "first_issues": main, "protected_fives": trial(state, five[i], five[j], True),
                      "active_issue_control": trial(state, active[i], active[j], True), "untouched_records_after": after})
    full = ledger(state)
    record_parts = [len(p["names"]) for p in full["parts"]]
    s = max(record_parts)
    ten_prob = Fraction(10*record_parts.count(10), full["eligible"])
    uncut = [i for i in range(len(units)) if not mask>>i&1]
    same_ready_issue_chance = Fraction(36*len(uncut)*(len(uncut)-1), full["eligible"]*(s-1))
    outside_pair = trial(state, outside[0][0], outside[1][0], True)
    return {"within_record": first, "between_records": pairs, "first_name_in_a_ten": str(ten_prob),
            "all_ordered_eligible_first_issue_crossings": str(same_ready_issue_chance), "outside_trial": outside_pair}


def run_path(launch_state, prepared, mask, order="interleaved", orientation="normal"):
    state = launch_state.copy()
    k = len(prepared["sixes"])-2
    p_list, a_list = prepared["triples"][:k], prepared["sixes"][:k]
    b, c = prepared["sixes"][-2:]
    outside = list(prepared["triples"][k:])+[b,c]
    units, events, outside_receipts, outsiders = [], [], [], []

    def paid(pair, label):
        issue, row = birth(state, pair, label)
        events.append(row)
        return issue

    def service(index):
        pair = ((b[0], c[0]), (b[1], None), (c[1], None))[index]
        if index:
            pair = (pair[0], outsiders[-1][0])
        next_outside = []
        for group in outside:
            tail = tuple(n for n in group if n not in pair)
            if tail:
                next_outside.append(tail)
        issue = paid(pair, f"outside service {index+1}")
        outsiders.append(issue)
        outside[:] = next_outside+[issue]
        outside_receipts.append(events[-1])

    if order == "early":
        for j in range(3):
            service(j)
    for i, (triple, six) in enumerate(zip(p_list, a_list, strict=True)):
        a, t, c_old = triple
        d = six[0]
        if orientation == "triple_swap":
            a, t = t, a
        elif orientation == "release_reverse":
            t, c_old = c_old, t
        inside = bool(mask>>i&1)
        if orientation.startswith("six_first"):
            assert not inside
            if orientation == "six_first_alternate":
                a, c_old = c_old, a
            opening = (d, a)
        else:
            opening = (a, c_old if inside else d)
        x = paid(opening, f"record {i+1} founding")
        if inside:
            assert state.at(x[0]).names == set(x) and state.at(x[0]).even_odd == (30, 0)
        else:
            assert state.at(t).names == {t,c_old} and state.at(t).even_odd == (0, 2)
        units.append({"a": a, "b": t, "c": c_old, "d": d, "E": six[1:], "X": x})
        if not i and order == "interleaved":
            service(0)
    for i, unit in enumerate(units):
        y = paid((unit["b"], unit["d"] if mask>>i&1 else unit["c"]), f"record {i+1} pair returns")
        unit["Y"] = y
        if not mask>>i&1:
            assert state.at(y[0]).names == set(y) and state.at(y[0]).even_odd == (30, 0)
        if not i and order == "interleaved":
            service(1)
    before = certificate(state, outside, units, mask, False, len(prepared["steps"])+len(events))
    for i, unit in enumerate(units):
        unit["D"] = paid(unit["Y"][:2], f"record {i+1} common third payment")
        unit["R"] = unit["Y"][2:]
        if not i and order == "interleaved":
            service(2)
    ready = certificate(state, outside, units, mask, True, len(prepared["steps"])+len(events))
    return {"mask": mask, "order": order, "orientation": orientation, "steps": events, "units": units,
            "outside_receipts": outside_receipts, "before": before, "ready": ready,
            "probes": probes(state, units, mask, outside)}


def factors(cert):
    """Canonical exact descriptions once the literal certificates pass."""
    result = []
    for f in [cert["continuing"], *cert["separate"]]:
        mixed = tuple(sorted(tuple(sorted(g)) for g in f["mixed"]))
        linked = tuple(sorted(tuple(tuple(sorted(g)) for g in p) for p in f["linked"]))
        result.append((mixed, linked, f["parity"], f["word_count"]))
    return tuple(sorted(result))


def under_names(cert, names):
    def shape(slot):
        return tuple(names.get(n,n) for n in slot)

    def transfer(factor):
        return {**factor, "mixed": [shape(g) for g in factor["mixed"]],
                "linked": [(shape(p),shape(q)) for p,q in factor["linked"]]}

    return factors({"continuing": transfer(cert["continuing"]), "separate": [transfer(f) for f in cert["separate"]]})


def verify_masks(rows, k):
    base = rows[0]
    start_size = max(len(p["names"]) for p in base["ready"]["menu"]["parts"])
    actual_before = factors(base["before"])
    by_count = {}
    prefix_masks = []
    for mask, row in enumerate(rows):
        q = mask.bit_count()
        changes = {}
        for i, unit in enumerate(row["units"]):
            if mask>>i&1:
                changes.update(zip(unit["X"], unit["Y"]))
                changes.update(zip(unit["Y"], unit["X"]))
        assert under_names(row["before"], changes) == actual_before
        assert row["ready"]["menu"]["eligible"] == base["ready"]["menu"]["eligible"]
        assert row["ready"]["menu"]["missing"] == base["ready"]["menu"]["missing"] * Fraction(290,279)**q
        sizes = sorted(len(p["names"]) for p in row["ready"]["menu"]["parts"])
        assert sizes == sorted([6]*q + [10]*(k-q) + [start_size+4*q])
        earlier = by_count.setdefault(q, row)
        role_map = {}
        for flag in (0,1):
            groups = [[u for i,u in enumerate(r["units"]) if r["mask"]>>i&1 == flag] for r in (row,earlier)]
            for unit, target in zip(*groups, strict=True):
                for key in ("X", "E", "R", "D"):
                    role_map.update(zip(unit[key],target[key], strict=True))
        assert under_names(row["ready"], role_map) == factors(earlier["ready"])
        for i in range(k):
            if mask>>i&1:
                earlier = rows[mask^(1<<i)]
                for label in (f"record {i+1} founding", f"record {i+1} pair returns", f"record {i+1} common third payment"):
                    a,b = [next(s for s in route["steps"] if s["stage"] == label) for route in (earlier,row)]
                    assert a["first"] == b["first"] and a["eligible"] == b["eligible"]
                    assert (a["ordered_price"] == b["ordered_price"]) == label.endswith("founding")
        assert [(s["pair"],s["issued"]) for s in row["outside_receipts"]] == [(s["pair"],s["issued"]) for s in base["outside_receipts"]]
        prefix_masks.append({"mask": mask, "switched": q, "unmarked_sizes": sizes,
                             "word_ratio": str(Fraction(row["ready"]["menu"]["missing"],base["ready"]["menu"]["missing"]))})
    assert len({tuple(x["unmarked_sizes"]) for x in prefix_masks}) == k+1
    return prefix_masks


def commutation(state, opening, interleaved):
    early = run_path(state, opening, interleaved["mask"], "early")
    old = {step["stage"]: step["issued"] for step in interleaved["steps"]}
    mapping = {a:b for step in early["steps"] for a,b in zip(step["issued"],old[step["stage"]])}
    assert under_names(early["ready"], mapping) == factors(interleaved["ready"])
    return {"early": early, "issue_renaming": sorted(mapping.items()), "same_missing_table": True}


def orientation_controls(state, opening, base):
    result = {}
    for mode in ("triple_swap", "release_reverse"):
        rows = [run_path(state, opening, mask, orientation=mode) for mask in (0, 1)]
        assert all(factors(r["ready"]) == factors(b["ready"]) for r,b in zip(rows,base))
        result[mode] = rows
    rows = [run_path(state, opening, 0, orientation=mode) for mode in ("six_first", "six_first_alternate")]
    assert all(factors(r["ready"]) == factors(base[0]["ready"]) for r in rows)
    assert [r["steps"][0]["first"] for r in rows] == [rows[0]["units"][0]["d"]]*2
    assert [r["units"][0]["b"] for r in rows] == [base[0]["units"][0]["b"]]*2
    result["six_first"] = rows
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("k", type=int, choices=(1,2,3,4))
    parser.add_argument("--mask", type=int, help="time one switch subset without the between-subset checks")
    args = parser.parse_args()
    began = time.monotonic()
    state, opening = launch(args.k)
    if args.mask is not None and not 0 <= args.mask < 1<<args.k:
        parser.error("--mask must fit the number of records")
    if args.mask is not None:
        result = {"k": args.k, "launch": opening, "rows": [run_path(state, opening, args.mask)],
                  "resources": resources(began)}
        print(json.dumps(result,separators=(",",":")))
        return
    rows = [run_path(state, opening, mask) for mask in range(1<<args.k)]
    result = {"k": args.k, "launch": opening, "rows": rows, "mask_comparison": verify_masks(rows,args.k)}
    if args.k in (1,4):
        result["commutation"] = [commutation(state, opening, row) for row in (rows[0],rows[-1])]
    if args.k == 1:
        result["orientations"] = orientation_controls(state, opening, rows)
    result["resources"] = resources(began)
    result["registration_sha256"] = hashlib.sha256((Path(__file__).parents[1]/"usage.md").read_bytes()).hexdigest()
    print(json.dumps(result,separators=(",",":")))


if __name__ == "__main__":
    main()
