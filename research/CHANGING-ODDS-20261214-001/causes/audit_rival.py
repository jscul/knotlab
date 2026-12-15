"""Independent physical replay of the joint payment and its rival at cut seven.

Uses the primitive allowed relation directly. Includes the chance of spending
either watched name when checking one particular new–old meeting.
"""

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "SELF-ORGANIZE-20261214-001/referee-R1"
sys.path.insert(0, str(PRIOR))
from literal_histories import Diagram, History, SEED


ORDER = ("AA", "AB", "BA", "BB")
RIVALS = ((14, 20), (14, 5))


def offering_group(x):
    return 0 if x <= 8 else 1 + (x - 9) // 6


def group_pairs(groups):
    for a, b in combinations_with_replacement(sorted(groups), 2):
        ga, gb = groups[a], groups[b]
        if a == b and len(ga) < 2:
            continue
        if ga and gb:
            if a == b:
                yield a, b, (ga[0], ga[1]), comb(len(ga), 2)
            else:
                yield a, b, (ga[0], gb[0]), len(ga) * len(gb)


def start(label):
    tapes = json.loads((PRIOR / "joined_short.json").read_text())["ways"]
    d = Diagram()
    h = History(d.primitive(SEED), frozenset(SEED))
    for pair in tapes[label]["tape"][:7]:
        h = h.after(d, tuple(pair))
    return d, h


def groups_of(names):
    groups = defaultdict(list)
    for x in sorted(names):
        groups[offering_group(x)].append(x)
    return groups


def run(label, first):
    d, h = start(label)
    assert d.meet(h.allowed, (22, 34))
    g = h.after(d, first)
    groups = groups_of(g.live)
    issue = offering_group(max(g.live))
    proposal_classes = [(a, b, pair, count) for a, b, pair, count in group_pairs(groups)
                        if d.meet(g.allowed, pair)]
    degrees = defaultdict(int)
    for a, b, _, _ in proposal_classes:
        degrees[a] += len(groups[b]) - (a == b)
        if a != b:
            degrees[b] += len(groups[a])
    total_names = sum(len(names) for a, names in groups.items() if degrees[a])
    old_legal = {(a, b) for a, b, _, _ in proposal_classes}
    old_chance, fresh_chance, spent_chance, total = [Fraction() for _ in range(4)]
    named_risk = {a: Fraction() for a in groups if a != issue and (a, issue) in old_legal}
    for a, b, pair, count in proposal_classes:
        pair_mass = count * (Fraction(1, degrees[a]) + Fraction(1, degrees[b])) / total_names
        total += pair_mass
        child = g.after(d, pair)
        left = {k: [x for x in names if x not in pair] for k, names in groups.items()}
        loss, mixed_age_loss = False, False
        for i, j, probe, _ in group_pairs(left):
            if (i, j) not in old_legal or (loss and j != issue):
                continue
            if d.meet(child.allowed, probe):
                continue
            loss = True
            if j == issue and i != issue:
                mixed_age_loss = True
                survival = Fraction(len(left[i]), len(groups[i])) * Fraction(
                    len(left[issue]), len(groups[issue]))
                named_risk[i] += pair_mass * survival
        old_chance += loss * pair_mass
        fresh_chance += mixed_age_loss * pair_mass
        spent_chance += loss * (a != issue and b == issue) * pair_mass
    assert total == 1
    first_loss = any(j != issue and (i, j) not in old_legal
                     for i, j, _, _ in group_pairs(groups))
    return {
        "first_payment": first, "issued": list(groups[issue]), "degrees_by_name": {
            x: degrees[k] for k, names in groups.items() for x in names},
        "first_old_loss": first_loss,
        "22_34_met_before_first": True,
        "22_34_meet_after_first": d.meet(g.allowed, (22, 34)) if {22, 34} <= g.live else None,
        "legal_unordered_second_draws": sum(c for *_, c in proposal_classes),
        "second_old_loss": str(old_chance), "second_first_receipt_and_older_loss": str(fresh_chance),
        "second_old_loss_spending_one_first_receipt": str(spent_chance),
        "second_loss_with_one_particular_first_receipt_name_by_older_name": {
            x: str(named_risk[k]) if k in named_risk else None
            for k, names in groups.items() if k != issue for x in names},
    }


def physical_census():
    all_rows, totals = {}, {}
    for key in ORDER:
        d, h = start(key)
        groups = groups_of(h.live)
        classes = list(group_pairs(groups))
        assert len(h.live) == 36 and all(d.meet(h.allowed, pair) for _, _, pair, _ in classes)
        sums = defaultdict(Fraction)
        all_rows[key] = {}
        for a, b, pair, count in classes:
            row = run(key, pair)
            all_rows[key][a, b] = row
            mass = Fraction(count, comb(len(h.live), 2))
            sums["total"] += mass
            event = int(row["first_old_loss"])
            fresh = Fraction(row["second_first_receipt_and_older_loss"])
            second = Fraction(row["second_old_loss"])
            sums["E1"] += mass * event
            sums["E2"] += mass * second
            sums["fresh_old"] += mass * fresh
            sums["E1_E2"] += mass * event * second
            sums["E1_fresh_old"] += mass * event * fresh
            sums["E2_spends_one_first_receipt"] += mass * Fraction(row["second_old_loss_spending_one_first_receipt"])
        assert sums["total"] == 1
        totals[key] = {e: str(q) for e, q in sums.items()}
    return all_rows, totals


def all_rivals(all_rows):
    """Only the distinguished unspent names within a single issue need rematching."""
    _, h = start("AA")
    out = []
    match = {
        key: {a: b for way, a, b in ((key[0], 12, 21), (key[1], 18, 33))
              if way == "B" for a, b in ((a, b), (b, a))}
        for key in ORDER
    }
    seen = set()
    for x in (14, 20):
        for y in sorted(h.live.difference({14, 20})):
            signature = tuple(tuple(sorted((offering_group(x), offering_group(match[k].get(y, y)))))
                              for k in ORDER)
            if signature in seen:
                continue
            seen.add(signature)
            older = {}
            for z in sorted(h.live.difference({x, y, 14, 20})):
                chances = []
                for i, key in enumerate(ORDER):
                    sym = match[key]
                    physical = sym.get(z, z)
                    other_slots = []
                    for source in (signature[i], (1, 2)):
                        row = all_rows[key][source]
                        # Any surviving slot of the same physical issue represents z.
                        watch = row["second_loss_with_one_particular_first_receipt_name_by_older_name"]
                        risks = {risk for name, risk in watch.items()
                                 if offering_group(name) == offering_group(physical)}
                        assert len(risks) == 1
                        other_slots.append(risks.pop())
                    chances.append(other_slots)
                if all(q is not None for both in chances for q in both):
                    diffs = [Fraction(rival) - Fraction(actual) for rival, actual in chances]
                    interaction = diffs[0] - diffs[1] - diffs[2] + diffs[3]
                    older[z] = str(interaction)
            out.append({"rival": [x, y], "mixed_rival_minus_actual_by_old_name": older})
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.all:
        all_rows, totals = physical_census()
        rows = {"two_draw": totals, "all_single_payer_rivals": all_rivals(all_rows)}
    else:
        rows = {key: [run(key, pair) for pair in (RIVALS[:1] if args.pilot else RIVALS)]
                for key in (ORDER[:1] if args.pilot else ORDER)}
    text = json.dumps(rows, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
