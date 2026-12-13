"""One root omission, prepared descendants, and actual further highs at every leaf."""

import argparse
import importlib.util
import json
import sys
from itertools import combinations, count
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("nine_birth_control", HERE.parent / "cube_check/check.py")
CUBE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CUBE)
R, BASE = CUBE.R, CUBE.BASE


def catalogue(q, height):
    numbering = count(1)
    internal, leaf_cells, leaf_names = {}, {}, {}

    def prepare(source, path):
        shape = CUBE.block(source, next(numbering))
        assert {x for b in shape.preparation[:3] for x in b.pair} == set(source)
        known = set(source)
        for birth in shape.preparation:
            assert set(birth.pair) <= known
            known.difference_update(birth.pair)
            assert known.isdisjoint(birth.output)
            known.update(birth.output)
        assert set(shape.high.pair + shape.low.pair) <= known
        if len(path) == height:
            leaf_cells[path] = shape
            leaf_names[path] = source
            return
        internal[path] = shape
        prepare(shape.next_source, path+"D")
        prepare(shape.other_six, path+"C")

    prepare(q, "")
    assert len(leaf_names) == 2**height and len(internal) == 2**height - 1
    assert len(set().union(*map(set, leaf_names.values()))) == 6*len(leaf_names)
    return internal, leaf_cells, leaf_names


def preparations(nodes, chronology, low_path):
    def decision(path):
        return nodes[path].low if path == low_path else nodes[path].high

    if chronology == "early":
        # Insertion order is pre-order. The root alone waits in this schedule.
        for path, shape in nodes.items():
            yield from shape.preparation
            if path:
                yield decision(path)
    else:
        # Prepare each generation before the next, with C before D.
        ordered = sorted(nodes, key=lambda p: (len(p), p))
        for path in ordered:
            yield from nodes[path].preparation
        for path in reversed(ordered[1:]):
            yield decision(path)


def supports(state, leaves):
    d, missing = R.missing_diagram(state)
    return {path: [p for p in (0, 1) if d.both(missing, d.parity(g, p))] for path, g in leaves.items()}


def observed_pairs(state, leaves, reading, low_path, literal):
    observations = []
    for a, b in combinations(leaves, 2):
        open_pair = reading != "paid" or (low_path is not None and a.startswith(low_path) and b.startswith(low_path))
        result = BASE.watch(state, (leaves[a], leaves[b]), literal_all=literal)
        assert result["offers"] == 36*open_pair, (a, b, reading, result)
        observations.append({"leaves": [a, b], **result})
    parity = supports(state, leaves)
    for path, actual in parity.items():
        flexible = reading != "paid" or (low_path is not None and path.startswith(low_path))
        assert actual == ([0, 1] if flexible else [0]), (path, reading, actual)
    return {"group_pairs": observations, "leaf_parities": parity, "offers": sum(x["offers"] for x in observations)}


def follow_both(kept, omitted, leaves, cells, low_path):
    reports = []
    for path, names in leaves.items():
        s = cells[path]
        flexible = low_path is not None and path.startswith(low_path)
        assert BASE.parity_support(kept, names) == ([0, 1] if flexible else [0])
        assert BASE.parity_support(omitted, names) == [0, 1]
        kept, a = CUBE.write_all(kept, s.preparation)
        omitted, b = CUBE.write_all(omitted, s.preparation)
        before = [CUBE.watch(state, s, 36) for state in (kept, omitted)]
        kept, k = R.write(kept, s.high)
        omitted, o = R.write(omitted, s.high)
        assert a == b and k == o
        after = [CUBE.watch(kept, s, 36 if flexible else 0), CUBE.watch(omitted, s, 36)]
        reports.append({"leaf": path, "spent_old_six": names, "watched_new_sixes": [s.other_six, s.next_source],
                        "preparation_rows": [t.row for t in s.preparation], "actual_high": s.high.row,
                        "counts_before_X_omitted": [r["offers"] for r in before],
                        "counts_after_X_omitted": [r["offers"] for r in after]})
    return kept, omitted, reports


