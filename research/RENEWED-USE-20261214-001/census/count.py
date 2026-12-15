"""Count two successive uses and a matched earlier-payment replay."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
SERIES = HERE.parents[1] / "CHANGING-ODDS-20261214-001/series"
sys.path.insert(0, str(SERIES))
from physical import children, closed_prepare, issue, world_at


@dataclass(frozen=True)
class Draw:
    pair: tuple
    roles: tuple
    multiplicity: int
    serving_names: int
    weight: Fraction


def entrance(settings):
    tape, desc, _, _ = closed_prepare(tuple(map(int, settings)))
    reserve = issue(4)
    groups = {f"outside {arm + 1}" if kind == "outside" else f"contribution {arm + 1} {role}": names
              for kind, arm, role, names in desc}
    groups["F"] = reserve
    world = world_at(tape)
    assert len(tape) == 12 and len(world.parts) == 1 and len(world.where) == 56
    return tape, world, groups, reserve


def draw_classes(world, groups):
    """Permute remaining distinctions within a group, while fixing all groups."""
    named = [n for group in groups.values() for n in group if n in world.where]
    assert len(named) == len(world.where) and set(named) == world.where.keys()
    eligible = len(named)
    draws = []
    for part in world.parts.values():
        size = len(part.names)
        assert size > 1
        subsets = [(role, tuple(n for n in names if n in part.varof)) for role, names in groups.items()]
        subsets = [(role, names) for role, names in subsets if names]
        unit = Fraction(2, eligible * (size - 1))
        for role, names in subsets:
            if len(names) > 1:
                number = comb(len(names), 2)
                draws.append(Draw(names[:2], (role, role), number, size, unit * number))
        for (r, a), (s, b) in combinations(subsets, 2):
            number = len(a) * len(b)
            draws.append(Draw((a[0], b[0]), (r, s), number, size, unit * number))
    assert sum(draw.weight for draw in draws) == 1
    return draws


def can_meet(world, pair):
    a, b = pair
    assert a != b
    return a in world.where and world.where[a] == world.where.get(b)


def pay(world, pair, receipt):
    after, kept = children(world, pair, receipt)
    return after, [group for group in kept if group]


def loss_count(old_groups):
    return sum(len(a) * len(b) for a, b in combinations(old_groups, 2))


def lost_pairs(old_groups):
    return sorted(tuple(sorted((a, b))) for sources in combinations(old_groups, 2)
                  for a, b in product(*sources))


def bypass_check(bypass, payer, fresh, actual_losses):
    missing = sorted(set(payer) - bypass.where.keys())
    if missing:
        return {"answer": "missing_third_payer", "missing": missing}
    if not can_meet(bypass, payer):
        return {"answer": "third_payer_refused"}
    after, groups = pay(bypass, payer, fresh)
    present = [pair for pair in actual_losses if all(n in bypass.where for n in pair)]
    before = [pair for pair in present if can_meet(bypass, pair)]
    restored = [pair for pair in before if can_meet(after, pair)]
    if restored:
        outcome = "all_watches_restored" if restored == actual_losses else "some_watches_restored"
    elif not present:
        outcome = "no_watch_present"
    elif not before:
        outcome = "no_watch_offered_before"
    else:
        outcome = "no_watch_restored"
    return {"answer": outcome, "available_watches": len(present), "offered_before_watches": len(before),
            "restored_watches": len(restored), "watch": restored[0] if restored else None,
            "bypass_third_losses": loss_count(groups)}


def third_draws(actual, bypass, groups, reserve, y, fresh, stats, paths, first, second, second_losses):
    prefix = first.weight * second.weight
    y = set(y)
    for draw in draw_classes(actual, groups):
        stats["third_classes"] += 1
        mass = prefix * draw.weight
        if set(draw.pair) & reserve:
            stats["third_spent_reserve"] += mass
            continue
        if len(set(draw.pair) & y) != 1:
            stats["third_wrong_payers"] += mass
            continue
        _, kept = pay(actual, draw.pair, fresh)
        if len(kept) < 2:
            stats["third_no_loss"] += mass
            continue
        q, = set(draw.pair) - y
        rival = (min(reserve), q)
        if not can_meet(actual, rival):
            stats["third_rival_refused"] += mass
            continue
        _, rival_kept = pay(actual, rival, fresh)
        if len(rival_kept) > 1:
            stats["third_rival_loses"] += mass
            continue
        stats["two_uses"] += mass
        actual_losses = lost_pairs(kept)
        result = bypass_check(bypass, draw.pair, fresh, actual_losses)
        stats["bypass_" + result["answer"]] += mass
        if result.get("restored_watches"):
            stats["linked_uses"] += mass
            if result["bypass_third_losses"]:
                stats["linked_with_other_bypass_losses"] += mass
        z, = set(second.pair) - set(groups["W"])
        counts = first.multiplicity * second.multiplicity * draw.multiplicity
        paths.append({"draws": [asdict(d) for d in (first, second, draw)], "class_weight": mass,
                      "number_of_paths": counts, "named_path_weight": mass / counts,
                      "second_rival": (min(reserve), z), "third_rival": rival,
                      "second_lost_meetings": second_losses, "third_lost_meetings": len(actual_losses),
                      "bypass": result})


def second_draws(middle, groups, reserve, w, y, fresh, stats, paths, first):
    for draw in draw_classes(middle, groups):
        stats["second_classes"] += 1
        mass = first.weight * draw.weight
        if set(draw.pair) & reserve:
            stats["second_spent_reserve"] += mass
            continue
        if len(set(draw.pair) & w) != 1:
            stats["second_wrong_payers"] += mass
            continue
        actual, kept = pay(middle, draw.pair, y)
        if len(kept) < 2:
            stats["second_no_loss"] += mass
            continue
        z, = set(draw.pair) - w
        rival = (min(reserve), z)
        assert can_meet(middle, rival), "the accepted first draw leaves one whole part"
        bypass, rival_kept = pay(middle, rival, y)
        if len(rival_kept) > 1:
            stats["second_rival_loses"] += mass
            continue
        stats["B2"] += mass
        stats["B2_classes"] += 1
        third_draws(actual, bypass, {**groups, "Y": y}, reserve, y, fresh, stats, paths, first,
                    draw, loss_count(kept))


def census(settings, pilot=0):
    tape, world, groups, reserve = entrance(settings)
    w, y, fresh = (issue(i) for i in (13, 14, 15))
    stats = Counter()
    paths = []
    draws = draw_classes(world, groups)
    take = draws
    if pilot:
        take = sorted(draws, key=lambda d: set(d.pair) != {35, 36})[:pilot]
    for draw in take:
        stats["covered_first_draw"] += draw.weight
        if set(draw.pair) & set(reserve):
            stats["first_spent_reserve"] += draw.weight
            continue
        middle, _ = pay(world, draw.pair, w)
        if len(middle.parts) != 1:
            stats["first_divided"] += draw.weight
            continue
        second_draws(middle, {**groups, "W": w}, set(reserve), set(w), y, fresh, stats, paths, draw)
    mass_keys = (
        "covered_first_draw", "first_spent_reserve", "first_divided", "second_spent_reserve",
        "second_wrong_payers", "second_no_loss", "second_rival_loses", "B2",
        "third_spent_reserve", "third_wrong_payers", "third_no_loss", "third_rival_refused",
        "third_rival_loses", "two_uses", "bypass_missing_third_payer", "bypass_third_payer_refused",
        "bypass_no_watch_present", "bypass_no_watch_offered_before", "bypass_no_watch_restored",
        "bypass_some_watches_restored", "bypass_all_watches_restored", "linked_uses",
        "linked_with_other_bypass_losses",
    )
    assert stats.keys() <= set(mass_keys) | {"second_classes", "B2_classes", "third_classes"}
    probabilities = {k: Fraction(stats[k]) for k in mass_keys}
    assert sum(v for k, v in probabilities.items() if k.startswith(("first_", "second_"))) + stats["B2"] == stats["covered_first_draw"]
    assert sum(v for k, v in probabilities.items() if k.startswith("third_")) + stats["two_uses"] == stats["B2"]
    assert sum(v for k, v in probabilities.items() if k.startswith("bypass_")) == stats["two_uses"]
    assert sum(path["class_weight"] for path in paths) == stats["two_uses"]
    if not pilot:
        previous = json.loads((SERIES / "reserve.json").read_text())
        old_answer = next(row for row in previous["rows"] if row["settings"] == settings)
        assert stats["covered_first_draw"] == 1 and stats["B2"] == Fraction(old_answer["probability"])
    return {"settings": settings, "preparation": tape, "reserve": reserve, "W": w, "Y": y,
            "first_classes": len(draws), "first_classes_checked": len(take),
            **{k: stats[k] for k in ("second_classes", "B2_classes", "third_classes")},
            "probabilities": probabilities,
            "conditional_on_B2": {k: Fraction(stats[k], stats["B2"]) for k in ("two_uses", "linked_uses")}
            if stats["B2"] else None, "paths": paths}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bits", nargs="+", default=("00", "01", "10", "11"))
    parser.add_argument("--pilot", type=int, default=0, help="First draw classes per setting, sample only")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    results = []
    for bits in args.bits:
        started = perf_counter()
        row = census(bits, args.pilot)
        results.append(row)
        print(bits, row["first_classes_checked"], row["B2_classes"], row["third_classes"],
              row["probabilities"]["two_uses"], row["probabilities"]["linked_uses"],
              f"{perf_counter() - started:.3f} s", file=sys.stderr, flush=True)
    evidence = {"pilot": bool(args.pilot), "rows": results}
    if not args.pilot and {row["settings"] for row in results} == {"00", "01", "10", "11"}:
        evidence["mixed_difference_11_minus_10_minus_01_plus_00"] = {
            key: sum((-1) ** row["settings"].count("0") * row["probabilities"][key] for row in results)
            for key in ("B2", "two_uses", "linked_uses")}
    evidence = json.dumps(evidence, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(evidence)
    elif not args.pilot:
        sys.stdout.write(evidence)
