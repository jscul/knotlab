"""Check explicit payments, prices, watches, and parities across two returns.

Omitted rows retain their issue slots on all subsequent actual rows.  An
incidence reduction reads every complete menu.  A separate elimination on
the actual holders checks support of each intact six's two parities.
With --physical a second independent menu reduction also checks each prefix.
"""

import argparse
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/referee-R1"))
sys.path.insert(0, str(RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1"))
from short_tapes import Row, physical_parts
from sample_engine import holder_words, make_incidence, members, menus


def six(slot):
    return tuple(range(3 + 6 * slot, 9 + 6 * slot))


@lru_cache(maxsize=256)
def full_incidence(rows):
    return make_incidence([tuple(range(1, 9))] + [(r.x, r.y, *r.fresh) for r in rows])


@lru_cache(maxsize=512)
def exact_source(rows, fresh):
    inc = full_incidence(rows)
    root, = [i for i, ns in enumerate(inc.exterior) if set(ns) == set(fresh)]
    def ways(table, incoming):
        """Return every extendible bit on the incoming link, or fresh parity at the root."""
        holders = len(inc.exterior)
        if table < holders:
            exterior = inc.exterior[table]
            links = inc.links[table]
            slots = {link: i for i, link in enumerate(links, len(exterior))}
            child = {slots[k]: ways(holders + inc.end_blocks[k], k) for k in links if k != incoming}
            words = holder_words(len(exterior) + len(links), inc.constant_rows[table])
            result = set()
            for w in words:
                if all((w >> pos & 1) in values for pos, values in child.items()):
                    if incoming is None:
                        result.add((w & ((1 << len(exterior)) - 1)).bit_count() % 2)
                    else:
                        result.add(w >> slots[incoming] & 1)
            return result
        links = inc.block_holders[table - holders]
        choices = {(len(links) - 1) % 2}
        for k in links:
            if k != incoming:
                child = ways(inc.end_holders[k], k)
                choices = {a ^ b for a in choices for b in child}
        return choices
    return sorted(ways(root, None))


@dataclass(frozen=True)
class Cut:
    parts: tuple
    rows: tuple
    slot: int
    prices: tuple
    chance: Fraction

    def containing(self, name):
        return next(p for p in self.parts if name in p)

    def offer(self, pair):
        x, y = pair
        assert x != y
        self.containing(y)  # A missing input is an error, distinct from refusal.
        p = self.containing(x)
        if y not in p:
            return Fraction()
        return Fraction(2, (8 + 4 * len(self.rows)) * (len(p) - 1))

    def parities(self, fresh):
        return exact_source(self.rows, fresh)

    def take(self, pair, physical):
        p = self.offer(pair)
        assert p, (self.slot + 1, pair)
        fresh = six(self.slot + 1)
        row, = Row.read([(*pair, fresh)])
        rows = self.rows + (row,)
        new = Cut(incidence(rows), rows, self.slot + 1,
                  self.prices + (p,), self.chance * p)
        n = 8 + 4 * len(new.rows)
        sizes = [len(part) for part in new.parts]
        assert sum(sizes) == n and min(sizes) >= 2
        assert sum(comb(s, 2) * Fraction(2, n * (s-1)) for s in sizes) == 1
        if physical:
            assert new.parts == second_incidence(rows)
        return new, fresh

    def omit(self):
        return Cut(self.parts, self.rows, self.slot + 1, self.prices, self.chance)

    def record(self):
        return [{"pair": [r.x, r.y], "first_issued": r.fresh[0], "price": str(p)}
                for r, p in zip(self.rows, self.prices)]


@lru_cache(maxsize=512)
def incidence(rows):
    return physical_parts(rows)

@lru_cache(maxsize=512)
def second_incidence(rows):
    return {frozenset(members(m)) for m in set(menus(full_incidence(rows)).values())}


SEED = Cut(incidence(()), (), 0, (), Fraction(1))
WORDS = ("AA", "AB", "BA", "BB")


def replay(before, pairs, physical):
    for pair in pairs:
        before, fresh = before.take(tuple(pair), physical)
    return before, fresh


def roots(small, physical, refused):
    if small:
        rich, q = SEED.take((1, 2), physical)
        even, e = replay(SEED, [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)], physical)
        assert even.parities(e) == [0] and rich.parities(q) == [0, 1]
        return {"small_even": (even, e), "small_both": (rich, q)}

    data = json.loads((RESEARCH / "PASS-THE-ODDS-20261214-001/collective/results.json").read_text())
    out = {}
    for ref in data["whole"]:
        history = ref["setting"]
        prefix, _ = replay(SEED, [r["pair"] for r in ref["all_payments_through_gate"]], physical)
        assert bool(prefix.offer((333, 315))) == ("A" in history)
        for label, pair in (("actual", (333, 315)), ("changed", (333, 334))):
            if not prefix.offer(pair):
                refused[f"76_{history}_{label}"] = {"first_refusal": pair, "at_slot": prefix.slot + 1}
                continue
            first, _ = prefix.take(pair, physical)
            before = bool(first.offer((316, 327)))
            if not first.offer((339, 321)):
                assert history == "BB" and label == "changed"
                refused[f"76_{history}_{label}"] = {"first_refusal": (339, 321), "at_slot": first.slot + 1}
                continue
            after, _ = first.take((339, 321), physical)
            assert before and bool(after.offer((316, 327))) == (label == "changed")
            r = tuple(range(327, 333))
            saved = after.parities(r)
            after, u = after.take(r[:2], physical)
            after, v = after.take(r[2:4], physical)
            after, _ = after.take((u[0], v[0]), physical)
            after, q = after.take(r[4:], physical)
            assert saved == after.parities(q) == ([0] if label == "actual" else [0, 1])
            out[f"76_{history}_{label}"] = after, q
    return out


def prepare(before, q, setting, physical):
    cur = before

    def pay(pair):
        nonlocal cur
        cur, fresh = cur.take(tuple(pair), physical)
        return fresh

    b = pay(q[:2])
    c = pay(q[2:4])
    left = pay(c[:2])
    right = pay(c[2:4])
    for root, way in zip((left, right), setting):
        private = pay(root[:2])
        pay(root[2:4] if way == "A" else (root[2], private[0]))
    joins = [pay((left[i], right[i])) for i in (4, 5)]
    for join in joins:
        u = pay(join[:2])
        v = pay(join[2:4])
        pay((join[4], u[0]))
        pay((join[5], v[0]))
    p = pay(b[:2])
    s = pay(b[2:4])
    t = pay(p[:2])
    w = pay((b[4], p[2]))
    j = pay((t[0], w[0]))
    return cur, (s[0], p[3]), (j[0], p[4]), (b[5], p[3]), (q[4], c[4])


def options(before, q, setting, physical, clean=False, choices=("H", "L", "omit")):
    pre, high, low, older, watch = prepare(before, q, setting, physical)
    a = "A" in setting
    odd = 1 in before.parities(q)
    costs = [pre.offer(pair) for pair in (high, low, watch)]
    assert bool(costs[0]) == (a or odd) and costs[1] and bool(costs[2]) == a
    assert pre.offer(older)
    if costs[0]:
        assert set(high + low + older) <= pre.containing(high[0])
    records, children = {}, {}
    for way in choices:
        if way == "H" and not costs[0]:
            records[way] = {"status": "refused", "prepared_from_seed": str(pre.chance)}
            continue
        if way == "omit":
            assert not clean
            child = pre.omit()
            paid = None
        else:
            pair = {"H": high, "L": low, "O": older}[way]
            child, paid = pre.take(pair, physical)
        before_watch = bool(costs[2])
        after_watch = bool(child.offer(watch))
        assert after_watch == (a and (way != "H" or odd))
        if clean:
            for i in (0, 2, 4):
                child, _ = child.take(paid[i:i+2], physical)
            assert all(set(paid).isdisjoint(p) for p in child.parts)
            assert bool(child.offer(watch)) == after_watch
        before_t = len(child.containing(q[4]))
        child, d = child.take(q[4:], physical)
        out = child.parities(d)
        flag = (a and odd) if way == "H" else (a or odd)
        assert out == ([0, 1] if flag else [0])
        assert all(set(q).isdisjoint(p) for p in child.parts)
        if not flag:
            assert child.containing(d[0]) == set(d)
        selected = pre.offer(pair) if way != "omit" else None
        records[way] = {"status": "paid" if paid else "omitted", "high": high, "low": low,
                        "same_payer_older": older,
                        "watch": watch, "source": q[0], "fresh": d[0], "source_parities": before.parities(q),
                        "high_class_next_global_draw": str(18 * costs[0]),
                        "individual_price": str(selected) if selected is not None else None,
                        "price_from_entry": str(child.chance / before.chance), "from_seed": str(child.chance),
                        "watch_before": before_watch, "watch_after": after_watch,
                        "T_part_when_redeemed": before_t, "next_source_parities": out}
        children[way] = child, d
    return records, children


def cost_sizes(child, begin):
    sizes = []
    for i in range(begin, len(child.rows)):
        n = 8 + 4*i
        size = Fraction(2, n) / child.prices[i] + 1
        assert size.denominator == 1
        sizes.append(int(size))
    return sizes


def four_spent_cells(source, q, physical, depth):
    variants = {}
    for change in (None, *range(depth-1)):
        result = []
        cur, root = source, q
        for k in range(depth):
            way = "O" if k == change else "H"
            records, children = options(cur, root, "AA", physical, clean=True, choices=(way,))
            row = records[way]
            must_lose = change is None or k < change
            assert row["watch_before"] and row["watch_after"] == (not must_lose)
            assert row["next_source_parities"] == ([0] if must_lose else [0, 1])
            new, root = children[way]
            prices = cost_sizes(new, len(cur.rows))
            assert len(prices) == 28
            result.append({"kind": way, "high_if_chosen": row["high"], "actual_older_rival": row["same_payer_older"],
                           "watch": row["watch"], "watch_after": row["watch_after"],
                           "part_sizes_for_every_draw": prices, "global_at_first_draw": 8 + 4 * len(cur.rows),
                           "price_from_seed": str(new.chance)})
            cur = new
        variants["all_high" if change is None else f"older_at_{change+1}"] = result
    return variants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--physical", action="store_true")
    args = parser.parse_args()
    refused = {}
    small = roots(True, args.physical, refused)
    starts = small if args.pilot else {**small, **roots(False, args.physical, refused)}
    outcomes, paired, spending, tapes, older = {}, {}, {}, {}, {}
    more = {}
    for name, (source, q) in starts.items():
        if source.parities(q) == [0]:
            more[name] = four_spent_cells(source, q, args.physical, 2 if args.pilot else 4)
        outcomes[name] = {"price_to_entry": str(source.chance), "source": q[0], "settings": {}}
        for setting in (("AA",) if args.pilot else WORDS):
            records, children = options(source, q, setting, args.physical)
            outcomes[name]["settings"][setting] = records
            if name.startswith("76_"):
                continue
            shared, after_shared = options(source, q, setting, args.physical, choices=("O",))
            k = "/".join([name, setting])
            older[k] = {"first": shared["O"], "second": {}}
            for second in (("AA",) if args.pilot else ("AA", "BB")):
                cut, d = after_shared["O"]
                ends, _ = options(cut, d, second, args.physical, choices=("H",))
                older[k]["second"][second] = ends["H"]
            for way, (cut, d) in children.items():
                k = "/".join([name, setting, way])
                paired[k] = {}
                for second in (("AA",) if args.pilot else WORDS):
                    ends, post = options(cut, d, second, args.physical, choices=("H",))
                    paired[k][second] = ends["H"]
                    if name == "small_even" and setting == second == "AA":
                        tapes[k] = post["H"][0].record()
            clean, c2 = options(source, q, setting, args.physical, True, choices=("H", "L"))
            for way, (cut, d) in c2.items():
                for second in (("AA",) if args.pilot else ("AA", "BB")):
                    ends, _ = options(cut, d, second, args.physical, choices=("H",))
                    orig = paired["/".join([name, setting, way])][second]
                    check = ends["H"]
                    assert orig["status"] == check["status"]
                    if check["status"] != "refused":
                        for field in ("watch_before", "watch_after", "next_source_parities"):
                            assert orig[field] == check[field]
                    spending["/".join([name, setting, way, second])] = {
                        "first": clean[way], "second": check}
    print(json.dumps({"refused_entrances": refused, "one_cell": outcomes, "two_cells": paired,
                      "spent_first_receipt": spending, "same_payer_older": older,
                      "four_spent_cells": more, "example_tapes": tapes}, indent=2))


if __name__ == "__main__":
    main()
