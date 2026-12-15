"""Audit saved automatic-chain panels by rebuilding physical incidences.

No study engine is loaded. The saved pairing base and payment schedules
are inputs. Candidate classes, permissions and stopping opportunities are
recomputed independently, with all 64 histories in ascending bit-mask order.
"""

import argparse
import json
import sys
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
RESULTS = HERE.parent / "results"
EARLIER = RESEARCH / "THREE-INPUTS-20261214-001" / "referee-R1"
sys.path.insert(0, str(EARLIER))
from exact_replay import Position, histories
from sample_engine import read_menus


HISTORIES = 64
ALL = (1 << HISTORIES) - 1
LEVEL_ONE = ((7, 13), (19, 33), (25, 31))
RESERVED = set().union(*LEVEL_ONE, (14, 20, 32))
OR_MASKS = [sum(1 << h for h in range(HISTORIES) if (h >> (2*i)) & 3 != 3)
            for i in range(len(LEVEL_ONE))]
OR_LABELS = [tuple(mask >> h & 1 for mask in OR_MASKS) for h in range(HISTORIES)]
PANELS = (
    ("inside", False, 1, 9, 6), ("inside", False, 101, 121, 8),
    ("any", False, 1, 6, 6), ("any", False, 101, 121, 8),
    ("inside", True, 101, 121, 8),
)


def make_base(data):
    initial = Position()
    issued = [initial.pay(pair, "prelude") for pair in data["prelude"]]
    contributions = [issued[i] for i in data["contrib"]]
    private = set().union(*contributions)
    after_prelude = 9 + 6 * len(issued)
    private.update(range(after_prelude, after_prelude + 12 * len(contributions)))
    common_names = set().union(*data["tape"])
    states = {}
    for mask, state, moved in histories(initial, contributions, "B"):
        assert common_names.isdisjoint(moved)
        for pair in data["tape"]:
            state.pay(pair, ("base", mask))
        states[mask] = tuple(state.knots)
    assert sorted(states) == list(range(HISTORIES))
    return tuple(states[i] for i in range(HISTORIES)), private


@cache
def menu(tape):
    return read_menus(tape)


def permissions(menus, pair):
    x, y = pair
    return sum(1 << h for h, m in enumerate(menus) if m.get(x, 0) & (1 << y))


def availability(menus, pair):
    x, y = pair
    return sum(1 << h for h, m in enumerate(menus) if x in m and y in m)


def level_one_function(mask):
    table = {}
    return all(table.setdefault(label, mask >> h & 1) == (mask >> h & 1)
               for h, label in enumerate(OR_LABELS))


@cache
def small_functions(gates):
    """Find every minimum support through size two, including tied supports."""
    choices = {0: [((), (((), 0),))], ALL: [((), (((), 1),))]}
    for length in (1, 2):
        shorter = set(choices)
        for subset in combinations(range(len(gates)), length):
            classes = {key: ALL for key in product((0, 1), repeat=length)}
            for key in classes:
                for index, value in zip(subset, key):
                    classes[key] &= gates[index] if value else ALL ^ gates[index]
            observed = [(key, mask) for key, mask in classes.items() if mask]
            for table_values in product((0, 1), repeat=len(observed)):
                result = sum(mask for (_, mask), value in zip(observed, table_values) if value)
                if result not in shorter:
                    table = tuple((key, value) for (key, _), value in zip(observed, table_values))
                    choices.setdefault(result, []).append((subset, table))
    return choices


def pair_classes(menus, names):
    by_signature = {}
    for name in names:
        signature = tuple(m.get(name, 0) for m in menus)
        by_signature.setdefault(signature, []).append(name)
    return by_signature


