"""Independent replay of the weave-patch gate on stored shortcut bonds and null bonds.

The inputs are the archived knots, shortcut cores and null bonds, plus one
earlier weave patch for the equality claim in the decision. Each candidate
is developed through shared pairs with an explicit connectivity and injectivity
test. Null cores are recovered with one selector per knot. Run at the repo root
with OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B and this file.
Use --pilot for a small timed run without writing the report.
"""

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
from functools import cache
import gzip
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
CENSUS = (ROOT / "artifacts/GROW-COUNT-20261111-001A"
          / "GROW-COUNT-20261111-001A-E001_count_from_growth/census.json")
EARLIER_PATCHES = (ROOT / "artifacts/DOUBLE-MEET-20261118-001B"
                   / "DOUBLE-MEET-20261118-001B-E001_patches/results.json")
PATCH_FLAG = "some set between is a patch of the endless weave"
CAP = 12
STEPS = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
sys.path.insert(0, str(ROOT / "tools"))
from knotlab import Relation, check_knot


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def positions_next_to(position):
    x, y = position
    return {(x + dx, y + dy) for dx, dy in STEPS}


class Pattern:
    def __init__(self, knots):
        self.knots = [tuple(sorted(t)) for t in knots]
        self.ids = {t: i for i, t in enumerate(self.knots)}
        assert len(self.ids) == len(self.knots) and all(len(set(t)) == 3 for t in self.knots)
        self.all_knots = (1 << len(knots)) - 1
        self.knot_places = [sum(1 << z for z in t) for t in self.knots]
        all_pairs = sorted({p for t in self.knots for p in combinations(t, 2)})
        pair_ids = {p: i for i, p in enumerate(all_pairs)}
        self.pairs = all_pairs
        self.knot_pairs = []
        self.on_pair = [0] * len(all_pairs)
        for i, t in enumerate(self.knots):
            mask = 0
            for p in combinations(t, 2):
                j = pair_ids[p]
                mask |= 1 << j
                self.on_pair[j] |= 1 << i
            self.knot_pairs.append(mask)

    def core_mask(self, knots):
        return sum(1 << self.ids[tuple(sorted(t))] for t in knots)

    def distinctions(self, chosen):
        support = 0
        for i in bits(chosen):
            support |= self.knot_places[i]
        return support

    def interval(self, core):
        support = self.distinctions(core)
        full = sum(1 << i for i, t in enumerate(self.knot_places) if t & support == t)
        return support, full

    def connected_by_distinctions(self, chosen):
        if not chosen:
            return False
        support = self.knot_places[(chosen & -chosen).bit_length() - 1]
        while True:
            new = support
            for i in bits(chosen):
                if support & self.knot_places[i]:
                    new |= self.knot_places[i]
            if new == support:
                return support == self.distinctions(chosen)
            support = new

    def is_patch(self, chosen, n_distinctions):
        if not chosen:
            return False
        # A co-knotted pair is shared at most twice. An actual disc has Euler count one.
        seen_pairs, twice = 0, 0
        for i in bits(chosen):
            key = self.knot_pairs[i]
            if twice & key:
                return False
            twice |= seen_pairs & key
            seen_pairs |= key
        if n_distinctions - seen_pairs.bit_count() + chosen.bit_count() != 1:
            return False
        # In an injective placement a distinction's knots are a subset of the
        # six-cycle there. A nonempty such subset is one path or the full cycle
        # iff it touches zero or two one-knot pairs at the distinction.
        selvage_count = Counter(z for j in bits(seen_pairs ^ twice) for z in self.pairs[j])
        if any(n != 2 for n in selvage_count.values()):
            return False
        return self.injectively_develops(chosen, n_distinctions)

    def injectively_develops(self, chosen, n_distinctions):
        first = (chosen & -chosen).bit_length() - 1
        a, b, c = self.knots[first]
        positions = {a: (0, 0), b: (1, 0), c: (0, 1)}
        occupied = set(positions.values())
        stack = [first]
        reached = 1 << first
        while stack:
            i = stack.pop()
            for j in bits(self.knot_pairs[i]):
                neighbours = chosen & self.on_pair[j] & ~(1 << i)
                if not neighbours:
                    continue
                # is_patch has already rejected every pair held three times.
                other = (neighbours & -neighbours).bit_length() - 1
                a, b = self.pairs[j]
                old = next(z for z in self.knots[i] if z not in (a, b))
                new = next(z for z in self.knots[other] if z not in (a, b))
                possible = positions_next_to(positions[a]) & positions_next_to(positions[b])
                possible.discard(positions[old])
                if len(possible) != 1:
                    return False
                address = possible.pop()
                if new in positions:
                    if positions[new] != address:
                        return False
                elif address in occupied:
                    return False
                else:
                    positions[new] = address
                    occupied.add(address)
                if not reached >> other & 1:
                    reached |= 1 << other
                    stack.append(other)
        return reached == chosen and len(positions) == n_distinctions

    def frozen_gate(self, core):
        support, full = self.interval(core)
        gap = full ^ core
        n = support.bit_count()
        if gap.bit_count() > CAP:
            return (self.is_patch(full, n), 1, gap.bit_count())
        tested = 0
        optional = tuple(bits(gap))
        # All shortcut intervals with a negative verdict thus count each subset.
        for k in range(len(optional) + 1):
            for extra in combinations(optional, k):
                trial = core | sum(1 << i for i in extra)
                tested += 1
                if self.is_patch(trial, n):
                    return (True, tested, gap.bit_count())
        return (False, tested, gap.bit_count())

    def mandatory_obstruction(self, core):
        """Lemma 0 requires every triple of co-knotted pairs to be a selected knot.

        Each forced knot only uses existing pairs, so one pass finds every such
        knot. An obstruction applies to every containing weave disc in the base.
        """
        neighbours = defaultdict(set)
        pairs = set()
        for i in bits(core):
            for x, y in combinations(self.knots[i], 2):
                pairs.add((x, y))
                neighbours[x].add(y)
                neighbours[y].add(x)
        for x in sorted(neighbours):
            if len(neighbours[x]) > 6:
                return "more than six co-knotted neighbours", [x, sorted(neighbours[x])[:7]]
        forced = core
        for x, y in sorted(pairs):
            for z in sorted(neighbours[x] & neighbours[y]):
                if y < z:
                    j = self.ids.get((x, y, z))
                    if j is None:
                        return "three co-knotted pairs with no available knot", [x, y, z]
                    forced |= 1 << j
        for x in sorted(neighbours):
            around = defaultdict(set)
            for i in bits(forced):
                if x in self.knots[i]:
                    y, z = (w for w in self.knots[i] if w != x)
                    around[y].add(z)
                    around[z].add(y)
            for y in sorted(around):
                if len(around[y]) > 2:
                    return "three mandatory knots on one pair", [[x, y], sorted(around[y])[:3]]
            unseen = set(around)
            while unseen:
                stack = [unseen.pop()]
                part = set(stack)
                while stack:
                    fresh = around[stack.pop()] & unseen
                    stack.extend(fresh)
                    part.update(fresh)
                    unseen.difference_update(fresh)
                if len(part) < 6 and all(len(around[v]) == 2 for v in part):
                    return "a mandatory cycle of fewer than six at a distinction", [
                        x, sorted([y, z] for y in part for z in around[y] if y < z)]
        return "no certificate from these tests", []


