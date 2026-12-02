"""Check the two-layer seven-law control, its offered triples and its majority readings.

Run with --pilot for a prefix, or with --output <file> for the complete check.
The input is the definition of the stage. No study module or saved result is used.
"""

import argparse
import itertools
import json
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from pysat.solvers import Solver


SLOTS = tuple(itertools.product(range(3), repeat=3))
ZERO = (0, 0, 0)


def differences(a, b):
    return sum(x != y for x, y in zip(a, b))


PATTERN = tuple(t for t in SLOTS if differences(t, ZERO) <= 1)


def member(group, first, last):
    return 1 + 9 * group + 3 * first + last


def lift(first, last):
    return tuple(member(g, first[g], last[g]) for g in range(3))


WHOLE = frozenset(lift(w, v) for w in PATTERN for v in PATTERN)


def name(t):
    return " ".join(
        f"{'ABC'[(v - 1) // 9]}{(v - 1) % 9 // 3}{(v - 1) % 3}" for v in t
    )


def clauses(laws):
    return [clause for t in laws for clause in (list(t), [-v for v in t])]


def extra(laws, *, first_only=False, excluded=frozenset()):
    """Return unheld triples constrained by the laws, omitting any in excluded.

    Constant unequal group values give all mixed words across the three groups.
    For a triple using at most two groups, leave its repeated group free and
    give the other two groups opposite constants. This also supplies every
    pair and singleton word. Across three groups only 000 needs a solver
    query, since complementing supplies 111. If a pair is never held together,
    set those two distinctions and the whole remaining group to zero and all
    others to one. This realizes 000 and saves the query.
    """
    ab = set()
    by_a = defaultdict(set)
    by_b = defaultdict(set)
    for a, b, c in laws:
        ab.add((a, b))
        by_a[a].add(c)
        by_b[b].add(c)
    possible = sorted(
        t
        for a, b in ab
        for c in by_a[a] & by_b[b]
        if (t := (a, b, c)) not in laws and t not in excluded
    )
    forced = []
    if possible:
        with Solver(bootstrap_with=clauses(laws)) as solver:
            for t in possible:
                if not solver.solve(assumptions=[-v for v in t]):
                    forced.append(t)
                    if first_only:
                        break
    return forced


def words(laws, target):
    """Direct truth table on the few distinctions in a forcing certificate."""
    variables = sorted(set(target).union(*(set(t) for t in laws)))
    seen = Counter()
    for bits in itertools.product((0, 1), repeat=len(variables)):
        values = dict(zip(variables, bits))
        if all(len({values[v] for v in t}) == 2 for t in laws):
            seen[tuple(values[v] for v in target)] += 1
    return seen


def partitions(labels=()):
    if len(labels) == 6:
        yield labels
    else:
        for n in range(max(labels, default=-1) + 2):
            yield from partitions(labels + (n,))


def lemma():
    # Within each group the unprimed and primed names are 0/1, 2/3 and 4/5.
    premises = ((1, 2, 5), (0, 3, 5), (0, 2, 4), (1, 3, 4))
    target = (1, 3, 5)
    table = words(premises, target)
    completions = [(x, y, z) for x, y, z in itertools.product((0, 1), (2, 3), (4, 5))
                   if (x, y, z) not in premises]
    assert all(set(words(premises, t)) == set(table) for t in completions)
    omitted = [
        bool(words(premises[:i] + premises[i + 1:], target)[ZERO])
        for i in range(4)
    ]
    all_partitions = list(partitions())
    invalid = 0
    same_group = Counter()
    for labels in all_partitions:
        mapped = [tuple(labels[v] for v in t) for t in premises]
        result = tuple(labels[v] for v in target)
        p = words(mapped, result)
        invalid += bool(p[ZERO] or p[(1, 1, 1)])
        groups = [{labels[2 * g], labels[2 * g + 1]} for g in range(3)]
        if all(a.isdisjoint(b) for a, b in itertools.combinations(groups, 2)):
            same_group["identifications allowed by three groups"] += 1
            same_group["target already a premise"] += result in mapped
    assert not invalid and all(omitted) and len(table) == 6
    return {
        "assignments tested on six distinct names": 64,
        "assignments satisfying all four": sum(table.values()),
        "target words": sorted("".join(map(str, t)) for t in table),
        "other triples across the paired names with the same six words": len(completions),
        "each single deletion allows 000": all(omitted),
        "all partitions of the six names checked": len(all_partitions),
        "partitions invalidating the implication": invalid,
        **same_group,
    }


def bit(i):
    return 1 << i


def mask_of(indices):
    return sum(bit(i) for i in indices)


def subsets(items):
    for mask in range(1 << len(items)):
        yield mask_of(v for i, v in enumerate(items) if mask & bit(i))


