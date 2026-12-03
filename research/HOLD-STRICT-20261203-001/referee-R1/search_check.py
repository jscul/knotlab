"""Try mixed private and tower pairs for the nine-member C block at height three."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from gate import check_gate, prefix_gates
from tower import COMPACT_LISTS, Readings, certificate_covers, chains, groups, parts


def key(knot):
    return tuple(sorted(knot))


def build(kind, positions, whole, complete_ab=False):
    base, _, outputs, private = parts(all_inputs=complete_ab)
    a, b, c = groups(3)
    target = outputs[2]
    fitting = [p for p in range(27) if p // 9 in (0, 2)]
    covers = certificate_covers()
    available = max(x for part in private[:2] for knot in part for x in knot) + 1
    fresh_rows = []

    def fresh(cover):
        i = available + 2 * len(fresh_rows)
        pair = (i, i + 1)
        fresh_rows.append((pair, covers[cover]))
        return pair

    if kind == "replace":
        by_suffix = {p % 9: p for p in positions}
        if len(by_suffix) != len(positions) or set(positions) - set(fitting):
            raise ValueError("choose at most one fitting tower row per certificate")
        pairs = [(a[by_suffix[j]], b[by_suffix[j]]) if j in by_suffix else fresh(j)
                 for j in range(9)]
        lists = COMPACT_LISTS
    elif kind in ("interleave", "fixed"):
        # Both lists begin with one fresh pair. On the first list an agreeing
        # original row can interrupt the forced alternating labels. To make the
        # row pivotal for the majority reading, alternate the A/B roles in each
        # nine-member original block before it, with the reverse roles after it.
        # A break between the two original blocks gives opposite block readings.
        if list(positions) not in ([], [1]):
            raise ValueError("the tested construction places one fresh pair after every tower pair")
        pairs = [fresh(0)]
        for p in fitting:
            j = p % 9
            pair = (a[p], b[p])
            if kind == "interleave" and j % 2 == 0:
                pair = pair[::-1]
            pairs.extend((pair, fresh(j)))
        long_list = (*range(len(pairs)), 0)
        second = [0]
        for j in (2, 3, 7, 8):
            second.append(len(pairs))
            pairs.append(fresh(j))
        lists = (long_list, (*second, 0))
    else:
        raise ValueError(kind)

    # Introduce each fresh C pair with a known input. Put the fitting row knots
    # and the output knot down before the parts make them compulsory.
    births = [(a[p], b[p], target) for p in fitting]
    if whole:
        births += [outputs]
        births += [k for part in private[:2] for k in part]
    births += [(c[j], *pair) for pair, cover in fresh_rows for j in cover]
    births += [(*pair, target) for pair, _ in fresh_rows]
    births += chains(pairs, lists, target)
    base = list(map(key, base))
    births = list(dict.fromkeys(map(key, births)))
    assert set(base).isdisjoint(births)
    return base, births, outputs


def measure(base, births, outputs, whole, limit=None):
    with Readings(base + births, groups(3)) as read:
        all_laws = list(range(len(read.knots)))
        trial = list(range(len(base))) if limit is None else list(range(min(limit, len(base))))
        block = [read.layers[0][2][i] for i in (0, 3, 6)]
        top = read.layers[0][-1]
        needs = read.needed(all_laws, trial, top)
        assert read.bound(all_laws, top)
        outside = all_laws[len(base):]
        target_laws = [i for i in trial if base[i][2] in groups(3)[2][:9]]
        failed_holding = [
            i for i in target_laws if not read.equivalent(
                [j for j in all_laws if j != i], block[-1], outputs[2] + 1)
        ]
        assert set(needs).intersection(target_laws).issubset(failed_holding)
        second_block = [read.layers[0][2][i] for i in (2, 5, 6)]
        def words(considered, names):
            return ["".join(map(str, w)) for w in read.words(considered, names)]
        return {
            "checked": len(trial), "needed": len(needs),
            "spare per crossing": sorted(Counter(i // 36 for i in set(trial) - set(needs)).items()),
            "held": [read.equivalent(all_laws, block[i], outputs[i] + 1)
                     for i in ((0, 1, 2) if whole else (2,))],
            "top words": words(all_laws, top),
            "crossing words": words(all_laws, block),
            "crossings bound by outside alone": [read.bound(outside, block),
                                                  read.bound(outside, second_block)],
            "output triple bound without tower or written output knot": read.bound(
                [j for j in outside if read.knots[j] != key(outputs)],
                [x + 1 for x in outputs]) if whole else None,
            "affected laws tested for stable holding": len(target_laws),
            "deletions breaking C holding": [list(base[i]) for i in failed_holding],
        }


def gates(base, births, mode):
    if mode == "omit":
        return {}
    start = perf_counter()
    states = list(prefix_gates(base, births)) if mode == "prefix" else []
    end = states[-1] if states else check_gate(base + births, stop_on_failure=(mode == "first"))
    result = {"passed": end.passed, "complete": end.complete, "ties": list(end.ties),
              "mixed": list(end.bonds), "missing": list(end.missing),
              "gate seconds": round(perf_counter() - start, 3)}
    if states:
        assert len(states) == len(births)
        result["prefixes"] = len(states)
        result["refused prefixes"] = [i for i, state in enumerate(states, 1) if not state.passed]
    return result


def run(kind, positions=(), whole=False, mode="omit", limit=None, complete_ab=False):
    start = perf_counter()
    base, births, outputs = build(kind, positions, whole, complete_ab)
    earlier = {x for knot in base for x in knot}
    pairs = {pair for knot in base for pair in combinations(knot, 2)}
    shared = Counter()
    shared_pair = 0
    for knot in births:
        shared[len(earlier.intersection(knot))] += 1
        new_pairs = list(combinations(knot, 2))
        shared_pair += int(any(pair in pairs for pair in new_pairs))
        earlier.update(knot)
        pairs.update(new_pairs)
    data = {"kind": kind, "positions": list(positions), "whole crossing": whole,
            "complete A and B": complete_ab, "outside knots": len(births),
            "distinctions": len(earlier), "pairs of distinctions": comb(len(earlier), 2),
            "triples of distinctions": comb(len(earlier), 3),
            "births by number of earlier distinctions": dict(shared),
            "births sharing a pair in an earlier knot": shared_pair}
    data.update(measure(base, births, outputs, whole, limit))
    data["gate"] = gates(base, births, mode)
    data["seconds"] = round(perf_counter() - start, 3)
    return data


def record():
    cases = [
        ("private nine-pair parts", "replace", (), True, False, "prefix"),
        ("one of nine C pairs from the tower", "replace", (1,), True, False, "prefix"),
        ("interleaved C only", "interleave", (1,), False, False, "prefix"),
        ("interleaved C with nine-certificate A and B", "interleave", (1,), True, False, "all"),
        ("same ordering with fixed A and B roles", "fixed", (1,), True, True, "all"),
        ("interleaved C with all 27 certificates on A and B", "interleave", (1,), True, True, "prefix"),
    ]
    result = {"zero-based tower law order": "tower.py tower(3)",
              "question": "Hold the selected layer-two C reading in one height-three tower with fewer than 72 spare laws at its top.",
              "search": "Deterministic finite constructions. Each whole crossing uses the A, B and C blocks with first letter zero.",
              "stop": "A holding of all three readings that keeps all 216 tower laws needed and passes every birth.",
              "scope": "No frequency measured. Other sizes, blocks, and minimum birth counts were not run."}
    rows = []
    for label, kind, positions, whole, complete_ab, mode in cases:
        trial = run(kind, positions, whole, "omit", 6, complete_ab)
        row = run(kind, positions, whole, mode, None, complete_ab)
        row["construction"] = label
        row["pilot first six deletions in seconds"] = trial["seconds"]
        rows.append(row)
    result["rows"] = rows
    result["peak resident KiB"] = getrusage(RUSAGE_SELF).ru_maxrss
    path = Path(__file__).with_name("search_counts.json")
    path.write_text(json.dumps(result, indent=1) + "\n")
    return [{"construction": r["construction"], "needed": r["needed"],
             "gate": r["gate"]["passed"], "prefixes": r["gate"].get("prefixes")}
            for r in rows]


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--kind", choices=["replace", "interleave", "fixed"], default="replace")
    parser.add_argument("--rows", type=int, nargs="*", default=[])
    parser.add_argument("--whole", action="store_true")
    parser.add_argument("--complete-ab", action="store_true")
    parser.add_argument("--gate", choices=["omit", "first", "all", "prefix"], default="omit")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    outcome = record() if args.record else run(
        args.kind, args.rows, args.whole, args.gate, args.limit, args.complete_ab)
    print(json.dumps(outcome))
