"""Count strict subsets of the named 49 laws under the nine fixed majority blocks.

Build the substitution and the reading directly. Dynamic SAT checks supply
minimal sets of optional laws broken by an equal crossing. A labelled subset
forbids that word exactly when it hits every such set. The final search reads
every one of the remaining subset masks, including disconnected choices.
"""

import argparse
import json
import resource
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
TEMPLATE = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7),
            (2, 4, 7), (2, 4, 8), (2, 5, 8))
LAWS = tuple(tuple(3 * upper + lower % 3 for upper, lower in zip(a, b))
             for a, b in product(TEMPLATE, repeat=2))
ALL_LAWS = tuple(range(len(LAWS)))
MIDDLE = tuple(range(28, 37))
TOP = (37, 38, 39)
CROSSINGS = tuple(tuple(MIDDLE[g] for g in t) for t in TEMPLATE)
SELECTORS = tuple(range(40, 40 + len(LAWS)))
WORDS = tuple(product((0, 1), repeat=3))
NEIGHBORS = tuple({i for i, other in enumerate(LAWS) if len(set(law) & set(other)) == 2}
                  for law in LAWS)


def make_reader():
    clauses = []
    inputs = tuple(range(1, 28)) + MIDDLE
    for i, output in enumerate((*MIDDLE, *TOP)):
        for a, b in combinations(inputs[3 * i:3 * i + 3], 2):
            clauses.extend(((output, -a, -b), (-output, a, b)))
    for selector, places in zip(SELECTORS, LAWS):
        values = [v + 1 for v in places]
        clauses.extend(([-selector, *values], [-selector, *[-v for v in values]]))
    return Solver(bootstrap_with=clauses)


def possible(reader, selected, target, word=(0, 0, 0)):
    fixed = [v if b else -v for v, b in zip(target, word)]
    return reader.solve(assumptions=[*fixed, *(SELECTORS[i] for i in selected)])


def raw_word(reader):
    positive = set(x for x in reader.get_model() if 1 <= x <= 27)
    return tuple(int(i in positive) for i in range(1, 28))


def readings(raw):
    middle = tuple(int(sum(raw[i:i + 3]) >= 2) for i in range(0, 27, 3))
    top = tuple(int(sum(middle[i:i + 3]) >= 2) for i in range(0, 9, 3))
    return (None, *raw, *middle, *top)


def broken(raw):
    return {i for i, (a, b, c) in enumerate(LAWS) if raw[a] == raw[b] == raw[c]}


def digits(values):
    return "".join(str(v) for v in values)


def full_deletions(reader):
    witnesses = []
    for ti, target in enumerate((*CROSSINGS, TOP)):
        for i in ALL_LAWS:
            remaining = [j for j in ALL_LAWS if j != i]
            if possible(reader, remaining, target):
                word = raw_word(reader)
                assert broken(word) == {i}
                state = readings(word)
                assert all(state[v] == 0 for v in target)
                witnesses.append({"law": i, "target": ti, "raw": digits(word)})
    return witnesses


def minimal_broken_sets(target, mandatory, optional):
    """Enumerate inclusion-minimal violations, using a counterexample at each pass."""
    blocking = []
    with make_reader() as reader:
        for i in mandatory:
            reader.add_clause([SELECTORS[i]])
        for v in target:
            reader.add_clause([-v])
        while reader.solve():
            initial = broken(raw_word(reader))
            assert initial and not initial.intersection(mandatory)
            keep = [SELECTORS[i] for i in optional if i not in initial]
            for i in sorted(initial):
                if reader.solve(assumptions=[*keep, SELECTORS[i]]):
                    keep.append(SELECTORS[i])
            assert reader.solve(assumptions=keep)
            state = raw_word(reader)
            failures = sorted(broken(state))
            assert failures and not set(failures).intersection(mandatory)
            assert all(readings(state)[x] == 0 for x in target)
            blocking.append({"broken": failures, "raw": digits(state)})
            # Every earlier clause is positive in selectors. Any raw state that
            # holds at least one law in each clause can turn them all on.
            reader.add_clause([SELECTORS[i] for i in failures])
    return sorted(blocking, key=lambda row: row["broken"])