class Cover:
    def __init__(self, w):
        self.w = w
        self.pool = tuple(lift(w, t) for t in SLOTS)
        self.cover = frozenset(lift(w, t) for t in PATTERN)
        self.rest = WHOLE - self.cover
        self.own = SLOTS.index(w)
        self.names = [SLOTS.index(t) for t in PATTERN]
        self.others = [i for i, t in enumerate(SLOTS) if t not in PATTERN]
        self.blocks = tuple(
            tuple(member(g, w[g], s) for s in range(3)) for g in range(3)
        )
        self.verdict = lru_cache(maxsize=None)(self._admitted)

    def stage(self, mask):
        return self.rest.union(t for i, t in enumerate(self.pool) if mask & bit(i))

    def _admitted(self, mask):
        return not extra(self.stage(mask), first_only=True)

    def bound(self, mask):
        # Three majority-zero conditions are equivalent to forbidding two ones
        # in every block. Complementation gives the majority-one case.
        conditions = [
            [-u, -v] for block in self.blocks for u, v in itertools.combinations(block, 2)
        ]
        with Solver(bootstrap_with=clauses(self.stage(mask)) + conditions) as s:
            return not s.solve()


def direct_core_search(base, trial, hole, other_premises):
    """Every choice of this many background premises, with arbitrary overlap."""
    counts = Counter()
    for choice in itertools.combinations(sorted(base), other_premises):
        core = frozenset((*choice, trial))
        forced = extra(core, excluded=base)
        counts["choices"] += 1
        counts["force an unheld triple"] += bool(forced)
        counts["force an unheld triple outside the hole"] += any(t not in hole for t in forced)
    return dict(counts)


def certificate(hub, offer):
    t = hub.pool[offer]
    changed = [g for g, slot in enumerate(SLOTS[offer]) if slot]
    i, j = changed[:2]
    k = next(g for g in range(3) if g not in (i, j))
    a, b, c = t[i], t[j], t[k]
    a0, b0, c0 = (member(g, 0, 0) for g in (i, j, k))
    nc = member(k, 1, 0)

    def law(u, v, w):
        return tuple(sorted((u, v, w)))

    target = law(a, b, nc)
    core = [t, law(a0, b0, c0), law(a, b0, nc), law(a0, b, nc)]
    if len(changed) == 3:
        nb = member(j, 1, 0)
        core.extend([law(a, nb, c0), law(a0, nb, c)])
    table = words(core, target)
    assert set(core[1:]) <= hub.stage(bit(hub.own))
    assert target not in WHOLE and target not in hub.pool
    assert len(table) == 6 and ZERO not in table and (1, 1, 1) not in table
    deletion = all(words(core[:r] + core[r + 1:], target)[ZERO] for r in range(len(core)))
    return {
        "offer": name(t),
        "places changed": len(changed),
        "premises": [name(l) for l in core],
        "outside triple forced": name(target),
        "states satisfying premises": sum(table.values()),
        "outside triple admits 000 using the first four premises": bool(words(core[:4], target)[ZERO]),
        "each listed premise needed for this certificate": deletion,
    }


def own_subsets(hole, pilot):
    saved = bit(hole.own)
    missing = [i for i in hole.names if i != hole.own]
    prefixes = [saved | m for m in subsets(missing)]
    if pilot:
        prefixes = [prefixes[0], prefixes[-1]]
    counts = Counter()
    admits = Counter()
    for m in prefixes:
        counts["named subsets admitted"] += hole.verdict(m)
        counts["named subsets binding the crossing"] += hole.bound(m)
        for t in missing:
            if not m & bit(t):
                counts["single named additions tested"] += 1
                counts["single named additions admitted"] += hole.verdict(m | bit(t))
        for t in hole.others:
            ok = hole.verdict(m | bit(t))
            counts["outside-pattern offers tested"] += 1
            counts["outside-pattern offers admitted"] += ok
            admits[t] += ok
    initial = hole.stage(saved)
    held = set().union(*initial)
    full = mask_of(hole.names)
    full_extras = [t for t in hole.others if hole.verdict(full | bit(t))]
    always = [t for t, n in admits.items() if n == len(prefixes)]
    assert all(held.intersection(t) for t in hole.pool)
    return {
        "outer slots": hole.w,
        "named subsets tested": len(prefixes),
        **counts,
        "admitted at every tested subset (last slots)": [SLOTS[t] for t in always],
        "admitted after the exact named refill (last slots)": [SLOTS[t] for t in full_extras],
        "all offers meet an initially held distinction": True,
    }


