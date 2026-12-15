"""Compare the independently calculated seven-birth tables and the matched rival."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "SELF-ORGANIZE-20261214-001/referee-R1"
sys.path.insert(0, str(PRIOR))
from literal_histories import Diagram, History, SEED


ORDER = ("AA", "AB", "BA", "BB")
FIRST = ((14, 20), (14, 5))


def read(name):
    return json.loads((HERE / name).read_text())


def delta(values):
    aa, ab, ba, bb = map(Fraction, values)
    return aa - ab - ba + bb


def panel_values(record, event):
    return [record["conditional"][key][event] for key in ORDER]


def check_private_orders():
    tapes = json.loads((PRIOR / "joined_short.json").read_text())["ways"]
    tested = 0
    for key in ORDER:
        tape = tapes[key]["tape"]
        d = Diagram()
        h = History(d.primitive(SEED), frozenset(SEED))
        for pair in tape[:2]:
            h = h.after(d, tuple(pair))
        supports = [set(range(9, 15)), set(range(15, 21))]
        for i in range(2, 6):
            support = supports[(i - 2) // 2]
            assert set(tape[i]) <= support
            support.difference_update(tape[i])
            support.update(range(9 + 6 * i, 15 + 6 * i))
        assert supports[0].isdisjoint(supports[1])
        roots = set()
        for left_slots in combinations(range(4), 2):
            left, right = iter((2, 3)), iter((4, 5))
            root = h.allowed
            for pos in range(4):
                i = next(left) if pos in left_slots else next(right)
                pair = tuple(tape[i])
                assert d.meet(root, pair)
                fresh = tuple(range(9 + 6 * i, 15 + 6 * i))
                root = d.exists(d.and_(root, d.primitive(pair + fresh)), set(pair))
            assert d.meet(root, (13, 19))
            roots.add(root)
            tested += 1
        assert len(roots) == 1
    return tested


def main():
    private_orders = check_private_orders()
    prefixes = read("prefixes.json")
    seven, = read("seven.json")
    physical = read("physical.json")
    rivals = read("rival.json")
    matching_cuts = [r["births_so_far"] for r in prefixes if r["same_complete_named_menu"]]
    earliest = next(r for r in prefixes if r["same_complete_named_menu"] and Fraction(r["mixed_difference"]))
    assert earliest["rows"] == seven["rows"] and earliest["births_so_far"] == 7
    assert physical["two_draw"] == seven["two_draw"]
    assert all(v["pairs"] == 630 and v["parts"] == [36] for v in earliest["rows"].values())

    first = seven["first_draw_classes"]
    assert sum(r["multiplicity"] for r in first) == 630
    assert sum(Fraction(r["mass"]) for r in first) == 1
    joint = [r for r in first if delta(panel_values(r, "E1"))]
    assert len(joint) == 1 and joint[0]["multiplicity"] == 1
    assert set(joint[0]["pair"]) == set(FIRST[0])
    selected = [next(r for r in first if set(r["pair"]) == set(pair)) for pair in FIRST]

    names = {"E2": "second_old_loss", "fresh_old": "second_first_receipt_and_older_loss",
             "E2_spends_one_first_receipt": "second_old_loss_spending_one_first_receipt"}
    for key in ORDER:
        for i, row in enumerate(rivals[key]):
            assert tuple(row["first_payment"]) == FIRST[i]
            for a, b in names.items():
                assert selected[i]["conditional"][key][a] == row[b]
            assert row["22_34_met_before_first"] and row["22_34_meet_after_first"] == (
                key == "AA" if i == 0 else key[0] == "A")
    for row in rivals["AA"]:
        assert Counter(row["degrees_by_name"].values()) == {39: 40}
    contrasts = {e: str(delta(panel_values(selected[0], e)) - delta(panel_values(selected[1], e)))
                 for e in names}

    detailed = physical["all_single_payer_rivals"]
    individual = [q for r in detailed for q in r["mixed_rival_minus_actual_by_old_name"].values()]
    assert len(detailed) == 16 and len(individual) == 96 and all(q == "0" for q in individual)
    print("Common menus across the four chosen histories after", matching_cuts, "births.")
    print("Legal private growth orders", private_orders, "with full named equality per setting.")
    print("All seven-birth physical and factor probabilities agree.")
    print("Mixed differences of the conditional join-minus-rival gaps", contrasts)
    print("Individually offered fresh/older watches with a nonzero gap interaction",
          sum(bool(Fraction(q)) for q in individual), "of", len(individual))


if __name__ == "__main__":
    main()
