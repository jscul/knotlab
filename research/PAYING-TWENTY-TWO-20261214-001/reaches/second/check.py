"""Physical replay from the filtered twenty to a second loss and a fresh 35."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("filtered_twenty_seed", HERE.parent / "stretch/check.py")
STRETCH = module_from_spec(SPEC)
SPEC.loader.exec_module(STRETCH)
C = STRETCH.C

PREPARATION = (
    ("redeem old pair", (151, 152)),
    ("make K", (219, 220)),
    ("leave marked S", (221, 225)),
    ("first K cross", (226, 231)),
    ("second K cross", (227, 232)),
    ("use second triple", (228, 237)),
    ("first filter double", (233, 234)),
    ("second filter double", (235, 236)),
    ("filter four odd", (255, 261)),
)
S = tuple(range(222, 225))
FIVE = tuple(range(238, 243))
STOCKS = tuple(tuple(range(start, start + 6)) for start in (243, 249))


def mixed(diagram, names):
    return diagram.weight(names, range(1, len(names)))


def active_parity(part):
    d = part.diagram
    phase, = [bit for bit in (0, 1) if d.both(part.missing, d.parity(part.names, bit))]
    return phase


def family_on_omission(root, rows, skipped):
    part = root.acting if skipped == "f" else C.joined(root.children)
    readings = {}
    for row in rows:
        if row.role != skipped:
            before = part
            part = part.advance(row)
            assert part is not None, (skipped, row.role)
            readings[row.role] = (before, part)
    return part, readings


def fixed_exterior(part, local, section):
    """Find one exterior extending every missing word in the proposed section."""
    d = part.diagram
    bad = d.both(section, d.negate(part.missing))
    for name in sorted(local):
        bad = d.hide(bad, name)
    exterior = sorted(part.names - set(local))
    word = d.example(d.negate(bad), exterior)
    if word is None:
        return None
    assignment = dict(zip(exterior, map(int, word), strict=True))
    actual_section = part.missing
    for name, bit in assignment.items():
        actual_section = d.fix(actual_section, name, bit)
    assert d.both(section, d.negate(actual_section)) == 0
    return assignment


def check_filtered_twenty(family, root):
    local = S + FIVE + STOCKS[0] + STOCKS[1]
    actor = family.piece(local)
    assert actor.names == set(local)
    even_or_odd = active_parity(actor)
    d = actor.diagram
    expected = d.all((d.parity(local, even_or_odd), *(mixed(d, block) for block in (S, FIVE, *STOCKS))))
    assert actor.missing == expected

    omitted, _ = family_on_omission(root, family.rows, "f")
    d = omitted.diagram
    opposite = 1 - even_or_odd
    section = d.all((d.parity(local, opposite), *(mixed(d, block) for block in (FIVE, *STOCKS))))
    exterior = fixed_exterior(omitted, local, section)
    assert exterior is not None
    actual_words = actor.count
    opposite_words = d.count(section, local)
    supports = [d.count(d.both(section, d.weight(S, (weight,))), local) for weight in range(4)]
    assert all(supports)
    return {
        "acting_names": local,
        "actual_total": even_or_odd,
        "actual_missing_words": actual_words,
        "withheld_35_total": opposite,
        "withheld_35_missing_words_at_fixed_exterior": opposite_words,
        "withheld_35_words_by_S_weight": supports,
        "fixed_family_exterior": exterior,
    }


def stock_doubles(family, number_of_stocks):
    groups = []
    for index, stock in enumerate(STOCKS[:number_of_stocks], 1):
        u, _, _ = family.pay(f"stock {index} first double", stock[:2])
        v, _, _ = family.pay(f"stock {index} second double", stock[2:4])
        groups.append((stock[4:6], u, v))
    return groups


def check_stock_relation(family, groups, phase):
    untouched = STOCKS[len(groups):]
    names = S + FIVE + tuple(n for group in groups for block in group for n in block)
    names += tuple(n for stock in untouched for n in stock)
    part = family.piece(names)
    assert part.names == set(names)
    d = part.diagram
    factors = [d.parity(names, phase), *(mixed(d, block) for block in (S, FIVE, *untouched))]
    for a, u, v in groups:
        factors.extend((mixed(d, u), mixed(d, v), d.any((mixed(d, a), d.parity(u, 0), d.parity(v, 0)))))
    assert part.missing == d.all(factors)
    return part.count


def diagram_omission_checks(root, rows, losses, v):
    entrances, restorations = {}, {}
    omissions = {"omit 35": "f", "omit g": "g", "omit second loss": "second loss"}
    index = {row.role: i for i, row in enumerate(rows)}
    for label, skip in omissions.items():
        _, readings = family_on_omission(root, rows, skip)
        part = readings["return first double"][0]
        d = part.diagram
        odd = d.weight(v, (1, 3, 5))
        if label == "omit 35":
            assert d.both(part.missing, odd) == 0
        entrances[label] = fixed_exterior(part, v, odd)

        for target, lost in losses.items():
            if skip in index and index[skip] >= index[target]:
                continue
            before, after = readings[target]
            count = sum(after.offers(pair) and before.offers(pair) for pair in lost)
            restorations.setdefault(target, {})[label] = count
    assert entrances["omit 35"] is None
    assert entrances["omit g"] is not None and entrances["omit second loss"] is not None
    assert restorations["second loss"]["omit 35"] == restorations["fresh 35"]["omit 35"] == 0
    return entrances, restorations


def make_tape(base, root, number_of_stocks):
    family = STRETCH.Family(base, root)
    for role, pair in PREPARATION:
        family.pay(role, pair)
    prefix = check_filtered_twenty(family, root)
    doubled = stock_doubles(family, number_of_stocks)
    stock_count = check_stock_relation(family, doubled, prefix["actual_total"])

    a, u, v = doubled[0]
    issued_g, before_g, g_losses = family.pay("g", (S[0], u[0]))
    g_watch = (S[1], u[1])
    assert g_watch in g_losses
    STRETCH.check_opposite_pair(family.piece(S[1:]), S[1:])

    issued_f, before_f, f_losses = family.pay("second loss", (a[0], FIVE[0]))
    f_watch = (FIVE[1], v[0])
    assert f_watch in f_losses
    STRETCH.check_even_six(family.piece(v), v)

    left, _, _ = family.pay("return first double", v[:2])
    right, _, _ = family.pay("return second double", v[2:4])
    return_pair = left[0], right[0]
    _, before_return, return_losses = family.pay("fresh 35", return_pair)
    return_watch = (v[4], left[1])
    assert return_watch in return_losses and len(return_losses) == 20
    match = C.matching(root.acting, root.paid.pair, before_return, return_pair)
    assert match is not None and before_return.count == 5640
    assert family.unspent(root.paid.output) == root.paid.output
    assert family.unspent(issued_g) == issued_g and family.unspent(issued_f) == issued_f
    loss_sets = {"g": g_losses, "second loss": f_losses, "fresh 35": return_losses}
    odd, restorations = diagram_omission_checks(root, family.rows, loss_sets, v)
    assert restorations["g"]["omit 35"] == len(g_losses)
    absent_on_omit_g = sum(bool(set(pair).intersection(issued_g)) for pair in f_losses)
    assert absent_on_omit_g == 36
    assert restorations["second loss"]["omit g"] == len(f_losses) - absent_on_omit_g
    assert restorations["fresh 35"]["omit g"] == restorations["fresh 35"]["omit second loss"] == 20
    return family, {
        "doubled_stocks": number_of_stocks,
        "filtered_cut": prefix,
        "stock_groups_before_g": doubled,
        "missing_words_before_g": stock_count,
        "named_watches": {"g": g_watch, "second loss": f_watch, "fresh 35": return_watch},
        "acting_width_at_g": len(before_g.names),
        "acting_width_at_second_loss": len(before_f.names),
        "fixed_exterior_for_odd_V_on_omissions": odd,
        "lost_meetings_restored_on_omissions": restorations,
        "matching_to_fresh_35": match,
    }


def raw_checks(base, family, watches):
    rows = base + tuple(family.rows)
    terms = {"actual": (), "omit 35": ("f",), "omit g": ("g",), "omit second loss": ("second loss",)}
    replays = {name: C.CHECK.raw_tape(rows, skip) for name, skip in terms.items()}
    assert all(tape[1] is None for tape in replays.values()), {name: value[1] for name, value in replays.items()}
    result = {}
    for target, watch in watches.items():
        birth = len(base) + family.records[target]["family_service"]
        comparison = {}
        for label, tape in replays.items():
            skip = terms[label]
            if skip and next(i for i, row in enumerate(rows, 1) if row.role == skip[0]) >= birth:
                continue
            comparison[label] = C.CHECK.raw_comparison(tape, birth, watch)["watch_before_after"]
        result[target] = {"birth": birth, "watch": watch, "comparison": comparison}

    lost, restored = ["written", "refused"], ["written", "written"]
    expected = {
        "g": {"actual": lost, "omit 35": restored},
        "second loss": {"actual": lost, "omit 35": lost, "omit g": restored},
        "fresh 35": {"actual": lost, "omit 35": lost, "omit g": restored, "omit second loss": restored},
    }
    assert {target: row["comparison"] for target, row in result.items()} == expected, result
    return result


def full_costs(base, family):
    global_mass = Fraction(1)
    for record in family.records.values():
        birth = len(base) + record["family_service"]
        population = 8 + 4 * (birth - 1)
        size = record["acting_width"]
        chance = Fraction(2, population * (size - 1))
        record.update(birth=birth, global_population=population, named_global_probability=chance)
        global_mass *= chance
    return {
        "conditional_named_family_path": family.path_probability,
        "global_consecutive_path_after_35": global_mass,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="test one doubled stock")
    config = parser.parse_args()
    base, book = C.seed()
    root, = book.entries
    results = {"seed_history_through_35": [C.serial(row) for row in base], "cases": {}}
    for stocks in ((1,) if config.pilot else (1, 2)):
        family, audit = make_tape(base, root, stocks)
        raw = raw_checks(base, family, audit["named_watches"])
        costs = full_costs(base, family)
        results["cases"][stocks] = {**audit, "physical_checks": raw, "path_costs": costs, "rows": family.records}
    print(json.dumps(results, indent=2, default=str))


if __name__ == "__main__":
    main()
