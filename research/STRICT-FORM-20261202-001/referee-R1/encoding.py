"""Independent checks of the fixed two-layer clauses and the local cover list."""

import argparse
import hashlib
import itertools
import json
import os
import resource
import sys
from collections import Counter, deque
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
CROSSINGS = (
    (0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7),
    (2, 4, 7), (2, 4, 8), (2, 5, 8),
)
LOCAL = tuple(itertools.product(range(3), range(3, 6), range(6, 9)))
POOL = tuple(
    tuple(3 * block + member for block, member in zip(blocks, members))
    for blocks in CROSSINGS
    for members in itertools.product(range(3), repeat=3)
)
BY_LAW = {law: i for i, law in enumerate(POOL)}
NEIGHBORS = [
    {j for j, other in enumerate(POOL) if len(set(law) & set(other)) == 2}
    for law in POOL
]
GATE_LIBRARY = Path("experiments/KNOTS-ALONE-20261111-001A/KNOTS-ALONE-20261111-001A-E001_knots_alone_census")
GATE_DIGEST = "aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de"


def bits_mask(values):
    return sum(1 << value for value in values)


def majority(bits):
    return int(sum(bits) >= 2)


def bit(word, index):
    return (word >> index) & 1


def majority_word(word):
    return tuple(majority([bit(word, 3 * k + j) for j in range(3)]) for k in range(3))


def monochrome(word, law):
    return len({bit(word, j) for j in law}) == 1


def direct_clauses():
    """Enumerate raw states before asking which choices exclude each one."""
    raw_clauses = {}
    histogram = Counter()
    for word in range(512):
        histogram[majority_word(word)] += 1
        if majority_word(word) == (0, 0, 0):
            raw_clauses[word] = bits_mask(i for i, law in enumerate(LOCAL) if monochrome(word, law))
    compared = 0
    for word, mask in raw_clauses.items():
        ones = {i for i in range(9) if bit(word, i)}
        minority = tuple(next((j for j in range(3 * k, 3 * k + 3) if j in ones), None) for k in range(3))
        expected = bits_mask(
            i for i, law in enumerate(LOCAL)
            if law == minority or all(v != m for v, m in zip(law, minority))
        )
        assert mask == expected
        assert majority_word(511 ^ word) == (1, 1, 1)
        for i, law in enumerate(LOCAL):
            assert bool(mask & (1 << i)) == monochrome(511 ^ word, law)
            compared += 1
    masks = tuple(raw_clauses.values())
    assert len(set(POOL)) == 189 and len(set(masks)) == 64
    for cross, blocks in enumerate(CROSSINGS):
        for word, local_mask in raw_clauses.items():
            mapped = sum(bit(word, 3 * k + j) << (3 * block + j)
                         for k, block in enumerate(blocks) for j in range(3))
            for i, law in enumerate(POOL[27 * cross:27 * (cross + 1)]):
                assert monochrome(mapped, law) == bool(local_mask & (1 << i))
    clause_hist = Counter(mask.bit_count() for mask in masks)
    return masks, {
        "nine-distinction states": sum(histogram.values()),
        "counts by majority word": {"".join(map(str, k)): v for k, v in sorted(histogram.items())},
        "distinct clauses per crossing": len(set(masks)),
        "clause sizes": dict(sorted(clause_hist.items())),
        "clause memberships compared per crossing and again on complements": compared,
        "placed clause memberships compared over seven crossings": compared * len(CROSSINGS),
    }


def covers_archive(masks, rows, full):
    """Test every listed minimum. Block their supersets and ask whether a cover remains."""
    mask_by_law = [
        bits_mask(k for k, mask in enumerate(masks) if mask & (1 << law))
        for law in range(27)
    ]
    all_states = (1 << len(masks)) - 1
    seen = set()
    sizes = Counter()
    deletions = 0
    for row in rows:
        assert row == sorted(set(row)) and all(0 <= law < 27 for law in row)
        key = tuple(row)
        assert key not in seen
        seen.add(key)
        covered, singly = 0, 0
        for law in row:
            removes = mask_by_law[law]
            singly = (singly & ~removes) | (removes & ~covered)
            covered |= removes
        assert covered == all_states
        for law in row:
            assert singly & mask_by_law[law]
            deletions += 1
        sizes[len(row)] += 1
    clauses = [[law + 1 for law in range(27) if mask & (1 << law)] for mask in masks]
    blocked = [[-1 - law for law in row] for row in rows]
    with Solver(bootstrap_with=clauses + blocked) as residual:
        has_more = residual.solve()
    # Discarding just one least cover's blocker must admit that cover itself.
    with Solver(bootstrap_with=clauses + blocked[1:]) as leave_one:
        omitted = rows[0]
        fix_omitted = [i + 1 if i in omitted else -1 - i for i in range(27)]
        assert leave_one.solve(assumptions=fix_omitted)
    if full:
        assert not has_more
    return {
        "listed least covers verified": len(seen), "single deletions with a private state": deletions,
        "size histogram": dict(sorted(sizes.items())), "additional cover avoiding all listed subsets": has_more,
        "omitted first cover admitted in control": omitted,
    }


