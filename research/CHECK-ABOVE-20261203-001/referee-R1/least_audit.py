"""Independent finite check of the least layer on the six crossings of P6.

Run with the repository interpreter, one thread, and a 2 GiB address-space cap.
The argument to --order names the original SAT backend only for reproducing the
record's solver-ordered prefixes. The lower bound uses a separate enumeration.
"""

import argparse
import json
import os
import resource
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations, islice, product
from math import comb
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
PAIR = tuple(
    (a, b, c)
    for offset in (6, 9)
    for a, b, c in product(range(3), range(3, 6), range(offset, offset + 3))
)
LABEL = (0, 1, 2, 9, 10, 11, 18, 19, 20, 21, 22, 23)


def stored(name):
    return json.loads((STUDY / "out" / name).read_text())


def uniform(triple, values):
    a, b, c = triple
    return values[a] == values[b] == values[c]


def majority(values):
    return int(sum(values) >= 2)


def block_readings(values):
    return tuple(majority(values[i:i + 3]) for i in range(0, len(values), 3))


def word_bits(n):
    """Bit w in each integer gives one distinction in lexicographic word w."""
    words = 1 << n
    return [
        sum(1 << w for w in range(words) if w & (1 << (n - 1 - col)))
        for col in range(n)
    ]


class PairStates:
    def __init__(self):
        self.all = (1 << 4096) - 1
        bits = word_bits(12)
        self.breaks = []
        for row in PAIR:
            a, b, c = (bits[k] for k in row)
            self.breaks.append((a & b & c) | (self.all ^ (a | b | c)))
        self.allows = [self.all ^ broken for broken in self.breaks]
        self.cross_bad = [0, 0]
        for word, values in enumerate(product(range(2), repeat=12)):
            a, b, c, d = block_readings(values)
            if a == b == c:
                self.cross_bad[0] |= 1 << word
            if a == b == d:
                self.cross_bad[1] |= 1 << word
        self.fails = self.cross_bad[0] | self.cross_bad[1]

    def allowed(self, selected):
        alive = self.all
        for index in selected:
            alive &= self.allows[index]
        return alive

    def unheld_implied(self, alive, selected):
        held = set(selected)
        return [
            i for i, broken in enumerate(self.breaks)
            if i not in held and not (alive & broken)
        ]

    def gate(self, alive, selected):
        # Group constants realise all six nonconstant words. Triples with a
        # repeated group are free by choosing the other two groups opposite.
        # Thus every gate failure is an omitted one-from-each-group triple.
        held = set(selected)
        return all(i in held or alive & broken for i, broken in enumerate(self.breaks))

    def failing_clauses(self):
        # Preserve the stored solver order for the 9- and 10-knot prefix only.
        for word in range(4096):
            bit = 1 << word
            if bit & self.fails:
                yield [j + 1 for j, broken in enumerate(self.breaks) if bit & broken]


def in_record_labels(ids):
    return [[LABEL[x] for x in PAIR[j]] for j in ids]


def local_indices(triples):
    index = {tuple(LABEL[x] for x in t): j for j, t in enumerate(PAIR)}
    return tuple(sorted(index[tuple(t)] for t in triples))


def gate_registered(triples):
    from takeup import registered
    held = sorted(set().union(*map(set, triples)))
    names = {a: i for i, a in enumerate(held)}
    return registered(len(held), [tuple(names[x] for x in t) for t in triples])