def survey(menus, private, gates, always_unpaid):
    # The authors use the all-A roster and a representative of each class
    # defined by per-history membership. An independent menu-part mask is
    # equivalent to a part identifier for this equality test.
    names = sorted(set().union(*menus) - private)
    groups = pair_classes(menus, names)
    functions = small_functions(gates)
    current = len(gates) - 1
    candidates = {}
    counts = Counter()
    new_examples = {}
    for (left, xs), (right, ys) in combinations_with_replacement(groups.items(), 2):
        same = left == right
        if same and len(xs) < 2:
            continue
        mask = sum(1 << h for h, (x, y) in enumerate(zip(left, right)) if x and x == y)
        if mask in (0, ALL):
            continue
        support = functions.get(mask)
        if not support or len(support[0][0]) != 2:
            continue
        primary = current in support[0][0]
        tied_newest = not primary and any(current in k for k, _ in support)
        if not primary and not tied_newest:
            continue
        pair = (xs[0], xs[1] if same else ys[0])
        pair_count = len(xs) * (len(xs) - 1) // 2 if same else len(xs) * len(ys)
        if primary:
            counts["union_candidate_classes"] += 1
            counts["union_candidate_pairs"] += pair_count
            if left[0] and right[0]:
                counts["first_history_candidate_classes"] += 1
                counts["first_history_candidate_pairs"] += pair_count
                if all(left) and all(right):
                    counts["always_unpaid_candidate_classes"] += 1
                if not always_unpaid or (all(left) and all(right)):
                    candidates[pair] = (mask, support[0])
            elif "union_only_pair" not in new_examples:
                new_examples["union_only_pair"] = pair
        elif left[0] and right[0]:
            counts["first_history_tied_newest_classes_excluded"] += 1
            if all(left) and all(right):
                counts["always_unpaid_tied_newest_classes_excluded"] += 1
            if "excluded_tie_pair" not in new_examples:
                new_examples["excluded_tie_pair"] = pair
    counts["implemented_candidate_classes"] = len(candidates)
    counts["implemented_candidate_truth_vectors"] = len({value[0] for value in candidates.values()})
    return candidates, counts, new_examples


def cause_by_before(pair, before, after, just_issued, mask):
    if set(pair).intersection(just_issued):
        return {"kind": "just-issued name"}
    old = permissions(before, pair)
    shared_live = availability(before, pair) & availability(after, pair)
    change = old ^ mask
    return {"kind": "old pair, changed" if change else "old pair, unchanged",
            "before_truth_hex": f"{old:016x}", "changed_histories": change.bit_count(),
            "changed_with_both_unpaid": (change & shared_live).bit_count()}


def replay(saved, mode, always_unpaid, limit, base, private):
    recorded = saved["record"]
    tapes = base
    menus = tuple(map(menu, tapes))
    first = 9 + 6 * (len(base[0]) - 1)
    possible_sources = {33}
    seen = []
    stages = []
    for index, gate in enumerate(saved["gates"]):
        probe, rival = (tuple(gate[key]) for key in ("probe", "rival"))
        mask = permissions(menus, probe)
        assert set(rival).isdisjoint(RESERVED | private)
        assert permissions(menus, rival) == ALL, (mode, saved["seed"], index, rival)
        if mode == "inside":
            assert any(set(rival) <= set(range(source, source + 6)) for source in possible_sources)
        else:
            assert set(rival).isdisjoint(probe)
        stage = {"gate": probe, "rival": rival, "truth_hex": f"{mask:016x}", "legal_in": mask.bit_count(),
                 "rival_shares_probe_name": not set(rival).isdisjoint(probe)}
        if index < len(LEVEL_ONE):
            assert probe == LEVEL_ONE[index]
            assert mask == OR_MASKS[index], (mode, saved["seed"], index, mode, "OR")
        else:
            row = recorded[index - len(LEVEL_ONE)]
            candidates, counts, examples = survey(menus, private, tuple(seen), always_unpaid)
            assert row["level"] == index - 1
            assert row["candidates"] == len(candidates), (mode, saved["seed"], index, row, counts)
            chosen = next((value for pair, value in candidates.items() if set(pair) == set(probe)), None)
            # Representatives depend on the order of names. When the author
            # selected a different member of the same class, read its signature.
            if chosen is None:
                selected_signatures = {tuple(m.get(name, 0) for m in menus) for name in probe}
                for pair, value in candidates.items():
                    signatures = {tuple(m.get(name, 0) for m in menus) for name in pair}
                    if signatures == selected_signatures:
                        chosen = value
                        break
            assert chosen is not None, (mode, saved["seed"], index, probe)
            selected_mask, (support, table) = chosen
            assert tuple(row["gate"]) == probe and selected_mask == mask
            assert list(support) == row["reads_gates"]
            assert [[list(key), value] for key, value in table] == row["table"]
            assert row["legal_in"] == mask.bit_count()
            assert level_one_function(mask), (mode, saved["seed"], index, "extra information")
            if always_unpaid:
                assert availability(menus, probe) == ALL
            stage.update(candidate_counts=counts, examples=examples, reads_gates=support,
                         relative_to_previous_payment=cause_by_before(probe, before, menus, just_issued, mask))
        assert gate["issued"] == first + 6 * index
        just_issued = tuple(range(gate["issued"], gate["issued"] + 6))
        tapes = tuple(tape + ((probe if mask >> h & 1 else rival) + just_issued,) for h, tape in enumerate(tapes))
        possible_sources.add(gate["issued"])
        before = menus
        menus = tuple(map(menu, tapes))
        seen.append(mask)
        stages.append(stage)

    built = len(stages) - len(LEVEL_ONE)
    assert built == saved["levels_built"]
    candidates, counts, examples = survey(menus, private, tuple(seen), always_unpaid)
    if built < limit:
        assert len(recorded) == built + 1 and recorded[-1] == {"level": built+2, "candidates": 0}
        assert not candidates
    else:
        assert len(recorded) == built == limit
    end = {"stop": "survey empty" if built < limit else "cap",
           "candidate_counts": counts, "examples": examples}
    if candidates:
        end["sample_next_candidate_class"] = next(iter(candidates))
    return {"seed": saved["seed"], "levels_built": built, "always_unpaid": always_unpaid,
            "stages": stages, "end": end}


