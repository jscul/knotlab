"""Exact first-release, overlap, and deletion checks on the ordinary 21-knot source."""

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache, cached_property
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "experiments/GENERATORS-20261120-001A/GENERATORS-20261120-001A-E001_generators"))
from fixtures import certify_source, source_from, trajectory


A = ("v", "r1", "r2", "r3")
P = {f"b{i}": ("v", "s", f"b{i}", "t") for i in range(3)}
ARCS = tuple(zip(A, A[1:] + A[:1])) + (("v", "s"), ("t", "v"), ("s", "b0"), ("t", "b0"),
                                                ("s", "b1"), ("b1", "t"), ("t", "b2"), ("b2", "s"))
LINKS = {frozenset(pair) for pair in ARCS}
ORIGINALS = sorted(set().union(*LINKS))


def canonical(w):
    return min(w, w[::-1])


def walk(w):
    return all(frozenset((a, b)) in LINKS for a, b in zip(w, w[1:])) and all(a != c for a, c in zip(w, w[2:]))


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def literal_source(horizon):
    """Start the actual two laws on all 21 physical holdings and match short words."""
    holder = {v: i for i, v in enumerate(ORIGINALS)}
    links = []
    loose = Counter()
    for i, (a, b) in enumerate(ARCS, len(holder)):
        links.extend(((holder[a], i), (holder[b], i), (holder[b], i)))
        loose.update((holder[a], holder[b]))
    stars = source_from(links, [loose[i] for i in range(len(holder) + len(ARCS))])
    assert len(stars) == 21 and len({name for row in stars for name in row}) == 60
    adjacency = {v: sorted(next(iter(p - {v})) for p in LINKS if v in p) for v in ORIGINALS}
    result = {}
    for law in ("parity", "nae"):
        certify_source(stars, law)
        _, layers = trajectory(stars, law, horizon)
        assert len(layers) == horizon
        old = {(v,): i for v, i in holder.items()}
        values = []
        for size, (births, _) in enumerate(layers, 2):
            lookup = {frozenset(b.parents): b for b in births if len(b.parents) == 2}
            assert len(lookup) == sum(len(b.parents) == 2 for b in births)
            witnesses = set()
            new = {}
            for word in old:
                for orient in (word, word[::-1]):
                    for after in adjacency[orient[-1]]:
                        if len(orient) > 1 and orient[-2] == after:
                            continue
                        w = canonical((*orient, after))
                        without_l, without_r = old[canonical(w[1:])], old[canonical(w[:-1])]
                        assert without_l != without_r
                        b = lookup[frozenset((without_l, without_r))]
                        assert len(b.fresh) >= 2 and len(b.parents) == 2
                        new[w] = b.knot
                        witnesses.add(b.knot)
            assert len(new) == len(witnesses)
            values.append({"size": size, "complete_births": len(births), "words_matched_to_both_actual_parents": len(new)})
            old = new
        result[law] = values
    assert result["parity"] == result["nae"]
    return {"source_knots": len(stars), "source_distinctions": 60, "laws": result}


