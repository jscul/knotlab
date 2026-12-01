"""Find the earlier paired laws as unordered subsets of raw laws after arbitrary renaming."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from pathlib import Path
import resource
from time import perf_counter

from replay_growth import grow, iter_saved, replay


HERE = Path(__file__).resolve().parent


def key(row):
    return tuple(sorted(row))


def laws(names):
    a, b, c, u0, v0, *later = names
    pairs = [(u0, v0)] + list(zip(later[::2], later[1::2]))
    yield (a, b, c)
    yield (b, u0, v0)
    for t in range(1, len(pairs)):
        for j in range(2):
            loose = pairs[t - 1][j]
            taken = a if t == 1 else pairs[t - 2][1 - j]
            yield (loose, taken, pairs[t][j])


def displays(names):
    """The earlier sign pairs, in the distinguished names of this copy."""
    a, b, c, *data = names
    pairs = list(zip(data[::2], data[1::2]))
    end = len(pairs)
    for s in range(2):
        def picked(t, arm):
            return pairs[t][arm ^ (t % 2)]
        common = key((*pairs[3], picked(6, s)))
        fixed = key((*pairs[1], c))
        for i, j, k in product(range(6, end), range(7, end), range(8, end)):
            if i == k:
                continue
            first = key((common, fixed, key((*pairs[2], picked(i, 1 - s)))))
            second = key((
                common, key((*pairs[4], picked(j, s))),
                key((*pairs[5], picked(k, 1 - s))),
            ))
            yield tuple(sorted((first, second)))


def prefix_matches(rows):
    """Enumerate injective maps, modulo interchanging both arms at every level."""
    threes = frozenset(key(row) for row in rows if len(row) == 3)
    at = defaultdict(list)
    third = defaultdict(list)
    for triple in sorted(threes):
        for x in triple:
            at[x].append(triple)
            other = tuple(t for t in triple if t != x)
            third[other].append(x)

    def extend(names, used):
        yield names
        u, v = names[-2:]
        take_u, take_v = (names[0], names[0]) if len(names) == 5 else (names[-3], names[-4])
        for fresh_u in third.get(key((u, take_u)), ()):
            if fresh_u in used:
                continue
            for fresh_v in third.get(key((v, take_v)), ()):
                if fresh_v == fresh_u or fresh_v in used:
                    continue
                yield from extend(names + (fresh_u, fresh_v), used | {fresh_u, fresh_v})

    for anchor in sorted(threes):
        for a, b, c in permutations(anchor):
            for second in at[b]:
                if a in second or c in second:
                    continue
                u, v = (x for x in second if x != b)
                names = (a, b, c, u, v)
                yield from extend(names, set(names))


def birth_records(growth, last_round):
    by_id = {}
    for t, stage in growth.stages.items():
        if t > last_round:
            break
        for birth in stage.births:
            by_id[birth["id"]] = (t, birth)
    return by_id


def check_births(names, at_row, n_start, by_id):
    pattern = list(laws(names))
    if not any(i < n_start for i in at_row[key(pattern[0])]):
        return False
    earlier = {i for i in at_row[key(pattern[1])] if i < n_start}
    if not earlier:
        return False
    parents = [earlier, earlier]
    for offset, (loose, taken, fresh) in enumerate(pattern[2:]):
        level, arm = 1 + offset // 2, offset % 2
        next_parents = set()
        for i in at_row[key((loose, taken, fresh))]:
            if i not in by_id:
                continue
            t, birth = by_id[i]
            if (t == level and birth["kind"] == "offshoot" and
                len(birth["parents"]) == 1 and birth["parents"][0] in parents[arm] and
                birth["loose"] == [loose] and birth["rule_takes"] == [taken]
                and birth["fresh"] == [fresh]):
                next_parents.add(i)
        if not next_parents:
            return False
        parents[arm] = next_parents
    return True


def inspect(growth, t):
    stage = growth.stages[t]
    at_row = defaultdict(list)
    for i, row in enumerate(stage.rows):
        at_row[key(row)].append(i)
    by_id = birth_records(growth, t)
    counts, born = Counter(), Counter()
    longest = ()
    full = []
    for names in prefix_matches(stage.rows):
        level = (len(names) - 5) // 2
        counts[level] += 1
        came_from_starts = check_births(names, at_row, stage.n_start, by_id)
        if came_from_starts:
            born[level] += 1
        if len(names) > len(longest):
            longest = names
        if level >= 8:
            mapped = list(laws(names))
            assert len(set(names)) == len(names) and all(key(law) in at_row for law in mapped)
            full.append({
                "level": level,
                "a_b_c_then_pairs": names,
                "stage_law_indices": [at_row[key(row)] for row in mapped],
                "from_recorded_births": came_from_starts,
                "earlier_named_pairs": len(set(displays(names))),
            })
    return {
        "stage_hash": stage.stage_hash,
        "level_counts": dict(sorted(counts.items())),
        "maximum_level": max(counts, default=-1),
        "longest_names": longest,
        "from_start_laws_and_registered_births": dict(sorted(born.items())),
        "maximum_level_from_births": max(born, default=-1),
        "level_eight_or_more": full,
    }


def controls():
    growth = grow(1598, rounds=8)
    positive = inspect(growth, 8)
    matches = positive["level_eight_or_more"]
    assert len(matches) == 1 and matches[0]["from_recorded_births"]
    assert matches[0]["earlier_named_pairs"] == 8
    named = matches[0]["a_b_c_then_pairs"]
    # Reverse names and order; add a separate larger law. No order or size equality is required.
    shuffle = lambda x: 5 * (100 - x) + 7
    isolated = tuple(tuple(shuffle(x) for x in row) for row in reversed(list(laws(named))))
    embedded = isolated[::2] + ((601, 602, 603, 604),) + isolated[1::2]
    hits = [n for n in prefix_matches(embedded) if len(n) >= 21]
    assert len(hits) == 1
    assert {key(row) for row in laws(hits[0])} == {key(row) for row in isolated}
    damaged = embedded[:-1]
    assert all(len(n) < 21 for n in prefix_matches(damaged))
    return {
        "newest_control_census_entry": 1598, "round": 8,
        "copy": matches[0], "renamed_laws_in_shuffled_larger_stage": len(hits),
        "copies_after_one_paired_law_removed": 0,
    }


def positive_rows():
    return sorted((row for row in iter_saved(("W1", "ROUTES"))
                   if any(rr.get("sign pairs", 0) for rr in row.get("rounds", ()))),
                  key=lambda r: (r["mode"], r["start"], r["history"]))


def history_result(row):
    growth = replay(row)
    positives = [s["round"] for s in row["rounds"] if s.get("sign pairs", 0)]
    last = max(growth.stages)
    final = growth.stages[last].rows
    assert all(final[:len(stage.rows)] == stage.rows for stage in growth.stages.values())
    tested = {t: inspect(growth, t) for t in sorted({*positives, last})}
    changed = [take.round for take in growth.takes if take.chosen != len(take.candidates) - 1]
    return {
        "mode": row["mode"], "census_entry": row["start"], "history": row["history"],
        "scheduled_positive_rounds": positives,
        "nonnewest_choices": len(changed), "first_nonnewest_round": min(changed, default=None),
        "nonnewest_through_first_scheduled_sign": sum(t <= positives[0] for t in changed),
        "last_round": last, "stages": tested,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    start = perf_counter()
    checked = controls()
    cases = positive_rows()
    results = [history_result(row) for row in cases[:args.limit]]
    first_levels, final_levels, final_birth_levels = Counter(), Counter(), Counter()
    for r in results:
        first_levels[r["stages"][r["scheduled_positive_rounds"][0]]["maximum_level"]] += 1
        final = r["stages"][r["last_round"]]
        final_levels[final["maximum_level"]] += 1
        final_birth_levels[final["maximum_level_from_births"]] += 1
    output = {
        "coverage": {"scheduled_positive_histories": len(cases), "tested": len(results)},
        "controls": checked, "at_first_scheduled_sign_maximum_level": dict(first_levels),
        "at_final_round_maximum_level": dict(final_levels),
        "at_final_round_maximum_level_from_start_births": dict(final_birth_levels),
        "cases": results, "seconds": round(perf_counter() - start, 4),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({k: v for k, v in output.items() if k not in ("controls", "cases")}))


if __name__ == "__main__":
    main()
