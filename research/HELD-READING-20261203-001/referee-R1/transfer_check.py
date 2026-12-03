"""Recheck one substitution, its full gate, and the signs of mixed held readings."""

import argparse
import json
import os
import resource
from collections import Counter
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from gate_core import Holdings, first_refusal, gadget, gate, nae_clauses, raw_deletion_witnesses


HERE = Path(__file__).resolve().parent


def neighbors(height, word):
    if height == 0:
        return (0,)
    head, last = divmod(word, 3)
    return tuple(3 * q + j for q in neighbors(height - 1, head)
                 for j in (last, (last + 1) % 3))


def tower(height):
    width = 3 ** height
    return tuple((p, width + p, 2 * width + q)
                 for p in range(width) for q in neighbors(height, p))


def word_maps(height):
    """All independent digit permutations and digit position permutations on A/B."""
    digits = tuple(product(range(3), repeat=height))
    index = {s: i for i, s in enumerate(digits)}
    for pos in permutations(range(height)):
        for actions in product(tuple(permutations(range(3))), repeat=height):
            yield tuple(index[tuple(actions[j][s[pos[j]]] for j in range(height))] for s in digits)


def one_key(width, knot):
    counts = Counter(v % width for v in knot)
    return tuple(sorted(counts.items()))


def one_orbits(height):
    width = 3 ** height
    transforms = list(word_maps(height))
    groups = {}
    assigned = {}
    for knot in combinations(range(2 * width), 3):
        key = one_key(width, knot)
        if key not in assigned:
            for f in transforms:
                image = tuple(sorted((f[w], n) for w, n in key))
                assigned[image] = knot
        groups.setdefault(assigned[key], []).append(knot)
    return groups


def two_orbits(height):
    """A/B within each word may be exchanged. Only agreement on shared words matters."""
    width = 3 ** height
    supports = tuple(combinations(range(width), 3))
    transforms = list(word_maps(height))
    assigned = {}
    orbits = Counter()
    for i, first in enumerate(supports):
        for second in supports[i:]:
            both = set(first) & set(second)
            for length in range(len(both) + 1):
                for delta in combinations(sorted(both), length):
                    if first == second and not delta:
                        continue
                    key = (first, second, delta)
                    if key not in assigned:
                        for f in transforms:
                            a, b, d = [tuple(sorted(f[w] for w in item)) for item in key]
                            a, b = sorted((a, b))
                            assigned[a, b, d] = key
                    # There are 2^|union| possible endpoint assignments. For coincident
                    # supports exchanging the two knots counts the same family twice.
                    count = 2 ** len(set(first) | set(second)) // (2 if first == second else 1)
                    orbits[assigned[key]] += count
    return { (a, tuple(sorted(w + width if w in delta else w for w in b))): count
             for (a, b, delta), count in orbits.items() }


class LowerTable:
    """Truth tables for pair and triple words over the two lower groups and the third.

    Fix the common value of equal A/B pairs to 0, then include the opposite of each
    requested word. Every C bit can be chosen independently except where forced to 1.
    """

    def __init__(self, height):
        self.width = n = 3 ** height
        self.laws = set(tower(height))
        states = 3 ** n
        self.full = (1 << states) - 1
        # The three pair values are 00, 10, 01 in base-three order within a word.
        may1 = []
        for choice in (1, 2):
            for w in range(n):
                run = 3 ** w
                period = (1 << run) - 1
                rep = ((1 << states) - 1) // ((1 << (3 * run)) - 1)
                may1.append((period << (choice * run)) * rep)
        self.values = [(self.full ^ b, b) for b in may1]
        for c in range(n):
            can_be_zero = self.full
            for w in range(n):
                if c in neighbors(height, w):
                    can_be_zero &= may1[w] | may1[n + w]
            self.values.append((can_be_zero, self.full))
        self.tests = []
        self.excludes = {}
        for t in combinations(range(3 * n), 3):
            masks = []
            for b, c in product(range(2), repeat=2):
                masks.append(self._word_mask(t, (0, b, c)) | self._word_mask(t, (1, 1-b, 1-c)))
            if t[-1] < 2 * n:
                self.excludes[t] = masks[0]
            self.tests.append((t, masks))

    def _word_mask(self, t, word):
        a, b, c = (self.values[v][bit] for v, bit in zip(t, word))
        return a & b & c

    def check(self, family, collect=False):
        placed = self.laws | set(family)
        allowed = self.full
        for t in family:
            allowed &= ~self.excludes[t]
        first = [None, None]
        all_missing = []
        for t, masks in self.tests:
            category = int(t[-1] >= 2 * self.width)
            if first[category] and not collect:
                continue
            for j, mask in enumerate(masks):
                if (j or t not in placed) and not (allowed & mask):
                    item = (t, (0, *divmod(j, 2)))
                    first[category] = first[category] or item
                    if collect:
                        all_missing.append(item)
        return first, all_missing