def parts(selected):
    rest = set(selected)
    found = []
    while rest:
        root = min(rest)
        part = {root}
        todo = [root]
        while todo:
            new = (NEIGHBORS[todo.pop()] & rest) - part
            part.update(new)
            todo.extend(new)
        rest.difference_update(part)
        found.append(sorted(part))
    return found


def radius(part):
    def from_law(start):
        distance = {start: 0}
        queue = deque([start])
        while queue:
            law = queue.popleft()
            for new in NEIGHBORS[law].intersection(part).difference(distance):
                distance[new] = distance[law] + 1
                queue.append(new)
        return max(distance.values())
    return min(from_law(law) for law in part)


def reach_codes(universe, depth):
    """Encode the one-way implications, with fixed labels for independent comparisons."""
    n = len(universe)
    selected = list(range(1, n + 1))
    roots = list(range(1 + n, 1 + 2 * n))
    marks = [[1 + 2 * n + k * n + i for i in range(n)] for k in range(depth + 1)]
    clauses = [roots]
    clauses.extend([[-a, -b] for a, b in itertools.combinations(roots, 2)])
    for i, law in enumerate(universe):
        neighbors = [j for j, other in enumerate(universe) if other in NEIGHBORS[law]]
        clauses.extend(([-roots[i], selected[i]], [-marks[0][i], roots[i]], [-selected[i], marks[-1][i]]))
        for k in range(1, depth + 1):
            step = [-marks[k][i], marks[k - 1][i]]
            clauses.extend((step + [selected[i]], step + [marks[k - 1][j] for j in neighbors]))
    return clauses


