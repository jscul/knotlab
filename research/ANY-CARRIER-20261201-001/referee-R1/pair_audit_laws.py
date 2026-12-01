"""Count exact isomorphism classes of the law lists after forgetting their reading.

The upper groups and blocks matter to the reading. The growth conditions
use only the law lists. Incidence is used here solely to test whether two
lists have the same laws after renaming their distinctions.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import networkx as nx

from pair_audit import OUT, as_laws, examine, incidences, read, representation


def make_graph(laws):
    graph = nx.Graph()
    for i, triple in enumerate(sorted(laws)):
        graph.add_edges_from((27 + i, member) for member in triple)
    return graph


def signature(graph):
    """Isomorphic graphs have the same signature. All matches need an exact test."""
    colors = {v: (v >= 27, len(graph[v])) for v in graph}
    profile = [tuple(sorted(Counter(colors.values()).items()))]
    ranks = {x: i for i, x in enumerate(sorted(set(colors.values())))}
    colors = {v: ranks[c] for v, c in colors.items()}
    while True:
        values = {v: (colors[v], tuple(sorted(colors[w] for w in graph[v]))) for v in graph}
        counts = Counter(values.values())
        profile.append(tuple(sorted(counts.items())))
        ranks = {x: i for i, x in enumerate(sorted(counts))}
        updated = {v: ranks[c] for v, c in values.items()}
        if len(counts) == len(set(colors.values())):
            nx.set_node_attributes(graph, updated, "type")
            return tuple(profile)
        colors = updated


def isomorphic(graph, laws, candidate):
    other_graph, other_laws = candidate
    rename = nx.vf2pp_isomorphism(graph, other_graph, node_label="type")
    if rename is None:
        return False
    assert all((v < 27) == (w < 27) for v, w in rename.items())
    assert {tuple(sorted(rename[x] for x in law)) for law in laws} == other_laws
    return True


def run(pilot):
    middle = read(OUT / "minimal.json")["classes"]
    binding_counts = read(OUT / "bindcheck.json")
    result = []
    buckets = defaultdict(list)
    systems = []
    size_counts = Counter()
    entry_lookup = {}
    normalized = {}
    for i, row in enumerate(middle):
        if row["size"] > 6:
            continue
        _, lookup = examine(i, row, binding_counts)
        if not lookup:
            continue
        binding = representation(row)
        through = incidences(binding)
        representatives = sorted(set(lookup.values()))
        weight = Counter(lookup.values())
        if pilot:
            # Include early and late representatives of every nonempty middle class.
            representatives = sorted(set(representatives[:5] + representatives[-5:]))
        selected = set(representatives)
        for (choice, phase), canon in lookup.items():
            if canon in selected:
                normalized[i, choice, phase] = (i, *canon)
        classes_seen = set()
        comparisons = 0
        for choice, phase in representatives:
            laws = as_laws(binding, through, choice, phase)
            graph = make_graph(laws)
            key = signature(graph)
            for s in buckets[key]:
                comparisons += 1
                if isomorphic(graph, laws, systems[s]):
                    break
            else:
                s = len(systems)
                systems.append((graph, laws))
                buckets[key].append(s)
            entry_lookup[i, choice, phase] = s
            classes_seen.add(s)
            size_counts[s] += weight[choice, phase]
        result.append({"class_index": i, "full_reading_classes_checked": len(representatives),
                       "law_list_classes_present": len(classes_seen), "exact_comparisons": comparisons})
    # Reconstruct all source identities from the law sets in the exact classes.
    by_size = {}
    for m in (4, 5, 6):
        indices = {n for n, (_, laws) in enumerate(systems) if len(laws) == 4 * m}
        class_ids = {c for c, r in enumerate(middle) if r["size"] == m}
        by_size[m] = {"reading_classes": sum(c in class_ids for c, _, _ in entry_lookup),
                      "law_list_classes": len(indices),
                      "normalized_rows": sum(size_counts[s] for s in indices)}
    return {"pilot": pilot, "by_middle_class": result, "by_size": by_size,
            "reading_classes_checked": len(entry_lookup), "law_list_classes": len(systems),
            "isomorphism_buckets": len(buckets), "normalized_rows": sum(size_counts.values()),
            "normalized_rows_per_law_list_class": dict(sorted(Counter(size_counts.values()).items())),
            "exact_comparisons": sum(row["exact_comparisons"] for row in result)}, entry_lookup, normalized


def ordering_survivors(path, pilot, entry_lookup, normalized):
    selected = set()
    for row in read(path)["rows"]:
        i = row["class_index"]
        choice = tuple(map(tuple, row["omissions"]))
        phase = sum(bit << t for t, bit in enumerate(row["parity"]))
        key = i, choice, phase
        if pilot and key not in normalized:
            continue
        assert key in normalized and key not in selected
        selected.add(key)
    reading = {normalized[key] for key in selected}
    law_ids = {entry_lookup[canon] for canon in reading}
    assert selected == {key for key, canon in normalized.items() if entry_lookup[canon] in law_ids}

    by_middle_class = {}
    for i in sorted({key[0] for key in normalized}):
        same_class = [canon for canon in reading if canon[0] == i]
        by_middle_class[i] = {"surviving_rows": sum(key[0] == i for key in selected),
                              "surviving_reading_classes": len(same_class),
                              "surviving_law_list_classes": len({entry_lookup[c] for c in same_class})}
    return {"pilot": pilot, "ordering_input": path.name, "by_middle_class": by_middle_class,
            "normalized_rows_considered": len(normalized), "surviving_rows": len(selected),
            "reading_classes_considered": len(entry_lookup), "surviving_reading_classes": len(reading),
            "law_list_classes_considered": len(set(entry_lookup.values())),
            "surviving_law_list_classes": len(law_ids),
            "order_survival_constant_within_every_law_list_class": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--ordering-survivors", type=Path,
                        help="Compute the class counts represented in an independent ordering check")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result, entry_lookup, normalized = run(args.pilot)
    if args.ordering_survivors:
        result = ordering_survivors(args.ordering_survivors, args.pilot, entry_lookup, normalized)
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