class NullCoreReader:
    def __init__(self, pattern, stack):
        self.pattern = pattern
        self.solver = stack.enter_context(Solver())
        self.first_selector = max(max(t) for t in pattern.knots) + 2
        for j, knot in enumerate(pattern.knots, self.first_selector):
            values = [z + 1 for z in knot]
            self.solver.add_clause([-j, *values])
            self.solver.add_clause([-j, *(-z for z in values)])

    def admits(self, chosen, fixed):
        selectors = [self.first_selector + i for i in bits(chosen)]
        return self.solver.solve(assumptions=fixed + selectors)

    def bond_reading(self, chosen, distinctions):
        names = tuple(str(z) for z in distinctions)
        states = frozenset(state for state in product((False, True), repeat=len(distinctions))
                           if self.admits(chosen, [z + 1 if v else -(z + 1) for z, v in zip(distinctions, state)]))
        relation = Relation(names, states)
        verdict = check_knot(relation, names[:-1], names[-1])
        erased = [len(relation.project(tuple(n for n in names if n != z)).rows) for z in names]
        assert verdict.loss_on_erasure == all(count == 2 ** (len(names) - 1) for count in erased)
        return {"distinctions": distinctions, "K1-K3": verdict.is_knot, "allowed states": len(states),
                "excluded patterns": ["".join(str(int(v)) for v in row) for row in relation.excluded()],
                "one-distinction erasure counts": erased}

    def recover(self, bond):
        chosen = self.pattern.all_knots
        for state in product((0, 1), repeat=len(bond)):
            fixed = [z + 1 if b else -(z + 1) for z, b in zip(bond, state)]
            if not self.admits(chosen, fixed):
                break
        else:
            raise ValueError(f"null bond {bond} allows every pattern")
        for i in range(len(self.pattern.knots)):
            without = chosen ^ (1 << i)
            if not self.admits(without, fixed):
                chosen = without
        if self.admits(chosen, fixed) or any(not self.admits(chosen ^ (1 << i), fixed) for i in bits(chosen)):
            raise ValueError(f"null core for {bond} fails deletion minimality")
        return chosen


