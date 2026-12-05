"""Explain the cutoff and exhaust old-name pairs in the ten preceding saved births."""

from collections import Counter
from contextlib import ExitStack
import gzip
from itertools import combinations, product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
SEAL = "e2b77955942aee5d1c9916815f7df02e25badaa4"
PINS = (3, 6, 22)
OLD_PAIR = (5, 24)
SIGNS = (1, 0)
BIRTH_23 = (5, 24, 30)
LOWER = (3, 14, 22)
SHORT_ROSTER = ((5, 12, 24), (6, 17, 24), (12, 17, 22))


def sealed(path):
    saved = subprocess.check_output(["git", "show", f"{SEAL}:{path.relative_to(ROOT)}"], cwd=ROOT)
    assert saved == path.read_bytes()
    return saved


def clauses(roster):
    for knot in roster:
        yield [name + 1 for name in knot]
        yield [-name - 1 for name in knot]


def require_values(names, values):
    return [(name + 1) * (2 * value - 1) for name, value in zip(names, values, strict=True)]


def projections(solver, fixed, names):
    return {bits for bits in product((0, 1), repeat=len(names))
            if solver.solve(assumptions=fixed + require_values(names, bits))}


def bin_pins(t):
    return require_values(PINS, (1 - t, t, 1 - t))


def encoded(words):
    return ["".join(map(str, word)) for word in sorted(words)]


def cut_forms(base, births):
    return {"intact": base + births,
            "omit23": base + tuple(k for k in births if k != BIRTH_23),
            "omit_lower": tuple(k for k in base if k != LOWER) + births,
            "omit_both": tuple(k for k in base + births if k not in {LOWER, BIRTH_23})}


def early_losses(base, births):
    """Older and fresh outputs are counted separately. No incidence requirement."""
    totals = Counter()
    early = []
    for age in range(24, 34):
        before = base + births[:age - 1]
        prior_names = sorted({v for law in before for v in law})
        width = len(prior_names)
        assert prior_names == list(range(width))
        added = births[age - 1]
        fresh = max(added) == width
        names = prior_names + ([width] if fresh else [])
        axes = [(v,) for v in names if v >= 27 and v != 30]
        axes.extend(pair for pair in combinations(names, 2) if any(v >= 27 and v != 30 for v in pair))
        counts = Counter()
        forms = cut_forms(base, births[:age])
        with ExitStack() as stack:
            pre = stack.enter_context(Minisat22(bootstrap_with=clauses(before)))
            solvers = {key: stack.enter_context(Minisat22(bootstrap_with=clauses(roster)))
                       for key, roster in forms.items() if key != "omit_both"}
            for names_read in axes:
                kind = "fresh_output" if fresh and width in names_read else "old_names"
                if fresh and kind == "old_names":
                    counts["unchanged_old_projections_by_fresh_extension"] += 1
                    continue
                counts[kind + "_axes_read"] += 1
                pre_table = projections(pre, bin_pins(1), names_read)
                post_table = projections(solvers["intact"], bin_pins(1), names_read)
                if pre_table == post_table:
                    continue
                assert post_table and post_table < pre_table
                marginal_open = len(names_read) == 1 or all(len({word[i] for word in post_table}) == 2 for i in (0, 1))
                for word in sorted(pre_table - post_table):
                    counts[kind + "_all_signed_losses"] += 1
                    counts[kind + "_proper_signed_losses"] += int(marginal_open)
                    cuts = {}
                    for switch in ("omit23", "omit_lower"):
                        available = []
                        for sign in SIGNS:
                            value = word if sign == 1 else tuple(1 - bit for bit in word)
                            fixed = bin_pins(sign) + require_values(names_read, value)
                            available.append(solvers[switch].solve(assumptions=fixed))
                        assert available[0] == available[1]
                        cuts[switch] = available[0]
                    if cuts["omit23"]:
                        counts[kind + "_signed_losses_reopened_by_23"] += 1
                        early.append({"birth": age, "output": kind, "names": names_read, "word_010": word,
                                      "both_marginals_open_if_binary": marginal_open, "second_cut_reopens": cuts["omit_lower"]})
        totals.update(counts)
    return {"range": [24, 33], "counts": dict(totals), "new_losses_reopened_by_23": early,
            "reading": "All unary or binary choices involving another grown name. Also counts losses with a fixed "
                       "marginal. Fresh-output pre-tables lift each old assignment by a free, previously absent bit."}


