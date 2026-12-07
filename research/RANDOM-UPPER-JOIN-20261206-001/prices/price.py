"""Price the registered physical prefixes exactly, with no upper draws."""

from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import gzip
import json
from math import comb, prod
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = "FIFTH-JOIN-TAIL-20261206-001C"
SOURCE = ROOT / "artifacts" / OLD / (OLD + "-E001_native_modules")
LEAF = ROOT / "research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A/paid/rough-01-47/01.json.gz"
MODULE_SHA = "9ac5a10b76590c1ad07eb18674bfc3a4e539c9b11ff2754562dd4ca5e0d62ff5"
OLD_WEIGHT = Fraction(9, 10)
FRESH_WEIGHT = Fraction(1, 10)


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def show(value):
    with localcontext() as ctx:
        ctx.prec = 16
        number = Decimal(value.numerator) / Decimal(value.denominator)
        return {"exact": str(value), "decimal": f"{number:.12E}"}


def sources():
    module = SOURCE / "module.json"
    assert sha256(module.read_bytes()).hexdigest() == MODULE_SHA
    data = read(module)
    assert sha256(LEAF.read_bytes()).hexdigest() == data["inputs"][str(LEAF.relative_to(ROOT))]
    parent = read(LEAF)["results"][0]["top"]["winner"]["both_paid_parents"][0]
    archived = data["source_module"]["physical_parent"]
    assert parent["physical_parent"] == archived
    base = tuple(map(tuple, data["source_module"]["base"]))
    assert list(map(list, base)) == parent["paid"]["literal"]["intact"]["stage"][: len(base)]
    return base, archived["moves"]


def menu(stage):
    others = defaultdict(set)
    pairs = set()
    for knot in stage:
        for pair in combinations(knot, 2):
            pairs.add(pair)
            third, = set(knot) - set(pair)
            others[third].add(pair)
    names = {v for row in stage for v in row}
    safe = {p for p in pairs if others[p[0]].isdisjoint(others[p[1]])}
    return names, pairs, safe


def price_step(stage, move):
    names, pairs, safe = menu(stage)
    payer, third, fresh = move
    knot = tuple(sorted((*payer, third)))
    assert knot not in stage and tuple(sorted(payer)) in pairs
    assert set(knot) - names == ({third} if fresh else set())
    paying = sorted(p for p in combinations(knot, 2) if p in pairs)
    n, h = len(names), len(pairs)
    if fresh:
        assert paying == [tuple(sorted(payer))] and paying[0] in safe
        raw = FRESH_WEIGHT / h
    else:
        raw = OLD_WEIGHT * len(paying) / (n * h)
    # Each existing knot has all three payer spellings. The two payer endpoints
    # are invalid choices of the old third and disjoint from written repeats.
    syntax = h * (n - 2) - 3 * len(stage)
    accept_hi = FRESH_WEIGHT * len(safe) / h + OLD_WEIGHT * syntax / (h * n)
    # The source has separately certified the present target on the old steps.
    accept_lo = FRESH_WEIGHT * len(safe) / h + (raw if not fresh else 0)
    assert 0 < accept_lo <= accept_hi <= 1
    detail = {
        "names": n, "knots": len(stage), "held_pairs": h, "fresh_legal_pairs": len(safe),
        "old_syntax_valid_spellings": syntax, "knot": knot, "fresh": fresh,
        "all_physical_paying_pairs": paying, "raw": str(raw),
        "total_acceptance_lower": str(accept_lo), "total_acceptance_upper": str(accept_hi),
        "next_accepted_lower": str(raw / accept_hi), "next_accepted_upper": str(raw / accept_lo),
    }
    if not fresh:
        a, b = paying[0]
        assert len(paying) == 1 and (a, b) in safe
        supporters = [v for v, w in ((a, b), (b, a))
                      if all(w in row for row in stage if v in row)]
        assert supporters
        detail["protected_companion_on_payer"] = supporters
        detail["old_before_competing_fresh_upper"] = str(Fraction(9, n + 9))
    return knot, detail


def sequence(base, moves):
    stage = list(base)
    stats = []
    for move in moves:
        knot, step = price_step(stage, move)
        stats.append(step)
        stage.append(knot)
    exact, lower, upper = [
        prod(Fraction(row[key]) for row in stats)
        for key in ("raw", "next_accepted_lower", "next_accepted_upper")
    ]
    return stats, (exact, lower, upper)


def enumerate_faithful(stage):
    names = sorted({v for knot in stage for v in knot})
    states = [bits for bits in product((0, 1), repeat=len(names))
              if all(len({bits[names.index(v)] for v in knot}) == 2 for knot in stage)]
    for knot in combinations(names, 3):
        observed = {tuple(bits[names.index(v)] for v in knot) for bits in states}
        if len(observed) != (6 if knot in stage else 8):
            return False
    return True


def toy():
    base = ((0, 1, 2), (1, 2, 3))
    names, pairs, safe = menu(base)
    old_count = fresh_count = 0
    for payer in pairs:
        for third in (*sorted(names), len(names)):
            knot = tuple(sorted((*payer, third)))
            if len(set(knot)) < 3 or knot in base:
                continue
            if enumerate_faithful((*base, knot)):
                if third in names:
                    old_count += 1
                else:
                    fresh_count += 1
    assert (fresh_count, old_count) == (len(safe), 4) == (5, 4)
    q = (0, 1, 3)
    ways = sorted(p for p in combinations(q, 2) if p in pairs)
    raw = OLD_WEIGHT * len(ways) / (len(names) * len(pairs))
    accepted = FRESH_WEIGHT * fresh_count / len(pairs) + OLD_WEIGHT * old_count / (len(names) * len(pairs))
    assert (raw, accepted, raw / accepted) == (Fraction(9, 100), Fraction(7, 25), Fraction(9, 28))
    return {"base": base, "old_test": q, "valid_payers": ways, "raw": str(raw),
            "total_acceptance": str(accepted), "next_accepted": str(raw / accepted)}