def periodic_weave(width):
    def z(x, y):
        return (x % width) + width * (y % width)

    return [knot for x in range(width) for y in range(width)
            for knot in ((z(x, y), z(x + 1, y), z(x, y + 1)),
                         (z(x + 1, y), z(x + 1, y + 1), z(x, y + 1)))]


def controls():
    ring = [(0, a, a % 6 + 1) for a in range(1, 7)]
    wrapped = periodic_weave(4)
    cases = {
        "one knot": ([(0, 1, 2)], True),
        "two knots sharing one pair": ([(0, 1, 2), (2, 1, 3)], True),
        "five knots in one path at a distinction": (ring[:-1], True),
        "six knots in one cycle at a distinction": (ring, True),
        "five knots in one cycle at a distinction": ([(0, a, a % 5 + 1) for a in range(1, 6)], False),
        "six knots in one path at a distinction": ([(0, a, a + 1) for a in range(1, 7)], False),
        "one pair in three knots": ([(0, 1, a) for a in (2, 3, 4)], False),
        "two knots sharing only one distinction": ([(0, 1, 2), (0, 3, 4)], False),
        "one knot followed by a disjoint finite repeat of six-regular weave":
            ([(16, 17, 18), *wrapped], False),
    }
    out = {}
    for label, (knots, expected) in cases.items():
        pattern = Pattern(knots)
        actual = pattern.is_patch(pattern.all_knots, len(set().union(*knots)))
        assert actual == expected, label
        out[label] = actual
    return out


def pair_steps(pattern, chosen, start, end):
    reached = {start}
    for depth in range(1, chosen.bit_count() + 1):
        others = {z for i in bits(chosen) if reached.intersection(pattern.knots[i]) for z in pattern.knots[i]}
        if end in others:
            return depth
        reached |= others
    raise ValueError("distinctions are disconnected")


def strict_excess_example():
    """Exhaust every allowed state and smaller bond through one prior patch's pair."""
    example = next(r for r in json.loads(EARLIER_PATCHES.read_text())["examples"] if r["kind"] == "off")
    placed = []
    for kind, i, j in example["patch"]:
        third = (i, j) if kind == "u" else (i + 1, j + 1)
        assert kind in ("u", "d")
        placed.append(((i + 1, j), (i, j + 1), third))
    places = sorted(set().union(*placed))
    ids = {z: i for i, z in enumerate(places)}
    base = Pattern([tuple(ids[z] for z in t) for t in placed])
    x, y = (ids[tuple(z)] for z in example["pair"])
    steps = pair_steps(base, base.all_knots, x, y)
    assert base.is_patch(base.all_knots, len(places))
    states = [v for v in range(1 << len(places)) if all(v & mask not in (0, mask) for mask in base.knot_places)]

    @cache
    def free(mask):
        return len({v & mask for v in states}) == 1 << mask.bit_count()

    others = [i for i in range(len(places)) if i not in (x, y)]
    by_size = {}
    for n in range(len(others) + 1):
        by_size[n + 2] = 0
        for extra in combinations(others, n):
            held = (x, y, *extra)
            mask = sum(1 << i for i in held)
            by_size[n + 2] += 1
            if free(mask) or any(not free(mask ^ (1 << i)) for i in held):
                continue
            names = tuple(str(z) for z in held)
            projected = Relation(names, frozenset(tuple(bool(v & (1 << i)) for i in held) for v in states))
            assert check_knot(projected, names[:-1], names[-1]).is_knot and len(held) - 1 > steps + 1
            return {"source": str(EARLIER_PATCHES.relative_to(ROOT)), "knots": example["patch"],
                    "distinctions": len(places), "allowed states": len(states), "pair": example["pair"],
                    "steps in the patch": steps, "least bond found": [places[i] for i in held],
                    "bond distance": len(held) - 1, "candidate sets through the pair tested by size": by_size}
    raise ValueError("previously bonded pair has no bond")


