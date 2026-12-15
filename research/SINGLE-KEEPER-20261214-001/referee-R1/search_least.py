"""Enumerate closed withholdings for one fixed loss and replay their outcomes."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
PREDECESSOR = HERE.parents[1] / "UNAIDED-CONTROL-20261214-001" / "referee-R1"
sys.path.insert(0, str(PREDECESSOR))
import replay_tapes as rt
from law import IllegalMove


SEED, LOSS_BIRTH, CLOSURE = 81, 1300, 148
NINE = (333, 395, 461, 462, 508, 718, 926, 977, 1019)


def save(path, data):
    serialized = json.dumps(data, indent=1) + "\n"
    try:
        out = path.open("x")
    except FileExistsError:
        # A rerun verifies the scientific result and keeps the original timing record.
        measurements = {"seconds", "tests_seconds", "total_seconds", "peak_rss_kib",
                        "replay_seconds", "full_estimated_replay_seconds_at_this_rate"}
        saved = json.loads(path.read_bytes())
        rerun = json.loads(serialized)
        assert {k: v for k, v in saved.items() if k not in measurements} == {
            k: v for k, v in rerun.items() if k not in measurements}, path
    else:
        with out:
            out.write(serialized)


def prepare():
    tic = perf_counter()
    tape, by_birth, _, before, after, inside, _, candidates = rt.regrow("first", SEED, LOSS_BIRTH)
    archive, path, source_hash = rt.read_record("first", SEED, LOSS_BIRTH)
    rebuilt = [(t, list(pair)) for t, pairs in by_birth.items() for pair in pairs]
    assert rebuilt == [(row["t"], row["pair"]) for row in archive]
    pairs = by_birth[LOSS_BIRTH]
    assert all(rt.meets(before, pair) and not rt.meets(after, pair) for pair in pairs)
    assert all(set(pair) <= after.keys() for pair in pairs)
    assert CLOSURE in candidates and len(inside[CLOSURE]) == 26
    data = {"seed": SEED, "loss_birth": LOSS_BIRTH, "closure": CLOSURE,
            "inputs": [row[:2] for row in tape[1:]], "inside": inside[CLOSURE],
            "losses": pairs, "archive_prefix_rows_checked": len(archive),
            "archive": path.name, "archive_sha256": source_hash,
            "independent_sources": {p.name: sha256(p.read_bytes()).hexdigest()
                                    for p in (Path(rt.__file__), rt.ORDER_SOURCE, rt.INCIDENCE_SOURCE)},
            "seconds": perf_counter() - tic}
    save(HERE / "search_tape.json", data)
    print(data["inside"], data["losses"], data["archive_prefix_rows_checked"], data["seconds"])


def physical_inputs(data):
    """Validate membership and reconstruct every immediate dependency from the physical names."""
    issued_by = dict.fromkeys(rt.SEED, 0)
    parents = {}
    inside = []
    names_inside = set()
    tape = [rt.SEED]
    for birth, inputs in enumerate(data["inputs"], 1):
        x, y = inputs
        fresh = rt.fresh(birth)
        parents[birth] = {issued_by.pop(x), issued_by.pop(y)}
        if birth == CLOSURE or x in names_inside and y in names_inside:
            names_inside.update(fresh)
            if birth != CLOSURE:
                inside.append(birth)
        names_inside.difference_update(inputs)
        issued_by.update(dict.fromkeys(fresh, birth))
        tape.append((x, y, *fresh))
    assert inside == data["inside"]
    inside_set = set(inside)
    assert all(not inside_set.intersection(parents[t]) for t in parents if t not in inside_set)
    # The second assertion rules out *any* extra user outside the 26 births.
    for t in inside:
        assert CLOSURE in parents[t] or parents[t] & inside_set
    return tape, inside, {t: parents[t] & inside_set for t in inside}


def closed_sets(inside, parents, max_size):
    """Visit each closed subset once, in chronological order. An omitted parent forces omission."""
    found = []

    def visit(index, omitted):
        if len(omitted) > max_size:
            return
        if index == len(inside):
            found.append(tuple(sorted(omitted)))
            return
        t = inside[index]
        if omitted.isdisjoint(parents[t]):
            visit(index + 1, omitted)
        visit(index + 1, omitted | {t})

    visit(0, set())
    return found


def generators(omitted, parents):
    return tuple(t for t in omitted if parents[t].isdisjoint(omitted))


def histogram(sets, parents):
    return {str(size): dict(sorted(Counter(len(generators(s, parents)) for s in sets
                                          if len(s) == size).items()))
            for size in sorted(set(map(len, sets)))}


def final_reading(tape, omitted, pairs):
    removed = set(omitted)
    menu = rt.read_menus([row for t, row in enumerate(tape) if t not in removed])
    return tuple(rt.meets(menu, p) for p in pairs)


def legal_replay(tape, omitted, pairs):
    state = rt.State.seed()
    before = None
    for t, row in enumerate(tape[1:], 1):
        if t == LOSS_BIRTH:
            before = [state.can_meet(*p) for p in pairs]
        if t in omitted:
            continue
        try:
            state.step(*row[:2], row[2:])
        except IllegalMove:
            return {"illegal_at": t}
    return {"before": before, "after": [state.can_meet(*p) for p in pairs]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--pilot", type=int)
    parser.add_argument("--max-size", default=9, type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.prepare:
        prepare()
        return
    start = perf_counter()
    source = HERE / "search_tape.json"
    raw = source.read_bytes()
    data = json.loads(raw)
    pairs = data["losses"]
    tape, inside, parents = physical_inputs(data)
    all_closed = closed_sets(inside, parents, len(inside))
    eligible = sorted((s for s in all_closed if len(s) <= args.max_size), key=lambda s: (len(s), s))
    hist = histogram(all_closed, parents)
    print("Closed candidates:", len(all_closed), "eligible:", len(eligible), "histogram:", hist, flush=True)
    selected = eligible
    if args.pilot:
        # Equal spacing across the size-ordered roster avoids timing only the shortest sets.
        selected = [eligible[i * len(eligible) // args.pilot] for i in range(args.pilot)]
        selected = list(dict.fromkeys([(), NINE, *selected]))
    tic = perf_counter()
    by_size = defaultdict(Counter)
    working = []
    illegal = []
    for skipped in selected:
        outcome = final_reading(tape, skipped, pairs)
        if any(outcome):
            replay = legal_replay(tape, skipped, pairs)
            if "illegal_at" in replay:
                illegal.append({"omitted": skipped, **replay})
            else:
                assert outcome == tuple(replay["after"]), (skipped, outcome, replay)
                working.append({"omitted": skipped, "generators": generators(skipped, parents),
                                "literal_incidence_after": outcome, "replay": replay})
        by_size[len(skipped)][str(outcome)] += 1
    result = {"pilot": args.pilot, "max_size": args.max_size, "losses": pairs,
              "closed_sets_by_size_and_generators": hist, "all_closed_sets": len(all_closed),
              "inside": inside, "immediate_inside_parents": {t: sorted(p) for t, p in parents.items()},
              "extra_users_outside_inside": 0, "eligible": len(eligible),
              "sets_tested": len(selected), "incidence_by_size": dict(sorted(by_size.items())),
              "any_restoration_but_illegal": illegal, "legal_restorations": working,
              "search_tape_sha256": sha256(raw).hexdigest(),
              "tests_seconds": perf_counter() - tic, "total_seconds": perf_counter() - start,
              "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}
    print({k: result[k] for k in ("sets_tested", "tests_seconds", "total_seconds", "peak_rss_kib")},
          "positive:", len(working), "illegal positive:", len(illegal), flush=True)
    if args.output:
        save(args.output, result)


if __name__ == "__main__":
    main()