def probability_triple(values):
    return dict(zip(("consecutive_raw", "consecutive_accepted_lower", "consecutive_accepted_upper"),
                    map(show, values), strict=True))


def diagnostic():
    base, moves = sources()
    rows, prices = sequence(base, moves)
    assert len(base) == 54 and len(rows) == 10
    assert [r["names"] for r in rows if not r["fresh"]] == [50, 53, 54]
    return {"source_module_sha256": MODULE_SHA, "source_paid_file": str(LEAF.relative_to(ROOT)),
            "one_part_rows": rows, "one_part_price": probability_triple(prices), "toy": toy()}


def prefix_checks(base, moves):
    from pysat.solvers import Minisat22

    knots = [tuple(sorted((*p, z))) for p, z, _ in moves]
    summaries = []
    # The complete final physical roster is faithful by the original paid
    # receipt. An earlier subset needs only recover the equal words on omitted
    # final knots whose three names are already present. Complement gives 111.
    subsets = [list(range(i)) + list(range(4, 4 + j)) for i in range(5) for j in range(5)]
    subsets.extend([list(range(9)), list(range(10))])
    for subset in subsets:
        stage = (*base, *(knots[i] for i in subset))
        names = {v for knot in stage for v in knot}
        clauses = [bits for knot in stage for bits in
                   ([v + 1 for v in knot], [-v - 1 for v in knot])]
        witnesses = {}
        with Minisat22(bootstrap_with=clauses) as solver:
            for i, knot in enumerate(knots):
                if i in subset or not set(knot) <= names:
                    continue
                assert solver.solve(assumptions=[-v - 1 for v in knot])
                ones = {v - 1 for v in solver.get_model() if v > 0 and v - 1 in names}
                assert not ones.intersection(knot)
                assert all(0 < len(ones.intersection(row)) < 3 for row in stage)
                witnesses[str(i + 1)] = hex(sum(1 << v for v in ones))
        summaries.append({"written_upper_rows_one_based": [i + 1 for i in subset],
                          "omitted_rows_full_000_witnesses_hex": witnesses})
    return summaries


def all_interleavings(base, moves):
    checks = prefix_checks(base, moves)
    counts = defaultdict(int)
    cache = {}
    totals = [Fraction(0) for _ in range(3)]
    for left_places in combinations(range(8), 4):
        it_left, it_right = iter(range(4)), iter(range(4, 8))
        order = [next(it_left) if i in left_places else next(it_right) for i in range(8)] + [8, 9]
        indices = frozenset()
        rows = []
        for index in order:
            key = indices, index
            if key not in cache:
                selected = [tuple(sorted((*moves[j][0], moves[j][1]))) for j in sorted(indices)]
                _, cache[key] = price_step((*base, *selected), moves[index])
            rows.append(cache[key])
            indices = indices | {index}
        old_widths = tuple(row["names"] for row in rows if not row["fresh"])
        counts[old_widths] += 1
        for i, key in enumerate(("raw", "next_accepted_lower", "next_accepted_upper")):
            totals[i] += prod(Fraction(row[key]) for row in rows)
    assert sum(counts.values()) == comb(8, 4)
    return {"orders": comb(8, 4), "stage_checks": checks, "orders_by_sizes_at_three_old_births":
            [{"sizes": ns, "orders": count} for ns, count in sorted(counts.items())],
            "summed_disjoint_prices": probability_triple(totals)}


def further_depths():
    summary = {}
    for k in (3, 5):
        receipt_path = SOURCE / f"depth{k}.json"
        receipt = read(receipt_path)
        m = 2 ** (k - 2)
        rows, prices = sequence(tuple(map(tuple, receipt["lower"])), receipt["upper"])
        assert [r["held_pairs"] for r in rows] == [103 * m - 3 + 2 * i for i in range(12 * m - 2)]
        assert sum(r["fresh"] for r in rows) == 8 * m - 1
        assert all(len(r["all_physical_paying_pairs"]) == 1 for r in rows)
        summary[str(k)] = {"copies": m, "source_sha256": sha256(receipt_path.read_bytes()).hexdigest(),
                           "fresh": 8 * m - 1, "old": 4 * m - 1, "prices": probability_triple(prices)}
    return summary


def main():
    parser = ArgumentParser()
    parser.add_argument("phase", choices=["diagnostic", "remaining"])
    options = parser.parse_args()
    then = perf_counter()
    if options.phase == "diagnostic":
        result = diagnostic()
    else:
        assert (HERE / "diagnostic.json").is_file(), "Run and time the ten-row and toy diagnostic first"
        base, moves = sources()
        result = {"all_interleavings": all_interleavings(base, moves), "further_depths": further_depths()}
    result["seconds"] = perf_counter() - then
    (HERE / (options.phase + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    print(f"{options.phase}: {result['seconds']:.3f} s")


if __name__ == "__main__":
    main()
