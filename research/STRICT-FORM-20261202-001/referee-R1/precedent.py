"""Compare the two-layer witnesses on their declared majority blocks.

Input consists only of the deposited data. Pool indices for the current stage
are the seven named crossings, with the 27 member choices in lexical order.
The earlier 49-law stage takes the seven-law pattern at both layers.
"""

import argparse
import hashlib
import json
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
CURRENT = HERE.parent
BUILT = RESEARCH / "TWO-STACK-20261130-001"
PAIR = RESEARCH / "PAIR-TOWER-20261202-001" / "referee-R1"
LEAN = RESEARCH / "LEAN-THIRD-20261202-001" / "referee-R1"
DIRECT = RESEARCH / "ANY-CARRIER-20261201-001" / "referee-R1"

UPPER = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7),
         (2, 4, 7), (2, 4, 8), (2, 5, 8))
SLOTS = tuple(product(range(3), repeat=3))
MIDDLE = tuple(product((0, 1), repeat=9))
NAE = set(product((0, 1), repeat=3)) - {(0, 0, 0), (1, 1, 1)}
WITHIN = ((0, 1, 2), (3, 4, 5), (6, 7, 8))


def read(path):
    return json.loads(path.read_text())


def values_at(word, positions):
    return tuple(word[index] for index in positions)


def upper_word(middle):
    return tuple(int(sum(values_at(middle, group)) >= 2) for group in WITHIN)


def placed(crossing, slots):
    return tuple(3 * block + slot for block, slot in zip(crossing, slots))


def repeated(template):
    return [placed(outer, tuple(x % 3 for x in inner))
            for outer, inner in product(template, repeat=2)]


def reachable(laws):
    """Count the laws reachable from each possible initial law."""
    neighbors = [set() for _ in laws]
    for left, right in combinations(range(len(laws)), 2):
        if len(set(laws[left]).intersection(laws[right])) == 2:
            neighbors[left].add(right)
            neighbors[right].add(left)
    sizes = {}
    for root in range(len(laws)):
        reached = {root}
        pending = [root]
        while pending:
            new = neighbors[pending.pop()] - reached
            reached.update(new)
            pending.extend(new)
        sizes[root] = len(reached)
    return dict(sorted(Counter(sizes.values()).items())), sum(map(len, neighbors)) // 2


def read_bits(variables, values):
    return [var if bit else -var for var, bit in zip(variables, values)]


def raw_model(solver):
    true_variables = {value for value in solver.get_model() if value > 0}
    return [int(var in true_variables) for var in range(1, 28)]


def add_majority(solver, inputs, output):
    for values in product((0, 1), repeat=3):
        answer = output if sum(values) >= 2 else -output
        solver.add_clause([-lit for lit in read_bits(inputs, values)] + [answer])


def upper_deletions():
    groups = {law: [] for law in UPPER}
    for word in MIDDLE:
        if upper_word(word) != (0, 0, 0):
            continue
        broken = [law for law in UPPER if values_at(word, law) not in NAE]
        if len(broken) == 1:
            groups[broken[0]].append(word)
    return groups