def replay(seed, q, height, chronology, low_path=None):
    nodes, cells, leaves = catalogue(q, height)
    root = nodes[""]
    before, _ = CUBE.write_all(seed, preparations(nodes, chronology, low_path))
    assert len(before.roster)-len(seed.roster) == 9*len(nodes)-1
    assert set(root.high.pair) <= before.live
    assert all(set(g) <= before.live for g in leaves.values())
    assert root.high.row not in before.roster
    all_pairs = height == 1  # The larger tests use the proven within-six exchange.
    incoming = observed_pairs(before, leaves, "before", low_path, literal=all_pairs)
    paid, _ = R.write(before, root.high)
    after = observed_pairs(paid, leaves, "paid", low_path, literal=all_pairs)
    omitted = observed_pairs(before, leaves, "omitted", low_path, literal=all_pairs)
    assert incoming == omitted

    kept, held, readings = follow_both(paid, before, leaves, cells, low_path)
    assert tuple(r for r in kept.roster if r != root.high.row) == held.roster
    assert sum(r == root.high.row for r in kept.roster) == 1
    assert all(set(root.high.output).isdisjoint(r) for r in held.roster)
    assert all(set(root.high.output).isdisjoint(r) for r in kept.roster if r != root.high.row)
    assert set(root.high.pair) <= held.live and set(root.high.output) <= kept.live
    assert len(kept.roster)-len(seed.roster) == 9*(2**(height+1)-1)

    controls = {}
    if height == 1:
        # Both readings were restored on one matched tape. Paying them together
        # would need two odd leaf sources at the same setting.
        a, b = cells.values()
        p = R.step("watch first branch", (a.other_six[0], a.next_source[0]), 9000)
        q1 = R.step("watch second branch", (b.other_six[0], b.next_source[0]), 9100)
        controls["two_restored_proposals_on_one_tape"] = CUBE.both_orders(held, p, q1, False)
        controls["using_root_receipt_X_and_omitted"] = [
            CUBE.pair_control(kept, root.high.output[:2], "written"),
            CUBE.pair_control(held, root.high.output[:2], "unavailable")]

    result = {"height": height, "chronology": chronology, "low_instead_of_nonroot_high": low_path,
              "all_rows_through_root_slot": kept.roster[len(seed.roster):len(paid.roster)],
              "root_high": root.high.row, "leaves_before_root": incoming, "leaves_after_root": after,
              "leaves_with_root_omitted": omitted, "actual_leaf_highs_and_matched_counts": readings,
              "total_names_after_all_leaf_highs_X_and_omitted": [len(kept.live), len(held.live)],
              "only_root_row_removed": True, "controls": controls}
    return (before, paid, kept, held), result


def run(depth, pilot, single_height):
    q_start, q = CUBE.start()
    if pilot:
        return replay(q_start, q, 1, "early")[1]
    out = {}
    heights = (single_height,) if single_height else range(1, depth+1)
    for h in heights:
        primary, result = replay(q_start, q, h, "early")
        records = {"all_high": result}
        if h >= 2 and not single_height:
            alternate, delayed = replay(q_start, q, h, "delayed")
            assert all(sorted(a.roster) == sorted(b.roster) for a, b in zip(primary, alternate))
            assert all(R.exact_equality(a, b) for a, b in zip(primary, alternate))
            _, low = replay(q_start, q, h, "early", low_path="D")
            records.update(alternate_order=delayed, whole_relations_agree_at_matched_cuts=True, one_lower_low=low)
        out[h] = records
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--depth", type=int, choices=range(1, 5), default=3)
    parser.add_argument("--single-height", type=int, choices=range(1, 5), help="use only the early schedule at this height")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    print(json.dumps(run(args.depth, args.pilot, args.single_height), indent=2))
