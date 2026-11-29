"""Rebuild the bounded patch rosters and independently read their NAE states.

Run from the repository root with OMP_NUM_THREADS=1 .venv/bin/python -B
research/EVEN-BOUND-20261129-001/referee-R1/census_check.py --write

The compressed records are comparators only. They supply neither the patches
in the reconstruction nor their allowed states. Each census counts one patch
up to relabelling, and each reading counts one unordered pair per patch.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import resource
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
KNOT = (0, 1, 2)
SEED = 20261129
NO_CLOSINGS_COUNTS = (1, 1, 1, 3, 4, 12, 27, 82, 228, 733, 2282, 7528, 24834)


def normalize(knots):
    return tuple(sorted(tuple(sorted(knot)) for knot in knots))


def canonical_code(knots):
    """Serialize the matching of the three pairs of each knot.

    For each oriented starting pair on the selvage, number the pairs as their
    knots are reached. A shared pair fixes the local order of the next knot:
    its two occurrences must read in opposite directions. Store 0 on the
    selvage and the mate's number elsewhere. A connected group of knots at
    each distinction ensures that the matching recovers every identification.
    """
    slots = 3 * len(knots)
    assert slots < 256
    mates = [-1] * slots
    crossing = [-1] * (2 * slots)
    order = [()] * (2 * slots)
    seen_pairs = {}
    for offset, (a, b, c) in enumerate(knots):
        for position, pair in enumerate(((a, b), (b, c), (c, a))):
            start = 3 * offset
            slot = start + position
            forward = 2 * slot
            following = 2 * (start + (position + 1) % 3)
            preceding = 2 * (start + (position + 2) % 3)
            order[forward] = (forward, following, preceding)
            order[forward + 1] = (forward + 1, preceding + 1, following + 1)
            key = tuple(sorted(pair))
            other = seen_pairs.get(key)
            if other is None:
                seen_pairs[key] = (slot, pair)
                continue
            previous, previous_pair = other
            assert mates[previous] < 0
            mates[slot], mates[previous] = previous, slot
            reverse = int(pair == previous_pair)
            crossing[forward] = 2 * previous + reverse
            crossing[forward + 1] = 2 * previous + (reverse ^ 1)
            crossing[2 * previous] = forward + reverse
            crossing[2 * previous + 1] = forward + (reverse ^ 1)

    best = None
    for root, mate in enumerate(crossing):
        if mate >= 0:
            continue
        pending = list(order[root])
        names = [0] * slots
        for number, slot in enumerate(pending, 1):
            names[slot // 2] = number
        key = bytearray()
        smaller = best is None
        for offset, slot in enumerate(pending):
            mate = crossing[slot]
            number = 0
            if mate >= 0:
                number = names[mate // 2]
                if not number:
                    number = len(pending) + 1
                    new = order[mate]
                    for index, entry in enumerate(new, number):
                        names[entry // 2] = index
                    pending.extend(new)
            if not smaller:
                if number > best[offset]:
                    break
                smaller = number < best[offset]
            key.append(number)
        else:
            assert len(key) == slots
            if smaller:
                best = bytes(key)
    assert best is not None, "canonical code requires a selvage"
    return best


def reachable(neighbours, root):
    found = {root}
    pending = [root]
    for item in pending:
        unseen = neighbours[item] - found
        found.update(unseen)
        pending.extend(unseen)
    return found


def profile(knots):
    """Check the meeting conditions directly, including the closed control."""
    pair_knots = defaultdict(set)
    links = defaultdict(lambda: defaultdict(set))
    for index, knot in enumerate(knots):
        for x, y in combinations(knot, 2):
            pair_knots[x, y].add(index)
        a, b, c = knot
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            links[x][y].add(z)
            links[x][z].add(y)
    joined = [set() for _ in knots]
    boundary = defaultdict(set)
    for (a, b), on_pair in pair_knots.items():
        for index in on_pair:
            joined[index].update(on_pair - {index})
        if len(on_pair) == 1:
            boundary[a].add(b)
            boundary[b].add(a)
    counts_off, counts_on = [], []
    links_ok = True
    for own in links.values():
        degrees = tuple(len(neighbours) for neighbours in own.values())
        links_ok &= max(degrees) <= 2 and len(reachable(own, next(iter(own)))) == len(own)
        counts = counts_off if min(degrees) == 2 else counts_on
        counts.append(sum(degrees) // 2)
    one_cycle = bool(boundary) and all(len(row) == 2 for row in boundary.values())
    if one_cycle:
        one_cycle = len(reachable(boundary, next(iter(boundary)))) == len(boundary)
    return {
        "distinct knots": len(set(knots)) == len(knots),
        "knots": len(knots),
        "distinctions": len(links),
        "connected through pairs": len(reachable(joined, 0)) == len(knots),
        "largest pair count": max(map(len, pair_knots.values())),
        "one group at each distinction": links_ok,
        "selvage pairs": sum(len(row) for row in boundary.values()) // 2,
        "one selvage cycle": one_cycle,
        "Euler count": len(links) - len(pair_knots) + len(knots),
        "counts off the selvage": sorted(counts_off),
        "counts on the selvage": sorted(counts_on),
    }


def is_patch(data):
    return all((
        data["distinct knots"], data["connected through pairs"],
        data["largest pair count"] <= 2, data["one group at each distinction"],
        data["one selvage cycle"], data["Euler count"] == 1,
    ))


def even_patch(data):
    return is_patch(data) and all(count >= 6 and count % 2 == 0
                                  for count in data["counts off the selvage"])


def extend(knots, even_only):
    """The single-knot steps in a shelling, obtained from the Euler count."""
    pairs = Counter(pair for knot in knots for pair in combinations(knot, 2))
    occurrences = Counter(v for knot in knots for v in knot)
    fresh = max(occurrences) + 1
    boundary = defaultdict(list)
    for (a, b), count in pairs.items():
        if count == 1:
            boundary[a].append(b)
            boundary[b].append(a)
            yield (a, b, fresh)  # All old pairs except the shared one are unchanged.
    for v, neighbours in boundary.items():
        a, b = sorted(neighbours)
        if (a, b) in pairs:
            continue
        count = occurrences[v] + 1
        if even_only and (count < 6 or count % 2):
            continue
        yield tuple(sorted((a, v, b)))  # Exactly one new pair, no new distinction.


def census(max_knots, even_only):
    start = monotonic()
    levels = {1: {canonical_code((KNOT,)): (KNOT,)}}
    proposals = {1: 1}
    for size in range(2, max_knots + 1):
        level = {}
        proposals[size] = 0
        for parent in levels[size - 1].values():
            for addition in extend(parent, even_only):
                proposals[size] += 1
                child = (*parent, addition)
                level.setdefault(canonical_code(child), child)
        levels[size] = level
        print(f"{'even' if even_only else 'general'} {size}: {len(level)} from "
              f"{proposals[size]} proposals, {monotonic() - start:.2f} s elapsed",
              file=sys.stderr, flush=True)
    return levels, proposals


@cache
def assignment_columns(width):
    """One bit per assignment before any restrictions, with no search order."""
    full = (1 << (1 << width)) - 1
    columns = {}
    for index in range(width):
        bit = 1 << index
        ones = ((1 << bit) - 1) << bit
        for remaining in range(index + 1, width):
            ones |= ones << (1 << remaining)
        columns[bit] = (full ^ ones, ones)
    return full, columns


class Reading:
    def __init__(self, knots):
        distinctions = sorted({v for knot in knots for v in knot})
        self.bits = {v: 1 << i for i, v in enumerate(distinctions)}
        self.full, self.columns = assignment_columns(len(distinctions))
        self.states = self.full
        self.knots = set()
        self.adjacent = {v: set() for v in distinctions}
        for knot in knots:
            a, b, c = (self.bits[v] for v in knot)
            zeros = self.columns[a][0] & self.columns[b][0] & self.columns[c][0]
            ones = self.columns[a][1] & self.columns[b][1] & self.columns[c][1]
            self.states &= self.full ^ (zeros | ones)
            self.knots.add(a | b | c)
            for a, b in combinations(knot, 2):
                self.adjacent[a].add(b)
                self.adjacent[b].add(a)
        self.freedom = {0: bool(self.states)}

    def projects_fully(self, selected):
        if selected not in self.freedom:
            least = selected & -selected
            # Global complementation pairs every projected state with its
            # complement. It suffices to check those with this position zero.
            self.freedom[selected] = self._all_choices(
                self.states & self.columns[least][0], selected ^ least)
        return self.freedom[selected]

    def _all_choices(self, states, selected):
        if not states:
            return False
        if not selected:
            return True
        least = selected & -selected
        zeros, ones = self.columns[least]
        rest = selected ^ least
        return self._all_choices(states & zeros, rest) and self._all_choices(states & ones, rest)

    def bond(self, selected):
        if selected.bit_count() < 3 or not self.states or self.projects_fully(selected):
            return False
        rest = selected
        while rest:
            omitted = rest & -rest
            if not self.projects_fully(selected ^ omitted):
                return False
            rest ^= omitted
        return True

    def tied_pairs(self):
        if not self.states:
            return []
        ties = []
        for a, b in combinations(self.bits, 2):
            a_value = self.columns[self.bits[a]][1]
            b_value = self.columns[self.bits[b]][1]
            unequal = self.states & (a_value ^ b_value)
            if unequal == 0 or unequal == self.states:
                ties.append((a, b, "opposite" if unequal else "equal"))
        return ties

    def distances(self):
        rows = {}
        for x in self.bits:
            steps = {x: 0}
            pending = [x]
            for u in pending:
                for v in self.adjacent[u]:
                    if v not in steps:
                        steps[v] = steps[u] + 1
                        pending.append(v)
            rows[x] = steps
        return rows

    def faithful(self):
        return bool(self.states) and not self.tied_pairs() and all(
            (a | b | c) in self.knots or self.projects_fully(a | b | c)
            for a, b, c in combinations(self.bits.values(), 3))

    def shortcuts(self):
        """Return the least shortcut bond size for each pair; a tie is separate."""
        found = {}
        distances = self.distances()
        for a, b in combinations(self.bits, 2):
            endpoints = self.bits[a] | self.bits[b]
            others = [bit for v, bit in self.bits.items() if v not in (a, b)]
            d = distances[a][b]
            for added in range(1, d):
                if any(self.bond(endpoints | sum(rest)) for rest in combinations(others, added)):
                    found[a, b] = (d, added + 2)
                    break
        return found


def archived_pairs(row, reading):
    found = {}
    for item in row["shortcuts"]:
        support = set(item["bond"])
        a, b = sorted((item["x"], item["y"]))
        assert {a, b} <= support
        assert reading.bond(sum(reading.bits[v] for v in support))
        found[a, b] = (item["steps"], len(support))
    return found


def roster(rows, max_knots):
    grouped = defaultdict(dict)
    copies = 0
    for row in rows:
        knots = normalize(row["T"])
        if len(knots) > max_knots:
            continue
        level = grouped[len(knots)]
        key = canonical_code(knots)
        copies += key in level
        level[key] = row
    return grouped, copies


def compare_rosters(levels, archived):
    compared = {}
    for size, level in levels.items():
        other = archived[size] if size > 1 else level
        compared[size] = {
            "independent": len(level),
            "archived": len(other) if size > 1 else None,
            "missing in archive": len(level.keys() - other.keys()),
            "additional in archive": len(other.keys() - level.keys()),
            "code set SHA-256": sha256(b"".join(sorted(level))).hexdigest(),
        }
    return compared


def check_relabellings(levels, limit):
    rng = Random(SEED)
    population = [pattern for level in levels.values() for pattern in level.values()]
    cases = rng.sample(population, min(len(population), limit))
    for knots in cases:
        distinctions = sorted({v for knot in knots for v in knot})
        renamed = rng.sample(range(100, 1000), len(distinctions))
        labels = dict(zip(distinctions, renamed))
        shuffled = [rng.sample([labels[v] for v in knot], 3) for knot in knots]
        rng.shuffle(shuffled)
        assert canonical_code(knots) == canonical_code(shuffled)
    return len(cases)


def kind(data):
    counts = data["counts off the selvage"]
    if any(count < 6 for count in counts):
        return "a count under six"
    if any(count % 2 for count in counts):
        return "an odd count above six, none under six"
    return "even, six or more"


def exact_readings(rows):
    groups = defaultdict(Counter)
    minimum = {}
    differences = []
    shape_coverage = Counter()
    checked, pairs, shortcuts, faithful = 0, Counter(), Counter(), 0
    for row in rows:
        knots = normalize(row["T"])
        reading = Reading(knots)
        found = reading.shortcuts()
        expected = archived_pairs(row, reading)
        shape = profile(knots)
        shape_coverage["a count above six off the selvage"] += any(
            k > 6 for k in shape["counts off the selvage"])
        shape_coverage["two or more distinctions off the selvage"] += (
            len(shape["counts off the selvage"]) >= 2)
        shape_coverage["a selvage count at least six"] += any(
            k >= 6 for k in shape["counts on the selvage"])
        checked += 1
        for a, distances in reading.distances().items():
            pairs.update(d for b, d in distances.items() if a < b)
        shortcuts.update(d for d, _ in found.values())
        faithful_here = reading.faithful()
        faithful += faithful_here
        groups[kind(shape)]["with a shortcut" if found else "without a shortcut"] += 1
        if "states" in row:
            assert reading.states.bit_count() == row["states"]
        if "faithful" in row:
            assert faithful_here == row["faithful"]
        if found != expected:
            differences.append({
                "knots": knots, "states": reading.states.bit_count(),
                "counts off the selvage": shape["counts off the selvage"],
                "ties": reading.tied_pairs(),
                "different independently": [[a, b, *value] for (a, b), value in sorted(found.items())
                                            if expected.get((a, b)) != value],
                "different in archive": [[a, b, *value] for (a, b), value in sorted(expected.items())
                                         if found.get((a, b)) != value],
                "has a shortcut in both": bool(found and expected),
            })
        counts = shape["counts off the selvage"]
        if len(counts) == 1 and found:
            count = counts[0]
            min_so_far = minimum.get(count)
            if min_so_far is None or len(knots) < min_so_far:
                minimum[count] = len(knots)
    return {"patches": checked, "pairs by steps": dict(sorted(pairs.items())),
            "shortcuts by steps": dict(sorted(shortcuts.items())), "faithful": faithful,
            "shape coverage": dict(shape_coverage),
            "by kind": dict(groups), "first shortcut by single count": dict(sorted(minimum.items())),
            "differences from the archived pair readings": differences}


def read_pair_ties(rows):
    patches, states_checked = 0, 0
    ties, unsatisfiable = [], []
    for row in rows:
        knots = normalize(row["T"])
        reading = Reading(knots)
        patches += 1
        if "states" in row:
            states_checked += 1
            assert reading.states.bit_count() == row["states"]
        if not reading.states:
            unsatisfiable.append(knots)
        tied = reading.tied_pairs()
        if tied:
            distances = reading.distances()
            ties.append({"knots": knots, "states": reading.states.bit_count(),
                         "pairs": [{"distinctions": [a, b], "steps": distances[a][b],
                                    "values": ["00", "11"] if relation == "equal" else ["01", "10"]}
                                   for a, b, relation in tied],
                         "archive still reports other shortcuts": bool(row["shortcuts"])})
    return {"patches": patches, "compared counts of states": states_checked,
            "patches with no states": unsatisfiable, "patches with ties": ties}


def explicit_controls(archived_summary):
    # The closed six-distinction, ten-knot triangulation of the literature's
    # projective plane checks the need for a nonempty selvage in a patch.
    closed = normalize(tuple(map(int, s)) for s in
                       "012 013 024 035 045 125 134 145 234 235".split())
    data = profile(closed)
    assert data["counts off the selvage"] == [5] * 6
    assert data["Euler count"] == 1 and not is_patch(data)
    results = {"closed Euler-one control": {"knots": closed, "shape": data,
                                            "states": Reading(closed).states.bit_count()}}
    single = archived_summary["P4 smallest patch with one distinction off the selvage that reads short, by its count"]
    for count, row in single.items():
        knots = normalize(row["T"])
        reading = Reading(knots)
        witnesses = archived_pairs(row, reading)
        found = reading.shortcuts()
        assert witnesses and all(found.get(pair) == record for pair, record in witnesses.items())
        assert profile(knots)["counts off the selvage"] == [int(count)]
        results[count] = {"knots": knots, "states": reading.states.bit_count(),
                          "pair shortcuts (a, b, steps, bond size)":
                              [[a, b, *value] for (a, b), value in sorted(found.items())]}
    return results


def wheel_counts():
    """Recount the dihedral orbits of subsets given an additional knot."""
    result = {}
    for size in range(7, 12):
        def turn(mask):
            return (mask >> 1) | ((mask & 1) << (size - 1))

        remaining = set(range(1 << size))
        orbits = 0
        while remaining:
            mask = min(remaining)
            reverse = int(f"{mask:0{size}b}"[::-1], 2)
            for _ in range(size):
                remaining.discard(mask)
                remaining.discard(reverse)
                mask, reverse = turn(mask), turn(reverse)
            orbits += 1
        result[size] = orbits
    return result


def sample_rows(levels, archived, each, rng):
    for size, level in levels.items():
        if size == 1:
            continue
        for key in rng.sample(sorted(level), min(each, len(level))):
            yield archived[size][key]


def gate_vi_replay(archive, archived_even, archived_general):
    pool = [row for family in ("even", "general") for row in archive[family] if len(row["T"]) >= 8]
    overlap = set().union(*(archived_even[size].keys() & archived_general[size].keys()
                            for size in range(8, 12)))
    sample = Random(11).sample(pool, 300)
    keys = [canonical_code(normalize(row["T"])) for row in sample]
    faithful, compared, with_shortcut = 0, 0, 0
    for row in sample:
        reading = Reading(normalize(row["T"]))
        if not reading.faithful():
            continue
        faithful += 1
        findings = reading.shortcuts()
        for a, distances in reading.distances().items():
            for b, step in distances.items():
                if a < b and step in (3, 4):
                    compared += 1
                    with_shortcut += (a, b) in findings
        assert findings == archived_pairs(row, reading)
    return {"rows in pool": len(pool), "classes in pool": len(pool) - len(overlap),
            "classes in both source rosters": len(overlap), "sampled rows": len(sample),
            "sampled classes": len(set(keys)), "sampled classes in both rosters": len(overlap & set(keys)),
            "faithful sampled patches": faithful, "pairs sampled at three or four steps": compared,
            "of those pairs, short": with_shortcut}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--even", type=int, default=13)
    parser.add_argument("--general", type=int, default=11)
    parser.add_argument("--sample-per-size", type=int, default=24)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if not 2 <= args.general <= min(11, args.even) or not 2 <= args.even <= 13:
        parser.error("require 2 <= general <= 11, general <= even, and even <= 13")
    if args.sample_per_size < 1:
        parser.error("sample-per-size must be positive")
    if args.write and (args.even, args.general) != (13, 11):
        parser.error("write requires the full census")

    started = monotonic()
    even, even_proposals = census(args.even, even_only=True)
    general, general_proposals = census(args.general, even_only=False)
    with gzip.open(HERE.parent / "patches.json.gz", "rt") as stream:
        archive = json.load(stream)
    summary = json.loads((HERE.parent / "summary.json").read_text())
    archived_even, even_duplicates = roster(archive["even"], args.even)
    archived_general, general_duplicates = roster(archive["general"], args.general)
    comparisons = {"even": compare_rosters(even, archived_even),
                   "general": compare_rosters(general, archived_general)}
    for compared in comparisons.values():
        assert all(not (row["missing in archive"] or row["additional in archive"])
                   for row in compared.values())
    assert not (even_duplicates or general_duplicates)

    no_closings, high_counts, high_selvage, intersection = {}, 0, 0, {}
    targeted_even = []
    for size, level in even.items():
        data = [profile(pattern) for pattern in level.values()]
        assert all(even_patch(shape) for shape in data)
        no_closings[size] = sum(not shape["counts off the selvage"] for shape in data)
        high_selvage += sum(any(count >= 6 for count in shape["counts on the selvage"]) for shape in data)
        for key, shape in zip(level, data):
            counts = shape["counts off the selvage"]
            high = any(count > 6 for count in counts)
            high_counts += high
            if high or len(counts) >= 2:
                targeted_even.append(archived_even[size][key])
    for size, level in general.items():
        data = {key: profile(pattern) for key, pattern in level.items()}
        assert all(is_patch(shape) for shape in data.values())
        eligible = {key for key, shape in data.items() if even_patch(shape)}
        assert eligible == even[size].keys()
        intersection[size] = len(eligible)
    assert tuple(no_closings.values()) == NO_CLOSINGS_COUNTS[:args.even]

    seeded, seeded_duplicates = roster(archive["seeded"], 85)
    seeded_total = sum(map(len, seeded.values()))
    assert all(even_patch(profile(normalize(row["T"])))
               for level in seeded.values() for row in level.values())
    seeded_intersection = sum(len(level.keys() & even.get(size, {}).keys()) for size, level in seeded.items())
    pairs_even = read_pair_ties(row for level in archived_even.values() for row in level.values())
    pairs_general = read_pair_ties(row for level in archived_general.values() for row in level.values())
    assert not pairs_even["patches with ties"] and not pairs_even["patches with no states"]
    assert not pairs_general["patches with no states"]

    print(f"roster comparisons done in {monotonic() - started:.2f} s", file=sys.stderr, flush=True)

    rng = Random(SEED)
    even_readings = exact_readings(sample_rows(even, archived_even, args.sample_per_size, rng))
    assert not even_readings["differences from the archived pair readings"]
    targeted_readings = exact_readings(targeted_even)
    assert not targeted_readings["differences from the archived pair readings"]
    general_readings = exact_readings(sample_rows(general, archived_general, args.sample_per_size, rng))
    assert not general_readings["differences from the archived pair readings"]
    gate_vi = None
    if args.general == 11 and args.even == 13:
        gate_vi = gate_vi_replay(archive, archived_even, archived_general)
        assert [gate_vi[key] for key in ("faithful sampled patches", "pairs sampled at three or four steps",
                                        "of those pairs, short")] == summary[
            "gate (vi): faithful patches kept of 300 sampled; pairs compared; of them shortcuts"]
    print(f"exact readings done in {monotonic() - started:.2f} s", file=sys.stderr, flush=True)

    results = {
        "counting": "one per relabelling class per census; one per unordered pair per patch for readings",
        "even knots at most": args.even, "general knots at most": args.general,
        "rosters by knots": comparisons, "even proposals by knots": even_proposals,
        "general proposals by knots": general_proposals, "no closings by knots": no_closings,
        "even patches at least two knots": sum(map(len, even.values())) - 1,
        "even patches with an off-selvage count above six": high_counts,
        "even patches with a selvage count at least six": high_selvage,
        "general patches at least two knots": sum(map(len, general.values())) - 1,
        "general even intersection by knots": intersection,
        "archive duplicates": {"even": even_duplicates, "general": general_duplicates,
                               "seeded": seeded_duplicates},
        "archived seeded patch classes": seeded_total,
        "archived seeded size range": [min(seeded), max(seeded)],
        "archived seeded classes also in even census": seeded_intersection,
        "independent relabellings unchanged": check_relabellings(even, 300),
        "gate vi row sample and truth-table replay": gate_vi,
        "all archived even pair ties": pairs_even, "all archived general pair ties": pairs_general,
        "even exact reading sample": {"seed": SEED, "maximum cases per knot count": args.sample_per_size,
                                      **even_readings},
        "even exact readings with a count above six or multiple distinctions off the selvage": targeted_readings,
        "general exact reading sample": {"seed": SEED, "maximum cases per knot count": args.sample_per_size,
                                         **general_readings},
        "controls": explicit_controls(summary), "wheel configuration counts": wheel_counts(),
    }
    if args.write:
        (HERE / "census_counts.json").write_text(json.dumps(results, indent=2) + "\n")
    else:
        print(json.dumps(results, indent=2))
    print(f"total {monotonic() - started:.2f} s; peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB",
          file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
