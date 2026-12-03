"""Independently recount height-two classes, bindings and thinning orders."""

import argparse
from collections import Counter, defaultdict
from itertools import chain, combinations, permutations, product
import json
from math import factorial
import os
from pathlib import Path
import random
import resource
import sys
from time import perf_counter

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
TAKE_UP = HERE.parents[1] / "TAKE-UP-20261202-001"
PREDECESSOR = HERE.parents[1] / "TIED-COPIES-20261203-001/out/layer_P6_cover_2.json"
sys.path.insert(0, str(TAKE_UP))
from takeup import registered

P6 = tuple((i, 3 + i, 6 + (i + step) % 3) for step, i in product(range(2), range(3)))
PAIRS = tuple((P6[i], P6[i + 3]) for i in range(3))
UPPER_STATES = tuple(
    word for word in product((0, 1), repeat=9)
    if all(len({word[b] for b in crossing}) > 1 for crossing in P6)
)
P6_SQUARED = tuple(tuple(3 * block + member % 3 for block, member in zip(x, y)) for x, y in product(P6, repeat=2))
PERMUTATIONS = tuple(permutations(range(3)))
ORDERS = (("n", 0), *(("r", seed) for seed in range(1, 6)))
RETHIN_FILES = {
    "crossing_first": (
        "grow_any_all_gate_c1_q0_f_r_203.json", "grow_one_all_gate_c1_q0_f_r_202.json",
        "grow_pair_all_gate_c1_q0_f_r_201.json", "grow_pair_all_gate_c1_qu_f_r_101.json",
        "grow_pair_all_gate_c1_q0.5_f_r_108.json",
    ),
    "bounded": tuple(
        f"grow_{birth}_all_k{bound}_c1_qu_f_r_{seed + bound}.json"
        for birth, seed in (("any", 410), ("pair", 400)) for bound in (1, 2, 3)
    ),
}


def read_json(path):
    return json.loads(path.read_text())