class OneCrossing:
    """Group the 27-knot subsets by exact C realisability for fixed A and B."""

    def __init__(self):
        # Global complementation lets both block majorities be set to zero.
        ab_words = [w for w in product(range(2), repeat=3) if not majority(w)]
        self.paired = list(product(ab_words, repeat=2))
        self.constant_on_a_or_b = sum(
            1 << i for i, (a, b) in enumerate(self.paired) if not any(a) or not any(b)
        )
        self.word_masks = []
        self.bad_masks = []
        self.all = (1 << 512) - 1
        for a, b in self.paired:
            possible = bad = 0
            for c in product(range(2), repeat=3):
                word = int("".join(map(str, a + b + c)), 2)
                possible |= 1 << word
                if not majority(c):
                    bad |= 1 << word
            self.word_masks.append(possible)
            self.bad_masks.append(bad)
        bits = word_bits(9)
        self.allows = [
            (bits[a] ^ bits[b]) | (bits[a] ^ bits[c]) for a, b, c in PAIR[:27]
        ]

    def signature(self, sub):
        alive = self.all
        for index in sub:
            alive &= self.allows[index]
        bad = possible = 0
        for i, (words, fails) in enumerate(zip(self.word_masks, self.bad_masks)):
            if alive & words:
                possible |= 1 << i
            if alive & fails:
                bad |= 1 << i
        return bad, possible


def signature_groups(one, size, limit=None):
    groups = defaultdict(list)
    examined = 0
    for sub in islice(combinations(range(27), size), limit):
        examined += 1
        bad, possible = one.signature(sub)
        if not bad & one.constant_on_a_or_b:
            groups[bad, possible].append(sub)
    return examined, groups


def min_other(groups):
    # For a bad context with minority positions u and v, the other crossing
    # always has C=111 as an extension unless it holds a knot using both u
    # and v. Distinct contexts require distinct knots in the other crossing.
    return min((bad.bit_count() for bad, _ in groups), default=None)


def joined_sets(groups):
    for (bad_a, possible_a), first in groups.items():
        for (bad_b, possible_b), second in groups.items():
            if bad_a & possible_b or bad_b & possible_a:
                continue
            for a in first:
                for b in second:
                    yield a + tuple(27 + j for j in b)


def census(states, one):
    smaller = {}
    for size in range(4):
        count, groups = signature_groups(one, size)
        lower = min_other(groups)
        assert lower is None or size + lower > 8
        smaller[size] = {
            "examined": count,
            "survive constant A or B": sum(map(len, groups.values())),
            "necessary knots on other crossing": lower,
        }
    # At total size <= 8, the smaller side is <= 4. For <= 3, the
    # previous loop ruled out every subset; only a 4 + 4 split remains.
    t0 = time.perf_counter()
    pilot, _ = signature_groups(one, 4, 250)
    signature_seconds = time.perf_counter() - t0
    estimate = signature_seconds * comb(27, 4) / pilot
    assert estimate < 3600
    count, groups = signature_groups(one, 4)
    pair_total = sum(
        len(first) * len(second)
        for (ba, pa), first in groups.items()
        for (bb, pb), second in groups.items()
        if not (ba & pb or bb & pa)
    )

    def read(selections):
        extra_counts = Counter()
        own = Counter()
        examples = {}
        for take in selections:
            alive = states.allowed(take)
            assert not (alive & states.fails)
            implied = states.unheld_implied(alive, take)
            extra_counts[len(implied)] += 1
            if len(implied) not in examples:
                examples[len(implied)] = (take, implied)
            separate = [
                not (states.allowed(take[:4]) & states.cross_bad[0]),
                not (states.allowed(take[4:]) & states.cross_bad[1]),
            ]
            own[sum(separate)] += 1
        return extra_counts, own, examples

    t0 = time.perf_counter()
    pilot_n = min(128, pair_total)
    read(islice(joined_sets(groups), pilot_n))
    gate_seconds = time.perf_counter() - t0
    gate_estimate = gate_seconds * pair_total / pilot_n
    assert gate_estimate < 3600
    t0 = time.perf_counter()
    extras, own, examples = read(joined_sets(groups))
    total_seconds = time.perf_counter() - t0
    assert sum(extras.values()) == pair_total
    fewest_extra = min(examples)
    take, implied = examples[fewest_extra]
    closure = take + tuple(implied)
    before, repaired = in_record_labels(take), in_record_labels(closure)
    assert states.allowed(take) == states.allowed(closure)
    gate_before = gate_registered(before)
    gate_after = gate_registered(repaired)
    assert not gate_before and gate_after
    return {
        "scope": "The 54 candidate knots on the two crossings of one pair beneath P6.",
        "states on four blocks": 4096,
        "break first crossing": states.cross_bad[0].bit_count(),
        "break second crossing": states.cross_bad[1].bit_count(),
        "break both": (states.cross_bad[0] & states.cross_bad[1]).bit_count(),
        "break at least one": states.fails.bit_count(),
        "smaller crossing sets": smaller,
        "size four examined on one crossing": count,
        "size four survive constant A or B": sum(map(len, groups.values())),
        "different pairs of masks at four": len(groups),
        "binding sets of at most seven": 0,
        "binding sets of eight": pair_total,
        "eight-set gate passes": extras[0],
        "by number of omitted implied knots": dict(sorted(extras.items())),
        "by number of crossings bound by their own knots": dict(sorted(own.items())),
        "gate failure repaired inside the same pair": {
            "original": before,
            "added implied knots": in_record_labels(implied),
            "allowed states before and after": states.allowed(take).bit_count(),
            "registered gate before": gate_before,
            "registered gate after": gate_after,
        },
        "timing seconds": {
            "signature pilot sets": pilot, "signature pilot": signature_seconds,
            "projected signature count": estimate, "gate pilot sets": pilot_n,
            "gate pilot": gate_seconds, "projected complete eight-set gates": gate_estimate,
            "complete eight-set gates": total_seconds,
        },
    }


