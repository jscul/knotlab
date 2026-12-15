"""Independent price and planted-control replay for the two published all-B tapes."""

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import log10, prod
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
STUDY_RESULTS = HERE.parent / "results"
RESEARCH = HERE.parents[1]
PRIOR = RESEARCH / "SELF-ORGANIZE-20261214-001" / "referee-R1"
TAPES = RESEARCH / "THREE-INPUTS-20261214-001" / "results"
sys.path.insert(0, str(PRIOR))
from literal_histories import Diagram, SEED
from sample_engine import members, read_menus


def read_tapes():
    two = TAPES / "witnesses2_ref.json"
    three = TAPES / "tree_ref_B_3_4_5_6_7_8.json"
    a = json.loads(two.read_bytes())["two_inside_one_six"]
    b = next(row for row in json.loads(three.read_bytes()) if row["k"] == 3)
    for row, path in ((a, two), (b, three)):
        pairs = [tuple(pair) for pair in row["prelude"]]
        starts = row.get("contrib_sixes") or [9 + 6 * i for i in row["contrib"]]
        for root in starts:
            first_child = 9 + 6 * len(pairs)
            pairs.extend(((root, root + 1), (root + 2, first_child)))
        pairs.extend(tuple(pair) for pair in row["tape"])
        assert pairs[0] == (1, 2)
        rows = [(pair, tuple(range(9 + 6 * i, 15 + 6 * i))) for i, pair in enumerate(pairs)]
        yield row["k"], tuple(row["probe"]), rows, starts, path


def meets(menu, pair):
    a, b = pair
    return a in menu and bool(menu[a] & (1 << b))


def incidence_replay(rows, *, omitted=(), remove_users=False):
    physical = [SEED]
    menus = [read_menus(physical)]
    discarded_names = set()
    users = []
    for step, (pair, fresh) in enumerate(rows, 1):
        if step in omitted or (remove_users and discarded_names.intersection(pair)):
            discarded_names.update(fresh)
            if step not in omitted:
                users.append(step)
        elif meets(menus[-1], pair):
            physical.append(pair + fresh)
        else:
            return menus, users, step
        menus.append(read_menus(physical))
    return menus, users, None


def literal_replay(rows, probe, ranking, *, omitted=(), users=(), checked_menus=None):
    diagram = Diagram()
    root = diagram.primitive(tuple(map(ranking.__getitem__, SEED)))
    available = set(SEED)
    checks = 0
    checked_menus = checked_menus or {}

    def check_menu(step):
        if step not in checked_menus:
            return 0
        menu = checked_menus[step]
        assert menu.keys() == available
        pairs = 0
        for a, b in combinations(sorted(available), 2):
            got = diagram.meet(root, (ranking[a], ranking[b]))
            assert got == meets(menu, (a, b)), (step, a, b, got)
            pairs += 1
        return pairs

    for step, (pair, fresh) in enumerate(rows, 1):
        checks += check_menu(step - 1)
        if step in omitted or step in users:
            continue
        tested = tuple(map(ranking.__getitem__, pair))
        checks += 1
        if not set(pair) <= available or not diagram.meet(root, tested):
            return False, checks, step
        born = tuple(map(ranking.__getitem__, fresh))
        root = diagram.exists(diagram.and_(root, diagram.primitive(tested + born)), set(tested))
        available.difference_update(pair)
        available.update(fresh)
    checks += check_menu(len(rows)) + 1
    success = set(probe) <= available and diagram.meet(root, tuple(map(ranking.__getitem__, probe)))
    return success, checks, None


def growth(rows):
    """Build extensional closures by scanning the whole tape for each issuing birth."""
    contents = {}
    inside = {}
    for origin, (_, issued) in enumerate(rows, 1):
        contents[origin] = set(issued)
        inside[origin] = set()
        for step, (pair, fresh) in enumerate(rows, 1):
            if step > origin and set(pair) <= contents[origin]:
                contents[origin].update(fresh)
                inside[origin].add(step)
    return contents, inside


def narrowed(rows, menus, contents):
    first_narrowing = {}
    at_step = {}
    for step, ((pair, fresh), before, after) in enumerate(zip(rows, menus, menus[1:]), 1):
        affected = (set(members(before[pair[0]])) - set(pair)) | set(fresh)
        if len({after[name] for name in affected}) < 2:
            continue
        at_step[step] = []
        for origin, every_name in contents.items():
            if origin > step or origin in first_narrowing:
                continue
            live = every_name & after.keys()
            if live & affected and all(set(members(after[name])) <= live for name in live):
                first_narrowing[origin] = step
                at_step[step].append(origin)
    return first_narrowing, at_step


