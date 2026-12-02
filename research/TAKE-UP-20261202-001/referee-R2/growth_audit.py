"""Check the substitution stages and replay recorded births under not-all-equal.

The prior stage builder supplies the laws and their labels. The reader checks
states without using the substitution proof or the study's gate. The forward
replay adds only born laws to its solver, testing every absent target law with
three held distinctions at each birth. The terminal stage's witnesses survive
restriction to every subset, so they also certify freedom of pairs and all
words other than these equal words on absent target laws at every prefix.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import random
import sys
from time import perf_counter

import numpy as np
from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "out"
sys.path.insert(0, str(HERE.parents[1] / "PAIR-TOWER-20261202-001"))
from tower import stage


def clauses(law):
    """Both equal words on this triple are forbidden."""
    return [[sign * (x + 1) for x in law] for sign in (1, -1)]


def groups_of(distinctions, height):
    width = 3 ** height
    return tuple(tuple(sorted(x for x in distinctions if x // width == g)) for g in range(3))


def direct_read(laws, distinctions, height, pilot=False):
    """Exact projection audit of a stage with one place per group in every law.

    A state that makes two groups uniform and opposite leaves the third free.
    This supplies every pair word, every word on a triple confined to one or
    two groups, and each mixed word on a triple taking one from every group.
    For the latter triples, test 000 and use complement symmetry for 111.
    On present laws those words are excluded by their clauses. For absent laws,
    a concrete sampled state suffices when it witnesses 000. An exact SAT
    query decides each remaining triple separately.
    """
    started = perf_counter()
    groups = groups_of(distinctions, height)
    group_sets = tuple(set(group) for group in groups)
    assert all(group_sets) and set.union(*group_sets) == distinctions
    assert all(len(law) == 3 and all(x in group for x, group in zip(law, group_sets)) for law in laws)
    first, second, third = groups
    if pilot:
        first = first[::max(1, len(first) // 9)]
    allowed = []
    candidate_calls = 0
    sample_hits = 0
    explicit = 0
    implied = []
    rng = random.Random(11)
    with Minisat22(bootstrap_with=[clause for law in sorted(laws) for clause in clauses(law)]) as solver:
        for _ in range(256):
            solver.set_phases([x + 1 if rng.getrandbits(1) else -(x + 1) for x in sorted(distinctions)])
            assert solver.solve()
            model = solver.get_model()
            assert all(abs(model[x]) == x + 1 for x in distinctions)
            allowed.append(np.asarray(model) > 0)
        states = np.asarray(allowed)
        assert np.all(np.isin(states[:, np.asarray(sorted(laws))].sum(axis=2), (1, 2)))
        zero_witnesses = np.packbits(np.concatenate((~states.T, states.T), axis=1), axis=1)
        pair_witnesses = zero_witnesses[list(second), None, :] & zero_witnesses[None, list(third), :]
        for a in first:
            seen = (pair_witnesses & zero_witnesses[a]).any(axis=2)
            sample_hits += int(seen.sum())
            for j, k in np.argwhere(~seen):
                triple = (a, second[j], third[k])
                if triple in laws:
                    explicit += 1
                    continue
                candidate_calls += 1
                if not solver.solve(assumptions=[-(x + 1) for x in triple]):
                    implied.append(triple)
    checked = len(first) * len(second) * len(third)
    assert explicit == sum(law[0] in first for law in laws)
    return {
        "distinctions": len(distinctions),
        "laws": len(laws),
        "pairs": comb(len(distinctions), 2),
        "triples": comb(len(distinctions), 3),
        "all-equal cross-triples checked": checked,
        "all-equal witnesses from sampled states": sample_hits,
        "all-equal SAT queries": candidate_calls,
        "present laws missing exactly 000 and 111": explicit,
        "extra not-all-equal bonds": implied,
        "complete": not pilot,
        "seconds": round(perf_counter() - started, 3),
    }


def record(name):
    path = SOURCE / (name + ".json")
    raw = path.read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def pair_order(law_pairs, start):
    by_pair = defaultdict(set)
    for index, pairs in enumerate(law_pairs):
        for pair in pairs:
            by_pair[pair].add(index)
    order = sorted(start)
    enrolled = set(order)
    for index in order:
        new = set.union(*(by_pair[pair] for pair in law_pairs[index])) - enrolled
        order.extend(sorted(new))
        enrolled.update(new)
    return order


class Forward:
    """Hold every laid law while adding only the born laws to the solver."""

    def __init__(self, laws, start, solver):
        self.laws = laws
        self.pairs = tuple(set(combinations(law, 2)) for law in laws)
        self.solver = solver
        self.held = set()
        self.held_pairs = set()
        self.distinctions = set()
        self.calls = 0
        for index in start:
            self.add_birth(index)

    def hold(self, index):
        assert index not in self.held
        self.held.add(index)
        self.held_pairs.update(self.pairs[index])
        self.distinctions.update(self.laws[index])

    def add_birth(self, index):
        self.hold(index)
        for clause in clauses(self.laws[index]):
            self.solver.add_clause(clause)

    def missing_implied(self):
        remain = []
        known = self.distinctions
        for index, (a, b, c) in enumerate(self.laws):
            if index not in self.held and a in known and b in known and c in known:
                self.calls += 1
                if not self.solver.solve(assumptions=[-(a + 1), -(b + 1), -(c + 1)]):
                    remain.append(index)
        return remain


def compare_whole(height, laws, n, pilot):
    reading = direct_read(set(laws), set(range(n)), height, pilot=pilot)
    assert not reading["extra not-all-equal bonds"], reading
    reading["laws reached by shared pairs from first law"] = len(pair_order(tuple(set(combinations(t, 2)) for t in laws), [0]))
    assert reading["laws reached by shared pairs from first law"] == len(laws)
    if not pilot:
        reading["faithful"] = True
        published, digest = record(f"faith_h{height}")
        observed = (reading["laws"], reading["distinctions"], reading["triples"], reading["present laws missing exactly 000 and 111"])
        expected = (published["laws"], published["distinctions"], published["triples in all"], published["knots missing exactly 000 and 111"])
        assert observed == expected
        assert published["pairs missing a word"] == published["extra three-place bonds"] == 0
        assert published["faithful (exact reader)"] and published["pair-connected"]
        reading["source SHA-256"] = digest
    return reading


RUNS = (
    (3, "one knot", "peel1_h3_knot_0", 1),
    (3, "copy of the lower stage", "peel1_h3_below_0", 1),
    (3, "one knot", "reach_h3_take_knot_bfs_0", None),
    (3, "copy of the lower stage", "reach_h3_take_below_bfs_0", None),
    (4, "one knot", "reach_h4_take_knot_bfs_0", None),
)


def pilot_births(count):
    """Time queries at five points along a recorded walk."""
    return {k for center in (0, count // 4, count // 2, 3 * count // 4, count - 15)
            for k in range(center + 1, center + 16)}


def verify_walk(height, laws, n, start_type, name, cap, pilot):
    started = perf_counter()
    published, digest = record(name)
    assert published["height"] == height
    start = [0] if start_type == "one knot" else list(range(0, len(laws), 7))
    if "start set" in published:
        assert published["start set"] == start
    events = published["events"]
    checks = pilot_births(len(events)) if pilot else range(1, len(events) + 1)
    direct_checks = {row["birth"] for row in published.get("checks", [])}
    if pilot:
        direct_checks &= checks
    histogram = Counter()
    observed_direct = []
    disjoint = []
    new_births = 0
    first_over = {}
    with Minisat22() as solver:
        forward = Forward(laws, start, solver)
        assert not forward.missing_implied()
        sequence = iter(pair_order(forward.pairs, start))
        for k, (birth, claimed) in enumerate(events, 1):
            assert birth not in forward.held and 0 <= birth < len(laws), (name, k, birth)
            assert forward.held_pairs & forward.pairs[birth], (name, k, birth)
            new = set(laws[birth]) - forward.distinctions
            assert len(new) <= 1
            new_births += len(new)
            if cap is None:
                assert birth == next(index for index in sequence if index not in forward.held)
            forward.add_birth(birth)
            computed = forward.missing_implied() if k in checks else claimed
            assert computed == claimed, (name, k, computed, claimed)
            assert cap is None or len(computed) <= cap
            assert all(set(laws[index]) <= forward.distinctions for index in computed)
            histogram[len(computed)] += 1
            for bound in range(len(computed)):
                first_over.setdefault(bound, [k, birth, computed])
            for index in computed:
                if not (set(laws[birth]) & set(laws[index])):
                    disjoint.append([k, birth, index])
            if k in direct_checks:
                reading = direct_read({laws[index] for index in forward.held}, forward.distinctions.copy(), height)
                assert sorted(reading["extra not-all-equal bonds"]) == sorted(laws[index] for index in computed), (name, k)
                observed_direct.append(k)
            for index in computed:
                forward.hold(index)
        assert forward.held == set(range(len(laws))) and len(forward.distinctions) == n
        assert len(events) == published["births"]
        implied = sum(amount * occurrences for amount, occurrences in histogram.items())
        assert implied == published["laws taken up"]
        if cap is None:
            assert len(forward.held) == published["laws held at the end"]
            assert {str(k): v for k, v in sorted(histogram.items())} == published["births by number of laws taken up"]
        else:
            assert published["found"] and published["whole stage"] and not published["replay problems"]
            assert len(forward.held) == published["held at the end"]
            assert max(histogram) == published["most taken up at one birth"]
    return {
        "source SHA-256": digest,
        "height": height,
        "start": start_type,
        "start knots": len(start),
        "births": len(events),
        "births exactly checked": len(checks),
        "after-birth direct reads": observed_direct,
        "new distinctions": new_births,
        "implied knots": implied,
        "births by implied-knot count": dict(sorted(histogram.items())),
        "implied knots sharing no distinction with their birth": disjoint,
        "first proposal exceeding each exceeded bound": first_over,
        "final knots": len(forward.held),
        "SAT queries": forward.calls,
        "seconds": round(perf_counter() - started, 3),
    }


def regrow(laws, n, pilot):
    started = perf_counter()
    events = []
    direct_checks = []
    checked_first_implied = False
    with Minisat22() as solver:
        forward = Forward(laws, [0], solver)
        while len(forward.held) < len(laws) and (not pilot or len(events) < 90):
            birth = next(index for index in reversed(range(len(laws)))
                         if index not in forward.held and forward.pairs[index] & forward.held_pairs)
            forward.add_birth(birth)
            implied = forward.missing_implied()
            events.append((birth, implied))
            k = len(events)
            if k == 1 or k % 31 == 0 or (implied and not checked_first_implied) or len(forward.held) + len(implied) == len(laws):
                reading = direct_read({laws[index] for index in forward.held}, forward.distinctions.copy(), 3)
                assert sorted(reading["extra not-all-equal bonds"]) == sorted(laws[index] for index in implied), k
                direct_checks.append(k)
                checked_first_implied |= bool(implied)
            for index in implied:
                forward.hold(index)
        if not pilot:
            assert forward.held == set(range(len(laws))) and len(forward.distinctions) == n
    histogram = Counter(len(implied) for _, implied in events)
    return {
        "order": "largest available law index sharing a held pair",
        "births": len(events),
        "implied knots": sum(amount * occurrences for amount, occurrences in histogram.items()),
        "births by implied-knot count": dict(sorted(histogram.items())),
        "after-birth direct reads": direct_checks,
        "final knots": len(forward.held),
        "SAT queries": forward.calls,
        "seconds": round(perf_counter() - started, 3),
        "events": events,
    }


def refusal(replay):
    accepted, digest = record("reach_h3_refuse_knot_bfs_0")
    laying, _ = record("reach_h3_take_knot_bfs_0")
    count, birth, implied = replay["first proposal exceeding each exceeded bound"][0]
    assert accepted["events"] == laying["events"][:count - 1]
    assert accepted["first refusal (bfs)"] == {"birth": count, "law": birth, "forced": len(implied)}
    assert accepted["laws held at the end"] == len(accepted["events"]) + 1
    return {"source SHA-256": digest, "accepted births before refusal": len(accepted["events"]),
            "knots held before refusal": accepted["laws held at the end"],
            "first refused proposal": count, "refused law": birth, "implied law indices": implied}


def changed_slots(x, y, height):
    return sum(x // 3 ** k % 3 != y // 3 ** k % 3 for k in range(height))


def eight_law_patterns(laws, height):
    """Enumerate complete two-by-two-by-two patterns from actual law membership."""
    index = {law: i for i, law in enumerate(laws)}
    support = defaultdict(lambda: defaultdict(set))
    for a, b, c in laws:
        support[a][b].add(c)
    one_slot_per_group = []
    all_patterns = 0
    for a_pair in combinations(sorted(support), 2):
        left, right = (support[a] for a in a_pair)
        shared = {b: left[b] & right[b] for b in left.keys() & right.keys()}
        for b_pair in combinations(sorted(b for b, cs in shared.items() if len(cs) >= 2), 2):
            for c_pair in combinations(sorted(shared[b_pair[0]] & shared[b_pair[1]]), 2):
                all_patterns += 1
                if all(changed_slots(x, y, height) == 1 for x, y in (a_pair, b_pair, c_pair)):
                    one_slot_per_group.append(frozenset(index[law] for law in product(a_pair, b_pair, c_pair)))
    return all_patterns, one_slot_per_group


def eight_law_coverage(towers, pilot):
    started = perf_counter()
    published, digest = record("check_eight")
    contents = {
        "peel1_h3_knot_0": "height 3, at most one per birth, from one knot",
        "reach_h3_take_knot_bfs_0": "height 3, breadth-first, from one knot",
        "reach_h3_take_below_bfs_0": "height 3, breadth-first, from the copy",
        "reach_h4_take_knot_bfs_0": "height 4, breadth-first, from one knot",
    }
    patterns = {h: eight_law_patterns(towers[h][0], h) for h in (3, 4)}
    out = {"source SHA-256": digest, "catalogue": {h: {"all complete eight-law patterns": total,
          "patterns changing one slot in each group": len(catalog)} for h, (total, catalog) in patterns.items()},
           "runs": {}}
    for height, start, name, _ in RUNS:
        laws = towers[height][0]
        walk, _ = record(name)
        held = {0} if start == "one knot" else set(range(0, len(laws), 7))
        exact = set(pilot_births(len(walk["events"]))) if pilot else range(1, len(walk["events"]) + 1)
        unexplained = {}
        shares = Counter()
        for k, (birth, implied) in enumerate(walk["events"], 1):
            held.add(birth)
            if k in exact:
                closed = held.copy()
                while True:
                    previous = len(closed)
                    for eight in patterns[height][1]:
                        missing = eight - closed
                        if len(missing) == 1:
                            closed.update(missing)
                    if len(closed) == previous:
                        break
                assert closed - held <= set(implied), (name, k, closed - held, implied)
                if closed - held != set(implied):
                    unexplained[k] = sorted(set(implied) - closed)
            for j in implied:
                shares[len(set(laws[j]) & set(laws[birth]))] += 1
            held.update(implied)
        if not pilot and name in contents:
            expected = published[contents[name]]
            assert len(exact) == expected["births"]
            assert len(exact) - len(unexplained) == expected["births whose implied knots equal the eight-law-set closure"]
            assert sum(shares.values()) == expected["implied knots"]
            assert shares[1] + shares[2] == expected["sharing a distinction with the birth"]
            assert shares[2] == expected["sharing a pair with the birth"]
        out["runs"][name] = {"births checked": len(exact), "births with unexplained implied knots": unexplained,
                             "implied knots by shared distinctions with the birth": dict(shares)}
    out["seconds"] = round(perf_counter() - started, 3)
    return out


def recount_stops():
    subset, _ = record("robust_h4_k1")
    core = set(subset["set"])
    assert len(core) == 303
    out = {}
    for start in ("knot", "below"):
        trials = {}
        stored = {}
        for path in sorted(SOURCE.glob(f"peel1_h4_{start}_*.json")):
            run, digest = record(path.stem)
            for trial in run["tried"]:
                assert trial["seed"] not in trials and not trial["found"]
                trials[trial["seed"]] = trial["left"]
            if "left set" in run:
                left = set(run["left set"])
                assert len(left) == run["left"] and core <= left
                stored[path.name] = {"source SHA-256": digest, "remaining laws": len(left),
                                     "laws of the 303-law subset held": len(left & core)}
        out[start] = {"archived trials by seed": trials, "remaining law sets checked": stored,
                      "individual remainder range in JSON": [min(trials.values()), max(trials.values())]}
    log = SOURCE / "peel1_h4_knot_0.log"
    if log.is_file():
        raw = log.read_bytes()
        batch = json.loads(raw)
        assert batch["height"] == 4 and batch["start"] == "knot" and not batch["found"]
        first_seed = batch["seed"] + 1 - batch["seeds tried"]
        members = set(range(first_seed, batch["seed"] + 1))
        in_json = set(out["knot"]["archived trials by seed"])
        out["knot"]["local three-seed log"] = {"source SHA-256": sha256(raw).hexdigest(),
                                              "seeds": sorted(members), "last seed": batch["seed"],
                                              "last seed remaining laws": batch["left"],
                                              "batch least remaining laws": batch["least left on a dead end"],
                                              "seeds with no individual count": sorted(members - in_json - {batch["seed"]}),
                                              "distinct seeds across archives": len(in_json | members)}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time a small part before executing every query")
    args = parser.parse_args()
    towers = {h: stage(h) for h in range(1, 5)}
    whole = {}
    replay = {}
    for height, (laws, n) in towers.items():
        whole[height] = compare_whole(height, laws, n, args.pilot)
        print(f"height {height} direct reading: {whole[height]}", flush=True)
    own = regrow(*towers[3], args.pilot)
    print("independent order:", {key: value for key, value in own.items() if key != "events"}, flush=True)
    for height, start, name, cap in RUNS:
        replay[name] = verify_walk(height, *towers[height], start, name, cap, args.pilot)
        print(name, {key: value for key, value in replay[name].items()
                     if key != "implied knots sharing no distinction with their birth"}, flush=True)
    coverage = eight_law_coverage(towers, args.pilot)
    print("eight-law patterns:", coverage, flush=True)
    stops = recount_stops()
    print("archived backward searches at height 4:", stops, flush=True)
    if not args.pilot:
        out = {"whole stages": whole, "independent growth": own, "replays": replay,
               "refusal": refusal(replay["reach_h3_take_knot_bfs_0"]), "eight-law coverage": coverage,
               "archived backward searches at height 4": stops}
        artifact = HERE / "growth_audit.json"
        artifact.write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