def both_stages(height, knots):
    """Lower height is given. Upper layer-one holders have the opposite sign."""
    old = tower(height)
    raw = tower(height + 1)
    width = 3 ** height
    held = Holdings(9 * width)
    for i in range(2 * width):
        held.hold(1, i)
    outside = tuple(tuple(sorted(held.outputs[1, pos] for pos in t)) for t in knots)
    return old + tuple(knots), raw + tuple(held.births) + outside


def projection(knots, vars_):
    """Direct SAT enumeration, admitting signed variable literals for comparing readings."""
    with Solver(bootstrap_with=nae_clauses(knots)) as s:
        return ["".join(map(str, w)) for w in product(range(2), repeat=len(vars_))
                if s.solve(assumptions=[v if b else -v for v, b in zip(vars_, w)])]


def top_law_deletions(height, stage, limit=None):
    """A raw law is needed at the chosen top if its removal permits an equal top."""
    law_count = len(tower(height))
    next_id = max(v for t in stage for v in t) + 2
    selectors = list(range(next_id, next_id + law_count))
    next_id += law_count
    clauses = []
    for i, t in enumerate(stage):
        condition = [-selectors[i]] if i < law_count else []
        clauses.extend([*condition, *c] for c in nae_clauses([t]))
    readings = list(range(1, 3 ** (height + 1) + 1))
    for _ in range(height):
        parents = []
        for j in range(0, len(readings), 3):
            out = next_id
            next_id += 1
            parents.append(out)
            for a, b in combinations(readings[j:j+3], 2):
                clauses.extend(([-a, -b, out], [a, b, -out]))
        readings = parents
    with Solver(bootstrap_with=clauses) as s:
        top = ["".join(map(str, w)) for w in product(range(2), repeat=3)
               if s.solve(assumptions=selectors + [v if bit else -v for v, bit in zip(readings, w)])]
        tested = law_count if limit is None else min(limit, law_count)
        spare = []
        for i in range(tested):
            assumptions = selectors[:i] + selectors[i+1:] + [-v for v in readings]
            if not s.solve(assumptions=assumptions):
                spare.append(stage[i])
    return dict(top_words=top, checked_laws=tested, needed_for_top=tested-len(spare), spare_for_top=spare)


def allheld(height, pilot=False):
    start = perf_counter()
    saved = None
    archived = None
    if height == 2:
        archived = json.loads((HERE.parent / "out/allheld_h3.json").read_text())
        saved = {tuple(t): (passed, pair) for t, passed, pair in archived["rows"]}
    lower, upper = both_stages(height, ())
    bare_lower, bare_upper = gate(lower), gate(upper)
    raw = tower(height + 1)
    refused, _ = first_refusal(raw, upper[len(raw):])
    results = []
    groups = one_orbits(height)
    errors = int(archived is not None and archived["all 18 held, through the gate"] != bare_upper.ok)
    tally = Counter()
    for index, (rep, members) in enumerate(groups.items()):
        if pilot and index >= 1:
            break
        before = perf_counter()
        lo, hi = both_stages(height, [rep])
        low, high = gate(lo), gate(hi)
        pair = len({w % (3 ** height) for w in rep}) < 3
        for t in members:
            if (saved is not None and saved.get(t) != (high.ok, pair)) or high.ok != low.ok:
                errors += 1
        tally[str((pair, high.ok))] += len(members)
        results.append(dict(representative=rep, triples=len(members), lower=low.ok, upper=high.ok,
                            lower_witness=low.witness, upper_witness=high.witness,
                            seconds=round(perf_counter()-before, 4)))
    if archived is not None and not pilot:
        assert len(saved) == len(archived["rows"]) == sum(len(m) for m in groups.values()) == 816
    return dict(lower_height=height, archived_rows=len(saved) if saved is not None else None,
                orbit_count=len(groups), base_pass=[bare_lower.ok, bare_upper.ok],
                upper_gadget_births=len(upper)-len(raw), first_refused_gadget_birth=refused,
                discrepancies=errors, tally=dict(tally), orbits=results, seconds=round(perf_counter()-start, 4))


