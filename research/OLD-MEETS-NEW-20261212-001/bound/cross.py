"""Cross-check old and normalized measured patterns, with an independent literal oracle."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import compare as checked
import normalized as current
import test as previous


HERE = Path(__file__).resolve().parent
C, P, Q, T = current.C, current.P, current.Q, current.T
EARLIER_COUNTS = current.BEFORE / "reduced/through-eighteen.jsonl"


def flip(table, name, full, bits):
    gap = 1 << name
    return ((table & (full ^ bits[name])) << gap) | ((table & bits[name]) >> gap)


def literal(shape, order=None, equal_q_t=False):
    """Evaluate each normalized site directly on the exterior word, without expansion."""
    n = shape[0]
    full, bits = previous.masks(n)
    names = iter(range(n) if order is None else order)
    accepted = full

    def visit(node, parent_kind):
        nonlocal accepted
        size, kind, local_names, children = node
        ports = [(bits[next(names)], 1) for _ in range(local_names)]
        for child in children:
            value = visit(child, kind)
            if kind != P and child[1] != P and not (equal_q_t and {kind, child[1]} == {Q, T}):
                value ^= full
            ports.append((value, child[0] % 2))
        degree = len(children) + int(parent_kind is not None)
        need = full if kind in (P, Q) and (degree - 1) % 2 else 0
        for value, _ in ports:
            need ^= value
        if parent_kind is None:
            accepted &= full ^ need
        else:
            ports.append((need, size % 2))

        if kind in (C, T):
            differs_from_zero, differs_from_complement = 0, 0
            for value, changing in ports:
                differs_from_zero |= value
                differs_from_complement |= value ^ full if changing else value
            accepted &= differs_from_zero & differs_from_complement
        elif kind == Q:
            no_zero, one_zero = full, 0
            for value, _ in ports:
                one_zero = (one_zero & value) | (no_zero & (full ^ value))
                no_zero &= value
            accepted &= one_zero
        return need

    visit(shape, None)
    assert next(names, None) is None
    return accepted


def literal_check(shape, table):
    n = shape[0]
    sizes, kinds, graph = current.expand(shape)
    measurements, mass = checked.on_tree(sizes, kinds, graph)
    assert table.bit_count() == mass
    owner = [v for v, count in enumerate(sizes) for _ in range(count)]
    full, bits = previous.masks(n)
    first_flips = [flip(table, i, full, bits) for i in range(n)]
    pairs = {}
    for i, j in combinations(range(n), 2):
        observed = previous.pair_reading(table, n, i, j)
        assert observed == checked.val(measurements, owner[i], owner[j]), (shape, i, j, observed)
        pairs[i, j] = table & flip(first_flips[i], j, full, bits)
    blocks = current.blocks(shape)
    refused = 0
    for i, j, k in combinations(range(n), 3):
        possible = bool(pairs[i, j] & pairs[i, k] & pairs[j, k])
        assert possible != current.refusal(blocks, i, j, k), (shape, i, j, k, possible)
        refused += not possible
    return len(pairs), n * (n - 1) * (n - 2) // 6, refused


def literal_trials(n, table):
    full, bits = previous.masks(n)
    first_flips = [flip(table, i, full, bits) for i in range(n)]
    pairs = {(i, j): table & flip(first_flips[i], j, full, bits) for i, j in combinations(range(n), 2)}
    return {"missing_words": table.bit_count(), "refused_triples": sum(
        not (pairs[i, j] & pairs[i, k] & pairs[j, k]) for i, j, k in combinations(range(n), 3))}


def controls():
    arm = (2, P, 2, ())
    qt = (10, T, 0, (arm, arm, arm, (4, Q, 0, (arm, arm))))
    qt_opposite = literal(qt)
    _, _, refused = literal_check(qt, qt_opposite)
    qt_equal = literal(qt, equal_q_t=True)
    assert (qt_opposite.bit_count(), refused, qt_equal.bit_count()) == (320, 24, 352)
    # Count compatible boundary bits again, independently of the word evaluator.
    assert qt_opposite.bit_count() == (1 * 4 + 2 * 3) * 2**5
    assert qt_equal.bit_count() == (1 * 3 + 2 * 4) * 2**5

    q = (12, Q, 0, (arm,) * 6)
    end = (4, C, 0, (arm, arm))
    inner = (6, C, 0, (arm, end))
    chain = (12, C, 0, (arm, arm, (8, C, 0, (arm, inner))))
    branching = (12, C, 0, (end, end, end))
    q_words = literal(q)
    assert literal(chain) == literal(branching) == q_words
    swap = (4, 5, 2, 3, 0, 1, 6, 7, 8, 9, 10, 11)
    assert literal(q, swap) == literal(chain, swap) == literal(branching, swap) == q_words
    q_pairs, q_triples, q_refused = literal_check(q, q_words)
    assert (q_words.bit_count(), q_refused) == (384, 160)
    assert literal_trials(12, literal(chain)) == literal_trials(12, literal(branching))
    return {"Q_T_opposite": {"missing_words": 320, "refused_triples": 24},
            "artificial_Q_T_equality": literal_trials(10, qt_equal),
            "Q6_chain_and_branching": {"missing_words": 384, "refused_triples": 160,
                                       "pair_measurements_checked": q_pairs, "named_triples": q_triples,
                                       "tested_swap_old_labels_by_position": swap,
                                       "identical_literal_missing_lists": True, "swap_preserves_literal_list": True}}


def check_lift(old, old_groups, new, new_groups, f):
    n = old[0]
    inverse = [None] * n
    for i, g in enumerate(old_groups):
        for a, b in zip(g, new_groups[f[i]], strict=True):
            inverse[b] = a
    assert sorted(inverse) == list(range(n))
    first = previous.missing(old, range(n))
    second = literal(new, inverse)
    assert first == second, (old, new, inverse, ((first ^ second) & -(first ^ second)).bit_length() - 1)


def digest(representatives, hits=None):
    # A receipt for covered representatives, never a substitute for exact isomorphism.
    h = hashlib.sha256()
    for i, (shape, table, _) in enumerate(representatives):
        if hits is None or i in hits:
            h.update(repr((i, shape, table)).encode("ascii"))
            h.update(b"\n")
    return h.hexdigest()


def cross(n, expected, literal_through):
    counts = Counter()
    index = defaultdict(list)
    representatives = []
    for new in current.all_shapes(n):
        counts["new_descriptions"] += 1
        _, table, keys, _ = checked.info(new)
        bucket = hash(tuple(sorted(keys)))
        if not any(checked.iso(table, representatives[i][1], keys, representatives[i][2]) is not None
                   for i in index[bucket]):
            index[bucket].append(len(representatives))
            representatives.append((new, table, keys))
        if n <= literal_through:
            p, t, r = literal_check(new, literal(new))
            counts.update(literal_new_descriptions=1, literal_pairs=p, literal_triples=t, literal_refusals=r)

    found = set()
    reached_buckets = set()
    for old in previous.all_shapes(n):
        counts["old_descriptions"] += 1
        _, table, old_groups, _, _ = previous.info(old)
        keys = tuple(checked.row_keys(table))
        bucket = hash(tuple(sorted(keys)))
        for k in index.get(bucket, ()):
            new, target, labels = representatives[k]
            f = checked.iso(table, target, keys, labels)
            counts["exact_isomorphism_tests"] += 1
            if f is None:
                continue
            if n <= literal_through and k not in found:
                groups, _, _, sizes = checked.info(new)
                new_groups = checked.groups_to_letters(sizes, groups)
                check_lift(old, old_groups, new, new_groups, f)
                counts["literal_lifts_of_old_representatives"] += 1
            found.add(k)
            reached_buckets.add(bucket)
            counts["old_descriptions_matched_exactly"] += 1
            break
        else:
            return {"size": n, "counts": counts, "complete": False,
                    "uncovered_old_description": old, "candidate_normalized_patterns": len(index.get(bucket, ()))}

    all_digest, found_digest = digest(representatives), digest(representatives, found)
    patterns = len(representatives)
    counts.update(new_patterns=patterns, old_representatives_matched=len(found),
                  measured_candidate_keys=len(index), reached_measured_candidate_keys=len(reached_buckets))
    earlier = expected["counts"]
    complete = (len(found) == patterns == earlier["different_patterns"] and counts["old_descriptions"] == earlier["shapes"]
                and counts["old_descriptions_matched_exactly"] == counts["old_descriptions"])
    return {"size": n, "counts": counts, "complete": complete,
            "earlier_reported_pattern_count": earlier["different_patterns"], "all_new_keys_sha256": all_digest,
            "exactly_matched_new_keys_sha256": found_digest,
            "uncovered_new_descriptions": [s for i, (s, _, _) in enumerate(representatives) if i not in found]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first", type=int, default=2)
    parser.add_argument("--last", type=int, default=18)
    parser.add_argument("--literal-through", type=int, default=12)
    args = parser.parse_args()
    assert 2 <= args.first <= args.last <= 18 and args.first % 2 == args.last % 2 == 0
    baseline = {d["size"]: d for d in map(json.loads, EARLIER_COUNTS.read_text().splitlines())}
    data = {"controls": controls(), "levels": []}
    for n in range(args.first, args.last + 1, 2):
        result = cross(n, baseline[n], args.literal_through)
        data["levels"].append(result)
        if not result["complete"]:
            break
    print(json.dumps(data, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
