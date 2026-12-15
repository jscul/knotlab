"""Check the four tapes by reducing the complete physical incidence at every cut."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/referee-R1"))
from short_tapes import Row, physical_parts


TAPES = RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1/joined_short.json"


def row(t, pair):
    return next(Row.read([(*pair, range(9 + t * 6, 15 + t * 6))]))


def origin(n):
    return 0 if n <= 8 else (n - 9) // 6 + 1


def side(n):
    if origin(n) in (1, 3, 4):
        return "left"
    if origin(n) in (2, 5, 6):
        return "right"
    return "rest"


def matching(word):
    return {x: y for bit, a, b in zip(word, (12, 18), (21, 33))
            if bit == "B" for x, y in ((a, b), (b, a))}


def representatives(parts):
    for part in parts:
        groups = defaultdict(list)
        for n in sorted(part):
            groups[origin(n)].append(n)
        for p, q in combinations_with_replacement(groups.values(), 2):
            if p is q:
                if len(p) >= 2:
                    yield part, (p[0], p[1]), comb(len(p), 2)
            else:
                yield part, (p[0], q[0]), len(p) * len(q)


def children(rows, part, pair):
    fresh = row(len(rows), pair)
    extended = rows + (fresh,)
    parts = physical_parts(extended)
    old = [p & part for p in parts if p & part]
    assert sum(map(len, old)) == len(part) - 2
    return extended, parts, old


def second(rows, parts, first):
    ans = Counter()
    total = 8 + 4 * len(rows)
    for part, pair, n in representatives(parts):
        weight = Fraction(2 * n, total * (len(part) - 1))
        _, _, old = children(rows, part, pair)
        ans["normalization"] += weight
        if len(old) >= 2:
            ans["E2"] += weight
            if len(set(pair) & first) == 1:
                ans["E2_uses_one"] += weight
            if any(p & first and q - first for p in old for q in old if p is not q):
                ans["E2_splits_first"] += weight
    assert ans["normalization"] == 1
    return ans


def audit(rows, word, deep):
    parts = physical_parts(rows)
    rename = matching(word)
    total = 8 + 4 * len(rows)
    pairs = sum(comb(len(p), 2) for p in parts)
    classes, masses, cells = Counter(), Counter(), Counter()
    for part, pair, n in representatives(parts):
        weight = Fraction(2 * n, total * (len(part) - 1))
        future, new, old = children(rows, part, pair)
        loss = len(old) >= 2
        masses["normalization"] += weight
        masses["E1"] += weight * loss
        aligned = tuple(rename.get(x, x) for x in pair)
        tag = "/".join(sorted(side(x) for x in aligned))
        if loss:
            cells[tag] += n
        classes["first"] += 1
        if deep:
            first = set(future[-1].fresh)
            scores = second(future, new, first)
            for key in ("E2", "E2_splits_first", "E2_uses_one"):
                masses[key] += weight * scores[key]
                masses["E1_and_" + key] += weight * loss * scores[key]
    assert masses["normalization"] == 1
    out = {
        "named_parts": sorted(sorted(rename.get(x, x) for x in p) for p in parts),
        "sizes": sorted(map(len, parts)),
        "pairs": pairs,
        "physical_classes": classes["first"],
        "mass": {k: str(v) for k, v in masses.items()},
    }
    if len(rows) == 7:
        out["loss_counts_by_sides"] = cells
        out["physical_controls"] = {}
        for label, pair in (("actual", (14, 20)), ("rival", (14, 5))):
            part, = (p for p in parts if set(pair) <= p)
            future, new, old = children(rows, part, pair)
            raw = second(future, new, set(future[-1].fresh))
            assert any(set((22, 34)) <= p for p in parts)
            out["physical_controls"][label] = {
                "payer": pair, "E1": int(len(old) >= 2),
                "meeting_22_34_after": any(set((22, 34)) <= p for p in new),
                **{k: str(raw[k]) for k in ("E2", "E2_splits_first", "E2_uses_one")},
            }
    return out


def name_risks(rows, pair):
    future = rows + (row(len(rows), pair),)
    fresh = future[-1].fresh
    mark = fresh[0]
    previous = physical_parts(future)
    cohort, = [p for p in previous if mark in p]
    available = cohort.difference(fresh)
    losses = Counter()
    denom = 40 * (len(cohort) - 1)
    for p in combinations(sorted(cohort), 2):
        if mark in p:
            continue
        _, child, _ = children(future, cohort, p)
        kept, = [q for q in child if mark in q]
        losses.update(available.difference(p, kept))
    return {n: Fraction(2 * losses[n], denom) for n in available}


def controls(tapes):
    rows = {w: r[:7] for w, r in tapes.items()}
    start, = physical_parts(rows["AA"])
    candidates = defaultdict(list)
    for n in sorted(start.difference((14, 20))):
        key = tuple(origin(matching(w).get(n, n)) for w in rows)
        candidates[key].append(n)
    rivals = [(payer, group[0]) for payer in (14, 20) for group in candidates.values()]

    def risks(pair):
        aligned = {}
        for w, tape in rows.items():
            rename = matching(w)
            used = tuple(rename.get(n, n) for n in pair)
            out = name_risks(tape, used)
            aligned[w] = {rename.get(n, n): val for n, val in out.items()}
        return aligned

    signs = {"AA": 1, "AB": -1, "BA": -1, "BB": 1}
    base = risks((14, 20))
    record = []
    for pair in rivals:
        variant = risks(pair)
        eligible = set.intersection(*(set(part) for part in (*base.values(), *variant.values())))
        gaps = {n: sum(signs[w] * (variant[w][n] - base[w][n]) for w in rows)
                for n in sorted(eligible)}
        record.append({"payer": list(pair), "always_offered_old_names": sorted(gaps),
                       "nonzero_rival_gap_differences": {n: str(q) for n, q in gaps.items() if q}})
    return record


def closed_arms(bits):
    rows = []

    def pay(x, y):
        entry = row(len(rows), (x, y))
        assert any({x, y} <= part for part in physical_parts(rows))
        rows.append(entry)
        return entry.fresh

    a = pay(1, 2)
    b = tuple(range(3, 9))
    left, right, spare = [pay(x, y) for x, y in zip(a[:3], b[:3])]
    for source, bit in zip((left, right), bits):
        u = pay(source[0], source[1])
        v = pay(source[2], u[0])
        w = pay(u[1], v[0])
        pay(w[0], u[2] if bit == "1" else v[1])
    return tuple(rows), frozenset(spare)


def substituted_payer(bits, limit=None):
    rows, spare = closed_arms(bits)
    before = physical_parts(rows)
    part, = before
    assert len(part) == 56
    total_mass = 0
    for i, (_, first, count) in enumerate(representatives(before)):
        if limit is not None and i == limit:
            break
        if spare.intersection(first):
            continue
        future, new, _ = children(rows, part, first)
        if len(new) != 1:
            continue
        serving, = new
        f = future[-1].fresh
        groups = defaultdict(list)
        for z in sorted(serving.difference(spare, f)):
            groups[origin(z)].append(z)
        for group in groups.values():
            z = group[0]
            _, _, actual = children(future, serving, (z, f[0]))
            if len(actual) < 2:
                continue
            _, _, rival = children(future, serving, (z, min(spare)))
            if len(rival) == 1:
                total_mass += count * len(f) * len(group)
    return total_mass


def main():
    ways = json.loads(TAPES.read_text())["ways"]
    report, tapes = {}, {}
    for word, case in ways.items():
        rows = ()
        for t, pair in enumerate(case["tape"]):
            assert any(set(pair) <= p for p in physical_parts(rows))
            rows += (row(t, pair),)
        tapes[word] = rows
        report[word] = {cut: audit(rows[:cut], word, cut in (7, 18))
                        for cut in range(6, 19)}
    substitute = {w: substituted_payer(w) for w in ("00", "01", "10", "11")}
    mixed = substitute["00"] + substitute["11"] - substitute["01"] - substitute["10"]
    assert mixed == 2 * 378
    return {"cuts": report, "fixed_receipt_slot_rivals": controls(tapes),
            "closed_two_arm_substitution": {"successful_ordered_birth_pairs": substitute,
                                            "common_denominator": comb(56, 2) * comb(60, 2),
                                            "mixed_numerator": mixed}}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
