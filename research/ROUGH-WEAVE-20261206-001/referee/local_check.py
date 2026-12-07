"""Read physical knot triples directly, including the actual signed words of the named release."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH / "RANDOM-ORDER-WEAVE-20261206-001/referee"))
from physical_menu import canonical


SEED = (0, 1, 2)
OCTAHEDRON = (SEED, (1, 2, 3), (0, 2, 4), (0, 1, 5),
              (0, 4, 5), (1, 3, 5), (2, 3, 4), (3, 4, 5))
A = RESEARCH / "ROUGH-WEAVE-20261206-001A"


class Words:
    def __init__(self, rows=()):
        self.rows = set()
        self.pairs = Counter()
        self.neighbors = defaultdict(set)
        self.incident = Counter()
        self.colors = {}
        for row in rows:
            self.add(row)

    def add(self, row):
        known = {v for v in row if v in self.colors}
        if not self.rows:
            self.colors.update(zip(row, range(3)))
        elif len(known) == 2:
            new, = set(row) - known
            self.colors[new], = set(range(3)) - {self.colors[v] for v in known}
        assert len({self.colors[v] for v in row}) == 3
        self.rows.add(row)
        self.incident.update(row)
        for u, v in combinations(row, 2):
            self.pairs[u, v] += 1
            assert self.pairs[u, v] <= 2
            self.neighbors[u].add(v)
            self.neighbors[v].add(u)

    def offered(self, row, strict):
        if row in self.rows or len(set(row)) < 3:
            return False
        pairs = list(combinations(row, 2))
        held = [self.pairs[p] for p in pairs]
        new = {v for v in row if v not in self.incident}
        if new:
            return len(new) == 1 and sorted(held) == [0, 0, 1]
        eligible = {v for v in row if self.incident[v] >= 3 and self.incident[v] % 2 == 1}
        if held == [1, 1, 1]:
            return len(eligible) == 3
        if sorted(held) != [0, 1, 1]:
            return False
        a, b = pairs[held.index(0)]
        x, = set(row) - {a, b}
        return x in eligible and (not strict or self.neighbors[a] & self.neighbors[b] == {x})

    def menu(self, strict):
        new = max(self.incident) + 1
        fresh = {(*p, new) for p, count in self.pairs.items() if count == 1}
        old = {t for t in combinations(sorted(self.incident), 3) if self.offered(t, strict)}
        return fresh | old


def binary_projection(rows):
    count = max(v for row in rows for v in row) + 1
    candidates = list(combinations(range(count), 3))
    states = [bits for bits in product(range(2), repeat=count)
              if all(len({bits[v] for v in t}) > 1 for t in rows)]
    projected = {t: {tuple(bits[v] for v in t) for bits in states} for t in candidates}
    constrained = {"".join(map(str, t)): sorted("".join(map(str, word)) for word
                   in set(product(range(2), repeat=3)) - words)
                   for t, words in projected.items() if t not in rows and len(words) != 8}
    assert all(len(projected[t]) == 6 for t in rows)
    return len(states), constrained


def named_control():
    trace = []
    for end in range(1, len(OCTAHEDRON) + 1):
        rows = OCTAHEDRON[:end]
        state = Words(rows)
        proposed = OCTAHEDRON[end] if end < 8 else None
        strict = state.menu(True)
        released = state.menu(False)
        signed, defects = binary_projection(rows)
        if proposed:
            assert proposed in released
        trace.append({"knots": end, "next": proposed, "strict_slots": len(strict),
                      "release_slots": len(released), "next_in_strict_menu": proposed in strict,
                      "whole_allowed_states": signed, "constrained_unwritten": defects})
    assert [r["next_in_strict_menu"] for r in trace[:6]] == [True]*5 + [False]
    assert trace[6]["next_in_strict_menu"]
    assert trace[5]["constrained_unwritten"] == {}
    assert trace[6]["constrained_unwritten"] == {"345": ["000", "111"]}
    assert trace[7]["constrained_unwritten"] == {}
    assert trace[6]["whole_allowed_states"] == trace[7]["whole_allowed_states"] == 18
    assert trace[7]["release_slots"] == 0
    return trace


def weighting_controls():
    three = (SEED, (0, 1, 3), (0, 2, 4))
    state = Words(three)
    children = Counter(canonical((*three, t)) for t in state.menu(True))
    assert sorted(children.values()) == [1, 1, 2, 2]

    # This lower-threshold comparison admits closing at two. It can lose a
    # legal continuation if the full signed check is imposed upon every write.
    before = (SEED, (0, 1, 3), (0, 2, 3))
    candidate_defects = {}
    assert binary_projection(before)[1] == {}
    for a, b in combinations((1, 2, 3), 2):
        z = 4
        other, = {1, 2, 3} - {a, b}
        defects = binary_projection((*before, (a, b, z)))[1]
        assert defects[f"0{other}{z}"] == ["001", "110"]
        candidate_defects[f"{a}{b}{z}"] = defects
    return {"four_knot_unlabelled_weights_from_six_slots": sorted(children.values()),
            "count_two_signed_failure_after_012_013_023": candidate_defects}


def exact_frontier(horizon, strict):
    current = {canonical((SEED,)): Fraction(1)}
    results = []
    for age in range(1, horizon + 1):
        following = Counter()
        stops = Fraction(0)
        dead_classes = total_offers = 0
        lowest_drift = None
        for rows, weight in current.items():
            state = Words()
            # A canonical unlabelled roster need not be in growth order.
            # The frontier only needs its three incidence indices.
            state.rows = set(rows)
            for row in rows:
                state.incident.update(row)
                for a, b in combinations(row, 2):
                    state.pairs[a, b] += 1
                    state.neighbors[a].add(b)
                    state.neighbors[b].add(a)
            menu = state.menu(strict)
            total_offers += len(menu)
            if strict:
                fresh_count = sum(1 for value in state.pairs.values() if value == 1)
                four_drift_sum = 0
                for t in menu:
                    fresh = any(v not in state.incident for v in t)
                    low_hit = sum(v in state.incident and state.incident[v] < 3 for v in t)
                    delta_deficit = 2 * fresh - low_hit
                    four_drift_sum += 4 * (1 if fresh else -1) + delta_deficit
                assert four_drift_sum >= 2 * fresh_count
                drift = Fraction(four_drift_sum, 4 * len(menu))
                assert drift >= Fraction(1, 4)
                lowest_drift = drift if lowest_drift is None else min(lowest_drift, drift)
            if not menu:
                stops += weight
                dead_classes += 1
            elif age < horizon:
                portion = weight / len(menu)
                for t in menu:
                    following[canonical((*rows, t))] += portion
        results.append({"knots": age, "classes": len(current), "slots_over_classes": total_offers,
                        "new_terminal_classes": dead_classes, "new_terminal_mass": str(stops)})
        if strict:
            results[-1]["minimum_deficit_potential_drift"] = str(lowest_drift)
        assert age == horizon or sum(following.values()) + stops == sum(current.values())
        current = following
    return results


def replay_sample(path):
    """Validate a full physical chronology while deriving every count from its past."""
    payload = json.loads(gzip.decompress(path.read_bytes()))
    tape = payload["knots"]
    encoded = json.dumps(tape, separators=(",", ":")).encode("ascii")
    assert sha256(encoded).hexdigest() == payload["knots_sha256"]
    assert tuple(tape[0]) == SEED
    state = Words((SEED,))
    for raw in tape[1:]:
        row = tuple(raw)
        assert row == tuple(sorted(row))
        assert state.offered(row, True)
        state.add(row)
    open_pairs = [p for p, count in state.pairs.items() if count == 1]
    incident_singles = Counter(v for p in open_pairs for v in p)
    assert set(incident_singles.values()) == {2}
    assert len(state.incident) - len(state.pairs) + len(state.rows) == 1
    degrees = Counter(q for v, q in state.incident.items() if v not in incident_singles)
    assert all(q >= 4 and q % 2 == 0 for q in degrees)
    return {"tape": path.name, "knots_sha256": payload["knots_sha256"], "knots": len(state.rows),
            "names": len(state.incident), "singly_held": len(open_pairs), "closed_counts": dict(sorted(degrees.items()))}


def compare_censuses(result, primary_path):
    registered = json.loads(primary_path.read_bytes())["census"]
    for key, name in (("primary", "protected"), ("release", "parity_only")):
        external, = [row for row in registered if row["law"] == name]
        for local, reported in zip(result[key], external["levels"], strict=True):
            assert local["knots"] == reported["knots"]
            assert local["classes"] == reported["physical_classes"]
            assert local["slots_over_classes"] == reported["distinct_paid_choices_summed_over_classes"]
            assert local["new_terminal_classes"] == reported["first_terminal_classes"]
            assert local["new_terminal_mass"] == reported["first_terminal_probability"]
    return sha256(primary_path.read_bytes()).hexdigest()


def compare_samples():
    run_path = A / "run.json"
    report = json.loads(run_path.read_bytes())
    checked = []
    for item in report["panel"]:
        row = replay_sample(A / "samples" / f"seed_{item['seed_id']:02d}.json.gz")
        final = item["checks"][-1]
        assert (row["knots_sha256"], row["knots"], row["names"], row["singly_held"]) == (
            item["knots_sha256"], final["knots"], final["names"], final["selvage_pairs"])
        assert {int(q): n for q, n in final["closed_degrees"].items()} == row["closed_counts"]
        checked.append(row)
    assert len(checked) == 16
    return {"run_sha256": sha256(run_path.read_bytes()).hexdigest(), "tapes": checked}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--through", type=int, default=8)
    parser.add_argument("--sample", type=Path)
    parser.add_argument("--all-samples", action="store_true")
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    if args.all_samples:
        output = compare_samples()
    elif args.sample:
        output = replay_sample(args.sample)
    else:
        output = {"release_control": named_control(), "weighting_controls": weighting_controls(),
                  "primary": exact_frontier(args.through, True),
                  "release": exact_frontier(min(args.through, 8), False)}
        if args.compare:
            output["small_census_sha256"] = compare_censuses(output, A / "checks.json")
    print(json.dumps(output, indent=2))