def hand_item_controls(census):
    # In this archived base, the same pair lies in bonds of different sizes.
    key = ("free", 0.3, 1)
    record = next(row for row in census if base_key(row) == key and row["law"] == "NAE")
    base = Pattern(record["T"])
    chain = (5, 3, 0, 1, 2, 4, 7)
    five_knots = [tuple(sorted(chain[i:i + 3])) for i in range(5)]
    patch = base.core_mask(five_knots)
    core = base.core_mask(five_knots[::2])
    larger_bond = (5, 3, 1, 4, 7)
    pattern = (0, 0, 1, 0, 0)
    fixed = [z + 1 if v else -(z + 1) for z, v in zip(larger_bond, pattern)]
    with ExitStack() as stack:
        reader = NullCoreReader(base, stack)
        four = reader.bond_reading(base.all_knots, (5, 7, 1, 6))
        five = reader.bond_reading(base.all_knots, larger_bond)
        assert four["K1-K3"] and five["K1-K3"] and five["allowed states"] == 30
        assert not reader.admits(core, fixed)
        assert all(reader.admits(core ^ (1 << j), fixed) for j in bits(core))
    assert pair_steps(base, base.all_knots, 5, 7) == pair_steps(base, patch, 5, 7) == 3
    assert base.is_patch(patch, base.distinctions(patch).bit_count())
    broader_reading = {
        "rule, closing bias, seed": key, "pair": [5, 7], "steps in the base and in the patch": 3,
        "bond witnessing the shortcut": four, "larger bond through the same pair": five,
        "patch holding a core of the larger bond": five_knots,
        "deletion-minimal core of the larger bond for 00100": five_knots[::2],
    }
    # A bond of three can join a two-step pair when faithfulness is dropped.
    unfaithful = Pattern([(0, 1, 2), (0, 1, 3), (2, 3, 4)])
    with ExitStack() as stack:
        reader = NullCoreReader(unfaithful, stack)
        three = reader.bond_reading(unfaithful.all_knots, (0, 1, 4))
        assert three["K1-K3"] and three["excluded patterns"] == ["001", "110"]
        assert pair_steps(unfaithful, unfaithful.all_knots, 0, 4) == 2
    return {"item 2 needs the bond witnessing the shortfall": broader_reading,
            "item 3 needs faithfulness": {"knots": unfaithful.knots, "pair": [0, 4], "steps": 2, "bond": three},
            "strict excess on a weave patch included in the systolic class": strict_excess_example()}


def read_rows(name):
    with gzip.open(STUDY / name, "rt") as f:
        yield from (json.loads(line) for line in f)


def base_key(row):
    return row["rule"], row["bias"], row["seed"]


