"""Named physical stretches between 35 and a fresh copy of its full marked type."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("stretch_source_35", HERE.parent / "scan.py")
S = module_from_spec(SPEC)
SPEC.loader.exec_module(S)
C = S.C


class Family:
    def __init__(self, base, root):
        self.parts = root.children
        self.first_name = base[-1].output[-1] + 1
        self.rows = []
        self.records = {}
        self.path_probability = Fraction(1)

    def piece(self, names):
        names = set(names)
        whole, = [part for part in self.parts if names <= part.names]
        return whole

    def unspent(self, group):
        live = frozenset().union(*(part.names for part in self.parts))
        return tuple(n for n in group if n in live)

    def pay(self, label, pair):
        pair = tuple(sorted(pair))
        part = self.piece(pair)
        row = C.R.step(label, pair, self.first_name + 6 * len(self.rows))
        after, losses = S.D.step_factors(part, row)
        assert all(len(p.names) >= 2 for p in self.parts)
        size = len(part.names)
        population = sum(len(p.names) for p in self.parts)
        chance = Fraction(2, population * (size - 1))
        self.path_probability *= chance
        self.parts = tuple(p for p in self.parts if p is not part) + after
        self.rows.append(row)
        self.records[label] = {
            "family_service": len(self.rows),
            "paid": pair,
            "issued": row.output,
            "acting_width": size,
            "family_size": population,
            "daughter_sizes": sorted(len(p.names) for p in after),
            "physical_losses": len(losses),
            "named_pair_probability": chance,
        }
        return row.output, part, losses

    def stock_cross(self, label, left, right):
        assert set(left).isdisjoint(right)
        x = self.unspent(left)[0]
        y = self.unspent(right)[0]
        issue, _, _ = self.pay(label, (x, y))
        return issue


def check_even_six(part, names):
    assert part.names == set(names)
    target = C.DIAGRAM()
    root = part.diagram.copy_to(part.missing, target)
    expected = target.both(target.parity(names, 0), target.weight(names, (2, 4)))
    assert root == expected and part.count == 30


def check_opposite_pair(part, names):
    assert part.names == set(names)
    assert part.missing == part.diagram.weight(names, (1,))


def named_plan(base, root, stock_length):
    f = Family(base, root)
    old_pair, ordinary = sorted(root.children, key=lambda p: len(p.names))
    a, b = tuple(g for g in ordinary.transpositions if len(g) == 5)
    w = root.paid.output
    assert set(w) <= ordinary.names and len(old_pair.names) == 2
    u, _, _ = f.pay("first exterior cross", (a[0], b[0]))
    v, _, _ = f.pay("second exterior cross", (a[1], b[1]))
    a3, b3 = a[2:], b[2:]
    stock = [u, v]
    for i in range(stock_length):
        if stock_length == 10 and i < 4:
            left, right = u, stock[-1]
        else:
            left, right = stock[-2:]
        stock.append(f.stock_cross(f"stock cross {i + 1}", left, right))

    isolated_stock_pair = None
    if stock_length == 10:
        isolated_stock_pair = u[4:]
        check_opposite_pair(f.piece(isolated_stock_pair), isolated_stock_pair)

    adjustments = 0
    while len(f.piece(a3 + w + stock[-1]).names) % 6:
        adjustments += 1
        assert adjustments <= 2
        stock.append(f.stock_cross(f"size adjustment {adjustments}", *stock[-2:]))
    s = stock[-1]
    watch_g = tuple(sorted((a3[1], s[1])))
    issued_g, acting_g, lost_g = f.pay("stretch loss", (a3[0], s[0]))
    assert watch_g in lost_g and len(acting_g.names) % 6 == 0
    check_opposite_pair(f.piece(a3[1:]), a3[1:])

    helper = f.unspent(stock[-2])[0]
    external, _, _ = f.pay("first shortening", (s[1], helper))
    f.pay("second shortening", (s[2], external[0]))
    six, _, _ = f.pay("redeem marked triple", s[3:5])
    check_even_six(f.piece(six), six)

    left, _, _ = f.pay("return first double", six[:2])
    right, _, _ = f.pay("return second double", six[2:4])
    pair = left[0], right[0]
    ret, acting_return, lost_return = f.pay("fresh matching cross", pair)
    watch_r = tuple(sorted((six[4], left[1])))
    assert watch_r in lost_return and len(lost_return) == 20
    match = C.matching(root.acting, root.paid.pair, acting_return, pair)
    assert match is not None and acting_return.count == root.acting.count == 5640
    check_opposite_pair(f.piece(old_pair.names), old_pair.names)
    assert f.unspent(w) == tuple(w) and f.unspent(issued_g) == issued_g
    assert f.unspent(b3) == b3
    return f, {
        "stock_length": stock_length,
        "adjustments": adjustments,
        "marked_five": s[1:],
        "isolated_stock_pair": isolated_stock_pair,
        "g_acting_width": len(acting_g.names),
        "ret_issued": ret,
        "root_type_correspondence": match,
        "watches": {"stretch loss": watch_g, "fresh matching cross": watch_r},
        "even_six": six,
        "early_receipt_intact": w,
        "loss_receipt_intact": issued_g,
        "named_family_path_probability": f.path_probability,
    }


def raw_checks(base, family, recipe):
    all_rows = base + tuple(family.rows)
    actual = C.CHECK.raw_tape(all_rows)
    assert actual[1] is None
    omit_root = C.CHECK.raw_tape(all_rows, ("f",))
    omit_g = C.CHECK.raw_tape(all_rows, ("stretch loss",))
    assert omit_root[1] is None and omit_g[1] is None, (omit_root[1], omit_g[1])
    outcomes = {}
    for target, watch in recipe["watches"].items():
        record = family.records[target]
        slot = len(base) + record["family_service"]
        before_after = C.CHECK.raw_comparison(actual, slot, watch)["watch_before_after"]
        assert before_after == ["written","refused"]
        checks = {"omit 35": C.CHECK.raw_comparison(omit_root, slot, watch)["watch_before_after"]}
        if target == "fresh matching cross":
            checks["omit stretch loss"] = C.CHECK.raw_comparison(omit_g, slot, watch)["watch_before_after"]
            assert checks["omit 35"] == ["written", "refused"]
        source = "omit 35" if target == "stretch loss" else "omit stretch loss"
        assert checks[source] == ["written", "written"], (recipe, target, checks)
        outcomes[target] = {
            "absolute_birth": slot,
            "physical_watch": watch,
            "actual": before_after,
            "single_omissions": checks,
        }
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=int, nargs="+", default=(0, 3, 10), choices=(0, 3, 10))
    options = parser.parse_args()
    base,book = C.seed()
    root, = book.entries
    result = {}
    for length in options.stock:
        family, recipe = named_plan(base, root, length)
        physical = raw_checks(base, family, recipe)
        result[length] = {**recipe, "family_rows": family.records, "physical_checks": physical}
    print(json.dumps({"original_35_paid": root.paid.pair, "cases": result}, indent=2, default=str))


if __name__ == "__main__":
    main()