def ordered_prefix(states, size, target, backend, pilot_count=1024):
    count = passed = 0
    first = None
    # Only equality and the order of blocking clauses reproduce the
    # source prefix. All binding and all gate verdicts use the truth table.
    equality = CardEnc.equals(list(range(1, 55)), size, encoding=EncType.seqcounter)
    cnf = list(states.failing_clauses()) + equality.clauses
    start = time.perf_counter()
    with Solver(name=backend, bootstrap_with=cnf) as sol:
        while count < target and sol.solve():
            model = sol.get_model()
            chosen = tuple(i for i in range(54) if model[i] > 0)
            assert len(chosen) == size
            alive = states.allowed(chosen)
            assert not (alive & states.fails)
            if states.gate(alive, chosen):
                passed += 1
                if first is None:
                    first = in_record_labels(chosen)
            sol.add_clause([-1 - i for i in chosen])
            count += 1
            if count == min(pilot_count, target):
                pilot_seconds = time.perf_counter() - start
                estimate = pilot_seconds * target / count
                if estimate > 3600:
                    target = max(count, int(3600 * count / pilot_seconds))
    return {
        "examined": count, "passing": passed, "first passing": first,
        "pilot length": min(pilot_count, count), "pilot seconds": pilot_seconds,
        "projected seconds": estimate, "actual seconds": time.perf_counter() - start,
    }


def rotate(knots, amount):
    def change(x):
        group, block, member = x // 9, x % 9 // 3, x % 3
        return 9 * group + 3 * ((block + amount) % 3) + member
    return [tuple(change(x) for x in triple) for triple in knots]


def crossing_pair_read(states, chosen):
    left = [i for i in chosen if i < 27]
    right = [i for i in chosen if i >= 27]
    alive = states.allowed(chosen)
    individually = [
        not bool(states.allowed(half) & bad)
        for half, bad in zip((left, right), states.cross_bad)
    ]
    return {
        "numbers of knots": [len(left), len(right)],
        "crossings bound by own knots": individually,
        "both bound by the pair": not bool(alive & states.fails),
        "pair gate": states.gate(alive, chosen),
        "deletions unbinding a crossing": sum(
            bool(states.allowed(chosen[:j] + chosen[j + 1:]) & states.fails)
            for j in range(len(chosen))
        ),
    }


