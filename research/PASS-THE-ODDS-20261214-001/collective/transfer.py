"""Price the four actual histories, matched replacements, payments and rivals."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/code"))
from law3 import birth, is_group, meets, origin, seed_part, six


SOURCE = RESEARCH / "THREE-INPUTS-20261214-001/referee-R2/literal_replay.json"


def price(part_size, n):
    return Fraction(2, n * (part_size - 1))


@dataclass
class Cut:
    parts: tuple
    n: int
    route: tuple
    chance: Fraction

    @property
    def available(self):
        return {x for p in self.parts for x in p.names}

    def offer(self, pair):
        x, y = pair
        live = self.available
        assert x != y and set(pair) <= live
        part = next(p for p in self.parts if x in p.varof)
        if y not in part.varof:
            return Fraction()
        assert meets(part, x, y)
        return price(len(part.names), len(live))

    def pay(self, pair):
        q = self.offer(pair)
        if not q:
            return None
        x, y = pair
        old = next(p for p in self.parts if x in p.varof)
        fresh = six(self.n + 1)
        rest = tuple(p for p in self.parts if p is not old)
        children = tuple(birth(old, x, y, fresh))
        sizes = sorted(len(p.names) for p in self.parts)
        assert sum(comb(s, 2) * price(s, sum(sizes)) for s in sizes) == 1
        survivors = [set(p.names).difference(fresh) for p in children]
        record = {"birth": self.n + 1, "pair": pair, "fresh_first": fresh[0],
                  "parts_before": sizes, "pair_price": str(q),
                  "separates_old_meeting": sum(bool(g) for g in survivors) >= 2}
        return Cut(rest + children, self.n + 1, self.route + (record,), self.chance * q)


def adjacent(lo, hi):
    return [(x, x + 1) for x in range(lo, hi, 2)]


def cleanups():
    private = adjacent(27, 50)
    first_join = [(64, 65), (66, 67), (70, 71), (72, 73), (68, 74)]
    first_join += adjacent(75, 80) + adjacent(81, 86)
    joins = first_join + [(x + 24, y + 24) for x, y in first_join]
    return {"original": [], "private": private,
            "whole": private + joins + adjacent(3, 8)}


def apply_pairs(cut, pairs):
    for pair in pairs:
        new = cut.pay(pair)
        assert new is not None, (cut.n + 1, pair)
        cut = new
    return cut


def outside_table(cut, hidden):
    """Test every count in every physical issue of the separated exterior."""
    exterior = cut.available - hidden
    assert all(set(p.names).isdisjoint(exterior) or set(p.names) <= exterior for p in cut.parts)
    parts = [p for p in cut.parts if set(p.names) <= exterior]
    groups = defaultdict(list)
    for x in sorted(exterior):
        groups[origin(x)].append(x)
    groups = list(groups.values())
    result = bytearray()
    for counts in product(*(range(len(g) + 1) for g in groups)):
        ones = {x for g, count in zip(groups, counts) for x in g[:count]}
        yes = True
        for p in parts:
            if (sum(x in ones for x in p.names) % 2) != p.parity:
                yes = False
                break
            for block in p.blocks:
                w = 0
                for i, v in enumerate(block.vars):
                    if is_group(v):
                        k = sum(x in ones for x in v)
                        if k == 0 or k == len(v):
                            yes = False
                            break
                        w |= (k % 2) << i
                    else:
                        w |= (v in ones) << i
                if not yes or w not in block.words:
                    yes = False
                    break
            if not yes:
                break
        result.append(yes)
    return groups, bytes(result)


def use(cut, pair, h_names):
    child = cut.pay(pair)
    if child is None:
        return {"offer": False, "pair": pair, "price": "0"}, None
    f = six(child.n)[0]
    public = {x: str(child.offer((f, x))) for x in sorted(child.available) if x != f}
    hidden_offers = [x for x in sorted(h_names) if child.offer((f, x))]
    exposed = {"offer": True, "pair": pair, "price": child.route[-1]["pair_price"],
               "separates_old_meeting": child.route[-1]["separates_old_meeting"],
               "path_from_seed": str(child.chance), "new": f,
               "offered_surviving_H_names": hidden_offers,
               "next_offer_from_one_fresh_slot": public,
               "parts_after": sorted(len(p.names) for p in child.parts)}
    return exposed, child


def run(row, mode):
    swap = dict(row["physical_to_baseline_swaps"])
    swap.update({v: k for k, v in list(swap.items())})
    cut = Cut((seed_part(),), 0, (), Fraction(1))
    cut = apply_pairs(cut, (tuple(b["pair"]) for b in row["payments_in_order"]))
    old_cut = cut.available
    start_chance = cut.chance
    initial = {"price_from_seed": str(start_chance), "menu_13_3": str(cut.offer((13, 3)))}
    tape = [tuple(swap.get(x, x) for x in pair) for pair in cleanups()[mode]]
    cut = apply_pairs(cut, tape)
    h_old = old_cut - {3, 4, 5, 6, 7, 8, 13, 14}
    h_names = h_old & cut.available
    for i in range(18, 18 + (len(tape) - 3 if mode == "whole" else len(tape))):
        h_names.update(six(i))
    if mode == "whole":
        s, reserve = 315, 316
        first_rival = (321, 322)
    else:
        s, reserve = 3, 4
        first_rival = (5, 6)
    x = six(cut.n + 1)[0]
    gate = cut.pay((13, 14))
    control = cut.pay(first_rival)
    assert gate and control
    assert (not old_cut & gate.available) == (mode == "whole")
    first_price = gate.chance / cut.chance
    q = gate.offer((x, s))
    source_mode = {"old_with_any_allocated_name_still_available": sorted(old_cut & gate.available),
                   "starting_76_still_available": len(old_cut & gate.available),
                   "private_originals_still_available": len({swap.get(n, n) for n in range(27, 51)}
                                                            & gate.available),
                   "present_H_names": len(h_names), "before_gate_menu_13_s": str(cut.offer((13, s))),
                   "first_payment": gate.route[-1], "rival_first_payment": control.route[-1],
                   "new_and_surviving_partner": (x, s),
                   "gate_new_offer": str(q), "rival_new_offer": str(control.offer((x, s))),
                   "older_substitute_offer": str(gate.offer((reserve, s))),
                   "named_gate_then_use_from_prepared_cut": str(first_price * q),
                   "named_rival_then_use_from_prepared_cut": str(control.chance / cut.chance * control.offer((x, s))),
                   "probability_of_cleanup_from_17": str(cut.chance / start_chance),
                   "named_cleanup_gate_and_use_from_17": str(gate.chance / start_chance * q),
                   "named_cleanup_gate_and_use_from_seed": str(gate.chance * q)}
    common, after_common = use(gate, (x, x + 1), h_names)
    outside, after_outside = use(gate, first_rival, h_names)
    actual, after_actual = use(gate, (x, s), h_names)
    older, _ = use(gate, (reserve, s), h_names)
    t = six(gate.n + 1)[0]
    source_mode.update({"actual_use": actual, "same_payer_rival": common,
                        "older_substitute_use": older, "other_family_rival": outside,
                        "fresh_after_double_and_old_partner": (t, s),
                        "after_receipt_double_offer": str(after_common.offer((t, s))),
                        "after_other_double_offer": str(after_outside.offer((t, s))),
                        "all_payments_through_gate": gate.route})
    table = None
    if after_actual:
        assert not actual["offered_surviving_H_names"]
        groups, table = outside_table(after_actual, h_names)
        source_mode["after_actual_exterior"] = {"issues": groups, "count_vectors": len(table),
                                                "missing_vectors": sum(table), "sha256": sha256(table).hexdigest()}
    return {"setting": row["history"], "start": initial, **source_mode}, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    cli = parser.parse_args()
    starts = json.loads(SOURCE.read_text())["cases"][0]
    assert starts["name"] == "two_inside_one_six"
    modes = ("original",) if cli.pilot else tuple(cleanups())
    rows = {}
    for mode in modes:
        outcomes, tables = [], []
        for row in starts["histories"][:1] if cli.pilot else starts["histories"]:
            out, table = run(row, mode)
            if table is not None:
                tables.append(table)
            outcomes.append(out)
            wide = "A" in row["history"]
            assert bool(Fraction(out["gate_new_offer"])) == wide
            assert Fraction(out["rival_new_offer"]) and Fraction(out["older_substitute_offer"])
            assert out["actual_use"]["offer"] == wide
            assert bool(Fraction(out["after_receipt_double_offer"])) == wide
            assert Fraction(out["after_other_double_offer"])
        assert all(t == tables[0] for t in tables)
        rows[mode] = outcomes
    data = json.dumps(rows, indent=2) + "\n"
    if cli.output:
        cli.output.write_text(data)
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