def two_search(pilot=False):
    start = perf_counter()
    groups = two_orbits(2)
    table = LowerTable(2)
    tally = Counter()
    gate_counts = Counter()
    mismatches = []
    witnesses = {}
    for i, (family, size) in enumerate(groups.items()):
        if pilot and i >= 5:
            break
        (ab, extra), _ = table.check(family)
        lower, upper = both_stages(2, family)
        low, high = gate(lower), gate(upper)
        if low.ok != (ab is None and extra is None) or high.ok != low.ok:
            mismatches.append(dict(family=family, low=low.ok, high=high.ok, lower_table=[ab, extra]))
        verdict = str((bool(ab), bool(extra)))
        tally[verdict] += size
        gate_counts[str((low.ok, high.ok))] += size
        witnesses.setdefault(verdict, dict(family=family, ab=ab, extra=extra))
    return dict(orbit_count=len(groups), pairs_of_individually_passing_knots=sum(groups.values()),
                pairs_with_an_individually_irreversible_refusal=comb(816, 2)-sum(groups.values()),
                lower_missing_ab_and_c=tally, full_gate_lower_and_upper=gate_counts, discrepancies=mismatches,
                witnesses=witnesses, seconds=round(perf_counter()-start, 4))


def subsets_at_two():
    table = LowerTable(1)
    singles = [t for t in combinations(range(6), 3) if len({v % 3 for v in t}) == 3]
    sizes = Counter()
    projected_defects = Counter()
    for i in range(len(singles) + 1):
        for family in combinations(singles, i):
            (ab, other), defects = table.check(family, collect=True)
            sizes[str((i, not (ab or other)))] += 1
            if ab is not None:
                projected_defects["some missing A/B word"] += 1
            if any(t[-1] < 6 and word != (0, 0, 0) for t, word in defects):
                projected_defects["some missing mixed A/B word"] += 1
            if ab is None:
                # A missing A/B word already refuses both by the projection identity.
                lo, hi = both_stages(1, family)
                assert gate(lo).ok == gate(hi).ok == (other is None)
    return dict(total_families=2**20, families_without_a_matched_pair=2**len(singles),
                irreversibly_refused_by_one_matched_pair=2**20-2**len(singles),
                no_matched_pair_by_size_and_passing=sizes, projected_defects=projected_defects)


def mixed_stage(height):
    h = Holdings(3 ** (height + 1))
    for level in range(1, height + 1):
        for w in range(2 * 3 ** (height - level)):
            h.hold(level, w)
    variables = [h.outputs[height-1, i] for i in range(6)] + [h.outputs[height, i] for i in range(2)]
    return tower(height) + tuple(h.births), variables


def mixed():
    lo, low_vars = mixed_stage(1)
    hi, high_vars = mixed_stage(2)
    counts = Counter()
    positive = []
    for positions in combinations(range(8), 3):
        low_knot = tuple(sorted(low_vars[i] for i in positions))
        high_knot = tuple(sorted(high_vars[i] for i in positions))
        if low_knot in lo:
            assert high_knot in hi
            counts["already a gadget knot"] += 1
            continue
        a = gate(lo + (low_knot,))
        b = gate(hi + (high_knot,))
        counts[str((a.ok, b.ok))] += 1
        if a.ok and b.ok:
            positive.append(positions)
    # Report both signed readings for the first positive mixed knot. The mixed relation on
    # unsigned majority readings is observable directly by changing the signs of literals.
    sample = positive[0]
    vars_ = [high_vars[i] + 1 for i in sample]
    K = tuple(v-1 for v in vars_)
    sample_stage = hi + (K,)
    lower, plain = both_stages(1, [(0, 1, 2)])
    extra_knot = tuple(high_vars[i] for i in (0, 1, 2))
    extra = hi + (extra_knot,)
    defect = tuple(high_vars[i] for i in (0, 3, 7))
    return dict(labels=["A0", "A1", "A2", "B0", "B1", "B2", "top A", "top B"],
                both_bases_pass=[gate(lo).ok, gate(hi).ok], fresh_verdicts=counts, positive=positive,
                mixed_knot=sample, held_words=projection(sample_stage, vars_),
                unsigned_reading_words=projection(sample_stage, [-vars_[0], -vars_[1], vars_[2]]),
                three_A_holders=dict(lower_bare=gate(lower).ok, upper_without_top_holders=gate(plain).ok,
                                     upper_with_top_holders=gate(extra).ok, unlaid_triple=defect,
                                     unlaid_triple_words=projection(extra, [v+1 for v in defect])))


