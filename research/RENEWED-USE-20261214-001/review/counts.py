"""Compare the physical issuance counts, represented mixed groups and menus at all 52 cuts."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
import sys

from physical import RESEARCH, classes, origin, physical_parts, representatives, row
from rebuild import TAPES

sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/code"))
from law3 import birth, seed_part, var_names


def holder_swap(h):
    return {1: 2, 2: 1, 3: 5, 5: 3, 4: 6, 6: 4}.get(h, h)


def arm_swap(n):
    if n <= 8:
        return {1: 3, 2: 4, 3: 1, 4: 2}.get(n, n)
    return n + 6 * (holder_swap(origin(n)) - origin(n))


def packet_sigs(parts, formula):
    assert {frozenset(f.names) for f in formula} == parts
    signatures = defaultdict(list)
    armsets = set()
    issuers = set()
    for f in formula:
        names = frozenset(f.names)
        groups = {frozenset(var_names(v)) for b in f.blocks for v in b.vars}
        assert set.union(*(set(s) for s in groups)) == set(names)
        piece = {frozenset(g) for g in classes(names)}
        assert all(len({origin(x) for x in g}) == 1 for g in groups)
        assert len(piece) == len({origin(next(iter(g))) for g in piece}.difference(issuers))
        issuers.update(origin(next(iter(g))) for g in piece)
        armsets.update(groups)
        signatures["menu"].append(len(names))
        signatures["issuance"].append(tuple(sorted(map(len, piece))))
        signatures["represented"].append(tuple(sorted(map(len, groups))))
        joint = [tuple(sorted(len(g) for g in groups if g <= p)) for p in piece]
        signatures["joint"].append(tuple(sorted(joint)))
    return {label: tuple(sorted(s)) for label, s in signatures.items()}, armsets


def make_bank():
    bank = {}
    for word, saved in json.loads(TAPES.read_text())["ways"].items():
        rows, formula = (), [seed_part()]
        for t, pair in enumerate(saved["tape"]):
            part, = [f for f in formula if pair[0] in f.names]
            assert pair[1] in part.names
            entry = row(t, pair)
            children = birth(part, *pair, entry.fresh)
            formula = [f for f in formula if f is not part] + list(children)
            rows += (entry,)
            if len(rows) < 6:
                continue
            pre = physical_parts(rows)
            sigs, groups = packet_sigs(pre, formula)
            chance = Fraction()
            for physical, payers, n in representatives(pre):
                post = physical_parts(rows + (row(t + 1, payers),))
                if sum(bool(p & physical) for p in post) >= 2:
                    chance += Fraction(2 * n, (8 + 4 * len(rows)) * (len(physical) - 1))
            bank[(len(rows), word)] = (sigs, chance, rows, groups)
    return bank


def literal_copy(left, right, law_groups):
    a = {holder_swap(i): {arm_swap(x) for x in (r.x, r.y, *r.fresh)} for i, r in enumerate(left[2], 1)}
    b = {i: {r.x, r.y, *r.fresh} for i, r in enumerate(right[2], 1)}
    if a != b:
        return False
    if law_groups:
        return {frozenset(arm_swap(x) for x in g) for g in left[3]} == right[3]
    return True


def classify(bank):
    result = {}
    for key in ("menu", "issuance", "represented", "joint"):
        counts = Counter()
        touched = set()
        matches = []
        for (p, a), (q, b) in combinations(sorted(bank.items()), 2):
            if a[0][key] != b[0][key]:
                counts["pair_unmatched"] += 1
                continue
            counts["matched"] += 1
            touched.update((p, q))
            same = a[1] == b[1]
            counts["agreeing" if same else "differing"] += 1
            full = literal_copy(a, b, key in ("represented", "joint"))
            counts["arm_swap_carries_complete_relation"] += full
            matches.append({"stages": [p, q], "probabilities": [str(a[1]), str(b[1])],
                            "physical_symmetry": full})
        counts["stages_without_match"] = len(bank) - len(touched)
        result[key] = {"counts": counts, "matches": matches}
    return result


if __name__ == "__main__":
    print(json.dumps(classify(make_bank()), indent=2))
