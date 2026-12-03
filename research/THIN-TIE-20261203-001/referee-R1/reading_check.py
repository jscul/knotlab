"""Check the unthinned stages, full-stage readings and the saved ends by identity.

Run with the repository interpreter and -B, first with --pilot, then without.
"""

import argparse
import itertools
import json
import resource
import time
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "out"
FIRST = {(i, i, (i + d) % 3) for i in range(3) for d in (0, 1)}
SEVEN = {tuple(map(int, word)) for word in "001 012 021 022 110 112 222".split()}


def beneath(parent, slots):
    return tuple(3 * x + digit for x, digit in zip(parent, slots))


def tied_layer():
    knots = set()
    for i in range(3):
        diagonal = (i, 3 + i, 6 + i)
        following = (i, 3 + i, 6 + (i + 1) % 3)
        joins = ((i - 1) % 3, 3 + i, 6 + i)
        knots.update(beneath(diagonal, word) for word in FIRST - {(0, 0, 0)})
        knots.update(beneath(following, word) for word in SEVEN)
        knots.update(beneath(joins, (0, j, k)) for j, k in itertools.product((1, 2), repeat=2))
    assert len(knots) == 48
    return knots


def rotation_classes(layer):
    def advance(k):
        return tuple(9 * (x // 9) + (x % 9 + 3) % 9 for x in k)

    classes = {tuple(sorted((k, advance(k), advance(advance(k))))) for k in layer}
    assert len(classes) == 16 and set(itertools.chain.from_iterable(classes)) == layer
    return sorted(classes)


def catalogue():
    """Which local words can a whole cover read, with nine Boolean members?"""
    result = {}
    for name, cover in (("first", FIRST), ("seven", SEVEN)):
        counts = {}
        for bits in itertools.product((0, 1), repeat=9):
            if any(bits[a] == bits[3 + b] == bits[6 + c] for a, b, c in cover):
                continue
            word = "".join(str(int(sum(bits[i:i + 3]) >= 2)) for i in (0, 3, 6))
            counts[word] = counts.get(word, 0) + 1
        assert set(counts) == {"001", "010", "011", "100", "101", "110"}
        result[name] = counts
    return result


def majority_table(children, reading):
    for values in itertools.product((0, 1), repeat=3):
        wrong = [(-lit if value else lit) for lit, value in zip(children, values)]
        yield wrong + [reading if sum(values) >= 2 else -reading]


def stage_read(layer, special, read_layer, saved_ends):
    stage = sorted(beneath(t, s) for t in layer for s in (SEVEN if t in special else FIRST))
    assert len(stage) == len(set(stage)) == 288 + len(special)
    # Members 1..81, layer-2 readings 82..108, selectors thereafter.
    selectors = list(range(109, 109 + len(stage)))
    clauses = []
    for block in range(27):
        clauses.extend(majority_table(range(3 * block + 1, 3 * block + 4), 82 + block))
    for selector, knot in zip(selectors, stage):
        members = [x + 1 for x in knot]
        clauses.extend([[-selector] + members, [-selector] + [-x for x in members]])

    with Solver(bootstrap_with=clauses) as solver:
        # Complement gives the all-one word when the all-zero word occurs.
        forced = []
        for i, knot in enumerate(stage):
            skip_one = selectors.copy()
            skip_one[i] *= -1
            if not solver.solve(assumptions=skip_one + [-x - 1 for x in knot]):
                forced.append(knot)
        parent_checks = []
        for filename, saved in saved_ends:
            missing = {tuple(d["dropped"]) for d in saved["drops"]}
            enabled = [s if k not in missing else -s for s, k in zip(selectors, stage)]
            own_stays_bound = []
            for i, knot in enumerate(stage):
                if knot in missing:
                    continue
                enabled[i] *= -1
                parent_zero = [-82 - x // 3 for x in knot]
                if not solver.solve(assumptions=enabled + parent_zero):
                    own_stays_bound.append(knot)
                enabled[i] *= -1
            parent_checks.append({"saved_file": filename, "tested": len(stage) - len(missing),
                                  "parent_still_bound_count": len(own_stays_bound),
                                  "first_example": next(iter(own_stays_bound), None)})
        for selector in selectors:
            solver.add_clause([selector])

        # Each group-constant unequal word witnesses that word on every
        # one-per-group triple. Others with two members of a group are free:
        # keep the other two groups constant and opposite. A missing pair in
        # a one-per-group triple witnesses 000 by setting its members and
        # the entire third group to zero, and every other member to one.
        pairs = {p for knot in stage for p in itertools.combinations(knot, 2)}
        held = set(stage)
        candidates = (t for t in itertools.product(range(27), range(27, 54), range(54, 81))
                      if t not in held and all(p in pairs for p in itertools.combinations(t, 2)))
        implied = []
        candidate_count = 0
        for t in candidates:
            candidate_count += 1
            if not solver.solve(assumptions=[-x - 1 for x in t]):
                implied.append(t)
        row = {"special": special, "stage_size": len(stage), "forced_held_knots_at_start": forced,
               "parent_crossing_after_an_end_knot_is_removed": parent_checks,
               "gate_at_start": not implied, "unheld_triples_requiring_SAT": candidate_count,
               "unheld_implied_triples": implied}
        if read_layer:
            bound = {t for t in itertools.product(range(9), range(9, 18), range(18, 27))
                     if not solver.solve(assumptions=[-82 - x for x in t])}
            words = []
            for values in itertools.product((0, 1), repeat=3):
                lits = [(82 + x) * (1 if v else -1) for x, v in zip(special[0], values)]
                if solver.solve(assumptions=lits):
                    words.append("".join(map(str, values)))
            row.update({"layer_2_triples_tested": 729, "bound_layer_2_triples": len(bound),
                        "missing": sorted(layer - bound), "extra": sorted(bound - layer), "words": words})
    return row


def compare_ends():
    def read(order):
        rows = json.loads((RAW / f"thin_one_{order}.json").read_text())["rows"]
        return {tuple(row["special"][0]): row for row in rows}

    by_name, seeded = read("name"), read("1")
    assert by_name.keys() == seeded.keys()
    comparison = []
    for k in sorted(by_name):
        a, b = by_name[k], seeded[k]
        a_drops, b_drops = ([tuple(step["dropped"]) for step in row["drops"]] for row in (a, b))
        comparison.append({
            "special": k, "spare_name_seed": [r["knots after"] - r["knots needed"] for r in (a, b)],
            "same_sequence": a_drops == b_drops, "same_end": set(a_drops) == set(b_drops),
            "dropped_only_by_name": sorted(set(a_drops) - set(b_drops)),
            "dropped_only_by_seed": sorted(set(b_drops) - set(a_drops)),
        })
    return comparison


def previous_joining_samples(pilot):
    previous = HERE.parents[1] / "TIED-COPIES-20261203-001" / "out"
    files = sorted(previous.glob("near3_*.json"))
    assert len(files) == 2
    counts = []
    for path in files:
        rows = json.loads(path.read_text())["rows"]
        # The saved groups are work groups. Rebuild shared-pair pieces for
        # every retained new-knot sample that is both strict and gate-passing.
        eligible = [(i, row) for i, row in enumerate(rows)
                    if row["strict"] and row["faithful"] and row["new joining kept"]]
        profiles = []
        for i, row in eligible[:1] if pilot else eligible:
            knots = [tuple(sorted(k)) for k in row["knots list"]]
            by_pair = {}
            for knot in knots:
                for p in itertools.combinations(knot, 2):
                    by_pair.setdefault(p, []).append(knot)
            unseen = set(knots)
            sizes = []
            while unseen:
                pending = [unseen.pop()]
                size = 0
                while pending:
                    knot = pending.pop()
                    size += 1
                    for p in itertools.combinations(knot, 2):
                        for other in by_pair[p]:
                            if other in unseen:
                                unseen.remove(other)
                                pending.append(other)
                sizes.append(size)
            profiles.append({"row_zero_based": i, "work_groups": len(row["groups"]),
                             "shared_pair_piece_sizes": sorted(sizes)})
        counts.append({"file": path.name, "saved_samples": len(rows), "qualified": len(eligible),
                       "piece_profiles": profiles})
    a = range(27)
    old = {(x, y, z) for x, y, z in itertools.product(a, repeat=3) if x // 9 != y // 9}
    proposed = {(x, y, z) for x, y, z in itertools.product(a, repeat=3) if x % 3 != y % 3}
    return {"samples": counts,
            "candidate_pools": {"previous": len(old), "proposed": len(proposed),
                                "shared": len(old & proposed), "previous_only": len(old - proposed),
                                "proposed_only": len(proposed - old)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    resource.setrlimit(resource.RLIMIT_AS, (1536 * 1024**2,) * 2)
    layer = tied_layer()
    classes = rotation_classes(layer)
    output = {"local_majority_word_counts": catalogue(), "starts": []}
    observed = {tuple(r["special"]): r for r in json.loads((RAW / "extra.json").read_text())}
    saved = {}
    for f in sorted(RAW.glob("thin_*.json")):
        for row in json.loads(f.read_text())["rows"]:
            key = tuple(sorted(map(tuple, row["special"])))
            saved.setdefault(key, []).append((f.name, row))
    timers = []
    for orbit in classes[:1] if pilot else classes:
        for special in ([orbit[0]], list(orbit)):
            before = time.perf_counter()
            single = len(special) == 1
            ends = saved[tuple(sorted(special))]
            assert len(ends) == (2 if single else 1)
            row = stage_read(layer, special, read_layer=single, saved_ends=ends)
            if single:
                raw = observed[special[0]]
                assert not row["missing"] and row["bound_layer_2_triples"] == raw["bound layer-2 triples"]
                assert row["extra"] == raw["extra"] and len(row["words"]) == raw["words on the special crossing"]
            output["starts"].append(row)
            timers.append(round(time.perf_counter() - before, 4))
    if pilot:
        begin = time.perf_counter()
        previous_joining_samples(True)
        print(json.dumps({"seconds_single_and_whole": timers, "estimated_seconds_for_16_of_each": 16 * sum(timers),
                          "seconds_previous_samples_one_qualifying_row": time.perf_counter() - begin}))
        return
    assert set(observed) == {orbit[0] for orbit in classes}
    output["end_comparison"] = compare_ends()
    output["previous_joining_sample_check"] = previous_joining_samples(False)
    output["seconds_per_start_alternating_single_and_whole"] = timers
    (HERE / "reading_counts.json").write_text(json.dumps(output, indent=2) + "\n")
    print(f"Matched {len(observed)} full-stage readings. Checked {len(output['starts'])} starts.")


if __name__ == "__main__":
    main()