def run(pilot):
    census = json.loads(CENSUS.read_text())["runs"]
    bases = {base_key(row): Pattern(row["T"]) for row in census if row["law"] == "NAE" and len(row["T"]) > 4}
    if pilot:
        # Includes all three rules and all three stretches of the gap cap.
        keep = {("free", 0.9, 2), ("open", 0.9, 3), ("disc", 0.9, 9)}
        bases = {key: base for key, base in bases.items() if key in keep}
    result = {
        "bases read": len(bases), "independent patch controls": controls(),
        "hand-item controls": hand_item_controls(census),
        "unit": "One shortcut core per recorded pair, bond and deletion order. One null core per recorded pair.",
        "frozen gap cap": CAP, "by rule": {}, "capped shortcut obstruction certificates": Counter(),
        "capped null obstruction certificates": Counter(), "one example of each capped shortcut obstruction": {},
        "checks against stored shortcut and null records": Counter(), "shortcut gap counts": Counter(),
        "null gap counts": Counter(),
    }
    counts = {rule: Counter() for rule in ("free", "open", "disc")}
    result["by rule"] = counts
    checks = result["checks against stored shortcut and null records"]
    for k in ("shortcut patch verdict mismatches", "shortcut cap mismatches", "shortcut tested-set count mismatches",
              "null patch verdict mismatches", "disconnected shortcut cores", "disconnected null cores"):
        checks[k] = 0
    cache = {}
    timer = perf_counter()
    for row in read_rows("rows.jsonl.gz"):
        key = base_key(row)
        if key not in bases:
            continue
        base, tally = bases[key], counts[key[0]]
        for bond in row["bonds"]:
            for order, saved in enumerate(bond["cores"]):
                core = base.core_mask(saved["knots"])
                identity = (key, core)
                if identity not in cache:
                    answer, tested, gap = base.frozen_gate(core)
                    connected = base.connected_by_distinctions(core)
                    obstruction = base.mandatory_obstruction(core) if gap > CAP else (None, [])
                    cache[identity] = (answer, tested, gap, connected, obstruction)
                answer, tested, gap, connected, (reason, witness) = cache[identity]
                above = gap > CAP
                tally["shortcut cores"] += 1
                tally["shortcut cores with a patch under the frozen cap"] += int(answer)
                tally["shortcut candidate sets tested under the frozen cap"] += tested
                tally["shortcut cores tested only at their largest set"] += int(above)
                tally["shortcut candidate sets omitted under the frozen cap"] += ((1 << gap) - 1) if above else 0
                checks["shortcut patch verdict mismatches"] += int(answer != saved[PATCH_FLAG])
                checks["shortcut tested-set count mismatches"] += int(tested != saved["sets tested"])
                checks["shortcut cap mismatches"] += int(above != saved["gap above the cap"])
                checks["disconnected shortcut cores"] += int(not connected)
                result["shortcut gap counts"][gap] += 1
                if above:
                    result["capped shortcut obstruction certificates"][reason] += 1
                    result["one example of each capped shortcut obstruction"].setdefault(reason, {
                        "rule, closing bias, seed": key, "pair": [row["x"], row["y"]], "bond": bond["bond"],
                        "deletion order (0 is forward)": order, "gap": gap, "distinctions": witness,
                    })
    result["shortcut seconds"] = round(perf_counter() - timer, 3)
    result["distinct shortcut core knot sets within bases"] = len(cache)
    timer = perf_counter()
    with ExitStack() as stack:
        solvers = {key: NullCoreReader(pattern, stack) for key, pattern in bases.items()}
        for row in read_rows("null.jsonl.gz"):
            key = base_key(row)
            if key not in bases:
                continue
            base, tally = bases[key], counts[key[0]]
            core = solvers[key].recover(row["bond"])
            answer, tested, gap = base.frozen_gate(core)
            tally["recovered deletion-minimal null cores"] += 1
            tally["null cores with a patch under the frozen cap"] += int(answer)
            tally["null cores tested only at their largest set"] += int(gap > CAP)
            tally["null candidate sets tested before first patch or stop"] += tested
            checks["null patch verdict mismatches"] += int(answer != row[PATCH_FLAG])
            checks["disconnected null cores"] += int(not base.connected_by_distinctions(core))
            result["null gap counts"][gap] += 1
            if gap > CAP:
                reason, _ = base.mandatory_obstruction(core)
                result["capped null obstruction certificates"][reason] += 1
    result["null seconds"] = round(perf_counter() - timer, 3)
    result["peak resident memory (KiB)"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (1_800_000_000, 1_800_000_000))
    summary = run(args.pilot)
    encoded = json.dumps(summary, sort_keys=True, indent=2) + "\n"
    if args.pilot:
        print(encoded, end="")
    else:
        (HERE / "patch_gate.json").write_text(encoded)
        print(json.dumps(summary["checks against stored shortcut and null records"], sort_keys=True))