def exact_prices(rows, menus):
    prices = [[], []]
    sizes = []
    for step, ((a, b), menu) in enumerate(zip((row[0] for row in rows), menus), 1):
        offered = {name: mask.bit_count() - 1 for name, mask in menu.items() if mask.bit_count() > 1}
        eligible = len(offered)
        total = sum(offered.values()) // 2
        assert a in offered and b in offered and meets(menu, (a, b)) and meets(menu, (b, a))
        prices[0].append(sum(Fraction(1, eligible * offered[name]) for name in (a, b)))
        prices[1].append(Fraction(1, total))
        sizes.append({"birth": step, "pair": [a, b], "part": offered[a] + 1,
                      "eligible": eligible, "legal_pairs": total})
    return prices, sizes


def probability_record(weights):
    probability = prod(weights)
    return {"numerator": probability.numerator, "denominator": probability.denominator,
            "log10": log10(probability.numerator) - log10(probability.denominator)}


def rank_names(rows, contents, starts):
    """Order only the literal decision variables, using the prior small-tape grouping."""
    origin_by_start = {fresh[0]: origin for origin, (_, fresh) in enumerate(rows, 1)}
    join_steps = range(len(starts) * 2 + 4, len(starts) * 3 + 4)
    roots = [origin_by_start[start] for start in starts] + list(join_steps)
    all_names = set(SEED).union(*(fresh for _, fresh in rows))
    groups = {name: name for name in all_names}
    for origin in roots:
        for name in contents[origin]:
            groups[name] = rows[origin - 1][1][0]
    ordered = sorted(all_names, key=lambda name: (groups[name], name))
    return {name: index for index, name in enumerate(ordered, 1)}


def verify_literal(rows, probe, ranking, replay, *, omitted=(), checked_menus=None):
    menus, users, failure = replay
    expected = failure is None and meets(menus[-1], probe)
    got, queries, literal_failure = literal_replay(rows, probe, ranking, omitted=omitted, users=users,
                                                 checked_menus=checked_menus)
    assert (got, literal_failure) == (expected, failure), (omitted, probe, got, expected)
    return queries


def verify_restart_relation():
    diagram = Diagram()
    seed = diagram.primitive(SEED)
    joint = diagram.and_(seed, diagram.primitive((1, 2, 9, 10, 11, 12, 13, 14)))
    after = diagram.exists(joint, {1, 2})
    for word in range(1 << 12):
        lower = word & 63
        upper = word >> 6
        missing = lower not in (0, 63) and upper not in (0, 63) and bool(word.bit_count() % 2)
        assert diagram.allows(after, word << 2) == (not missing)
    return 1 << 12