def reach_checks():
    universe = [0, 1, 4, 8, 17, 27, 30, 81]
    total = {}
    for depth in (0, 1, 2, 3):
        yes = 0
        with Solver(bootstrap_with=reach_codes(universe, depth)) as s:
            for word in range(1 << len(universe)):
                selected = [law for i, law in enumerate(universe) if bit(word, i)]
                p = parts(selected)
                expected = len(p) == 1 and radius(p[0]) <= depth
                observed = s.solve(assumptions=[(i + 1) * (1 if bit(word, i) else -1)
                                                for i in range(len(universe))])
                assert observed == expected
                yes += observed
        total[depth] = {"selections": 1 << len(universe), "accepted": yes}
    pair_counts = Counter()
    for p in {pair for law in POOL for pair in itertools.combinations(law, 2)}:
        pair_counts[(p[0] // 9, p[1] // 9)] += 1
    pairs = sum(pair_counts.values())
    return {
        "induced pool laws": universe, "existential reach versus shortest shared-pair counts": total,
        "available pairs by two upper groups": {str(p): n for p, n in pair_counts.items()},
        "available pairs": pairs, "shortest-chain step upper bound from two new pairs per law": (pairs - 3) // 2,
    }


def permutations():
    for block in range(9):
        for off in (0, 1):
            a, b = 3 * block + off, 3 * block + off + 1
            def swap(v):
                return b if v == a else a if v == b else v
            perm = tuple(BY_LAW[tuple(swap(v) for v in law)] for law in POOL)
            assert sorted(perm) == list(range(189)) and all(perm[perm[i]] == i for i in range(189))
            yield perm


SWAPS = tuple(permutations())


def obeys_leaders(selected):
    selectors = tuple(i in selected for i in range(189))
    return all(selectors >= tuple(selectors[i] for i in perm) for perm in SWAPS)


def lex_controls():
    # A free flag is forced by a genuinely equal prefix; the SAT reader quantifies all flags away.
    perm = (2, 4, 0, 3, 1, 5, 7, 6)
    n = len(perm)
    clauses = []
    previous = None
    for i, j in enumerate(perm):
        if j == i:
            continue
        guard = [] if previous is None else [-previous]
        new = n + 1 + i
        clauses.extend((guard + [i + 1, -1 - j], guard + [-1 - i, -1 - j, new],
                        guard + [i + 1, j + 1, new]))
        previous = new
    yes = 0
    with Solver(bootstrap_with=clauses) as s:
        for vals in itertools.product((0, 1), repeat=n):
            sat = s.solve(assumptions=[(1 + i) * (1 if v else -1) for i, v in enumerate(vals)])
            assert sat == (vals >= tuple(vals[j] for j in perm))
            yes += sat
    return {"pool-preserving exchanges": len(SWAPS), "test permutation": perm,
            "assignments tested": 1 << n, "accepted": yes}


class FixedStageReader:
    """Use the 81 four-distinction clauses for top 000, with no majority witnesses."""
    def __init__(self):
        self.selectors = tuple(range(100, 289))
        guarded = []
        for i, law in enumerate(POOL):
            guarded.append([-self.selectors[i]] + [v + 1 for v in law])
            guarded.append([-self.selectors[i]] + [-v - 1 for v in law])
        self.raw = Solver(bootstrap_with=guarded)
        forbid_majorities = []
        for group in range(3):
            blocks = [tuple(range(9 * group + 3 * k, 9 * group + 3 * k + 3)) for k in range(3)]
            for block1, block2 in itertools.combinations(blocks, 2):
                for p, q in itertools.product(itertools.combinations(block1, 2), itertools.combinations(block2, 2)):
                    forbid_majorities.append([-1 - v for v in p + q])
        assert len(forbid_majorities) == 81
        self.zero = Solver(bootstrap_with=guarded + forbid_majorities)

    def equal_after(self, stage, save=False):
        answer = self.zero.solve(assumptions=[self.selectors[i] for i in stage])
        if answer and save:
            positives = {v for v in self.zero.get_model() if v > 0}
            word = bits_mask(v for v in range(27) if v + 1 in positives)
            assert all(not monochrome(word, POOL[i]) for i in stage)
            assert all(majority(majority_word(word >> (9 * k))) == 0 for k in range(3))
            return format(word, "027b")[::-1]
        return answer

    def forced_extras(self, stage):
        # If a pair is absent, make its entire third group 0 and just those two members 0
        # in their groups. This realizes 000. All mixed words use constant groups.
        stage_laws = {POOL[i] for i in stage}
        held_pairs = {pair for law in stage_laws for pair in itertools.combinations(law, 2)}
        fixed = [self.selectors[i] for i in stage]
        candidates = (t for t in itertools.product(range(9), range(9, 18), range(18, 27))
                      if t not in stage_laws and all(p in held_pairs for p in itertools.combinations(t, 2)))
        return [t for t in candidates if not self.raw.solve(assumptions=fixed + [-v - 1 for v in t])]

    def close(self):
        self.raw.delete()
        self.zero.delete()


def stage_data(reader, stage, local_clauses):
    selected = set(stage)
    components = parts(stage)
    covered = [all(mask & bits_mask(i % 27 for i in selected if i // 27 == c) for mask in local_clauses)
               for c in range(7)]
    top_zero = reader.equal_after(selected)
    witnesses = {}
    for i in sorted(selected):
        witness = reader.equal_after(selected - {i}, save=True)
        if witness and not top_zero:
            word = int(witness[::-1], 2)
            assert monochrome(word, POOL[i])
            if all(covered):
                middle = bits_mask(b for b in range(9)
                                   if majority([bit(word, 3 * b + j) for j in range(3)]))
                assert [c for c, law in enumerate(CROSSINGS) if monochrome(middle, law)] == [i // 27]
            witnesses[i] = witness
    return {
        "laws": len(selected), "held distinctions": len({v for i in selected for v in POOL[i]}),
        "direct covers": covered, "full stage allows top 000": top_zero,
        "top 000 witnesses by deleted law, distinction 0 first": witnesses,
        "forced absent raw triples": reader.forced_extras(selected),
        "parts by shared pairs": components, "part radii": [radius(p) for p in components],
        "satisfies the 18 member exchange comparisons": obeys_leaders(selected),
    }


def witnessed_controls(reader):
    selected = {27 * cross + diagonal for cross in (0, 3, 6) for diagonal in (0, 13, 26)}
    same_witness = reader.equal_after(selected, save=True)
    assert same_witness and len({v for i in selected for v in POOL[i]}) == 27
    # A connected control satisfies even the 80-step bound and the generator comparisons.
    input_word = bits_mask(3 * block for block in range(9))
    connected = {i for i, law in enumerate(POOL) if not monochrome(input_word, law)}
    while not obeys_leaders(connected):
        vals = tuple(i in connected for i in range(189))
        perm = next(p for p in SWAPS if vals < tuple(vals[i] for i in p))
        connected = {perm[i] for i in connected}
    common_word = reader.equal_after(connected, save=True)
    connected_parts = parts(connected)
    assert common_word and len(connected_parts) == 1
    connected_radius = radius(connected_parts[0])
    assert connected_radius <= 80 and len({v for i in connected for v in POOL[i]}) == 27
    middle_hist = Counter()
    broken_alone = [[] for _ in CROSSINGS]
    for word in range(512):
        if majority_word(word) != (0, 0, 0):
            continue
        bad = [i for i, law in enumerate(CROSSINGS) if monochrome(word, law)]
        middle_hist[len(bad)] += 1
        if len(bad) == 1:
            broken_alone[bad[0]].append(format(word, "09b")[::-1])
    assert middle_hist[0] == 0
    equal_table = []
    for vals in itertools.product((0, 1), repeat=4):
        raw, dest = vals[:3], vals[3]
        six_hold = all((not (raw[i] and raw[j]) or dest)
                       and (raw[i] or raw[j] or not dest) for i, j in itertools.combinations(range(3), 2))
        assert bool(six_hold) == (dest == majority(raw))
        equal_table.append(bool(six_hold))
    return {
        "nine-law selection with top already free": sorted(selected),
        "same top 000 witness works for every deletion, distinction 0 first": same_witness,
        "connected witness-only control": {
            "selected laws": sorted(connected), "count": len(connected), "radius by shared pairs": connected_radius,
            "satisfies member comparisons": True,
            "common witness before and after every deletion, distinction 0 first": common_word,
        },
        "assignments checked for the six majority clauses": len(equal_table),
        "top 000 middle-word counts by number of broken crossings": dict(sorted(middle_hist.items())),
        "top 000 middle words breaking just each crossing, block 0 first": broken_alone,
    }


def registered(stage):
    root = HERE.parents[2]
    library = root / GATE_LIBRARY
    assert hashlib.sha256((library / "knots_alone.py").read_bytes()).hexdigest() == GATE_DIGEST
    sys.path.insert(0, str(library))
    from knots_alone import LAWS, read_law_sat
    laws = sorted(POOL[i] for i in stage)
    assert {v for law in laws for v in law} == set(range(27))
    return read_law_sat(27, laws, LAWS["NAE"])


def allowed_images(stage, first_order_only):
    """Enumerate distinct images satisfying all generator comparisons, pruning only fixed prefixes."""
    local_members = tuple(itertools.product(range(3), repeat=3))
    member_orders = tuple(itertools.permutations(range(3)))
    local_swaps = {}
    for place in range(3):
        for left in (0, 1):
            local_swaps[place, left] = []
            for loc in local_members:
                values = list(loc)
                v = loc[place]
                values[place] = (2 * left + 1 - v) if v in (left, left + 1) else v
                local_swaps[place, left].append(9 * values[0] + 3 * values[1] + values[2])
    transforms = []
    for c in range(7):
        members = [local_members[i % 27] for i in stage if i // 27 == c]
        table = {}
        for combo in itertools.product(range(6), repeat=3):
            new_ids = {sum(w * member_orders[p][v] for w, p, v in zip((9, 3, 1), combo, law))
                       for law in members}
            vals = tuple(i in new_ids for i in range(27))
            comparisons = []
            for (place, left), indices in local_swaps.items():
                image = tuple(vals[i] for i in indices)
                comparisons.append((2 * CROSSINGS[c][place] + left, (vals > image) - (vals < image)))
            table[combo] = new_ids, comparisons
        transforms.append(table)

    stages = set()
    def append_crossing(c, pinned, decided, held):
        if c == 7:
            image = tuple(sorted(held))
            assert obeys_leaders(set(image))
            stages.add(image)
            return
        blocks = CROSSINGS[c]
        fresh = [block for block in blocks if block not in pinned]
        for orders in itertools.product(range(6), repeat=len(fresh)):
            if c == 0 and first_order_only and orders[0] != 0:
                continue
            names = pinned | dict(zip(fresh, orders))
            ids, signs = transforms[c][tuple(names[b] for b in blocks)]
            open_signs = [(label, sign) for label, sign in signs if label not in decided]
            if any(sign < 0 for _, sign in open_signs):
                continue
            won = decided.union(label for label, sign in open_signs if sign > 0)
            append_crossing(c + 1, names, won, held.union(27 * c + i for i in ids))
    append_crossing(0, {}, set(), set())
    assert tuple(sorted(stage)) in stages
    return stages


def gate_cut_control(reader, masks, pilot):
    # Each index is 27 times its crossing number plus its local law number.
    refused = {
        0, 10, 14, 20, 25, 27, 31, 37, 39, 54, 65, 66, 70, 77, 81, 91,
        93, 97, 101, 106, 110, 111, 115, 119, 120, 124, 137, 142, 147, 155, 156, 160,
        162, 166, 176, 183, 187,
    }
    accepted = set(json.loads((OUT / "strict7_off_on.json").read_text())["stage"])
    refused_data = stage_data(reader, refused, masks)
    assert not refused_data["full stage allows top 000"] and all(refused_data["direct covers"])
    assert len(refused_data["top 000 witnesses by deleted law, distinction 0 first"]) == len(refused)
    assert obeys_leaders(refused) and obeys_leaders(accepted)
    reg_refused, reg_accepted = registered(refused), registered(accepted)
    assert not reg_refused["faithful"] and reg_accepted["faithful"]
    assert len(refused_data["forced absent raw triples"]) == reg_refused["extra_bonds3"]
    components = [set(p) for p in parts(refused)]
    assert len(components) > 1 and all(len({v for i in p for v in POOL[i]}) < 27 for p in components)
    cuts = [(p, set().union(*(NEIGHBORS[i] for i in p)) - p) for p in components]
    failed = [sorted(p) for p, neighbors in cuts if p <= accepted and not (neighbors & accepted)]
    assert [176] in failed and 176 in accepted
    # These are member permutations of one faithful strict stage, each meeting the static comparisons.
    permitted = allowed_images(accepted, first_order_only=pilot)
    casualties = [
        image for image in permitted
        if any(p.issubset(image) and neighbors.isdisjoint(image) for p, neighbors in cuts)
    ]
    extra_law = next(i for i in range(189) if i not in accepted)
    assert not reader.equal_after(accepted | {extra_law}) and not reader.equal_after(accepted)
    return {
        "control construction": "A finite search fixed a four-law cover under crossing (0,3,8) and kept law (7,16,26) isolated. The reader verifies the returned list directly.",
        "refused selectors": sorted(refused), "refused checks": refused_data,
        "registered gate on the refused stage": reg_refused, "registered gate on the stored 42": reg_accepted,
        "generated component cuts": len(cuts), "cuts violated by the stored 42, keyed by their component": failed,
        "isolated law": 176, "isolated law triple": POOL[176], "its pool neighbors": sorted(NEIGHBORS[176]),
        "all distinct member-permutation images of the stored 42 satisfying the static comparisons": len(permitted),
        "such images excluded by at least one of the refused stage's cuts": len(casualties),
        "such images surviving all cuts": len(permitted) - len(casualties),
        "spare-law control": {"added to the stored 42": extra_law, "top 000 after deleting it": False},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
        assert os.environ.get(key) == "1"
    timings = {}
    def timed(name, fn, *values):
        start = perf_counter()
        result = fn(*values)
        timings[name] = round(perf_counter() - start, 5)
        return result
    masks, clauses = timed("direct state table", direct_clauses)
    all_covers = json.loads((OUT / "direct_covers.json").read_text())
    cover_rows = all_covers[:64] if args.pilot else all_covers
    counts = timed("local covers and residual", covers_archive, masks, cover_rows, not args.pilot)
    reader = FixedStageReader()
    stages = {}
    records = {}
    for cx, gate in itertools.product(("off", "on"), repeat=2):
        name = f"strict7_{cx}_{gate}"
        row = json.loads((OUT / (name + ".json")).read_text())
        stage = tuple(row["stage"])
        records[name] = {k: row[k] for k in ("rounds", "faithfulness clauses", "seconds")}
        if stage not in stages:
            stages[stage] = timed(name, stage_data, reader, stage, masks)
        records[name]["verified stage with this many laws"] = len(stage)
    controls = timed("top witness controls", witnessed_controls, reader)
    gate_cut = timed("gate and connection cuts", gate_cut_control, reader, masks, args.pilot)
    reader.close()
    report = {
        "direct crossings": clauses, "one-crossing cover count": counts,
        "reach": timed("reach checks", reach_checks), "member exchanges": timed("lex checks", lex_controls),
        "witness and upper law controls": controls, "stored runs": records, "gate-option counterexample": gate_cut,
        "distinct saved stages": {len(stage): row for stage, row in stages.items()},
        "input digest": hashlib.sha256((OUT / "direct_covers.json").read_bytes()).hexdigest(),
        "timing seconds": timings, "peak process memory KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    if args.pilot:
        print(json.dumps({"cover count": counts, "timing seconds": timings, "peak KiB": report["peak process memory KiB"]}))
    else:
        (HERE / "encoding.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({"cover count": counts, "timing seconds": timings, "peak KiB": report["peak process memory KiB"]}))


if __name__ == "__main__":
    main()
