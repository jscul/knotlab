"""Recover the past selected pairs from each unordered physical prefix."""

import argparse
import importlib.util
import json
import resource
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random
from time import monotonic


def prior_repeat():
    path = (Path(__file__).resolve().parents[2] / "WHOLE-CHOICE-20261211-001"
            / "repeat" / "check.py")
    spec = importlib.util.spec_from_file_location("closed_repeat_replay", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


PRIOR = prior_repeat()
BASE = PRIOR.BASE
ROLE = PRIOR.READER
COUNTS = (4, 8, 16, 32)


def claim_pairs(makers, pending):
    claims = {*map(frozenset, makers.values()), *map(frozenset, pending.values())}
    assert len(claims) == len(makers) + len(pending)
    oriented = [(h, x) for left, right in claims for h, x in ((left, right), (right, left))
                if h in makers and x in makers]
    return claims, oriented


def classify_ancestry(makers, oriented):
    """Test indirect dependence and exclude all shortcuts of length one or two."""
    masks = {n: 1 << index for index, n in enumerate(makers)}
    ancestors = {}
    for child, (u, v) in makers.items():
        assert u not in makers or u in ancestors
        assert v not in makers or v in ancestors
        ancestors[child] = masks.get(u, 0) | masks.get(v, 0) | ancestors.get(u, 0) | ancestors.get(v, 0)
    return {(h, x) for h, x in oriented if masks[h] & ancestors[x]
            and h not in makers[x] and all(h not in makers.get(parent, ()) for parent in makers[x])}


def classify_local(makers, oriented):
    """Test only the prescribed immediate making relations."""
    marked = {n for n, inputs in makers.items() if BASE.direct_dependency(inputs, makers)}
    unmarked = set(makers) - marked
    formed_with_completed = {n for n in unmarked if any(parent in makers for parent in makers[n])}
    return {(h, x) for h, x in oriented if h in unmarked and x in unmarked
            and h not in makers[x] and x not in makers[h]
            and makers[x] <= marked and makers[h] & formed_with_completed}


def locate_start(found, makers, thirds):
    """Find the unique accepted h with the two different starting input patterns."""
    candidates = set()
    for h, _ in found:
        left, right = makers[h]
        for both, once in ((left, right), (right, left)):
            if both in makers and makers[both] <= thirds and once in makers:
                starting = makers[once] & thirds
                if len(starting) == 1:
                    seed, = starting
                    candidates.add((h, once, seed))
    assert len(candidates) == 1, ("first returned H", candidates)
    return candidates.pop()


def missing_words(lists, a, closes):
    """Read only the supplied lists, using the exact primary projection."""
    output = []
    for names in lists:
        ai = names.index(a)
        missing = []
        for word in product("01", repeat=len(names)):
            letter = word[ai]
            true = {n for n, bit in zip(names, word, strict=True) if n != a and bit != letter}
            false = set(names) - true - {a}
            if closes(true) & false:
                missing.append("".join(word))
        assert len(missing) == 2 and all(x != y for x, y in zip(*missing, strict=True))
        output.append(tuple(missing))
    return output


def decide(rows, lists=None):
    """In hidden mode the only argument is the current physical record."""
    common, thirds, a, makers, pending = BASE.raw_makers(rows)
    claims, orientations = claim_pairs(makers, pending)
    from_ancestry = classify_ancestry(makers, orientations)
    from_local = classify_local(makers, orientations)
    # This closure follows only the relation already decoded from the unordered
    # names. No interpretation of its roles or recorded order is supplied.
    implications = [(*inputs, head) for head, inputs in makers.items()]
    close = PRIOR.BINDING.closure_service(implications)
    initial_roots = None
    if lists is not None:
        old_missing = missing_words(lists, a, close)
        listed_a, _, initial, previous = BASE.recover_requirements(
            lists, old_missing, common, thirds, a, makers,
        )
        assert listed_a == a
        initial_roots = previous | {initial}
    outcomes = {}
    evaluated = {}
    for test, found in (("ancestry", from_ancestry), ("local", from_local)):
        selected = {x for _, x in found}
        first_return = None
        if initial_roots is None:
            first_return = locate_start(found, makers, thirds)
            _, x1, seed = first_return
            roots = selected | {x1, seed}
        else:
            roots = selected | initial_roots
        key = frozenset(roots)
        if key not in evaluated:
            choices, survivors, available = PRIOR.evidence(a, roots, makers)
            assert len(survivors) <= 1, ("nonunique choice", survivors)
            offer = None
            if survivors:
                c, = survivors
                witnesses = {w for w, end in choices if c == end}
                assert len(witnesses) == 1, ("nonunique extra name", c, witnesses)
                h, _ = PRIOR.locate_h(next(iter(witnesses)), makers)
                offer = frozenset((h, c))
                assert offer not in claims, ("choice already claimed", offer, roots)
            evaluated[key] = offer, available, len(choices)
        offer, available, matches = evaluated[key]
        mode = "hidden" if initial_roots is None else "lists"
        outcomes[f"{test}_{mode}"] = {
            "pairs": found, "sources": roots, "offer": offer,
            "first_return": first_return, "available": available, "matches": matches,
        }
    return outcomes, makers, pending


def power_of_two(i):
    return i >= 2 and i & (i - 1) == 0


def score(rows, start):
    read = PRIOR.decode_roles(rows, start)
    decoded = read.assignments[0]
    accepted = {
        tuple(producer.inputs)
        for producer in (*decoded.producers.values(), *decoded.unfinished.values())
        if producer.action == "advance" and producer.target[0] == "H" and power_of_two(producer.target[1] - 1)
    }
    by_tag = {tag: name for name, tag in decoded.signals.items()}
    first = tuple(by_tag[tag] for tag in (("H", 2, 0), BASE.selected(1)[2], ("A", 1, 5)))
    sources = {first[1], first[2]} | {x for _, x in accepted}
    possible = {pair for pair in read.pairs
                if PRIOR.classify(PRIOR.standard_action(pair, read), read) == "doubling_H"}
    assert len(possible) <= 1
    return read, accepted, sources, first, (next(iter(possible)) if possible else None)


def transported(result, permutation):
    return {mode: {
        "pairs": {(permutation[h], permutation[x]) for h, x in info["pairs"]},
        "sources": {permutation[n] for n in info["sources"]},
        "offer": None if info["offer"] is None else frozenset(permutation[n] for n in info["offer"]),
        "first_return": None if info["first_return"] is None else tuple(permutation[n] for n in info["first_return"]),
        "available": info["available"], "matches": info["matches"],
    } for mode, info in result.items()}


def both_modes(rows, supplied):
    hidden, makers, pending = decide(rows)
    listed, listed_makers, listed_pending = decide(rows, supplied)
    assert makers == listed_makers and pending == listed_pending
    return {**hidden, **listed}, makers, pending


def compare(rows, alias_rows, lists, alias_lists, permutation, start):
    actual, makers, pending = both_modes(rows, lists)
    renamed, alias_makers, alias_pending = both_modes(alias_rows, alias_lists)
    assert renamed == transported(actual, permutation)
    for old, new in ((makers, alias_makers), (pending, alias_pending)):
        assert {permutation[name]: {permutation[parent] for parent in inputs}
                for name, inputs in old.items()} == new
    read, accepted, known, first, offer = score(rows, start)
    interpretation = read.assignments[0]
    assert makers == {head: set(item.inputs) for head, item in interpretation.producers.items()}
    assert pending == {d: set(item.inputs) for d, item in interpretation.unfinished.items()}
    assert all(info["pairs"] == accepted and info["sources"] == known and info["offer"] == offer
               and info["first_return"] == (first if mode.endswith("_hidden") else None)
               for mode, info in actual.items()), (actual, accepted, known, first, offer)
    common = actual["ancestry_hidden"]
    return read, common


def saved(read, results, label, index, count):
    ir = read.assignments[0]
    roots = sorted(results["sources"])
    h = next(name for name, block in ir.signals.items() if block == ("H", count, 0))
    x = next(name for name, block in ir.signals.items() if block == BASE.selected(count)[2])
    pair = frozenset((h, x))
    assert (results["offer"] == pair) == (label == "before")
    claimed = {(head, use) for head, use in results["pairs"]}
    assert ((h, x) in claimed) == (label != "before")
    target = ("H", count + 1, 0)
    assert any(p.target == target for p in ir.unfinished.values()) == (label == "pending")
    assert (target in ir.signals.values()) == (label == "finished")
    return {"T": count, "stage": label, "knots": index, "H_and_X": [h, x],
            "S": roots, "S_roles_for_scoring": [ir.signals[n] for n in roots],
            "selected_pairs": sorted(claimed), "offer": None if label != "before" else [h, x]}


def checkpoints(sequence, trace, counts):
    markers = {}
    for count in counts:
        first, finish = trace.birth[("H", count + 1, 0)].knots
        before, after = sequence.index(first), sequence.index(finish)
        assert after == before + 1
        markers.update({before: ("before", count), before + 1: ("pending", count),
                        after + 1: ("finished", count)})
    return markers


def plan_through_32(trace, delayed):
    sequence = PRIOR.plan(trace, 32, delayed)
    if not delayed:
        return sequence
    first_h = trace.birth[("H", 33, 0)].knots[0]
    e, j, x = BASE.selected(32)
    step = 5 + 2 * e
    advance = 9 if x[0] == "B" else 3
    old = set(sequence)
    earlier_targets = [(f"R{e}", 32 + i, j - i * step) for i in range(1, 33)]
    earlier_targets += [(x[0], 32 + i, j + i * advance) for i in range(1, 33)]
    moved = sorted((k for block in earlier_targets for k in trace.birth[block].knots), key=max)
    assert len(moved) == 128 and not set(moved) & old
    pos = sequence.index(first_h)
    return sequence[:pos] + moved + sequence[pos:]


def replay(start, delayed, pilot):
    trace = BASE.Trace(cyclic=start == 5).line(7)
    counts = (4,) if pilot else COUNTS
    last_replayed = 4 if pilot else 16
    ordinary = PRIOR.plan(trace, last_replayed, delayed)
    sequence = ordinary if pilot else plan_through_32(trace, delayed)
    assert sequence[:len(ordinary)] == ordinary
    markers = checkpoints(sequence, trace, counts)
    initial = trace.name(("H", 4, 0)) - 2
    lists = [PRIOR.earlier(trace, p) for p in (2, 4)]
    names = sorted(set().union(*sequence))
    rng = Random(20261211 + start + int(delayed))
    permutation = dict(zip(names, rng.sample(names, len(names)), strict=True))
    alias_lists = [tuple(permutation[n] for n in reversed(reading)) for reading in lists]
    tally = Counter()
    records = []
    for index in (*range(initial, len(ordinary) + 1), *(i for i in sorted(markers) if i > len(ordinary))):
        rows = sequence[:index]
        aliases = [tuple(permutation[n] for n in row[::-1]) for row in rows]
        rng.shuffle(aliases)
        try:
            read, result = compare(rows, aliases, lists, alias_lists, permutation, start)
        except AssertionError as failure:
            raise AssertionError((start, delayed, index, markers.get(index), failure.args)) from failure
        tally["prefixes"] += 1
        tally["offers" if result["offer"] else "silences"] += 1
        tally["ordered_pairs"] += result["available"] * (result["available"] - 1)
        tally["positive_binding_matches"] += result["matches"]
        if index < len(ordinary):
            assert frozenset(sequence[index][:2]) in read.pairs
        if index in markers:
            label, count = markers[index]
            record = saved(read, result, label, index, count)
            if label == "before":
                assert frozenset(sequence[index][:2]) in read.pairs
                if delayed:
                    e, j, x = BASE.selected(count)
                    step = 9 if x[0] == "B" else 3
                    ready = set(read.assignments[0].signals.values())
                    assert {(f"Q{e}", count, j), (f"R{e}", 2 * count, 0),
                            (x[0], count + 2, j + 2 * step)} <= ready
            if label == "pending":
                assert frozenset(sequence[index][:2]) in read.pairs
            records.append(record)
    assert len(records) == 3 * len(counts)
    return {"start": start, "order": "delayed" if delayed else "ordinary", "counts": dict(tally),
            "four_variants_per_representation": True, "saved_cases": records}


def main():
    settings = argparse.ArgumentParser(description=__doc__)
    settings.add_argument("--pilot", action="store_true")
    options = settings.parse_args()
    start = monotonic()
    histories = [replay(core, delayed, options.pilot)
                 for core in ((5,) if options.pilot else (5, 6)) for delayed in (False, True)]
    status = Path("/proc/self/status").read_text().splitlines()
    resident = next(int(line.split()[1]) for line in status if line.startswith("VmHWM:"))
    print(json.dumps({"histories": histories, "seconds": round(monotonic() - start, 3),
                      "address_space_cap_bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
                      "peak_resident_kib": resident}, indent=2))


if __name__ == "__main__":
    main()