def class_terminals(hole):
    """Decide exact returns of every seven-law class member containing the kept law.

    A free final crossing stays free on every subset. An outsider eligible
    from the start and admitted on every subset prevents an exact finish on
    either schedule. The returned hub uses the converse certificate: all
    named subsets admitted and every other offer refused on every subset.
    """
    rows = []
    for center in SLOTS:
        correct = [i for i, t in enumerate(SLOTS) if differences(t, center) <= 1]
        if hole.own not in correct:
            continue
        full = mask_of(correct)
        row = {"center": center, "admitted": hole.verdict(full), "G possible": False, "B possible": False}
        rows.append(row)
        if not row["admitted"]:
            continue
        spare = [i for i in range(len(SLOTS)) if i not in correct]
        final_admissible = [i for i in spare if hole.verdict(full | bit(i))]
        row["crossing free at the end"] = not hole.bound(full)
        row["admitted further offers at end"] = len(final_admissible)
        assert row["crossing free at the end"]
        missing = [i for i in correct if i != hole.own]
        prefixes = [bit(hole.own) | m for m in subsets(missing)]
        unavoidable = next(
            (i for i in final_admissible if all(hole.verdict(m | bit(i)) for m in prefixes)),
            None,
        )
        if unavoidable is not None:
            row["an unavoidable additional offer (last slots)"] = SLOTS[unavoidable]
            continue
        assert all(hole.verdict(m) for m in prefixes)
        assert all(not hole.verdict(m | bit(i)) for m in prefixes for i in spare)
        row["G possible"] = row["B possible"] = True
    return rows


def majority_witness():
    # The first group is all zero, the other two are one just in last slot zero.
    pattern_state = ((0, 0, 0), (1, 0, 0), (1, 0, 0))
    states = {
        member(g, first, last): pattern_state[g][last]
        for g in range(3) for first, last in itertools.product(range(3), repeat=2)
    }
    assert all(len({states[v] for v in t}) == 2 for t in WHOLE)
    majorities = [
        sum(states[member(g, first, last)] for last in range(3)) >= 2
        for g in range(3) for first in range(3)
    ]
    assert not any(majorities)
    return {
        "values by group and last slot": pattern_state,
        "satisfied named raw laws at height two": len(WHOLE),
        "first-level zero majorities": len(majorities),
        "prescribed crossings admitting 000": len(PATTERN),
        "top words": 8,
        "construction": "At every positive height apply the base state to the last slot. Every raw law reads a base law. Every first majority is zero, as are all later majorities. Complementation gives 111. Constant unequal group values give the six mixed words.",
    }


def check(pilot):
    hub = Cover(ZERO)
    certs = [certificate(hub, i) for i in hub.others]
    initial = hub.stage(bit(hub.own))
    # Swapping groups and permuting the two nonzero last slots in each group
    # preserves both the initial stage and its hub. Thus all offers with the
    # same number of changed places are equivalent for the four-premise search.
    short_cores = []
    for t, size in (((1, 1, 0), 4), ((1, 1, 1), 4), ((1, 1, 1), 5)):
        i = SLOTS.index(t)
        trial = hub.pool[i]
        choices = frozenset(sorted(initial)[:12]) if pilot else initial
        result = direct_core_search(choices, trial, hub.pool, size - 1)
        short_cores.append({"offer": name(trial), "total premises including offer": size, **result})
    rows = []
    class_rows = []
    for w in PATTERN:
        cover = hub if w == ZERO else Cover(w)
        rows.append(own_subsets(cover, pilot))
        if not pilot or w == PATTERN[1]:
            class_rows.append({"outer slots": w, "final candidates": class_terminals(cover)})
    no_hub = [i for i in hub.others if hub.verdict(bit(i))]
    assert hub.verdict(0) and hub.verdict(bit(hub.own))
    omitted_words = []
    with Solver(bootstrap_with=clauses(initial)) as solver:
        for t in sorted(hub.cover - {hub.pool[hub.own]}):
            zeros = [-v for v in t]
            with Solver(bootstrap_with=clauses(WHOLE - {t})) as almost_full:
                omitted_words.append({
                    "law": name(t), "000 allowed at start": solver.solve(assumptions=zeros),
                    "000 allowed with all other 48 laws present": almost_full.solve(assumptions=zeros),
                })
    return {
        "stage": "N7 is the seven-law pattern containing 000 and its six one-place changes. Distinctions such as A01 name group A, first slot 0, last slot 1. A cover is indexed by its three first slots.",
        "gate": "Independent exact check for three disjoint groups and not-all-equal laws. Explicit group assignments cover singletons, pairs and mixed words. Remaining projections are checked by SAT.",
        "four-law lemma": lemma(), "candidate certificates at the retained hub": certs,
        "all short forcing certificates for representative offers": short_cores,
        "subsets with the own law kept": rows,
        "class used in the order check": "Independent renamings of the slots and permutations of the groups take the seven named triples to all seven triples differing in at most one slot from a chosen center. Exactly seven centers among the 27 give a class member containing the held own law.",
        "order check by exact seven-law class member, own law kept": class_rows,
        "missing named laws and the initial state": omitted_words,
        "hub cover without a kept law": {
            "hub admissible when offered first": True,
            "admitted nonpattern first offers (last slots)": [SLOTS[i] for i in no_hub],
        },
        "upper readings of the intact stage": majority_witness(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = time.perf_counter()
    result = check(args.pilot)
    elapsed = time.perf_counter() - start
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"pilot": args.pilot, "seconds": round(elapsed, 3),
                      "cover subsets checked": sum(row["named subsets tested"] for row in result["subsets with the own law kept"])}))