@cache
def windows(period, size):
    infinite = period * (1 + (size + len(period) - 1) // len(period))
    return tuple(infinite[i:i + size] for i in range(len(period)))


@dataclass(frozen=True)
class Packet:
    spacing: int
    size: int
    exceptional: str = "b1"

    @cached_property
    def period(self):
        j, residual = divmod(self.size, 2 * self.spacing)
        assert residual == 0 and j >= 2 and self.spacing % 4 == 0
        neutral = A * (self.spacing // 4 - 1)
        return (neutral + P["b0"]) * (j - 1) + neutral + P[self.exceptional]

    @cached_property
    def phases(self):
        return windows(self.period, self.size)

    @cached_property
    def reads(self):
        return frozenset(map(canonical, self.phases))


def has_exception_square(word, mark):
    """Search all candidate squares by the two copies of the same exceptional name."""
    positions = [i for i, x in enumerate(word) if x == mark]
    for a, b in combinations(positions, 2):
        step = b - a
        for start in range(max(0, a - step + 1), min(a, len(word) - 2 * step) + 1):
            if word[start:start + step] == word[start + step:start + 2 * step]:
                return True
    return False


@cache
def release(packet):
    p, m = packet.period, packet.size
    assert 2 * len(p) == m and sum(x == packet.exceptional for x in p) == 1
    assert walk(p * 2)
    previous = windows(p, m - 1)
    accepted = set(previous)
    results = {"spacing": packet.spacing, "size": m, "age": m - 1, "exceptional_mark": packet.exceptional,
               "primitive_period": len(p), "window_checks": []}
    for size in (m - 1, m, m + 1):
        words = windows(p, size)
        assert len(set(map(canonical, words))) == len(p)
        in_product = sum(not has_exception_square(w, packet.exceptional) for w in words)
        assert in_product == (len(p) if size < m else 0)
        if size == m:
            assert all(w[:-1] in accepted and w[1:] in accepted and w[:len(p)] == w[len(p):] for w in words)
        if size == m + 1:
            assert all(canonical(w[:-1]) in packet.reads and canonical(w[1:]) in packet.reads for w in words)
        assert all(walk(w) and canonical(w[1:]) != canonical(w[:-1]) for w in words)
        for w in words:
            mark_positions = [i for i, name in enumerate(w) if name in P]
            assert all(b - a == packet.spacing for a, b in zip(mark_positions, mark_positions[1:]))
        results["window_checks"].append({"size": size, "distinct_phases": len(words), "in_emitting_product": in_product})
    results["all_release_phases_have_both_deletion_parents_in_emitter"] = True
    return results


def common(left, right, size, allow_reverse=True):
    f = canonical if allow_reverse else tuple
    return set(map(f, windows(left.period, size))) & set(map(f, windows(right.period, size)))


def longest_common(left, right):
    lo, hi = 1, min(left.size, right.size)
    while lo < hi:
        m = (lo + hi + 1) // 2
        if common(left, right, m):
            lo = m
        else:
            hi = m - 1
    assert not common(left, right, lo + 1)
    return lo


def has_phase(word, packet):
    return any(canonical(word[i:i + packet.size]) in packet.reads for i in range(len(word) - packet.size + 1))


def straight(left, right, overlap):
    counts = Counter()
    joints = {}
    for a, b, orientation in ((left, right, "left_then_right"), (right, left, "right_then_left")):
        prefixes = defaultdict(list)
        for before in b.phases:
            prefixes[before[:overlap]].append(before)
        for after in a.phases:
            core = after[-overlap:]
            for following in prefixes[core]:
                joined = after + following[overlap:]
                assert walk(joined) and len(joined) == left.size + right.size - overlap
                assert canonical(joined) not in joints
                assert canonical(joined[:-1]) != canonical(joined[1:])
                levels = [(has_phase(parent, left), has_phase(parent, right)) for parent in (joined[:-1], joined[1:])]
                assert levels == ([(True, False), (False, True)] if a == left else [(False, True), (True, False)])
                joints[canonical(joined)] = {"word": " ".join(joined), "shared": " ".join(core), "orientation": orientation,
                                              "deletion_parents": [{"deleted": side, "contains_left": x, "contains_right": y,
                                                                    "canonical_sha256": digest(" ".join(canonical(parent)))}
                                                                   for (side, parent), (x, y) in zip(
                                                                       (("last", joined[:-1]), ("first", joined[1:])), levels)]}
                counts[orientation] += 1
    return joints, dict(counts)


def anchor(word, start):
    """Lift a path into the universal tree rooted at its chosen occurrence."""
    root = (word[start],)
    forward = [root]
    backward = []
    for x in word[start + 1:]:
        forward.append((*forward[-1], x))
    here = root
    for x in reversed(word[:start]):
        here = (*here, x)
        backward.append(here)
    return tuple(backward[::-1] + forward)


def tree_graph(nodes):
    graph = {w: [] for w in nodes}
    for w in nodes:
        if w[:-1] in graph:
            graph[w].append(w[:-1])
            graph[w[:-1]].append(w)
    assert sum(map(len, graph.values())) == 2 * (len(nodes) - 1)
    return graph


def center_code(graph, leaves):
    remaining = set(graph)
    fringe = leaves.copy()
    while len(remaining) > 2:
        remaining -= fringe
        fringe = {v for w in fringe for v in graph[w] if v in remaining
                  and sum(n in remaining for n in graph[v]) <= 1}

    def rooted(v, from_v):
        return v[-1], tuple(sorted(rooted(n, v) for n in graph[v] if n != from_v))

    return min(rooted(v, None) for v in remaining)


def sequence(a, b):
    k = 0
    for x, y in zip(a, b):
        if x != y:
            break
        k += 1
    assert k
    return tuple(a[:i] for i in range(len(a), k - 1, -1)) + tuple(b[:i] for i in range(k + 1, len(b) + 1))


def packet_occurrences(leaves, packet):
    found = set()
    for a, b in combinations(sorted(leaves), 2):
        trail = sequence(a, b)
        labels = tuple(v[-1] for v in trail)
        for i in range(len(trail) - packet.size + 1):
            j = i + packet.size
            if canonical(labels[i:j]) in packet.reads:
                found.add(frozenset(trail[i:j]))
    return found


def branch_replay(left, right, overlap, straight_count):
    """Enumerate the extremal connected unions and test uniqueness intrinsically."""
    placements = defaultdict(list)
    for y in right.phases:
        for j in range(len(y) - overlap + 1):
            placements[y[j:j + overlap]].append(frozenset(anchor(y, j)))
    counts = Counter()
    parents = Counter()
    union_codes = set()
    decompositions = 0
    for x in left.phases:
        for i in range(len(x) - overlap + 1):
            core = x[i:i + overlap]
            if core not in placements:
                continue
            u = frozenset(anchor(x, i))
            for v in placements[core]:
                assert len(u & v) == overlap
                w = u | v
                physical = tree_graph(w)
                leaves = {name for name, neighbors in physical.items() if len(neighbors) == 1}
                code = center_code(physical, leaves)
                assert code not in union_codes
                union_codes.add(code)
                decompositions += 1
                assert packet_occurrences(leaves, left) == {u}
                assert packet_occurrences(leaves, right) == {v}
                matches = [(leaf not in u, leaf not in v) for leaf in leaves]
                assert (True, True) not in matches and {(True, False), (False, True)} <= set(matches)
                parents.update("left_only" if a else "right_only" if b else "neither" for a, b in matches)
                counts[len(leaves)] += 1
    assert sum(counts.values()) == decompositions == len(union_codes)
    assert counts[2] == straight_count
    return {"all_maximal_phase_placements": decompositions, "distinct_deck_classes": len(union_codes),
            "counts_by_number_of_deletion_parents": dict(sorted(counts.items())),
            "deletion_parent_packet_ancestry": dict(sorted(parents.items())),
            "one_embedding_of_each_release_per_union": True}


def test(left, right, branches=False):
    for packet in (left, right):
        release(packet)
    overlap = longest_common(left, right)
    assert overlap == 2 * min(left.spacing, right.spacing) - 3
    assert common(left, right, overlap) == {canonical(w) for w in common(left, right, overlap, allow_reverse=False)}
    assert not (set(windows(left.period, 2)) & {w[::-1] for w in windows(right.period, 2)})
    originals, counts = straight(left, right, overlap)
    j, k = left.size // (2 * left.spacing), right.size // (2 * right.spacing)
    mark_choices = (j - 1) * (k - 1) + int(left.exceptional == right.exceptional)
    birth = left.size + right.size - overlap
    assert sum(counts.values()) == len(originals) == 2 * mark_choices
    expected = mark_choices * (left.size - overlap + 1) * (right.size - overlap + 1)
    outcome = {"left": release(left), "right": release(right), "longest_overlap": overlap,
               "longest_words_up_to_reversal": [" ".join(w) for w in sorted(common(left, right, overlap))],
               "first_joint_size": birth, "first_joint_age": birth - 1,
               "delays_from_the_two_releases": [birth - left.size, birth - right.size],
               "straight_examples": len(originals), "straight_by_orientation": counts,
               "straight_examples_sha256": digest("\n".join(" ".join(w) for w in sorted(originals))),
               "one_witness_of_each_orientation": [next(v for v in originals.values() if v["orientation"] == label)
                                                  for label in ("left_then_right", "right_then_left")],
               "phase_placement_formula": expected}
    if branches:
        trial = branch_replay(left, right, overlap, len(originals))
        assert trial["distinct_deck_classes"] == expected
        outcome["all_earliest_unions_replayed"] = trial
    return outcome


def study(pilot):
    bootstrap = literal_source(1 if pilot else 3)
    rows = [test(Packet(8, 32), Packet(12, 48), branches=not pilot)]
    if not pilot:
        rows.extend(test(Packet(8, m), Packet(12, n)) for m, n in ((96, 96), (48, 144), (144, 48)))
        rows.append(test(Packet(8, 48), Packet(12, 48), branches=True))
        rows.extend(test(Packet(12, m), Packet(16, n), branches=(m, n) == (48, 64))
                    for m, n in ((48, 64), (96, 96)))
        alternate = test(Packet(8, 32), Packet(12, 48, "b2"), branches=True)
        assert alternate["first_joint_size"] == rows[0]["first_joint_size"]
        assert alternate["straight_examples"] == rows[0]["straight_examples"] - 2
    return {"physical_source_replay": bootstrap, "registered_packet_comparisons": rows,
            "third_mark_variant": None if pilot else alternate}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--pilot", action="store_true")
    print(json.dumps(study(cli.parse_args().pilot), indent=2))