def choices_for_each_law(n):
    """Bit m is set in entry j exactly when subset number m selects law j."""
    nbytes = (1 << n) // 8
    assert n >= 3
    masks = []
    for j in range(n):
        if j < 3:
            period = bytes([(0xAA, 0xCC, 0xF0)[j]])
        else:
            width = 1 << (j - 3)
            period = bytes(width) + bytes([255]) * width
        masks.append(int.from_bytes(period * (nbytes // len(period)), "little"))
    return masks


def subsets(mandatory, optional, obstructions):
    by_option = choices_for_each_law(len(optional))
    by_law = dict(zip(optional, by_option))
    allowed = (1 << (1 << len(optional))) - 1
    cumulative = []
    for target_rows in obstructions:
        for record in target_rows:
            hit = 0
            for i in record["broken"]:
                hit |= by_law[i]
            allowed &= hit
        cumulative.append(allowed.bit_count())
    # Upward closure holds. A survivor is nonminimal iff it has a surviving
    # single deletion. A mandatory deletion can never preserve all crossings.
    nonminimal = 0
    for j, chosen in enumerate(by_option):
        nonminimal |= chosen & allowed & (allowed << (1 << j))
    minimal = allowed & ~nonminimal
    choices = []
    while minimal:
        bit = minimal & -minimal
        index = bit.bit_length() - 1
        choices.append(tuple(sorted([*mandatory, *(i for j, i in enumerate(optional) if (index >> j) & 1)])))
        minimal ^= bit
    return cumulative, choices


def pair_connected(selected):
    remaining = set(selected)
    reached = {remaining.pop()}
    while reached:
        nxt = remaining & set().union(*(NEIGHBORS[i] for i in reached))
        reached = nxt
        remaining -= nxt
    return not remaining


def sharpness(reader, keep, include_crossing_deletions):
    crossing = [t for t in CROSSINGS if not possible(reader, keep, t)]
    top_words = [digits(w) for w in WORDS if possible(reader, keep, TOP, w)]
    needed_top = []
    needed_some = []
    for i in keep:
        remainder = [j for j in keep if j != i]
        if "000" not in top_words and possible(reader, remainder, TOP):
            needed_top.append(i)
        if include_crossing_deletions and any(possible(reader, remainder, t) for t in crossing):
            needed_some.append(i)
    return {
        "size": len(keep), "connected": pair_connected(keep),
        "bound_crossings": [list(TEMPLATE[CROSSINGS.index(t)]) for t in crossing],
        "top_words": top_words,
        "needed_at_top": needed_top,
        **({"needed_for_crossings": needed_some} if include_crossing_deletions else {}),
    }


def free_middle_control():
    # Interpret any retained crossing family on nine independent readings.
    # Equal top after removing a single crossing implies the same after
    # removing any larger family containing that deletion.
    result = Counter()
    binding_masks = []
    for selected in range(1 << len(TEMPLATE)):
        free_words = set()
        for w in product((0, 1), repeat=9):
            if any((selected >> i) & 1 and w[a] == w[b] == w[c]
                   for i, (a, b, c) in enumerate(TEMPLATE)):
                continue
            free_words.add(tuple(int(sum(w[i:i + 3]) >= 2) for i in range(0, 9, 3)))
        result[len(free_words)] += 1
        if (0, 0, 0) not in free_words:
            binding_masks.append(selected)
    return {"family_counts_by_top_word_count": dict(result),
            "binding_family_masks": binding_masks}


def read_json(path):
    return json.loads(path.read_text())


def archive_and_controls(reader):
    pair = RESEARCH / "PAIR-TOWER-20261202-001" / "referee-R1"
    earlier = read_json(pair / "spare_fixed.json")
    pair_connected_search = earlier["fixed-block search with all seven middle triples"]
    current = read_json(HERE.parent / "out/born_strict.json")
    initial = read_json(RESEARCH / "TWO-STACK-20261130-001/referee-R1/growth_subsets.json")
    positive = read_json(pair / "spare_witness.json")
    controls = {}
    for stage in ("top-necessary witness", "every law needed at some specified layer"):
        row = positive[stage]
        control = sharpness(reader, row["law indices in birth order"], True)
        controls[str(control["size"])] = control
    no_cuts = current["without connectivity cuts"]
    final_row = no_cuts["last candidate"]
    for rejection in final_row["rejections"]:
        state = tuple(map(int, rejection["word"]))
        assert sorted(broken(state)) == sorted(rejection["violated"])
        assert not broken(state).intersection(final_row["laws"])
        assert all(readings(state)[28 + i] == 0 for i in rejection["target"])
    full_middle = {}
    for t in combinations(MIDDLE, 3):
        seen = [digits(w) for w in WORDS if possible(reader, ALL_LAWS, t, w)]
        expected = 6 if t in CROSSINGS else 8
        assert len(seen) == expected
        if expected == 6:
            assert seen == ["001", "010", "011", "100", "101", "110"]
        full_middle[len(seen)] = full_middle.get(len(seen), 0) + 1
    raw_deletions = []
    for i, law in enumerate(LAWS):
        other = tuple(j for j in ALL_LAWS if j != i)
        assert possible(reader, other, [x + 1 for x in law])
        raw = raw_word(reader)
        assert broken(raw) == {i}
        raw_deletions.append({"law": i, "raw": digits(raw)})
    lean_home = RESEARCH / "LEAN-THIRD-20261202-001/out"
    lean = read_json(lean_home / "min_lean_layered_40_3_keep_0.json")
    checked = read_json(lean_home / "verify3_min_lean_layered_40_3_keep_0.json")
    assert lean["laws after"] == checked["laws"] == len(set(lean["kept"]))
    assert lean["laws needed at the top"] == checked["laws needed at the top"]
    return {
        "first_connected_search_archive_by_template": [
            {"template_position": i, "mandatory": len(row["initially_mandatory"]),
             "tested_candidates": row["tested"], "verdict": row["status"]}
            for i, row in enumerate(initial)],
        "second_connected_search_archive": {"candidates": len(pair_connected_search["candidates"]),
            "mandatory": len(pair_connected_search["mandatory laws"]), "verdict": pair_connected_search["status"]},
        "new_recorded_rerun_candidates_with_cuts": next(
            row["candidates"] for key, row in current.items() if key.startswith("with connectivity")),
        "new_recorded_rerun_candidates_without_cuts": no_cuts["candidates"],
        "new_last_candidate_raw_rejections_checked": len(final_row["rejections"]),
        "fixed_block_controls_checked": controls,
        "all_84_middle_triples_full_stage_by_word_count": full_middle,
        "all_crossing_families_on_free_readings": free_middle_control(),
        "raw_deletion_witnesses_for_all_49_laws": raw_deletions,
        "earlier_190_law_record_recount": {
            "laws": len(set(lean["kept"])), "needed_at_top": checked["laws needed at the top"],
            "bound_crossings_by_layer": checked["crossing triples bound, by layer"],
            "needed_for_no_kept_crossing_nor_the_top": lean["laws needed for no kept crossing nor the top"],
        },
    }


def run(pilot):
    start = perf_counter()
    with make_reader() as reader:
        witnesses = full_deletions(reader)
        mandatory = sorted({row["law"] for row in witnesses if row["target"] < len(CROSSINGS)})
        optional = sorted(set(ALL_LAWS) - set(mandatory))
        targets = [CROSSINGS[1]] if pilot else CROSSINGS
        obstructions = [minimal_broken_sets(t, mandatory, optional) for t in targets]
        cumulative, choices = subsets(mandatory, optional, obstructions)
        count_estimation = perf_counter() - start
        tested = choices[:1] if pilot else choices
        summaries = []
        for chosen in tested:
            summary = sharpness(reader, chosen, False)
            assert all(list(TEMPLATE[CROSSINGS.index(t)]) in summary["bound_crossings"] for t in targets)
            if not pilot:
                assert summary["top_words"] == ["001", "010", "011", "100", "101", "110"]
            isolated_additions = [i for i in ALL_LAWS if i not in chosen and NEIGHBORS[i].isdisjoint(chosen)]
            summaries.append({"laws": chosen, "needed_at_top": summary["needed_at_top"],
                              "connected": summary["connected"],
                              "held_distinctions": len({v for i in chosen for v in LAWS[i]}),
                              "available_additions_sharing_no_pair": isolated_additions})
        if not pilot:
            controls = archive_and_controls(reader)
            assert controls["all_crossing_families_on_free_readings"]["binding_family_masks"] == [127]
        else:
            controls = {}
    connected_all = (not pilot and all(row["connected"] and not row["available_additions_sharing_no_pair"]
                                       for row in summaries))
    return {
        "scope": "49 labelled laws on nine fixed majority blocks, without any connectivity restriction",
        "pilot": pilot, "all_labelled_subsets": 1 << len(LAWS),
        "mandatory": mandatory, "optional": optional, "single_deletion_certificates": witnesses,
        "labelled_subsets_after_mandatory": 1 << len(optional),
        "crossings_tested": [list(TEMPLATE[CROSSINGS.index(t)]) for t in targets],
        "minimal_violations_by_crossing": obstructions,
        "cumulative_candidate_counts": cumulative,
        "minimal_surviving_subsets_after_selected_crossings": len(choices),
        "minimal_subsets_individually_checked_for_top_necessity": summaries,
        "minimal_subsets_checked_connected": sum(s["connected"] for s in summaries),
        "all_survivors_connected_by_minimal_subset_and_one_law_test": (
            cumulative[-1] if connected_all else None),
        "minimal_subset_size_distribution": dict(Counter(len(s["laws"]) for s in summaries)),
        "minimal_subset_spare_law_count_distribution": dict(Counter(
            len(s["laws"]) - len(s["needed_at_top"]) for s in summaries)),
        "all_laws_needed_at_top_among_minimal_subsets_checked": sum(
            len(s["laws"]) == len(s["needed_at_top"]) for s in summaries),
        "top_necessity_counts_at_minimal_subsets_checked": dict(Counter(
            len(s["needed_at_top"]) for s in summaries)),
        "time_to_count_subsets_seconds": round(count_estimation, 4),
        "wall_seconds": round(perf_counter() - start, 4),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        **controls,
    }


def earlier_three_layer_stage(pilot):
    """Check the crossing and necessity readings on the earlier 190-law witness."""
    start = perf_counter()
    retained = read_json(RESEARCH / "LEAN-THIRD-20261202-001/out/min_lean_layered_40_3_keep_0.json")["kept"]
    chosen = tuple(sorted(retained))
    laws = tuple(tuple(27 * g + 9 * (a[g] % 3) + 3 * (b[g] % 3) + c[g] % 3 + 1 for g in range(3))
                 for a, b, c in product(TEMPLATE, repeat=3))
    # Raw distinctions are followed by their 27, 9 and 3 majority readings.
    layers = [tuple(range(1, 82)), tuple(range(82, 109)), tuple(range(109, 118)), (118, 119, 120)]
    selectors = {i: 121 + i for i in chosen}
    with Solver() as reader:
        for previous, following in zip(layers, layers[1:]):
            for i, out in enumerate(following):
                for a, b in combinations(previous[3 * i:3 * i + 3], 2):
                    reader.add_clause([-a, -b, out])
                    reader.add_clause([a, b, -out])
        for i in chosen:
            reader.add_clause([-selectors[i], *laws[i]])
            reader.add_clause([-selectors[i], *[-v for v in laws[i]]])
        def equal(enabled, target):
            return reader.solve(assumptions=[*enabled, *[-v for v in target]])

        all_on = [selectors[i] for i in chosen]
        first = [(i, tuple(layers[1][v] for v in t)) for i, t in enumerate(LAWS)]
        second = [(i, tuple(layers[2][v] for v in t)) for i, t in enumerate(TEMPLATE)]
        bound = [[(i, triple) for i, triple in targets if not equal(all_on, triple)] for targets in (first, second)]
        assert not equal(all_on, layers[3])
        top_needed, some_crossing, forced = [], [], []
        cases = chosen[:4] if pilot else chosen
        for i in cases:
            selected = [selectors[j] for j in chosen if j != i]
            if equal(selected, layers[3]):
                top_needed.append(i)
            if any(equal(selected, triple) for group in bound for _, triple in group):
                some_crossing.append(i)
            if not equal(selected, laws[i]):
                forced.append(i)
    first_ids = [i for i, _ in bound[0]]
    second_ids = [i for i, _ in bound[1]]
    with make_reader() as free_crossings:
        derived_second = [i for i, t in enumerate(CROSSINGS) if not possible(free_crossings, first_ids, t)]
    assert derived_second == second_ids == list(range(7))
    return {
        "pilot": pilot, "earlier_stage_size": len(chosen), "deletions_checked": len(cases),
        "bound_first_layer_ids_of_49": first_ids, "bound_second_layer_ids_of_7": second_ids,
        "bound_second_from_first_layer_alone": derived_second,
        "needed_at_top": top_needed, "needed_for_some_crossing": some_crossing,
        "needed_for_no_crossing": sorted(set(cases) - set(some_crossing)),
        "forced_by_other_raw_laws": forced,
        "wall_seconds": round(perf_counter() - start, 4),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--earlier-stage", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = earlier_three_layer_stage(args.pilot) if args.earlier_stage else run(args.pilot)
    if args.output:
        args.output.write_text(json.dumps(data, indent=2) + "\n")
    if args.earlier_stage:
        print(json.dumps({"pilot": args.pilot, "deletions": data["deletions_checked"],
                          "top_needed": len(data["needed_at_top"]),
                          "crossing_needed": len(data["needed_for_some_crossing"]),
                          "wall_seconds": data["wall_seconds"], "peak_rss_kib": data["peak_rss_kib"]}))
    else:
        print(json.dumps({k: data[k] for k in (
            "pilot", "cumulative_candidate_counts", "minimal_surviving_subsets_after_selected_crossings",
            "all_laws_needed_at_top_among_minimal_subsets_checked", "time_to_count_subsets_seconds",
            "wall_seconds", "peak_rss_kib")}))