def run_case(k, probe, rows, starts, source, *, pilot):
    beginnings = perf_counter()
    baseline = incidence_replay(rows)
    menus, _, failure = baseline
    assert failure is None
    first_menu_sizes = sorted(mask.bit_count() for mask in set(menus[1].values()))
    assert first_menu_sizes == [12]
    losses = [step for step, (old, new) in enumerate(zip(menus, menus[1:]), 1)
              if meets(old, probe) and not meets(new, probe)]
    assert losses == [len(rows)] and set(probe) <= menus[-1].keys()
    contents, inside = growth(rows)
    ranking = rank_names(rows, contents, starts)
    menu_steps = [0, 1, len(rows) - 1, len(rows)] if pilot else range(len(menus))
    checked_menus = {step: menus[step] for step in menu_steps}
    literal_queries = verify_literal(rows, probe, ranking, baseline, checked_menus=checked_menus)
    literal_queries += verify_literal(rows[:-1], probe, ranking, (menus[:-1], [], None))
    weights, prices_by_birth = exact_prices(rows, menus)
    used = set().union(*(pair for pair, _ in rows))
    single_checks = []
    for step, (pair, fresh) in enumerate(rows[:-1], 1):
        if not used.isdisjoint(fresh):
            continue
        replay = incidence_replay(rows, omitted={step})
        remenus, _, failure = replay
        if not pilot or not single_checks:
            literal_queries += verify_literal(rows, probe, ranking, replay, omitted={step})
        single_checks.append({"birth": step, "pair": list(pair), "failed_birth": failure,
                              "probe_survives": failure is None and set(probe) <= remenus[-1].keys(),
                              "meeting_restored": failure is None and meets(remenus[-1], probe)})

    depart, at_step = narrowed(rows, menus, contents)
    loss = losses[0]
    possible = {origin for origin, when in depart.items() if loss - 40 <= when <= loss and inside[origin]}
    candidates = sorted(origin for origin in possible
                        if not any(contents[other] < contents[origin] for other in possible))
    ordinary_loss = not any(set(probe) <= contents[origin] for origin in at_step[loss])
    keepers = []
    for origin in candidates:
        drop = inside[origin]
        replay = incidence_replay(rows, omitted=drop, remove_users=True)
        remenus, users, failure = replay
        if not pilot or not keepers:
            literal_queries += verify_literal(rows, probe, ranking, replay, omitted=drop)
        keepers.append({"closure": origin, "first_narrowed": depart[origin], "inside_births": sorted(drop),
                        "dropped_users": users, "failed_birth": failure,
                        "retains_separating_birth": loss not in drop and loss not in users,
                        "probe_survives": failure is None and set(probe) <= remenus[-1].keys(),
                        "meeting_restored": failure is None and meets(remenus[-1], probe)})

    recurrence_bound = probability_record(Fraction(2, (6 + 4 * i) * (5 + 4 * i))
                                          for i in range(6 + len(rows) - 1))
    return {"contributions": k, "probe": list(probe), "births": len(rows),
            "source": str(source.relative_to(RESEARCH)), "source_sha256": sha256(source.read_bytes()).hexdigest(),
            "price_first_name": probability_record(weights[0]), "price_uniform_pairs": probability_record(weights[1]),
            "price_first_name_after_first_birth": probability_record(weights[0][1:]),
            "price_uniform_pairs_after_first_birth": probability_record(weights[1][1:]),
            "first_name_recurrence_lower_bound_per_sibling_trial": recurrence_bound,
            "menus": prices_by_birth, "separating_birth": loss, "single_birth_checks": single_checks,
            "qualifies_for_ordinary_loss_sample": ordinary_loss, "keeper_checks": keepers,
            "literal_menus_checked": len(checked_menus), "literal_queries": literal_queries,
            "elapsed_seconds": perf_counter() - beginnings}


def compare(result, reported_price, reported_control):
    price = next(row for row in reported_price.values() if row["births"] == result["births"])
    label = {2: "two contributions", 3: "three contributions"}[result["contributions"]]
    control, = reported_control[label]
    for heading in ("first_name", "uniform_pairs", "first_name_after_first_birth", "uniform_pairs_after_first_birth"):
        assert round(result[f"price_{heading}"]["log10"], 2) == price[f"log10_{heading}"]
    assert result["menus"] == price["menus"]
    assert result["separating_birth"] == control["t"] == price["separating_birth"]
    assert len(result["single_birth_checks"]) == price["withholdable"]
    assert sum(r["failed_birth"] is not None for r in result["single_birth_checks"]) == price["illegal_when_withheld"]
    assert [{"birth": r["birth"], "pair": r["pair"]} for r in result["single_birth_checks"] if r["meeting_restored"]] == price["necessary"]
    assert result["probe"] == control["pair"]
    assert len(result["keeper_checks"]) == control["candidates"]
    assert sum(r["meeting_restored"] for r in result["keeper_checks"]) == control["k"]
    for row, reported in zip(result["keeper_checks"], sorted(control["keepers"], key=lambda r: r["closure"])):
        assert row["closure"] == reported["closure"]
        assert row["meeting_restored"] == (reported["outcome"] == "keeper")
        assert len(row["inside_births"]) == reported["inside_births"]
        assert len(row["dropped_users"]) == reported["dropped_users"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    reported_price = json.loads((STUDY_RESULTS / "price_ref.json").read_bytes())
    reported_control = json.loads((STUDY_RESULTS / "keeper_control.json").read_bytes())
    restart_words = verify_restart_relation()
    outcomes = []
    for case in read_tapes():
        result = run_case(*case, pilot=args.pilot)
        compare(result, reported_price, reported_control)
        outcomes.append(result)
        print(json.dumps({key: value for key, value in result.items() if key != "menus"}), flush=True)
    if args.output:
        args.output.write_text(json.dumps({"incidence_engine_sha256": sha256((PRIOR / "sample_engine.py").read_bytes()).hexdigest(),
                                          "literal_engine_sha256": sha256((PRIOR / "literal_histories.py").read_bytes()).hexdigest(),
                                          "restart_words_checked": restart_words, "pilot": args.pilot,
                                          "cases": outcomes}, indent=2) + "\n")


if __name__ == "__main__":
    main()