def stage_counts(laws, inspect_upper_deletions=False):
    raw = list(range(1, 28))
    mid = list(range(28, 37))
    top = list(range(37, 40))
    active = list(range(40, 40 + len(laws)))
    assert len(set(laws)) == len(laws)
    with Solver() as solver:
        for layer, next_layer in ((raw, mid), (mid, top)):
            for block, output in enumerate(next_layer):
                add_majority(solver, layer[3 * block:3 * block + 3], output)
        for selector, law in zip(active, laws):
            members = [raw[x] for x in law]
            solver.add_clause([-selector, *members])
            solver.add_clause([-selector, *(-var for var in members)])

        words = [w for w in MIDDLE if solver.solve(active + read_bits(mid, w))]
        top_words = {upper_word(w) for w in words}
        constrained = []
        for triple in combinations(range(9), 3):
            seen = {values_at(word, triple) for word in words}
            if len(seen) < 8:
                assert seen == NAE
                constrained.append(triple)
        crossing_words = [w for w in MIDDLE
                          if all(values_at(w, triple) in NAE for triple in constrained)]
        needed = 0
        lift_counts = Counter()
        lifted = set()
        crossed_only = []
        neighbor_comparisons = Counter()
        neighbor_example = None
        unneeded_with_neighbor_witness = []
        deletion_words = upper_deletions()
        for index, law in enumerate(laws):
            rest = active[:index] + active[index + 1:]
            possible = solver.solve(rest + [-v for v in top])
            needed += possible
            if inspect_upper_deletions:
                crossing = tuple(x // 3 for x in law)
                lifted_here = [w for w in deletion_words[crossing] if solver.solve(rest + read_bits(mid, w))]
                assert bool(lifted_here) == possible
                lift_counts[len(lifted_here)] += 1
                lifted.update(lifted_here)
                neighbor_indices = {j for j, other in enumerate(laws)
                                    if j != index and set(crossing).intersection(x // 3 for x in other)}
                neighbor_laws = [active[j] for j in sorted(neighbor_indices)]
                extends_to_neighbors = False
                for w in deletion_words[crossing]:
                    if solver.solve(neighbor_laws + read_bits(mid, w)):
                        extends_to_neighbors = True
                        key = "extends through every cover" if w in lifted_here else "only verified through neighbors"
                        neighbor_comparisons[key] += 1
                        if w not in lifted_here and neighbor_example is None:
                            raw_assignment = raw_model(solver)
                            broken = [j for j, other in enumerate(laws) if values_at(raw_assignment, other) not in NAE]
                            assert index in broken and len(broken) >= 2 and not neighbor_indices.intersection(broken)
                            neighbor_example = {"raw law": law, "middle word": w,
                                                "raw state": raw_assignment,
                                                "other violated covers":
                                                    sorted({tuple(x // 3 for x in laws[j]) for j in broken if j != index})}
                if extends_to_neighbors and not possible:
                    unneeded_with_neighbor_witness.append(law)
                if not possible and solver.solve(rest + [-mid[b] for b in crossing]):
                    raw_assignment = raw_model(solver)
                    witness_middle = tuple(int(sum(raw_assignment[3*b:3*b+3]) >= 2) for b in range(9))
                    broken = [t for t in UPPER if values_at(witness_middle, t) not in NAE]
                    assert broken == [crossing] and upper_word(witness_middle) in NAE
                    crossed_only.append({"law index": index, "raw law": law, "state": raw_assignment,
                                         "middle": witness_middle, "top": upper_word(witness_middle)})
    starts, shared = reachable(laws)
    result = {
        "laws": len(laws),
        "used distinctions": len({x for law in laws for x in law}),
        "number of laws reachable by shared pairs to number of founders": starts,
        "pairs of laws sharing two distinctions": shared,
        "actual middle words": len(words),
        "constrained middle triples": constrained,
        "top words in the actual states": sorted(top_words),
        "middle words allowed by constrained middle triples alone": len(crossing_words),
        "top word count from constrained middle triples alone": len({upper_word(w) for w in crossing_words}),
        "three within-block word counts": [len({values_at(w, t) for w in words}) for t in WITHIN],
        "individual deletions admitting top 000": needed,
    }
    if inspect_upper_deletions:
        result["number of upper deletion words lifted to number of raw deletions"] = dict(sorted(lift_counts.items()))
        result["distinct upper deletion words realized"] = len(lifted)
        result["deletions freeing own crossing while keeping the top bound"] = len(crossed_only)
        result["first such deletion"] = crossed_only[0] if crossed_only else None
        result["top-000 words per raw deletion that extend through incident covers"] = neighbor_comparisons
        result["first extension through incident covers excluded by full set"] = neighbor_example
        result["raw laws with a witness on incident covers but none on the whole stage"] = unneeded_with_neighbor_witness
    return result


def direct_covers(limit):
    """Each member must exclude a middle word excluded by no other member."""
    zero = [w for w in MIDDLE if upper_word(w) == (0, 0, 0)]
    masks = [sum(1 << index for index, w in enumerate(zero)
                 if len({w[3 * group + slot] for group, slot in enumerate(slots)}) == 1)
             for slots in SLOTS]
    complete = (1 << len(zero)) - 1
    deposited = read(CURRENT / "out/direct_covers.json")[:limit]
    labelled_masks = set()
    connected_sevens = set()
    for cover in deposited:
        assert len(set(cover)) == len(cover)
        covered = private = 0
        for member in cover:
            hits = masks[member]
            private = (private & ~hits) | (hits & ~covered)
            covered |= hits
        assert covered == complete and all(private & masks[member] for member in cover)
        labelled_masks.add(sum(1 << member for member in cover))
        if len(cover) == 7:
            laws = [tuple(3*g + slot for g, slot in enumerate(SLOTS[member])) for member in cover]
            if len({x for law in laws for x in law}) == 9 and reachable(laws)[0] == {7: 7}:
                connected_sevens.add(frozenset(SLOTS[member] for member in cover))
    assert len(labelled_masks) == len(deposited)
    answer = {"distinct minimal covers in the deposit": len(labelled_masks),
              "by number of laws": Counter(len(cover) for cover in deposited)}
    if limit is None:
        packed = b"".join(mask.to_bytes(4, "little") for mask in sorted(labelled_masks))
        digest = hashlib.sha256(packed).hexdigest()
        archived = read(DIRECT / "minimal_audit.json")
        assert digest == archived["labelled_sets_sorted_little_endian_uint32_masks_sha256"]
        answer["matches the hash of the complete earlier labelled set"] = digest
        tested_class = renamed_templates(tuple(tuple(x % 3 for x in t) for t in UPPER))
        other = connected_sevens - tested_class
        assert tested_class <= connected_sevens and other == renamed_templates(next(iter(other)))
        answer["seven-law covers holding all nine distinctions connected by shared pairs"] = {
            "labelled": len(connected_sevens), "in the class of the tested top": len(tested_class),
            "in the sole other class": len(other),
        }
    return answer


def prior_pools(current):
    template_rows = read(LEAN / "ancillary.json")["fixed-block exact checks"]
    earlier_rows = read(BUILT / "referee-R1/growth_subsets.json")
    answer = []
    for source, earlier in zip(template_rows, earlier_rows, strict=True):
        template = [tuple(t) for t in source["template"]]
        assert template == list(map(tuple, earlier["upper"]))
        small_pool = set(repeated(template))
        answer.append({
            "upper crossings": template,
            "raw laws in the searched pool": len(small_pool),
            "laws shared with the 44-law stage at the declared labels": len(small_pool.intersection(current)),
            "concluded exclusion in earlier record, pair-connected subsets": earlier["status"],
            "concluded exclusion in later record, including disconnected subsets":
                source["excluded including disconnected subsets"],
        })
    return answer


def renamed_templates(template):
    perm = tuple(permutations(range(3)))
    variants = set()
    for group_order in perm:
        for members in product(perm, repeat=3):
            variants.add(frozenset(tuple(members[i][law[group_order[i]]] for i in range(3))
                                   for law in template))
    return variants


def local_comparison(current):
    """Allow independent local renamings, even permuting the three blocks."""
    template = tuple(tuple(x % 3 for x in t) for t in UPPER)
    variants = renamed_templates(template)
    by_crossing = []
    for crossing in UPPER:
        local = {tuple(x % 3 for x in law) for law in current if tuple(x // 3 for x in law) == crossing}
        by_crossing.append({"crossing": crossing, "laws": len(local),
                            "renamed seven-law covers containing all those laws":
                                sum(local <= variant for variant in variants)})
    return {"number of differently labelled seven-law covers tested": len(variants), "by crossing": by_crossing}


def main(pilot):
    witness = read(CURRENT / "out/strict7_on_on.json")
    pool = [placed(crossing, slots) for crossing in UPPER for slots in SLOTS]
    current = [pool[i] for i in witness["stage"]]
    earlier = read(PAIR / "spare_witness.json")
    square = repeated(UPPER)
    result = {"pool size": len(pool), "direct covers": direct_covers(256 if pilot else None)}
    if pilot:
        result["pilot of the full stage comparison"] = stage_counts(current, True)
        return result
    prepared = read(BUILT / "referee-R1/growth_reach.json")["variants"]["six"]["growth"]
    pooled = read(CURRENT / "out/strict7_off_on.json")
    disconnected = [pool[i] for i in pooled["stage"]]
    result.update({
        "fixed-pool comparisons": prior_pools(current),
        "local cover comparisons with the seven-law first layer": local_comparison(current),
        "top 000 middle words breaking a single upper law, entries give the blocks set to one":
            [{"crossing": law, "blocks set to one": [[i for i, bit in enumerate(w) if bit] for w in words]}
             for law, words in upper_deletions().items()],
        "number of founder identities tried by the archived successful search": witness["founders tried"],
        "earlier strict 36-law stage with supplied founders": {
            "supplied starting knots": len(prepared["initial"]),
            "recorded pair-reusing births": len(prepared["prepared_path_checks"]),
            "archive records faithfulness": prepared["raw_faithful"],
        },
    })
    stages = [
        ("24-law built stage", read(BUILT / "out/four.json")["knots"], False),
        ("36-law built stage", read(BUILT / "out/six.json")["knots"], False),
        ("27-law built stage", read(BUILT / "referee-R1/three_carrier.json")["laws"], False),
        ("49-law stage repeating the seven-law pattern", square, True),
        ("35-law single-founder substage", [square[i] for i in earlier["top-necessary witness"]["law indices in birth order"]], False),
        ("40-law single-founder substage", [square[i] for i in earlier["every law needed at some specified layer"]["law indices in birth order"]], False),
        ("44-law stage with one founder", current, True),
        ("42-law strict stage from the search allowing disconnected laws", disconnected, True),
    ]
    result["stage comparisons"] = {
        label: stage_counts(list(map(tuple, laws)), inspect) for label, laws, inspect in stages
    }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    arguments = parser.parse_args()
    print(json.dumps(main(arguments.pilot), indent=2))