def check_stored_pairs(states, rows):
    answers = Counter()
    unique = set()
    discrepancies = []
    for r, row in enumerate(rows):
        ids = local_indices(row["set"])
        unique.add(ids)
        read = crossing_pair_read(states, ids)
        answers["both bound alone"] += all(read["crossings bound by own knots"])
        answers["gate passes"] += read["pair gate"]
        # A violated crossing extends to a violated top by choosing opposite
        # constants on the other A/B pairs in opposite orders and matching
        # the spare C block to the failed crossing's majority.
        needed = 3 * read["deletions unbinding a crossing"]
        is_strict = read["both bound by the pair"] and needed == 3 * len(ids)
        answers["strict rotations"] += is_strict
        claimed = row["layer of three rotations"]
        if (
            row["binds each crossing alone"] != read["crossings bound by own knots"]
            or row["gate (pair alone)"] != read["pair gate"]
            or claimed["knots"] != 3 * len(ids)
            or claimed["needed at the top"] != needed
            or claimed["strict"] != is_strict
            or claimed["gate"] != read["pair gate"]
            or len(ids) != 8 or not read["both bound by the pair"]
        ):
            discrepancies.append(r)
    return {"rows": len(rows), "unique": len(unique), **answers, "discrepancies": discrepancies}


P6 = [(i, 3 + i, 6 + j) for i in range(3) for j in (i, (i + 1) % 3)]


