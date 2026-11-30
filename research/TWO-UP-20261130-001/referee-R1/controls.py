"""Reconstruct the two small witnesses and the four-copy control exactly."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations, islice, product
from math import prod
from pathlib import Path
from time import perf_counter


BITS = (0, 1)
TRIPLES = tuple(product(BITS, repeat=3))
T3 = ((4, 5, 10), (7, 11, 12), (2, 3, 8))
T4 = ((1, 2, 3), (0, 6), (4, 7, 8))
COPIES = ((0, 1), (2, 3)), ((0, 3), (1, 2)), ((0, 2), (1, 3))
DEFINING = tuple((i, 2 + j, 4 + k) for i, j, k in TRIPLES if i == (j ^ k))
OTHER = tuple((i, 2 + j, 4 + k) for i, j, k in TRIPLES if i != (j ^ k))
CONNECTORS = (4, 9, 14)
NAMES = ("P0", "P1", "Q0", "Q1", "R0", "R1")


def support(knot):
    return (2 * knot, 2 * knot + 1, 2 * knot + 2)


def word(row):
    return "".join(map(str, row))


def counts(rows):
    return dict(sorted((word(row), count) for row, count in rows.items()))


def take(row, indices):
    return tuple(row[i] for i in indices)


def agreements(state, carriers):
    return tuple(int(all(state[i] == state[carrier[0]] for i in carrier)) for carrier in carriers)


def chain_rows(length, kept):
    """Extend by both new distinctions, retaining the shared value from the preceding knot."""
    rows = [(0,), (1,)]
    for k in range(length):
        rows = [
            row + (private, right)
            for row in rows
            for private, right in product(BITS, repeat=2)
            if k not in kept or len({row[-1], private, right}) > 1
        ]
    return rows


def pair_counts(words):
    return [len({take(state, pair) for state in words}) for pair in combinations(range(3), 2)]


def image(rows, readers):
    return Counter(readers(row) for row in rows)


def fibres(rows, key, value):
    outputs = defaultdict(set)
    for row in rows:
        outputs[key(row)].add(value(row))
    return {
        "fixed": {word(key): next(iter(bits)) for key, bits in sorted(outputs.items()) if len(bits) == 1},
        "open": [word(key) for key, bits in sorted(outputs.items()) if len(bits) == 2],
    }


def small_check(length, carriers):
    kept = set(range(length))
    rows = chain_rows(length, kept)
    reading = lambda row: agreements(row, carriers)
    words = image(rows, reading)
    reading_at_knot = [
        [fibres(rows, lambda row: take(row, support(k)), lambda row: reading(row)[j]) for k in range(length)]
        for j in range(3)
    ]
    deletions = [image(chain_rows(length, kept - {k}), reading) for k in range(length)]
    necessary = [k for k, after in enumerate(deletions) if after.keys() - words.keys()]
    minimal = image(chain_rows(length, set(necessary)), reading)
    assert minimal.keys() == words.keys()
    all_pairs_free = pair_counts(words) == [4, 4, 4]
    raw_fields = {
        "knots": length,
        "carriers": [list(carrier) for carrier in carriers],
        "missing": [word(missing) for missing in TRIPLES if missing not in words],
        "pairs free": all_pairs_free,
        "read at a knot": [any(not f["open"] for f in per_knot) for per_knot in reading_at_knot],
        "laws needed": necessary,
    }
    at_two_places = {
        k for k in kept if any(len(set(support(k)) & set(carrier)) >= 2 for carrier in carriers)
    }
    direct_states = [row for row in chain_rows(length, at_two_places) if reading(row) == (1, 1, 1)]
    controls = {
        "states": len(rows),
        "word counts": counts(words),
        "pair word counts": pair_counts(words),
        "single source knot fibres": reading_at_knot,
        "single deletions word counts": [counts(after) for after in deletions],
        "minimal source word counts": counts(minimal),
        "laws acting on two places of a carrier": sorted(at_two_places),
        "111 states with only those laws": len(direct_states),
    }
    if length == 6:
        assert at_two_places == {1, 2, 5}
        assert direct_states and all(len(set(take(row, support(3)))) == 1 for row in direct_states)
        assert (1, 1, 1) not in image(chain_rows(length, at_two_places | {3}), reading)
        controls["111 states with those laws and K3"] = 0
        controls["111 example with only those laws"] = word(direct_states[0])
        controls["sets reached directly by carriers"] = [
            sorted(set(carrier) | {
                x for k in at_two_places
                if len(set(carrier) & set(support(k))) == 2
                for x in support(k)
            })
            for carrier in carriers
        ]
    return raw_fields, controls


def translated_carriers(copies):
    return tuple(tuple(10 * c + x for x in carrier) for c in range(copies) for carrier in T4)


def local_blocks(copies, deleted):
    return [chain_rows(4, {k for k in range(4) if 5 * c + k not in deleted}) for c in range(copies)]


def product_counts(copies, deleted):
    block_counts = [image(rows, lambda row: agreements(row, T4)) for rows in local_blocks(copies, deleted)]
    assert all(value % 2 == 0 for block in block_counts for value in block.values())
    multiplier = 2 * prod(4 if k in deleted else 3 for k in CONNECTORS[:copies - 1])
    result = Counter()
    for words in product(*(block.items() for block in block_counts)):
        flat = tuple(bit for local, _ in words for bit in local)
        result[flat] = multiplier * prod(count // 2 for _, count in words)
    return result


def lower_indices(triad):
    return tuple(3 * c + t // 2 for t in triad for c in COPIES[t // 2][t % 2])


def lower_bonds():
    return tuple(tuple(range(3 * c, 3 * c + 3)) for c in range(4))


def third_row(row):
    return tuple(int(all(take(row, (3 * c + t for c in pair)))) for t, pairs in enumerate(COPIES) for pair in pairs)


def top_row(row, both, dropped=None):
    values = []
    for t in range(3):
        pair = take(row, (2 * t, 2 * t + 1))
        if t != both:
            values.append(int(any(pair)))
        elif dropped is None:
            values.append(int(all(pair)))
        else:
            values.append(pair[1 - dropped])
    return tuple(values)


def projection(weighted, reading):
    result = Counter()
    for row, count in weighted.items():
        result[reading(row)] += count
    return result


def completion(left, right):
    return {private for private in BITS if len({left, private, right}) > 1}


def essential_flips():
    """Keep all three connector values fixed while one carrier member flips."""
    block = local_blocks(1, set())[0]
    allowed = set(block)
    reading = {row: agreements(row, T4) for row in block}
    certificates = []
    for both, family in product(range(3), repeat=2):
        for c in range(4):
            family_pair = next(pair for pair in COPIES[family] if c in pair)
            values = {other: int(family == both or other in family_pair) for other in range(4)}
            base = [next(row for row in block if reading[row][family] == values[other]) for other in range(4)]
            for x in T4[family]:
                for before in block:
                    after = before[:x] + (1 - before[x],) + before[x + 1:]
                    if after in allowed and reading[before][family] != reading[after][family]:
                        break
                else:
                    raise AssertionError((family, c, x))
                packed = [base[:c] + [side] + base[c + 1:] for side in (before, after)]
                gap = []
                for i in range(3):
                    common = completion(packed[0][i][-1], packed[0][i + 1][0])
                    common &= completion(packed[1][i][-1], packed[1][i + 1][0])
                    gap.append(min(common))
                states = [tuple(bit for i, row in enumerate(parts) for bit in row + tuple(gap[i:i + 1])) for parts in packed]
                assert [i for i in range(39) if states[0][i] != states[1][i]] == [10 * c + x]
                assert all(len(set(take(row, support(k)))) > 1 for row in states for k in range(19))
                outputs = [top_row(third_row(agreements(row, translated_carriers(4))), both)[family] for row in states]
                assert set(outputs) == {0, 1}
                certificates.append({
                    "top both": "PQR"[both], "top reading": "PQR"[family],
                    "changed distinction": 10 * c + x, "states": [word(row) for row in states], "outputs": outputs,
                })
    return certificates


def set_partitions(items, size):
    if not items:
        yield ()
        return
    for start in combinations(items[1:], size - 1):
        group = (items[0],) + start
        rest = tuple(x for x in items if x not in group)
        for partition in set_partitions(rest, size):
            yield (group,) + partition


def three_agreement_layouts(size):
    items = tuple(range(size))
    if size == 9:
        yield from set_partitions(items, 3)
        return
    for pair in combinations(items, 2):
        for left, right in set_partitions(tuple(x for x in items if x not in pair), 3):
            yield pair, left, right
    for common in items:
        other = tuple(x for x in items if x != common)
        for outside in combinations(other, 3):
            rest = tuple(x for x in other if x not in outside)
            for left, right in set_partitions(rest, 2):
                yield outside, left + (common,), right + (common,)


def mask(rows, predicate):
    return int.from_bytes(bytes(int(predicate(row)) for row in rows), "little")


def cells(columns, universe):
    return tuple(
        prod_mask(universe, (column if target else universe ^ column for column, target in zip(columns, state)))
        for state in TRIPLES
    )


def prod_mask(universe, columns):
    for column in columns:
        universe &= column
    return universe


def determines(parts, target, universe):
    return all(not (part & target and part & (universe ^ target)) for part in parts)


def stage_agreement_locality(pilot):
    """Any candidate for Q must see all eight essential distinctions."""
    checked = {}
    for size in (8, 9):
        rows = tuple(product(BITS, repeat=size))
        universe = mask(rows, lambda row: True)
        columns = {carrier: mask(rows, lambda row: agreements(row, (carrier,))[0]) for width in (2, 3)
                   for carrier in combinations(range(size), width)}
        equalities = tuple(columns[(2 * i, 2 * i + 1)] for i in range(4))
        targets = (prod_mask(universe, equalities), (equalities[0] & equalities[3]) | (equalities[1] & equalities[2]))
        stats = {"disjoint": 0, "overlapping": 0, "determines AND-of-ANDs": 0, "determines OR-of-ANDs": 0}
        options = three_agreement_layouts(size)
        for layout in islice(options, 25) if pilot else options:
            stats["disjoint" if sum(map(len, layout)) == size else "overlapping"] += 1
            partition = cells([columns[tuple(sorted(carrier))] for carrier in layout], universe)
            stats["determines AND-of-ANDs"] += determines(partition, targets[0], universe)
            stats["determines OR-of-ANDs"] += determines(partition, targets[1], universe)
        checked[str(size)] = stats
    return checked


def repackaged_locality(rows, pilot):
    """All three pairs of disjoint inputs selected from the twelve given agreements."""
    universe = mask(rows, lambda row: True)
    lower = [mask(rows, lambda row: row[i]) for i in range(12)]
    columns = {pair: (lower[pair[0]] & lower[pair[1]], lower[pair[0]] | lower[pair[1]])
               for pair in combinations(range(12), 2)}
    targets = [mask(rows, lambda row: top_row(third_row(row), both)[family])
               for both, family in product(range(3), repeat=2)]
    stats = {"clauses": 0, "triples": 0, "pairwise free proper images": 0,
             "determining pairwise free proper images by top role": [0] * 9}
    selections = combinations(range(12), 6)
    for six in islice(selections, 12) if pilot else selections:
        for pairing in set_partitions(six, 2):
            for choices in TRIPLES:
                stats["triples"] += 1
                partition = cells([columns[pair][choice] for pair, choice in zip(pairing, choices)], universe)
                present = [v for v, cell in zip(TRIPLES, partition) if cell]
                if len(present) == 8 or pair_counts(present) != [4, 4, 4]:
                    continue
                stats["pairwise free proper images"] += 1
                stats["clauses"] += len(present) == 7
                for j, target in enumerate(targets):
                    stats["determining pairwise free proper images by top role"][j] += determines(partition, target, universe)
    return stats


def counterfeit(pilot):
    carriers = translated_carriers(4)
    assert len(set().union(*map(set, carriers))) == sum(map(len, carriers)) == 32
    double_counts = product_counts(2, set())
    assert double_counts == image(chain_rows(9, set(range(9))), lambda row: agreements(row, translated_carriers(2)))
    weighted = product_counts(4, set())
    assert sum(weighted.values()) == 2 * 3**19
    expected = {row for row in product(BITS, repeat=12) if all(take(row, bond) != (1, 1, 1) for bond in lower_bonds())}
    assert weighted.keys() == expected
    lower_views = {
        f"copy {c}": counts(projection(weighted, lambda row: take(row, bond)))
        for c, bond in enumerate(lower_bonds())
    }
    middle = projection(weighted, third_row)
    abstract = {row for row in product(BITS, repeat=6) if all(take(row, triad) != (1, 1, 1) for triad in DEFINING)}
    assert middle.keys() == abstract
    middle_views = {}
    for triad in combinations(range(6), 3):
        present = projection(middle, lambda row: take(row, triad))
        source = lower_indices(triad)
        middle_views[" ".join(take(NAMES, triad))] = {
            "word counts": counts(present), "pair word counts": pair_counts(present),
            "lower bonds on its six readings": [c for c, bond in enumerate(lower_bonds()) if set(bond) <= set(source)],
        }

    top_roles = {}
    for both in range(3):
        top = lambda row: top_row(third_row(row), both)
        top_roles["PQR"[both]] = {
            "top word counts": counts(projection(weighted, top)),
            "top pair word counts": pair_counts(projection(weighted, top)),
            "111 with either reading of top both dropped": [
                projection(weighted, lambda row: top_row(third_row(row), both, dropped))[(1, 1, 1)] for dropped in BITS
            ],
            "111 with top both replaced by either": sum(count for row, count in middle.items() if all(
                any(take(row, (2 * t, 2 * t + 1))) for t in range(3))),
            "at defining third-layer relations": [
                [fibres(weighted, lambda row: take(third_row(row), triad), lambda row: top(row)[t]) for t in range(3)]
                for triad in DEFINING
            ],
            "at the six agreements of each defining third-layer relation": [
                [fibres(weighted, lambda row: take(row, lower_indices(triad)), lambda row: top(row)[t]) for t in range(3)]
                for triad in DEFINING
            ],
            "at defining lower bonds": [
                [fibres(weighted, lambda row: take(row, bond), lambda row: top(row)[t]) for t in range(3)]
                for bond in lower_bonds()
            ],
            "111 after deleting each abstract lower clause": [sum(
                1 for row in product(BITS, repeat=12) if top(row) == (1, 1, 1) and all(
                    take(row, bond) != (1, 1, 1) for j, bond in enumerate(lower_bonds()) if j != removed))
                for removed in range(4)
            ],
            "111 after deleting each abstract third-layer clause": [sum(
                1 for row in product(BITS, repeat=6) if top_row(row, both) == (1, 1, 1) and all(
                    take(row, triad) != (1, 1, 1) for j, triad in enumerate(DEFINING) if j != removed))
                for removed in range(4)
            ],
        }

    deletions = {}
    for k in range(19):
        after = product_counts(4, {k})
        assert sum(after.values()) == 2 * 3**18 * 4
        after_mid = projection(after, third_row)
        deletions[str(k)] = {
            "third-layer 111": [projection(after_mid, lambda row: take(row, triad))[(1, 1, 1)] for triad in DEFINING],
            "top 111 by role": [projection(after_mid, lambda row: top_row(row, both))[(1, 1, 1)] for both in range(3)],
        }
    necessary = [int(k) for k, result in deletions.items() if any(result["top 111 by role"])]
    minimal = product_counts(4, set(range(19)) - set(necessary))
    assert minimal.keys() == weighted.keys()
    lower_locality = {
        name: [fibres(weighted, lambda row: take(row, bond), lambda row: third_row(row)[t]) for bond in lower_bonds()]
        for t, name in enumerate(NAMES)
    }
    assert all(f["open"] for per_name in lower_locality.values() for f in per_name)
    for role in top_roles.values():
        assert role["top pair word counts"] == [4, 4, 4] and "111" not in role["top word counts"]
        assert len(role["top word counts"]) == 7
        for key in ("at defining third-layer relations", "at defining lower bonds",
                    "at the six agreements of each defining third-layer relation"):
            assert all(f["open"] for per_relation in role[key] for f in per_relation)
    return {
        "knots": 19, "raw states": sum(weighted.values()), "distinct lower words": len(weighted),
        "lower carriers": carriers, "lower word counts at two copies": len(double_counts),
        "two-copy raw states checked directly": sum(double_counts.values()),
        "lower bond word counts": lower_views,
        "defining third-layer triples": [take(NAMES, triad) for triad in DEFINING],
        "other arrangement triples": [take(NAMES, triad) for triad in OTHER],
        "third-layer word counts": counts(middle), "third-layer triples": middle_views,
        "third-layer readings at defining lower bonds": lower_locality,
        "top roles": top_roles, "source law deletions": deletions,
        "minimal source laws": necessary, "minimal source lower words": len(minimal),
        "essential single-distinction flips": essential_flips(),
        "arbitrary raw three-agreement locality for Q": stage_agreement_locality(pilot),
        "regrouped third-layer triples on the twelve supplied agreements": repackaged_locality(tuple(weighted), pilot),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="limit the two larger control enumerations")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    archive = json.loads((Path(__file__).resolve().parent.parent / "out/checks.json").read_text())
    t3, t3_extra = small_check(6, T3)
    t4, t4_extra = small_check(4, T4)
    raw = {"T3 closing through a knot": t3, "T4 one copy of the counterfeit": t4}
    assert raw == archive
    result = {
        "raw checks": raw, "T3 added controls": t3_extra, "T4 added controls": t4_extra,
        "19-knot counterfeit": counterfeit(args.pilot), "pilot": args.pilot,
    }
    if args.output is not None:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(f"Verified both small checks and the 19-knot control in {perf_counter() - started:.2f} seconds.")
    print(json.dumps({key: result["19-knot counterfeit"][key] for key in (
        "minimal source laws", "arbitrary raw three-agreement locality for Q",
        "regrouped third-layer triples on the twelve supplied agreements",
    )}, indent=2))


if __name__ == "__main__":
    main()