def missing_c():
    family = ((3, 8, 9), (3, 15, 16), (4, 9, 17), (7, 13, 15), (7, 13, 17))
    table = LowerTable(2)
    lo, hi = both_stages(2, family)
    low, high = gate(lo), gate(hi)
    reasons, all_missing = table.check(family, collect=True)
    old_names = (4, 16, 26)
    held_ab = (81 + 4, 81 + 16)
    fine_c = (78, 79, 80)
    reader = max(v for t in hi for v in t) + 1
    read_hi = hi + gadget(fine_c, reader)
    subset_tally = Counter()
    upper_subsets_passed = 0
    for size in range(len(family) + 1):
        for part in combinations(family, size):
            smaller, larger = both_stages(2, part)
            a, b = gate(smaller).ok, gate(larger).ok
            subset_tally[str((size, a, b))] += 1
            upper_subsets_passed += b
    return dict(lower_height=2, upper_height=3, knots=family,
                visible_lower_ab_gate_pass=reasons[0] is None, lower_full_gate_pass=low.ok,
                upper_full_gate_pass=high.ok, all_lower_defects=all_missing,
                lower_triple=old_names, lower_words=projection(lo, [v+1 for v in old_names]),
                upper_three_opposite_readings=projection(read_hi, [v+1 for v in (*held_ab, reader)]),
                upper_with_one_raw_c=[dict(members=(*held_ab, c),
                                           words=projection(hi, [v+1 for v in (*held_ab, c)]))
                                      for c in fine_c],
                subsets_by_size_lower_upper=subset_tally,
                insertions_in_any_order_upstairs=upper_subsets_passed == 2 ** len(family),
                raw_tower_laws_with_deletion_witness=[
                    len(raw_deletion_witnesses(stage, range(len(tower(height)))))
                    for height, stage in [(2, lo), (3, hi)]],
                old_tower_laws_at_the_top=[top_law_deletions(2, lo), top_law_deletions(3, hi)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["pilot", "allheld", "two", "height4", "mixed", "subsets", "witness", "record"])
    args = parser.parse_args()
    if args.mode == "pilot":
        result = dict(one=allheld(2, True), two=two_search(True), height4=allheld(3, True))
    elif args.mode == "allheld":
        result = allheld(2)
    elif args.mode == "height4":
        result = allheld(3)
    elif args.mode == "mixed":
        result = mixed()
    elif args.mode == "subsets":
        result = subsets_at_two()
    elif args.mode == "witness":
        result = missing_c()
    elif args.mode == "record":
        start = perf_counter()
        pilot = {"height_three_one_single_class_seconds": allheld(2, True)["seconds"],
                 "height_three_five_double_classes_seconds": two_search(True)["seconds"],
                 "height_four_one_single_class_seconds": allheld(3, True)["seconds"]}
        result = dict(pilot=pilot, height_three=allheld(2), height_four=allheld(3),
                      height_two_all_families=subsets_at_two(), height_three_two_knots=two_search(),
                      missing_c_counterexample=missing_c(), mixed_layers=mixed())
        result["runtime"] = dict(seconds=round(perf_counter()-start, 3),
                                 address_space_limit_bytes=resource.getrlimit(resource.RLIMIT_AS)[0],
                                 omp_num_threads=os.environ.get("OMP_NUM_THREADS"),
                                 openblas_num_threads=os.environ.get("OPENBLAS_NUM_THREADS"))
    else:
        result = two_search()
    result["max_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if args.mode == "record":
        with (HERE / "transfer_counts.json").open("w") as output:
            json.dump(result, output, indent=1)
            output.write("\n")
    else:
        print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
