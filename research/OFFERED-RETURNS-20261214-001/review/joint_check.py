"""Check the joint price directly on every small even daughter partition.

Input is the integer-vector certificate.  No optimization or A/B
partition-envelopes are used.  Size-only bounds take the most expensive
allowed outcome separately on every safe pair.
"""

from collections import Counter
from functools import cache
from fractions import Fraction as F
import json
from math import comb
from pathlib import Path
import sys


SOURCE = Path(__file__).resolve().parents[1] / "checks"


@cache
def partitions(size, minimum=2):
    if not size:
        return ((),)
    return tuple(
        (first,) + rest
        for first in range(minimum, size + 1, 2)
        for rest in partitions(size - first, first)
    )


def run(path):
    certificate = json.loads(path.read_text())
    data = json.loads((SOURCE / "rows.json").read_text())
    mixed = json.loads((SOURCE / "price.json").read_text())
    ratio = F(certificate["ratio_percent"], 100)
    limit = certificate["limit"]
    small = certificate.get("small", 0)
    weights = certificate["values"]
    helpers = any(k.startswith(("F", "R")) for k in weights)
    unit, slope = map(F, (weights["T"], weights["C"]))
    assert 0 < ratio < 1 and slope > 0 and unit > 0
    assert len(mixed) == len(data["sources"]) == 112

    @cache
    def cost(s, internal):
        if internal and s <= 8:
            return F(0)
        if s >= limit:
            return slope * (s - 8 if internal else s)
        return F(weights[("V" if internal else "U") + str(s)])

    def U(s):
        return cost(s, False)

    def V(s):
        return cost(s, True)

    def helper(s, internal):
        regular = V(s) if internal else U(s)
        result = F(weights.get(("R" if internal else "F") + str(s), regular))
        assert 0 <= result <= regular
        return result

    def opening(inside, outside, older=None):
        """Only the new account receives the first-service rebate."""
        if inside == 6:
            return F(0)
        # -1 means the protected six and helper are in the same part.
        bill = helper(inside, True) if older == -1 else V(inside)
        for i, s in enumerate(outside):
            amount = helper(s, False) if i == older else U(s)
            if helpers and inside > 8:
                touch_rate = 12 - F(30, inside - 1)
                amount *= (s + 8 + inside - touch_rate) / (s + inside)
            bill += amount
        return bill

    prices = []
    margins = {}
    cases = Counter()

    def check(label, credit, debit):
        slack = credit - debit
        assert slack >= 0, (label, credit / unit, debit / unit)
        cases[label] += 1
        margins[label] = min(slack, margins.get(label, slack))

    for position, (record, (w, other)) in enumerate(zip(mixed, data["sources"], strict=True)):
        assert record["type"] == position
        bound = record["bound"]
        if w + sum(other) - 4 <= small:
            price = opening(w, other) / ratio
            check("small catalogued source", unit, price)
        elif bound is not None and F(bound) < ratio:
            price = unit * F(bound) / ratio
            check("typed mixed source", ratio * price, unit * F(bound))
        else:
            price = unit
            check("typed general source", ratio * price, opening(w, other))
        assert 0 < price <= unit
        prices.append(price)

    def after(parts, old_index):
        if old_index is None:
            return sum(map(U, parts))
        w = parts[old_index]
        if w == 6:
            return F(0)
        return V(w) + sum(U(s) for i, s in enumerate(parts) if i != old_index)

    # Untyped menus. Even partitions alone overestimate their actual divisions.
    for s in range(2, limit, 2):
        check("large-tail dominance U", slope*s, U(s))
        if s >= 8:
            check("large-tail dominance V", slope*(s-8), V(s))
        exterior, interior = F(0), F(0)
        for parts in partitions(s + 4):
            if max(parts) < 6:
                continue
            exterior = max(exterior, after(parts, None))
            if s >= 10:
                for j, w in enumerate(parts):
                    if w < 6:
                        continue
                    interior = max(interior, after(parts, j))
        check("untyped exterior", (s+8)*U(s), s*exterior)
        if s >= 10:
            check("untyped interior", comb(s, 2)*V(s), comb(s-6, 2)*interior)

    small_rows = {}
    if small:
        flags = set()
        def freeze_list(value):
            return tuple(map(freeze_list, value)) if isinstance(value, list) else value

        if helpers:
            sizes = SOURCE.parent / "sizes"
            horizon = 18 if small <= 18 else 20
            signatures = json.loads((sizes / f"through{horizon}.json").read_text())
            narrowed = {
                (s, active): set(map(freeze_list, schedules))
                for s, active, schedules in json.loads((sizes/f"intact{horizon}.json").read_text())
            }
        else:
            signatures = json.loads((SOURCE / "small.json").read_text())
            narrowed = {}
        for s, active, schedules in signatures:
            if s > small:
                continue
            flags.add((s, active))
            assert schedules and active in (0, 1)
            small_rows[s, active] = set()
            cheap_rows = narrowed.get((s, active), set())
            assert cheap_rows <= set(map(freeze_list, schedules))
            for schedule in schedules:
                bill = F(0)
                pair_count = 0
                projection = Counter()
                for (loss, old, new, extra), n in schedule:
                    assert n > 0 and loss in (0, 1) and bool(active) == bool(old)
                    parts = tuple(x for x in [old, new, *extra] if x)
                    assert sum(parts) == s+4 and all(x >= 2 and x % 2 == 0 for x in parts)
                    old_index = 0 if old else None
                    new_index = (1 if old else 0) if new else 0
                    new_part = parts[new_index]
                    nonfresh = parts[:new_index] + parts[new_index+1:]
                    # "loss" tests for common surviving letters in two daughters.
                    common = list(parts)
                    common[new_index] -= 6
                    if old_index is not None:
                        common[old_index] -= 6
                    assert min(common) >= 0 and loss == int(sum(x > 0 for x in common) >= 2)
                    reward = F(0)
                    if loss and new_part != 6:
                        if old_index is None:
                            remaining_receipt = None
                        elif old_index == new_index:
                            remaining_receipt = -1
                        else:
                            remaining_receipt = old_index - int(new_index < old_index)
                        reward = opening(new_part, nonfresh, remaining_receipt) / ratio
                        check("small live source", unit, reward)
                    old_exterior = tuple(sorted(parts[1:] if old else parts))
                    projection[old, old_exterior] += n
                    continuing = F(0)
                    if old != 6:
                        for k, daughter in enumerate(parts):
                            if k == new_index:
                                continuing += helper(daughter, k == old_index)
                            else:
                                continuing += (V if k == old_index else U)(daughter)
                    bill += n * (continuing + reward)
                    pair_count += n
                small_rows[s, active].add(tuple(sorted(projection.items())))
                assert pair_count == comb(s - 6 * active, 2)
                is_cheap = freeze_list(schedule) in cheap_rows
                account = helper(s, bool(active)) if is_cheap else (V if active else U)(s)
                category = ("intact " if is_cheap else "small ") + ("interior" if active else "exterior")
                if active:
                    check(category, comb(s, 2)*account, bill)
                else:
                    check(category, (s+8)*(s-1)*account, 2*bill)
        assert flags == {(s, a) for s in range(6, small+1, 2) for a in (0, 1) if s > 8*a}

    marked = set()
    for row in data["tables"]:
        size = row["size"]
        assert size < limit
        for old, outcomes in [(None, row["exterior"])] + row["old"]:
            if old is not None:
                assert len(set(old)) == 6
            count = sum(line[3] for line in outcomes)
            assert count == comb(size - (6 if old else 0), 2)
            bill = F(0)
            for identity, w, exterior, multiplicity in outcomes:
                assert bool(w) == bool(old) and multiplicity > 0
                parts = (w, *exterior) if old else tuple(exterior)
                assert sum(parts) == size+4 and all(p >= 2 and p % 2 == 0 for p in parts)
                if identity != -1:
                    marked.add(identity)
                    new_w, new_outside = data["sources"][identity]
                    assert sorted(parts) == sorted([new_w, *new_outside])
                    price = prices[identity]
                else:
                    price = F(0)
                if old and w == 6 and len(parts) == 2:
                    price = F(0)
                bill += multiplicity * (price + after(parts, 0 if old else None))
            if size <= small:
                projection = Counter()
                for _, w, ext, n in outcomes:
                    projection[w, tuple(ext)] += n
                assert tuple(sorted(projection.items())) in small_rows[size, int(bool(old))]
                continue  # The all-age signatures already pay every genuine loss at this width.
            if old:
                check("typed interior placement", comb(size, 2)*V(size), bill)
            else:
                check("typed exterior", (size+8)*(size-1)*U(size), 2*bill)
    assert marked == set(range(len(prices)))
    assert max(small, max(row["size"] for row in data["tables"])) < limit
    assert limit >= 10  # large-tail interior difference uses 8s^2-86s+168 > 0
    for kind in cases:
        print(kind, cases[kind], "minimum normalized slack", margins[kind] / unit)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