def knot_list(values):
    knots = tuple(tuple(knot) for knot in values)
    assert len(set(knots)) == len(knots)
    assert all(tuple(x // 9 for x in knot) == (0, 1, 2) for knot in knots)
    assert all(0 <= x < 27 for knot in knots for x in knot)
    return knots


def blocks(knot):
    return tuple(x // 3 for x in knot)


def nae_clauses(knots):
    for knot in knots:
        yield [x + 1 for x in knot]
        yield [-x - 1 for x in knot]


def gate(knots):
    held = sorted(set(chain.from_iterable(knots)))
    names = {x: i for i, x in enumerate(held)}
    return registered(len(held), [tuple(names[x] for x in knot) for knot in knots])


class LowerRead:
    """Test binding from complement symmetry and the full majority truth table."""

    def __init__(self, knots):
        self.knots = knots
        self.all = tuple(range(len(knots)))
        self.crossings = tuple(tuple(28 + b for b in crossing) for crossing in P6)
        self.top = (37, 38, 39)
        majorities = [(range(3 * b + 1, 3 * b + 4), 28 + b) for b in range(9)]
        majorities += [(range(28 + 3 * g, 31 + 3 * g), 37 + g) for g in range(3)]
        clauses = []
        for members, read in majorities:
            for word in product((0, 1), repeat=3):
                different = [-x if v else x for x, v in zip(members, word)]
                clauses.append([*different, read if sum(word) >= 2 else -read])
        for i, knot in enumerate(knots):
            selector = -(40 + i)
            clauses.append([selector, *(x + 1 for x in knot)])
            clauses.append([selector, *(-x - 1 for x in knot)])
        self.solver = Solver(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def solve(self, held, readings):
        return self.solver.solve(assumptions=[*(40 + i for i in held), *readings])

    def binds(self, held, target):
        return not self.solve(held, [-x for x in target])

    def implied(self, held, knot):
        return self.binds(held, [x + 1 for x in knot])

    def crossing_witness(self, held, i):
        assert not self.binds(held, self.crossings[i])
        model = self.solver.get_model()
        word = [int(v > 0) for v in model[:27]]
        assert all(len({word[x] for x in self.knots[j]}) > 1 for j in held)
        assert all(sum(word[3 * b:3 * b + 3]) <= 1 for b in P6[i])
        return word

    def missing(self, held):
        return sum(not self.solve(held, [28 + b if v else -28 - b for b, v in enumerate(word)])
                   for word in UPPER_STATES)

    def needs(self, held, target):
        assert self.binds(held, target)
        return {i for i in held if not self.binds(except_index(held, i), target)}


def except_index(held, index):
    return tuple(i for i in held if i != index)


def finish_read(reader):
    held = reader.all
    crossing_needs = [reader.needs(held, target) for target in reader.crossings]
    layer_needs = set().union(*crossing_needs)
    top_needs = reader.needs(held, reader.top)
    assert top_needs <= layer_needs
    implied = {i for i in held if reader.implied(except_index(held, i), reader.knots[i])}
    assert not implied & layer_needs
    return {
        "strict": len(top_needs) == len(held),
        "needed at the top": len(top_needs),
        "needed for the layer": len(layer_needs),
        "off the crossings": sum(blocks(k) not in P6 for k in reader.knots),
        "states lost": reader.missing(held),
        "implied knots": [reader.knots[i] for i in sorted(implied)],
        "spare at the top": [reader.knots[i] for i in held if i not in top_needs],
        "crossing need sets": crossing_needs,
    }


def cover_class(knots):
    names = [tuple(x % 3 for x in knot) for knot in knots]
    return str(min(tuple(sorted((a[x], b[y], c[z]) for x, y, z in names))
                   for a, b, c in product(PERMUTATIONS, repeat=3)))


def apartness(knots, side):
    left = [knots[i] for i in side]
    right = [knot for i, knot in enumerate(knots) if i not in side]
    if not left or not right:
        return None, None, None
    shared = sorted(set(chain.from_iterable(left)) & set(chain.from_iterable(right)))
    if not shared:
        return 0, True, True
    right_restricts = left_restricts = False
    with Solver(bootstrap_with=nae_clauses(left)) as s, Solver(bootstrap_with=nae_clauses(right)) as t:
        # Complementing values makes the first shared distinction 0 without changing extendability.
        for word in product((0, 1), repeat=len(shared) - 1):
            literals = [-shared[0] - 1, *(x + 1 if v else -x - 1 for x, v in zip(shared[1:], word))]
            in_left, in_right = s.solve(assumptions=literals), t.solve(assumptions=literals)
            right_restricts |= in_left and not in_right
            left_restricts |= in_right and not in_left
            if right_restricts and left_restricts:
                break
    return len(shared), not right_restricts, not left_restricts


def component_sizes(count, sets):
    groups = [{i} for i in range(count)]
    for members in sets:
        joined = set(members)
        if not joined:
            continue
        touching, disjoint = [], []
        for group in groups:
            (touching if group & joined else disjoint).append(group)
        groups = [*disjoint, set.union(*touching)]
    return sorted(len(group) for group in groups)


def structural_read(reader, crossing_needs):
    knots = reader.knots
    copies = tuple(frozenset(i for i, knot in enumerate(knots) if blocks(knot) == crossing) for crossing in P6)
    pair_sets = tuple(copies[i] | copies[i + 3] for i in range(3))
    enlarged = tuple(frozenset(j for j, knot in enumerate(knots) if blocks(knot)[:2] == P6[i][:2]) for i in range(3))
    crossing_rows = []
    for i, (target, copy) in enumerate(zip(reader.crossings, copies)):
        alone = reader.binds(copy, target)
        with_partner = reader.binds(pair_sets[i % 3], target)
        with_enlarged_pair = reader.binds(enlarged[i % 3], target)
        shared, rest_unrestrictive, copy_unrestrictive = apartness(knots, copy)
        row = {
            "crossing": list(P6[i]),
            "knots": len(copy),
            "class": cover_class([knots[j] for j in sorted(copy)]),
            "binds alone": alone,
            "every knot needed alone": alone and len(reader.needs(copy, target)) == len(copy),
            "rest never restricts it": rest_unrestrictive,
            "it never restricts the rest": copy_unrestrictive,
            "shared": shared,
            "binds with crossing partner": with_partner,
            "binds with enlarged pair": with_enlarged_pair,
        }
        if not with_partner:
            row["witness against binding with crossing partner"] = reader.crossing_witness(pair_sets[i % 3], i)
        crossing_rows.append(row)
    pair_rows = []
    for pair, held in zip(PAIRS, pair_sets):
        shared, rest_unrestrictive, pair_unrestrictive = apartness(knots, held)
        pair_rows.append({"crossings": [list(x) for x in pair], "rest never restricts it": rest_unrestrictive,
                          "shared": shared, "pair never restricts the rest": pair_unrestrictive})
    shared_pairs = defaultdict(set)
    for i, knot in enumerate(knots):
        for pair in combinations(knot, 2):
            shared_pairs[pair].add(i)
    return {
        "knots": len(knots),
        "crossings": crossing_rows,
        "pairs of copies": pair_rows,
        "shared-pair components": component_sizes(len(knots), shared_pairs.values())[::-1],
        "work groups": component_sizes(len(knots), crossing_needs),
    }


def block_relabellings():
    for group, *inside in product(PERMUTATIONS, repeat=4):
        relabel = tuple(3 * group[b // 3] + inside[b // 3][b % 3] for b in range(9))
        if {tuple(sorted(relabel[b] for b in crossing)) for crossing in P6} == set(P6):
            yield relabel


BLOCK_MAPS = tuple(block_relabellings())


def distinction_degrees(knots):
    degree = Counter(chain.from_iterable(knots))
    return tuple(tuple(degree[3 * b + i] for i in range(3)) for b in range(9))


def block_counts(knots, relabel):
    return sorted(Counter(tuple(sorted(relabel[x // 3] for x in knot)) for knot in knots).items())


def class_key(knots):
    degree = distinction_degrees(knots)
    return min((tuple(block_counts(knots, relabel)),
                tuple(sorted((relabel[b], tuple(sorted(degree[b]))) for b in range(9)))) for relabel in BLOCK_MAPS)


def remap_knots(knots, relabel, members):
    mapping = tuple(3 * relabel[b] + members[b][i] for b, i in product(range(9), range(3)))
    return frozenset(tuple(sorted(mapping[x] for x in knot)) for knot in knots)


def same_class(left, right):
    counts = block_counts(right, range(9))
    left_degree, right_degree = distinction_degrees(left), distinction_degrees(right)
    right_set = frozenset(right)
    for relabel in BLOCK_MAPS:
        if block_counts(left, relabel) != counts:
            continue
        inside = [tuple(p for p in PERMUTATIONS
                        if all(left_degree[b][i] == right_degree[relabel[b]][p[i]] for i in range(3))) for b in range(9)]
        if any(remap_knots(left, relabel, members) == right_set for members in product(*inside)):
            return True
    return False


def class_partition(stages):
    by_key = defaultdict(list)
    for name, knots in stages.items():
        classes = by_key[class_key(knots)]
        for group in classes:
            if same_class(knots, stages[group[0]]):
                group.append(name)
                break
        else:
            classes.append([name])
    return [group for classes in by_key.values() for group in classes], len(by_key)


def finished_runs():
    runs = {}
    for path in sorted(OUT.glob("grow_*.json")):
        if not path.stem.rsplit("_", 1)[1].isdigit():
            continue
        data = read_json(path)
        for row in data["rows"]:
            if row["stop"] in ("finished", "bound"):
                key = (path.name, row["run"])
                assert key not in runs
                runs[key] = row
    return runs


def run_label(file, run):
    return f"{Path(file).stem}#{run}"


def earlier_layers(strict_layers, limit):
    rows = read_json(PREDECESSOR)["rows"]
    candidates = sorted((len(row["knots"]), index) for index, row in enumerate(rows)
                        if row.get("strict") and row.get("faithful"))
    by_key = defaultdict(list)
    for name, knots in strict_layers.items():
        by_key[class_key(knots)].append(name)
    checked = []
    for size, index in candidates[:limit]:
        knots = knot_list(rows[index]["knots"])
        with LowerRead(knots) as reader:
            reading = finish_read(reader)
        assert gate(knots) and reading["strict"] and reading["states lost"] == 0
        match = next((name for name in by_key[class_key(knots)] if same_class(knots, strict_layers[name])), None)
        checked.append({"row index, zero-based": index, "knots": size,
                        "knots needed at the top": reading["needed at the top"],
                        "same class among current layers": match})
    return {"source": str(PREDECESSOR.relative_to(HERE.parents[2])), "rows checked": checked}


def audit_layers(runs, limit):
    strict_layers = {"P6 squared": P6_SQUARED}
    stored = read_json(OUT / "layers.json")
    actual = {}
    nonstrict = []
    gate_failures = []
    for (file, run), row in list(runs.items())[:limit]:
        name = run_label(file, run)
        thinned = knot_list(row["thinned list"])
        with LowerRead(thinned) as reader:
            result = finish_read(reader)
            assert result["strict"] == row["thinned"]["strict"], name
            passes_gate = gate(thinned)
            assert passes_gate == row["thinned"]["gate"], name
            if not passes_gate:
                gate_failures.append(name)
            if not result["strict"]:
                nonstrict.append(name)
                continue
            strict_layers[name] = thinned
            actual[name] = structural_read(reader, result["crossing need sets"])
            actual[name]["off the crossings"] = result["off the crossings"]
            actual[name]["upper states lost"] = result["states lost"]
    with LowerRead(P6_SQUARED) as reader:
        actual["P6 squared"] = structural_read(reader, finish_read(reader)["crossing need sets"])

    differing_fields = []
    for name, result in actual.items():
        expected = stored["plain" if name == "P6 squared" else name]
        for field in ("knots", "work groups", "shared-pair components"):
            if result[field] != expected[field]:
                differing_fields.append((name, field))
        for field in ("crossings", "pairs of copies"):
            for i, row in enumerate(expected[field]):
                if any(result[field][i][key] != value for key, value in row.items()):
                    differing_fields.append((name, field, i))
    classes, distinct_keys = class_partition(strict_layers)
    if limit is None:
        assert set(stored) == {"plain", *(set(actual) - {"P6 squared"})}
        iso = read_json(OUT / "iso.json")
        assert iso["layers"] == len(strict_layers) - 1
        actual_classes = {frozenset(group) - {"P6 squared"} for group in classes}
        actual_classes.discard(frozenset())
        assert actual_classes == {frozenset(group) for group in iso["classes"]}
    sample = next(reversed(strict_layers.values()))
    rng = random.Random(633)
    recodings = []
    for relabel in BLOCK_MAPS:
        members = [rng.choice(PERMUTATIONS) for _ in range(9)]
        recoded = tuple(sorted(remap_knots(sample, relabel, members)))
        recodings.append(same_class(sample, recoded) and class_key(sample) == class_key(recoded))
    assert all(recodings)

    plain = actual.pop("P6 squared")
    scope_counts = Counter()
    pair_restrictions = Counter()
    copy_apartness = Counter()
    apartness_reads = Counter()
    missing_partner = []
    restricted_layers = []
    for name, result in actual.items():
        for row in result["crossings"]:
            if row["binds alone"]:
                scope_counts["own"] += 1
            elif row["binds with crossing partner"]:
                scope_counts["own plus crossing partner"] += 1
            elif row["binds with enlarged pair"]:
                scope_counts["enlarged pair only"] += 1
            else:
                scope_counts["requires knots outside the enlarged pair"] += 1
            if not row["binds with crossing partner"]:
                missing_partner.append({"run": name, **row})
        restricted = sum(row["rest never restricts it"] is False for row in result["pairs of copies"])
        pair_restrictions[restricted] += 1
        if restricted:
            restricted_layers.append({"run": name, "pairs restricted": restricted,
                                      "knots off the crossings": result["off the crossings"]})
        copy_apartness[sum(row["rest never restricts it"] is True for row in result["crossings"])] += 1
        for part in ("crossings", "pairs of copies"):
            apartness_reads[part] += sum(row["shared"] is not None for row in result[part])

    return {
        "finished runs read": len(actual) + len(nonstrict),
        "strict layers": len(actual),
        "non-strict run labels": nonstrict,
        "run labels failing the gate": gate_failures,
        "strict layers losing upper states": [name for name, row in actual.items() if row["upper states lost"]],
        "classes including P6 squared": classes,
        "distinct invariant keys including P6 squared": distinct_keys,
        "admitted block maps": BLOCK_MAPS,
        "group order on distinctions": len(BLOCK_MAPS) * factorial(3) ** 9,
        "positive relabelling controls": len(recodings),
        "recoding seed": 633,
        "knots per strict layer": dict(sorted(Counter(len(knots) for name, knots in strict_layers.items()
                                                      if name != "P6 squared").items())),
        "plain comparison": plain,
        "stored structural fields differing": differing_fields,
        "binding by available knots": dict(scope_counts),
        "layers by crossings binding on their own": dict(sorted(Counter(sum(row["binds alone"] for row in result["crossings"])
                                                          for result in actual.values()).items())),
        "crossings not bound with their partner": missing_partner,
        "layers with knots off the crossings": sum(bool(result["off the crossings"]) for result in actual.values()),
        "layers by number of pairs the rest restricts": dict(sorted(pair_restrictions.items())),
        "layers by number of copies the rest never restricts": dict(sorted(copy_apartness.items())),
        "restricted layers": restricted_layers,
        "nonempty splits read": dict(apartness_reads),
        "earlier layers from the whole-layer crossing pool": earlier_layers(strict_layers, limit),
    }


def replay_order(grown, order, seed):
    rng = random.Random(seed)
    with LowerRead(grown) as reader:
        held = reader.all
        while True:
            proposals = list(held)
            if order == "n":
                proposals.reverse()
            else:
                rng.shuffle(proposals)
            for i in proposals:
                remainder = except_index(held, i)
                if all(reader.binds(remainder, crossing) for crossing in reader.crossings):
                    # Weakening the stage can only make words reappear. Only the removed knot
                    # can become an unheld constraint. It does so iff it remains implied.
                    if not reader.implied(remainder, grown[i]):
                        held = remainder
                        break
            else:
                return tuple(grown[i] for i in held)


def audit_thinning(runs, limit):
    result = {}
    for batch, files in RETHIN_FILES.items():
        data = read_json(OUT / f"rethin_{batch}.json")
        assert {(row["file"], row["run"]) for row in data} == {key for key in runs if key[0] in files}
        assert len(data) == len({(row["file"], row["run"]) for row in data})
        rows = []
        diffs = []
        exceptions = []
        for row in data[:limit]:
            file, run = row["file"], row["run"]
            name = run_label(file, run)
            grown = knot_list(runs[file, run]["knots list"])
            assert row["grown knots"] == len(grown)
            assert gate(grown), name
            assert [(x["order"], x["seed"]) for x in row["thinnings"]] == list(ORDERS)
            outcomes = []
            for stored in row["thinnings"]:
                order, seed = stored["order"], stored["seed"]
                thinned = replay_order(grown, order, seed)
                assert gate(thinned), (name, order, seed)
                with LowerRead(thinned) as reader:
                    reading = finish_read(reader)
                    if reading["off the crossings"] == 0:
                        assert reading["needed at the top"] == reading["needed for the layer"]
                    assert reading["needed for the layer"] + len(reading["implied knots"]) == len(thinned)
                    if reading["off the crossings"] == 0 and not reading["strict"]:
                        for knot in reading["implied knots"]:
                            remaining = tuple(k for k in thinned if k != knot)
                            assert not gate(remaining)
                        exceptions.append({"run": name, "order": order, "seed": seed, "knots": len(thinned),
                                           "spare at the top": reading["spare at the top"],
                                           "implied knots": reading["implied knots"]})
                observed = {"order": order, "seed": seed, "knots": len(thinned), "list": [list(k) for k in thinned],
                            "cover classes": [cover_class([k for k in thinned if blocks(k) == c]) for c in P6],
                            **{key: reading[key] for key in ("strict", "needed at the top", "needed for the layer",
                                                            "off the crossings", "states lost")}}
                for field, value in observed.items():
                    if stored[field] != value:
                        diffs.append((name, order, seed, field))
                outcomes.append({key: value for key, value in observed.items() if key not in ("list", "cover classes")})
            strict_in = sum(x["strict"] for x in outcomes)
            if row["strict in"] != strict_in or row["of"] != len(outcomes):
                diffs.append((name, "strict summary"))
            rows.append({"run": name, "file": file, "grown knots off the crossings": sum(blocks(k) not in P6 for k in grown),
                         "strict in": strict_in, "thinnings": outcomes})
        result[batch] = {"grown stages replayed": len(rows), "orders replayed": len(rows) * len(ORDERS),
                         "stored fields differing": diffs, "crossing-only exceptions": exceptions,
                         "strict orders per grown stage": dict(sorted(Counter(row["strict in"] for row in rows).items())),
                         "crossing-only ends": sum(not o["off the crossings"] for r in rows for o in r["thinnings"]),
                         "rows": rows}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="Time a prefix of each audit without writing counts.")
    args = parser.parse_args()
    started = perf_counter()
    assert len(UPPER_STATES) == 126
    runs = finished_runs()
    layers = audit_layers(runs, args.limit)
    layers_seconds = perf_counter() - started
    thinning = audit_thinning(runs, args.limit)
    timing = {"layers seconds": round(layers_seconds, 3),
              "thinning seconds": round(perf_counter() - started - layers_seconds, 3),
              "peak resident KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              "address-space cap bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
              "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS")}
    report = {"upper states": len(UPPER_STATES), "layers": layers, "thinning": thinning, "execution": timing}
    if args.limit is None:
        (HERE / "classes_counts.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"finished runs read": layers["finished runs read"], "strict layers": layers["strict layers"],
                      "orders replayed": {key: data["orders replayed"] for key, data in thinning.items()},
                      "execution": timing}))


if __name__ == "__main__":
    main()