def main():
    history = json.loads(sealed(OUT / "growth/history.json"))
    rows = json.loads(gzip.decompress(sealed(OUT / "readings/rows.json.gz")))
    base = tuple(map(tuple, history["base"]))
    births = tuple(map(tuple, history["births"]))
    assert (base[12], base[22], births[33]) == SHORT_ROSTER
    assert base[13] == LOWER and births[22] == BIRTH_23
    signed = {}
    for age in (23, 33, 34, 623):
        signed[age] = {}
        for key, laws in cut_forms(base, births[:age]).items():
            with Minisat22(bootstrap_with=clauses(laws)) as solver:
                signed[age][key] = [encoded(projections(solver, bin_pins(t), OLD_PAIR)) for t in SIGNS]
        if age >= 34:
            for value in signed[age].values():
                assert value == [["00", "01", "10"], ["01", "10", "11"]]
        else:
            assert all(signed[age][key] == [["00", "01", "10", "11"]] * 2
                       for key in ("omit23", "omit_lower", "omit_both"))
    names = (5, 24, 6, 22)
    with Minisat22(bootstrap_with=clauses(SHORT_ROSTER)) as solver:
        table = encoded(projections(solver, [], names))
        assert set(table) == set(encoded(product((0, 1), repeat=4))) - {"0001", "1110"}
    removal = []
    for knot in SHORT_ROSTER:
        remainder = tuple(law for law in SHORT_ROSTER if law != knot)
        with Minisat22(bootstrap_with=clauses(remainder)) as solver:
            removal.append({"removed": knot,
                            "both_excluded_words_reopen": all(solver.solve(assumptions=require_values(names, bits))
                                                              for bits in ((0, 0, 0, 1), (1, 1, 1, 0)))})
    assert all(row["both_excluded_words_reopen"] for row in removal)
    at27 = births[26]
    trace = json.loads(gzip.decompress(sealed(OUT / "growth/history_offers.json.gz")))
    paid = next(row[2] for row in trace["rows"] if row[1] == 27 and row[5] == "accepted")
    payers = [i for i, law in enumerate(births[:26], 1) if set(paid) <= set(law)]
    assert at27 == (5, 30, 33) and paid == [5, 30] and payers == [23]
    assert not any(set(paid) <= set(law) for law in base)
    closest = next(row for row in rows if row["outcome"] == "one_cut_release")
    unary, = [row for row in rows if row["tier"] == "unary"]
    start = set(base + births[:23])
    held = {pair for knot in start for pair in combinations(knot, 2)}
    present = sorted({v for knot in start for v in knot})
    old_offers = sum(1 for knot in combinations(present, 3)
                     if knot not in start and any(pair in held for pair in combinations(knot, 2)))
    assert (len(present), len(start), len(held), old_offers) == (31, 55, 112, 2472)
    report = {"one_step_offer_count_before_gate": {"names": len(present), "written": len(start),
                                                   "held_pairs": len(held), "distinct_old_options": old_offers},
              "role": "post-stop analysis of the saved history only", "science_seal": SEAL,
              "blocking_birth": 34, "independent_three_knots": SHORT_ROSTER, "four_name_order": names,
              "three_knot_projection": table, "three_knot_single_removals": removal, "signed_old_pair_tables": signed,
              "funded_reuse": {"birth": 27, "law": at27, "paid_pair": paid, "only_earlier_payer": payers},
              "closest_by_restoration": closest, "only_unary_loss": unary, "early_expanded_screen": early_losses(base, births)}
    (OUT / "explanation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["early_expanded_screen"], sort_keys=True))


if __name__ == "__main__":
    main()
