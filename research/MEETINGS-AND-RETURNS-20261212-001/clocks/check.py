"""Read matched physical preparations, compare pure returns and count lost common children."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
earlier_path = ROOT / "research/RETURN-AND-REVISION-20261212-001/clocks/check.py"
spec = spec_from_file_location("fresh_return_checks", earlier_path)
earlier = module_from_spec(spec)
sys.modules[spec.name] = earlier
spec.loader.exec_module(earlier)


def exactly_one(items):
    item, = items
    return item


def prepare(keep_third):
    arcs = [pair for pair in earlier.ARCS if keep_third or "b2" not in pair]
    labels = sorted({v for pair in arcs for v in pair})
    names = {v: i for i, v in enumerate(labels)}
    opens = Counter()
    meetings = []
    for witness, (a, b) in enumerate(arcs, len(labels)):
        meetings.extend([(names[a], witness), (names[b], witness), (names[b], witness)])
        opens.update([names[a], names[b]])
    stars = earlier.source_from(meetings, [opens[i] for i in range(len(labels) + len(arcs))])
    return stars, names


def read_roles(stars):
    owners = defaultdict(list)
    for i, row in enumerate(stars):
        for bit in row:
            owners[bit].append(i)
    multiplicities = Counter(tuple(v) for v in owners.values() if len(v) == 2)
    original = {v for pair, n in multiplicities.items() if n > 1 for v in pair}
    connections = defaultdict(dict)
    for (u, v), count in multiplicities.items():
        if u in original and v in original:
            connections[u][v] = connections[v][u] = count
    live = {v for v in original if len(stars[v]) > sum(connections[v].values())}
    neighbors = defaultdict(set)
    forward = defaultdict(set)
    for witness in original - live:
        tail, head = sorted(connections[witness], key=connections[witness].get)
        assert connections[witness] == {tail: 1, head: 2}
        forward[tail].add(head)
        neighbors[tail].add(head)
        neighbors[head].add(tail)
    forks = {v for v in live if len(neighbors[v]) >= 3}
    v = exactly_one(v for v in forks if len(neighbors[v] & forks) == 2)
    s = exactly_one(forward[v] & forks)
    t = exactly_one((neighbors[v] & forks) - {s})
    assert v in forward[t]
    marks = (neighbors[s] & neighbors[t]) - {v}
    b0 = exactly_one(marks & forward[s] & forward[t])
    b1 = exactly_one(b for b in marks & forward[s] if t in forward[b])
    r1 = exactly_one(forward[v] - {s})
    r2 = exactly_one(forward[r1])
    r3 = exactly_one(forward[r2])
    assert forward[r3] == {v}
    roles = dict(v=v, s=s, t=t, b0=b0, b1=b1, r1=r1, r2=r2, r3=r3)
    if len(marks) == 3:
        roles["b2"] = exactly_one(marks - {b0, b1})
    assert set(roles.values()) == live
    graph = {u: {w for w in roles if roles[w] in neighbors[i]} for u, i in roles.items()}
    return roles, graph


def physical(keep_third, depth):
    stars, expected = prepare(keep_third)
    roles, graph = read_roles(stars)
    assert roles == expected
    swap = {"b0": "b1", "b1": "b0"}
    for name, neighbors in graph.items():
        assert {swap.get(n, n) for n in neighbors} == graph[swap.get(name, name)]
    receipt = {}
    parity_layers = None
    for law in ("parity", "nae"):
        earlier.certify_source(stars, law)
        frames, layers = earlier.trajectory(stars, law, depth)
        if law == "parity":
            parity_layers = layers
        else:
            assert layers == parity_layers
        for frame in frames:
            assert read_roles(frame) == (expected, graph)
            permuted = tuple(tuple(-1 - d for d in row) for row in reversed(frame))
            new_roles, new_graph = read_roles(permuted)
            assert new_roles == {v: len(frame) - 1 - i for v, i in expected.items()}
            assert new_graph == graph
        first = {frozenset(b.parents): len(b.fresh) for b in layers[0][0]}
        assert len(first) == len(layers[0][0]) == sum(map(len, graph.values())) // 2
        receipt[law] = {
            "physical_births_in_each_step": [len(births) for births, _ in layers],
            "fresh_at_v_s": first[frozenset([roles["v"], roles["s"]])],
            "fresh_at_v_r1": first[frozenset([roles["v"], roles["r1"]])],
        }
    assert receipt["parity"] == receipt["nae"]
    return graph, {"knots": len(stars), "names": len(set().union(*stars)), "laws": receipt}


def available_at_word(word, graph):
    choices = []
    for i, role in enumerate(word):
        used = set(word[max(0, i - 1):i] + word[i + 1:i + 2])
        assert used <= graph[role]
        choices.extend((i, neighbor) for neighbor in graph[role] - used)
    return set(choices)


def pure(packet, full, reduced):
    earlier.release(packet)
    full_counts, reduced_counts = set(), set()
    for w in packet.phases:
        paid, after = available_at_word(w, full), available_at_word(w, reduced)
        assert after == {(i, x) for i, x in paid if x != "b2"}
        full_counts.add(len(paid))
        reduced_counts.add(len(after))
    j = packet.size // (2 * packet.spacing)
    assert full_counts == {2 + j * (packet.spacing + 8)}
    assert reduced_counts == {2 + j * (packet.spacing + 4)}
    swapped = {earlier.canonical(tuple({"b0": "b1", "b1": "b0"}.get(x, x) for x in w))
               for w in packet.phases}
    assert (swapped == packet.reads) == (j == 2)
    return {"spacing": packet.spacing, "fresh_size": packet.size, "phases": len(packet.phases),
            "full_fresh": exactly_one(full_counts), "reduced_fresh": exactly_one(reduced_counts)}


def ancestry(packets):
    counts = Counter()
    for sender in packets:
        for receiver in packets:
            if sender == receiver:
                assert earlier.common(sender, receiver, sender.size)
                continue
            if sender.spacing == receiver.spacing:
                assert not earlier.common(sender, receiver, sender.size)
                counts["same_spacing_other_index"] += 1
            else:
                assert earlier.common(sender, receiver, 13)
                for length in (14, sender.size - 1, sender.size):
                    assert not earlier.common(sender, receiver, length)
                counts[f"spacing_{sender.spacing}_to_{receiver.spacing}"] += 1
    return dict(counts)


def deliver_in_order(first, second):
    """Write the two finite ancestry closures in the requested order."""
    built = set()
    release_positions = []
    for packet in (first, second):
        for size in range(1, packet.size + 1):
            for word in earlier.windows(packet.period, size):
                w = earlier.canonical(word)
                if w in built:
                    continue
                if size > 1:
                    assert earlier.canonical(w[1:]) in built
                    assert earlier.canonical(w[:-1]) in built
                built.add(w)
        assert packet.reads <= built
        release_positions.append(len(built))
        if packet == first:
            assert not (second.reads & built)
    return release_positions


def lost_children(left, right, pilot):
    length = earlier.longest_common(left, right)
    assert length == 13
    right_placements = defaultdict(list)
    cores = earlier.common(left, right, length, allow_reverse=False)
    for w in right.phases:
        for i in range(len(w) - length + 1):
            if w[i:i + length] in cores:
                right_placements[w[i:i + length]].append(set(earlier.anchor(w, i)))
    codes = set()
    union_count = 0
    for w in left.phases:
        for i in range(len(w) - length + 1):
            core = w[i:i + length]
            if core not in cores:
                continue
            left_points = set(earlier.anchor(w, i))
            for right_points in right_placements[core]:
                union = left_points | right_points
                assert len(union) == left.size + right.size - length
                graph = earlier.tree_graph(union)

                def rooted(point, parent):
                    descendants = sorted(rooted(q, point) for q in graph[point] if q != parent)
                    return point[-1] + "(" + "".join(descendants) + ")"

                for p in graph:
                    if p[-1] in {"s", "t"}:
                        assert all(q[-1] != "b2" for q in graph[p])
                        code = "b2(" + rooted(p, None) + ")"
                        assert code not in codes
                        codes.add(code)
                union_count += 1
                if pilot and union_count == 20:
                    return {"first_unions_examined": union_count, "distinct_lost_children": len(codes)}
    j, k = left.size // 16, right.size // 24
    assert union_count == ((j - 1) * (k - 1) + 1) * (left.size - 12) * (right.size - 12)
    assert len(codes) == union_count * (4 * j + 4 * k - 2)
    return {"first_unions_examined": union_count, "distinct_lost_children": len(codes),
            "first_size": left.size + right.size - length}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    depth = 1 if args.pilot else 3
    full, full_receipt = physical(True, depth)
    reduced, reduced_receipt = physical(False, depth)
    for law in ("parity", "nae"):
        assert full_receipt["laws"][law]["fresh_at_v_s"] == 6
        assert reduced_receipt["laws"][law]["fresh_at_v_s"] == 5
        assert full_receipt["laws"][law]["fresh_at_v_r1"] == reduced_receipt["laws"][law]["fresh_at_v_r1"] == 4
    packets = [earlier.Packet(s, 2 * s * j) for j in range(2, 3 if args.pilot else 7) for s in (8, 12)]
    report = {"physical_sources": {"full": full_receipt, "reduced": reduced_receipt},
              "pure_releases": [pure(p, full, reduced) for p in packets],
              "ordered_ancestry_checks": ancestry(packets),
              "distinct_words_in_the_two_ancestry_prefixes_including_singletons": {
                  "size_32_before_48": deliver_in_order(packets[0], packets[1]),
                  "size_48_before_32": deliver_in_order(packets[1], packets[0]),
              },
              "next_size_common_births": lost_children(packets[0], packets[1], args.pilot)}
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