def totals(rows):
    bounds = Counter(row["levels_built"] for row in rows)
    change, end, omitted, supports = Counter(), Counter(), Counter(), Counter()
    overlapping = 0
    for row in rows:
        overlapping += sum(step["rival_shares_probe_name"] for step in row["stages"])
        for step in row["stages"][len(LEVEL_ONE):]:
            previous = step["relative_to_previous_payment"]
            change[previous["kind"]] += 1
            if previous.get("changed_with_both_unpaid"):
                change["old pair with at least one change while both unpaid"] += 1
            counts = step["candidate_counts"]
            omitted["union classes missing from paid surveys"] += counts["union_candidate_classes"] - counts["first_history_candidate_classes"]
            omitted["tied newest classes missing from paid surveys"] += counts["first_history_tied_newest_classes_excluded"]
            supports["earlier input from level one" if step["reads_gates"][0] < 3 else "both inputs above level one"] += 1
        stop = row["end"]
        counts = stop["candidate_counts"]
        end[stop["stop"]] += 1
        if counts["implemented_candidate_classes"]:
            end["cap with another candidate"] += 1
        if not counts["first_history_candidate_classes"] and counts["union_candidate_classes"]:
            end["empty first-history survey with union candidate"] += 1
        if not counts["first_history_candidate_classes"] and counts["first_history_tied_newest_classes_excluded"]:
            end["empty first-history survey with a tied newest candidate"] += 1
        if row["always_unpaid"] and not counts["implemented_candidate_classes"]:
            if counts["first_history_candidate_classes"]:
                end["empty always-unpaid survey with a first-history candidate"] += 1
            if counts["always_unpaid_tied_newest_classes_excluded"]:
                end["empty always-unpaid survey with a tied newest candidate"] += 1
    return {"levels_built": dict(sorted(bounds.items())), "end": end, "appearance": change,
            "omissions_across_paid_surveys": omitted, "support": supports,
            "rivals_sharing_a_name_with_probe": overlapping}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    base_file = RESULTS / "gadgets_base_3.json"
    base, private = make_base(json.loads(base_file.read_bytes()))
    sources = [Path(__file__), EARLIER / "exact_replay.py",
               RESEARCH / "SELF-ORGANIZE-20261214-001" / "referee-R1" / "sample_engine.py", base_file]
    panels = {}
    for mode, always_unpaid, from_seed, past_seed, limit in PANELS:
        path = RESULTS / f"auto_ref_{mode}_live{int(always_unpaid)}_{from_seed}_{past_seed}_{limit}.json"
        sources.append(path)
        saved = json.loads(path.read_bytes())
        assert [row["seed"] for row in saved] == list(range(from_seed, past_seed))
        rows = [replay(row, mode, always_unpaid, limit, base, private)
                for row in (saved[:1] if args.pilot else saved)]
        panels[path.name] = {"summary": totals(rows), "rows": rows}
        menu.cache_clear()
        small_functions.cache_clear()
    print(json.dumps({"history_mask": "bit j selects B at contribution j, indexing from zero",
                      "truth_hex": "bit h is the pair's legal value in history mask h",
                      "initial_OR_truth_hex": [f"{mask:016x}" for mask in OR_MASKS],
                      "pilot": args.pilot, "panels": panels,
                      "elapsed_seconds": round(perf_counter() - started, 3),
                      "sources_sha256": {str(path.relative_to(RESEARCH)): sha256(path.read_bytes()).hexdigest()
                                         for path in sources}}, indent=2))


if __name__ == "__main__":
    main()