def extension_checks():
    candidates = list(product(range(9), range(9, 18), range(18, 27)))
    families = [
        {t for t in candidates if t[0] // 3 == i and tuple(x // 3 for x in t) in P6}
        for i in range(3)
    ]
    crossings = set.union(*families)
    def through_pair(i, limit=None):
        pair_blocks = (i, 3 + i, 6 + i, 6 + (i + 1) % 3)
        rest = crossings - families[i]
        apart = to_top = 0
        for values in islice(product(range(2), repeat=12), limit):
            a, b, c, d = block_readings(values)
            lower = [0] * 27
            for block, offset in zip(pair_blocks, range(0, 12, 3)):
                lower[3 * block:3 * block + 3] = values[offset:offset + 3]
            for j in range(3):
                if j != i:
                    lower[9 + 3 * j:12 + 3 * j] = [1] * 3
            assert not any(uniform(t, lower) for t in rest)
            apart += 1
            if not (a == b == c or a == b == d):
                continue
            other = [j for j in range(3) if j != i]
            for j, v in zip(other, (a, 1 - a)):
                lower[3 * j:3 * j + 3] = [v] * 3
                lower[9 + 3 * j:12 + 3 * j] = [1 - v] * 3
            spare = 18 + 3 * ((i + 2) % 3)
            lower[spare:spare + 3] = [a] * 3
            assert not any(uniform(t, lower) for t in rest)
            assert block_readings(block_readings(lower)) == (a, a, a)
            to_top += 1
        return {"local words extending over all 108 other knots": apart,
                "failed crossings extended to a failed top": to_top}
    t0 = time.perf_counter()
    through_pair(0, 64)
    secs = time.perf_counter() - t0
    estimate = secs * 4096 * 3 / 64
    assert estimate < 3600
    local = [through_pair(i) for i in range(3)]
    # Every state of the rest also extends through the pair by putting A_i
    # and B_i constant and opposite, independently of the shared C blocks.
    for i, family in enumerate(families):
        for shared in product(range(2), repeat=6):
            values = [0] * 9 + [1] * 9 + [0] * 9
            for j, offset in ((i, 0), ((i + 1) % 3, 3)):
                values[18 + 3*j:21 + 3*j] = shared[offset:offset + 3]
            assert not any(uniform(t, values) for t in family)
    # An unheld one-from-each-group triple can fail only by implication.
    # Even the full pool of 162 permits 000 on every triple off the crossings.
    outside = sorted(set(candidates) - crossings)
    for a, b, c in outside:
        i, j = a // 3, (b - 9) // 3
        lower = [0] * 9 + [1] * 9 + [0] * 9
        if i != j:
            lower[3 * j:3 * j + 3] = [1] * 3
        else:
            for k in (i, (i + 1) % 3):
                lower[18 + 3 * k:21 + 3 * k] = [1] * 3
        lower[9 + 3 * j:12 + 3 * j] = [0] * 3
        assert lower[a] == lower[b] == lower[c] == 0
        assert not any(uniform(t, lower) for t in crossings)
    return {
        "pilot words": 64, "pilot seconds": secs, "projected seconds": estimate,
        "pair extensions": local, "shared C words extended per pair in reverse": 64,
        "knots on the six crossings": len(crossings),
        "other triples allowing 000 with all crossing knots held": len(outside),
        "conclusion": (
            "Each pair keeps precisely its own states in a crossing-only layer. "
            "The full gate passes exactly when each of its three fixed pair sets passes. "
            "A crossing that fails to bind permits a state with the top readings all equal."
        ),
        "extension of the seven-knot obstruction": (
            "In the full three-group pool, keep a chosen pair's twelve distinctions fixed "
            "and map every other distinction to any of those twelve in the same group. "
            "At most seven knots map to at most seven of the pair's 54. A local word "
            "violating a crossing extends to the full stage by copying along this map. "
            "The sum of three separate pair bounds requires knots on the crossings."
        ),
    }


def layer_read(knots, *, include_witnesses=False):
    """Independent majority encoding checked against exact requested readings."""
    # 1:27 bottom, 28:36 block readings, 37:39 top readings.
    triples = [tuple(k) for k in knots]
    clauses = []
    for source, goal, n in ((1, 28, 9), (28, 37, 3)):
        for j in range(n):
            out = goal + j
            members = range(source + 3 * j, source + 3 * j + 3)
            for a, b in combinations(members, 2):
                clauses.extend(([-a, -b, out], [a, b, -out]))
    switches = list(range(40, 40 + len(triples)))
    for switch, triple in zip(switches, triples):
        places = [1 + x for x in triple]
        clauses.append([-switch, *places])
        clauses.append([-switch, *[-x for x in places]])
    p6_states = {s for s in product(range(2), repeat=9) if not any(uniform(t, s) for t in P6)}
    top_counterexamples = []
    with Solver(bootstrap_with=clauses) as sol:
        realised = set()
        for word in product(range(2), repeat=9):
            fixed = [28 + i if bit else -28 - i for i, bit in enumerate(word)]
            if sol.solve(assumptions=switches + fixed):
                realised.add(word)
        zero_top = [-37, -38, -39]
        top_bound = not sol.solve(assumptions=switches + zero_top)
        for j, deleted in enumerate(triples):
            active = switches.copy()
            active[j] = -active[j]
            if not sol.solve(assumptions=active + zero_top):
                continue
            values = tuple(int(v > 0) for v in sol.get_model()[:27])
            assert block_readings(block_readings(values)) == (0, 0, 0)
            assert uniform(deleted, values)
            assert not any(uniform(t, values) for i, t in enumerate(triples) if i != j)
            top_counterexamples.append({
                "delete": deleted,
                "bottom word": "".join(map(str, values)),
            })
    allowed = set(p6_states)
    crossings = sum(not any(uniform(t, w) for w in realised) for t in P6)
    needed = len(top_counterexamples)
    row = {
        "knots": len(knots), "crossings bound": crossings,
        "P6 states realised": len(realised & allowed),
        "P6 states missing": len(allowed - realised),
        "other upper states realised": len(realised - allowed),
        "top bound": top_bound, "needed at the top": needed,
        "strict": top_bound and needed == len(knots) and crossings == len(P6),
        "registered gate": gate_registered(triples),
    }
    if include_witnesses:
        row["top counterexample for each necessary knot"] = top_counterexamples
    return row


def witness_checks(states, census_result, archived):
    ids = local_indices(archived[0]["set"])
    passing = stored("least_by_size.json")["9"]["first passing"]
    nine = local_indices(passing)
    octet = in_record_labels(ids)
    supplied = stored("k2_supplied.json")["rows"][2]["thinned list"]
    small_layer = sum((rotate(octet, rot) for rot in range(3)), [])
    gate_layer = sum((rotate(passing, rot) for rot in range(3)), [])
    fixed = census_result["gate failure repaired inside the same pair"]
    repaired_layer = [tuple(k) for k in fixed["original"] + fixed["added implied knots"]]
    repaired_layer += rotate(passing, 1) + rotate(passing, 2)
    assert set(gate_layer) == set(map(tuple, supplied))
    t0 = time.perf_counter()
    small_result = layer_read(small_layer, include_witnesses=True)
    secs = time.perf_counter() - t0
    estimate = secs * (30 / 24)**3
    assert estimate < 3600
    return {
        "pilot seconds for 24-knot layer": secs,
        "projected seconds for 30-knot layer": estimate,
        "nine-knot pair from stored prefix": {
            "knots": passing, **crossing_pair_read(states, nine),
            "registered gate": gate_registered(passing),
        },
        "rotations equal the supplied 27-knot list": True,
        "three rotations of one eight-set": small_result,
        "three rotations of the stored nine-set": layer_read(gate_layer, include_witnesses=True),
        "finished layer with repaired eight-set and two nine-sets": layer_read(repaired_layer),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order", required=True)
    parser.add_argument("--prefix", type=int, default=300000)
    parser.add_argument("--sample-only", action="store_true")
    args = parser.parse_args()
    if args.prefix < 1:
        parser.error("--prefix must be positive")
    if os.environ.get("OMP_NUM_THREADS") != "1":
        parser.error("set OMP_NUM_THREADS=1")
    cap = 2 * 1024**3
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    if soft == resource.RLIM_INFINITY or soft > cap:
        resource.setrlimit(resource.RLIMIT_AS, (cap, hard))
    sys.path.insert(0, str(STUDY.parent / "TAKE-UP-20261202-001"))
    states = PairStates()
    out = {"least binding pair": census(states, OneCrossing())}
    out["two-way apartness, gate and strictness"] = extension_checks()
    rows = stored("least.json")["rows"]
    t0 = time.perf_counter()
    check_stored_pairs(states, rows[:32])
    secs = time.perf_counter() - t0
    assert secs * len(rows) / 32 < 3600
    out["stored integer-program prefix"] = check_stored_pairs(states, rows)
    out["stored integer-program prefix"].update({
        "pilot length": 32, "pilot seconds": secs, "projected seconds": secs * len(rows) / 32,
    })
    out["whole-layer witnesses"] = witness_checks(states, out["least binding pair"], rows)
    archive = stored("least_by_size.json")
    for size in (9, 10):
        ordered = ordered_prefix(states, size, args.prefix, args.order)
        source = archive[str(size)]
        ordered["stored prefix length"] = source["binding sets"]
        ordered["stored passing"] = source["pass the gate"]
        ordered["matches stored first passing"] = ordered["first passing"] == source["first passing"]
        ordered["matches stored passing at same length"] = (
            ordered["passing"] == source["pass the gate"]
            if ordered["examined"] == source["binding sets"] else None
        )
        out[f"ordered {size}-knot prefix"] = ordered
    out["scope of ordered prefixes"] = (
        "Each prefix follows the enumeration order used in the stored count. "
        "The sets beyond those prefixes were not run."
    )
    out["peak resident KiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if args.sample_only:
        print(json.dumps(out, indent=2))
    else:
        (HERE / "least_counts.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
