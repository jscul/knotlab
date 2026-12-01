"""Which census starts are even subcollections of the named whole targets?"""

from collections import Counter, defaultdict
from itertools import combinations, islice, permutations
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CENSUS = ROOT / "research/FORBID-EDITS-20261126-001/starts.json"


def find_starts(laws, count, lookup, limit=None):
    """With at most two holders, pair multiplicities and loose counts determine a start."""
    ids = range(len(laws))
    occurrences = Counter()
    pairs = {(i, j): (laws[i] & laws[j]).bit_count() for i, j in combinations(ids, 2)}
    subsets = combinations(ids, count)
    for group in (subsets if limit is None else islice(subsets, limit)):
        held = repeated = 0
        for i in group:
            if laws[i] & repeated:
                break
            repeated |= held & laws[i]
            held |= laws[i]
        else:
            key = tuple(pairs[pair] for pair in combinations(group, 2))
            if key in lookup:
                occurrences[lookup[key]] += 1
    return occurrences


def main():
    census = json.loads(CENSUS.read_text())
    tables = defaultdict(dict)
    ternary = defaultdict(list)
    for index, (n, shared, loose) in enumerate(census):
        degree = list(loose)
        pair = [[0] * n for _ in range(n)]
        for i, j, m in shared:
            pair[i][j] = pair[j][i] = m
            degree[i] += m
            degree[j] += m
        if set(degree) != {3}:
            continue
        ternary[n].append(index)
        for perm in permutations(range(n)):
            key = tuple(pair[i][j] for i, j in combinations(perm, 2))
            assert tables[n].setdefault(key, index) == index
    archive = json.loads((HERE.parent / "out/targets2.json").read_text())
    targets = {}
    for row in archive:
        if "roles" in row and row["stage"] not in targets:
            laws = [0] * len(row["rounds_of"])
            for key in row["roles"]:
                k, x = map(int, key.split(":"))
                laws[k] |= 1 << x
            assert all(law.bit_count() == 3 for law in laws)
            targets[row["stage"]] = laws
    by_target = {}
    pilots = {}
    for name, laws in targets.items():
        found = Counter()
        for n, lookup in tables.items():
            before = perf_counter()
            find_starts(laws, n, lookup, limit=128)
            pilots[f"{name}/{n}"] = round(perf_counter() - before, 6)
            found.update(find_starts(laws, n, lookup))
        by_target[name] = dict(qualifying_census_starts=len(found),
                               law_subsets_per_census_entry=dict(sorted(found.items())))
    any_target = set().union(*(set(r["law_subsets_per_census_entry"]) for r in by_target.values()))
    out = dict(census_starts=len(census), entirely_three_place_by_size=ternary,
               raw_census_entries_contained_in_at_least_one_target=sorted(any_target),
               target_counts=by_target, prefix_seconds=pilots)
    (HERE / "census_starts.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
