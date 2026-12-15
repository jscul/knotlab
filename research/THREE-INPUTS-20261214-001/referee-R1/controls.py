"""Small scaffold and rival-payment checks. Use the earlier independent incidence reader."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "SELF-ORGANIZE-20261214-001" / "referee-R1"))
from sample_engine import read_menus


SEED = tuple(range(1, 9))


def receipt(tape):
    first = 9 + 6 * (len(tape) - 1)
    return tuple(range(first, first + 6))


def legal(menu, x, y):
    return x != y and x in menu and bool(menu[x] & (1 << y))


def pay(tape, x, y):
    menu = read_menus(tape)
    if not legal(menu, x, y):
        raise ValueError((len(tape), x, y))
    fresh = receipt(tape)
    tape.append((x, y, *fresh))
    return fresh


def prepare(k, ways, early_spend=False):
    tape = [SEED]
    sixes = [pay(tape, 2 * j + 1, 2 * j + 2) for j in range(k)]
    if k == 3 and early_spend:
        pay(tape, 7, 8)
    swaps = {}
    for six, way in zip(sixes, ways):
        child = pay(tape, *six[:2])
        if way == "B":
            swaps.update({six[3]: child[0], child[0]: six[3]})
        pay(tape, six[2], six[3] if way == "A" else child[0])
    return tape, swaps, sixes


def alternate_orders(names):
    if not names:
        yield []
        return
    first, *rest = names
    for i, other in enumerate(rest):
        if (first - 9) // 6 != (other - 9) // 6:
            for pairs in alternate_orders(rest[:i] + rest[i+1:]):
                yield [(first, other), *pairs]


def prepare_probe(tape, six):
    child = pay(tape, *six[:2])
    second = pay(tape, *six[2:4])
    pay(tape, six[4], child[0])
    return six[5], second[0]


def varied_order(k, ways, joins, target, when, omit):
    tape, _, _ = prepare(k, ways, early_spend=when == "early")
    joined = [pay(tape, *pair) for pair in joins]
    if k == 3 and when == "late":
        pay(tape, 7, 8)
    for i, six in enumerate(joined):
        if i != target:
            last_pair = prepare_probe(tape, six)
            if i != omit:
                pay(tape, *last_pair)
    probe = prepare_probe(tape, joined[target])
    return legal(read_menus(tape), *probe)


def scaffold_checks():
    result = {}
    for k, when in [(3, "keep"), (3, "late"), (3, "early"), (4, "early")]:
        names = [9+6*i+j for i in range(k) for j in (4, 5)]
        counts = Counter()
        failures = Counter()
        examples = {}
        for pairs in alternate_orders(names):
            for target in range(k):
                refused = []
                truth = []
                for ways in product("AB", repeat=k):
                    try:
                        truth.append(varied_order(k, ways, pairs, target, when, None))
                    except ValueError as exc:
                        refused.append((*exc.args[0], "".join(ways)))
                if refused:
                    counts["illegal_common_order"] += 1
                    step, x, y, history = min(refused)
                    failures[step] += 1
                    examples.setdefault(step, {"joins": pairs, "probe_join": target + 1,
                                               "refused_pair": [x, y], "history": history})
                    continue
                label = "all_but_all_B" if truth == [True]*((1 << k)-1) + [False] else str(sum(truth))
                counts[label] += 1
        result[f"{k}_{when}"] = {"counts": dict(counts), "first_illegal_birth": dict(failures),
                                  "examples_by_first_illegal_birth": examples}
    pairs = [(13, 20), (19, 26), (25, 14)]
    result["k3_omit_fourth_payment_inside_one_other_join"] = {
        "".join(ways): varied_order(3, ways, pairs, 0, "keep", 1) for ways in product("AB", repeat=3)
    }
    return result


def rival_checks():
    row = json.loads((HERE.parent / "results" / "tree_law3_B_3.json").read_text())[0]
    probe = tuple(row["probe"])
    finals = {}
    common_names = None
    menus_by_cut = {}
    transitions = {}
    for ways in product("AB", repeat=3):
        label = "".join(ways)
        tape, swaps, _ = prepare(3, ways)
        for i in range(len(row["tape"]) + 1):
            menus = read_menus(tape)
            normalized = {swaps.get(x, x) for x in menus}
            normalized_pairs = {
                tuple(sorted((swaps.get(x, x), swaps.get(y, y)))) for x, y in combinations(menus, 2)
                if legal(menus, x, y)
            }
            if i not in menus_by_cut:
                menus_by_cut[i] = []
            menus_by_cut[i].append(normalized_pairs)
            if i < len(row["tape"]):
                x, y = row["tape"][i]
                assert x not in swaps and y not in swaps
                pay(tape, x, y)
        assert not (set(probe) & set(swaps))
        if common_names is None:
            common_names = normalized
        assert normalized == common_names
        finals[label] = tape
    all_common = set.intersection(*menus_by_cut[len(row["tape"])])
    rival = min(pair for pair in all_common if probe[0] in pair and probe[1] not in pair)
    for pair in [probe, rival]:
        tape = finals["AAA"].copy()
        fresh = pay(tape, *pair)
        transitions[pair] = read_menus(tape)
    first, second = transitions[probe], transitions[rival]
    literal_names = sorted(first.keys() & second.keys())
    before = read_menus(finals["AAA"])
    def compare(x, y):
        return [legal(state, x, y) for state in (first, second)]
    different = next((x, y) for x, y in combinations(literal_names, 2)
                     if y < fresh[0] and legal(before, x, y) and compare(x, y)[0] != compare(x, y)[1])
    fresh_example = next((x, y) for x in literal_names if x < fresh[0] for y in fresh
                         if compare(x, y)[0] != compare(x, y)[1])
    def describe_cut(pair_sets):
        return {"distinct_menus": len({frozenset(s) for s in pair_sets}),
                "common_pairs": len(set.intersection(*pair_sets)),
                "menu_sizes": sorted({len(s) for s in pair_sets})}
    return {"probe": probe, "rival_sharing_first_payer": rival, "rival_legal_in_every_history": rival in all_common,
            "matched_menus_by_common_births_paid": {i: describe_cut(ss) for i, ss in menus_by_cut.items()},
            "fixed_history": "AAA", "literally_available_in_both_successors": len(literal_names),
            "old_pair_legal_before": different, "after_probe_then_after_rival": compare(*different),
            "new_pair": fresh_example, "new_pair_after_probe_then_after_rival": compare(*fresh_example)}


if __name__ == "__main__":
    mode = sys.argv[1]
    result = rival_checks() if mode == "rival" else scaffold_checks()
    print(json.dumps(result, indent=2))
