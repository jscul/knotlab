"""Check the published control readings and the recorded born-law rosters."""

import argparse
import json
import sys
from collections import defaultdict, deque
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
sys.path.insert(0, str(HERE.parents[1] / "PAIR-TOWER-20261202-001"))
from tower import T7, stage as t7_stage


T7 = tuple(T7)
N7 = ((0, 3, 6), (0, 3, 7), (0, 3, 8), (0, 4, 6), (0, 5, 6), (1, 3, 6), (2, 3, 6))
K27 = tuple(product(range(3), range(3, 6), range(6, 9)))
PATTERNS = {"T7": T7, "N7": N7, "K27": K27}
PATTERNS.update({f"T7-{i}": T7[:i] + T7[i + 1 :] for i in range(len(T7))})
ALL_CASES = [(name, height) for name in PATTERNS for height in range(1, 3 if name == "K27" else 4)]
HISTORIES = (
    "reach_h2_take_knot_bfs_0.json",
    "reach_h3_take_knot_bfs_0.json",
    "reach_h3_take_below_bfs_0.json",
    "peel1_h3_knot_0.json",
    "peel1_h3_below_0.json",
    "reach_h4_take_knot_bfs_0.json",
)
WORDS = tuple(product((0, 1), repeat=3))
CENSUS9 = tuple(product((0, 1), repeat=9))
UNEQUAL_WORDS = set(WORDS) - {(0, 0, 0), (1, 1, 1)}


def stage(pattern, height):
    if height == 1:
        return pattern, 9
    parents, n = stage(pattern, height - 1)
    laws = tuple(
        tuple(3 * prefix[g] + child[g] % 3 for g in range(3))
        for prefix in parents
        for child in pattern
    )
    return laws, 3 * n


def holds(word, law):
    a, b, c = law
    return not (word[a] == word[b] == word[c])


def read_direct(word):
    return tuple(int(sum(word[i : i + 3]) >= 2) for i in range(0, len(word), 3))


def majority_layers(n):
    levels = [tuple(range(1, n + 1))]
    clauses = []
    next_var = n + 1
    while len(levels[-1]) > 3:
        previous = levels[-1]
        current = tuple(range(next_var, next_var + len(previous) // 3))
        for offset, target in enumerate(current):
            inputs = previous[3 * offset : 3 * offset + 3]
            for bits in WORDS:
                without_bits = [-v if b else v for v, b in zip(inputs, bits)]
                clauses.append([*without_bits, target if sum(bits) >= 2 else -target])
        levels.append(current)
        next_var += len(current)
    return levels, clauses, next_var


def nae(triple):
    return [list(triple), [-v for v in triple]]


def force(triple, word):
    return [v if bit else -v for v, bit in zip(triple, word)]


def classify_base(pattern):
    states = [w for w in CENSUS9 if all(holds(w, law) for law in pattern)]
    law_set = set(pattern)
    full_correct = True
    for triple in combinations(range(9), 3):
        expected = UNEQUAL_WORDS if triple in law_set else set(WORDS)
        full_correct &= {tuple(w[v] for v in triple) for w in states} == expected
    return {
        "states": len(states),
        "faithful by exhaustive words on every triple": full_correct,
        "top words": sorted(set(map(read_direct, states))),
    }


def pair_orders(laws):
    incidence = defaultdict(list)
    for i, law in enumerate(laws):
        for pair in combinations(law, 2):
            incidence[pair].append(i)
    neighbors = [set() for _ in laws]
    for family in incidence.values():
        for i in family:
            neighbors[i].update(family)
    components = []
    seen = set()
    for start in range(len(laws)):
        if start in seen:
            continue
        order = []
        queue = deque([start])
        seen.add(start)
        while queue:
            i = queue.popleft()
            order.append(i)
            for j in sorted(neighbors[i] - seen):
                seen.add(j)
                queue.append(j)
        components.append(order)
    return components


def check_word(model, n, laws, failed, level=None, target=None):
    raw = tuple(int(lit > 0) for lit in model[:n])
    assert all(abs(lit) == i for i, lit in enumerate(model[:n], 1))
    assert [i for i, law in enumerate(laws) if not holds(raw, law)] == failed
    if target is not None:
        word = raw
        for _ in range(level):
            word = read_direct(word)
        assert all(word[i] == 0 for i in target)
    return "".join(map(str, raw))


def layer_law_count(pattern, bound_at_previous, local_height):
    local_laws, n = stage(pattern, local_height)
    levels, clauses, _ = majority_layers(n)
    with Minisat22(bootstrap_with=clauses) as solver:
        for i in bound_at_previous:
            solver.append_formula(nae(tuple(v + 1 for v in local_laws[i])))
        upper = stage(pattern, local_height - 1)[0] if local_height > 1 else ((0, 1, 2),)
        return sum(not solver.solve(assumptions=force(tuple(levels[1][v] for v in triple), (0, 0, 0))) for triple in upper)


def read_roster(pattern, height, laws, n, top_only=False):
    levels, clauses, start_guard = majority_layers(n)
    selectors = list(range(start_guard, start_guard + len(laws)))
    raw_laws = [tuple(v + 1 for v in law) for law in laws]
    named_targets = [stage(pattern, height - k)[0] for k in range(1, height)]
    with Minisat22(bootstrap_with=clauses) as solver:
        for selector, law in zip(selectors, raw_laws):
            solver.append_formula([[-selector, *cl] for cl in nae(law)])

        def target_query(active, k, target):
            query = force(tuple(levels[k][v] for v in target), (0, 0, 0))
            return solver.solve(assumptions=[*query, *active])

        top = (0, 1, 2)
        top_words = [
            bits for bits in WORDS if solver.solve(assumptions=[*force(levels[-1], bits), *selectors])
        ]
        top_bound = set(top_words) == UNEQUAL_WORDS
        assert top_bound or len(top_words) == 8
        top_witness = None
        if not top_bound:
            assert target_query(selectors, height, top)
            top_witness = check_word(solver.get_model(), n, laws, [], height, top)

        bound = []
        for k, names in enumerate(named_targets, 1):
            bound.append([i for i, target in enumerate(names) if not target_query(selectors, k, target)])
        middle = []
        for k, (names, kept) in enumerate(zip(named_targets, bound), 1):
            full_words = [
                bits
                for bits in WORDS
                if solver.solve(assumptions=[*force(levels[k][:3], bits), *selectors])
            ]
            held = set().union(*map(set, laws))
            full_support = sum(
                all(j in held for v in target for j in range(v * (3 ** k), (v + 1) * (3 ** k)))
                for target in names
            )
            middle.append({
                "layer": k,
                "named crossing triples": len(names),
                "crossing triples with every raw distinction held": full_support,
                "bound crossings": len(kept),
                "bound crossing IDs": kept,
                "next layer bindings from these crossings alone": layer_law_count(pattern, kept, height - k),
                "words on first within-group triple": len(full_words),
            })

        if height == 2:
            actual_words = {
                w for w in CENSUS9 if solver.solve(assumptions=[*force(levels[1], w), *selectors])
            }
            expected_words = {w for w in CENSUS9 if all(holds(w, law) for law in pattern)}
            word_projection = {
                "image words": len(actual_words),
                "pattern words": len(expected_words),
                "exact equality": actual_words == expected_words,
            }
        else:
            word_projection = None

        needed_top, needed_middle, forced, spare_nonforced = [], [], [], []
        witnesses = {}
        for i, (sel, raw_law) in enumerate(zip(selectors, raw_laws)):
            active = selectors[:i] + [-sel] + selectors[i + 1 :]
            if top_bound and target_query(active, height, top):
                needed_top.append(i)
                witnesses[i] = check_word(solver.get_model(), n, laws, [i], height, top)
            elif not top_only:
                if not solver.solve(assumptions=[*force(raw_law, (0, 0, 0)), *active]):
                    forced.append(i)
                else:
                    spare_nonforced.append(i)

            if not top_only and bound and i not in forced:
                for k, (names, kept) in enumerate(zip(named_targets, bound), 1):
                    broken = next((j for j in kept if target_query(active, k, names[j])), None)
                    if broken is not None:
                        check_word(solver.get_model(), n, laws, [i], k, names[broken])
                        needed_middle.append(i)
                        break

        crosses_alone = top_bound and (
            height == 1 or all(
                row["next layer bindings from these crossings alone"]
                == (len(named_targets[k + 1]) if k + 1 < len(named_targets) else 1)
                for k, row in enumerate(middle)
            )
        )
        return {
            "top words": top_words,
            "top bound": top_bound,
            "top 000 witness": top_witness,
            "individual top deletions checked": len(laws) if top_bound else 0,
            "laws individually needed at top": needed_top,
            "top deletion witness words": witnesses,
            "middle layers": middle,
            "nine-bit image check": word_projection,
            "crossings alone bind each next layer": crosses_alone,
            "every law needed at top": top_bound and len(needed_top) == len(laws),
            "strict": crosses_alone and len(needed_top) == len(laws),
            "layered with every law individually needed at a middle crossing": (
                None if top_only or height == 1 else crosses_alone and len(needed_middle) == len(laws)
            ),
            "laws needed for any middle crossing": None if top_only else needed_middle,
            "laws forced by all the others": None if top_only else forced,
            "laws neither needed at top nor forced": None if top_only else spare_nonforced,
            "strict up to forced": None if top_only else crosses_alone and not spare_nonforced,
        }


def audit_controls(cases):
    rows = []
    for name, height in cases:
        pattern = PATTERNS[name]
        start = perf_counter()
        laws, n = stage(pattern, height)
        if name == "T7":
            published_laws, published_n = t7_stage(height)
            assert (laws, n) == (tuple(published_laws), published_n)
        components = pair_orders(laws)
        held = set().union(*map(set, laws))
        founder_distinctions = set().union(*(set(laws[i]) for i in components[0]))
        outside = set(range(len(laws))) - set(components[0])
        potentially_implied_outside = [i for i in sorted(outside) if set(laws[i]) <= founder_distinctions]
        reading = read_roster(pattern, height, laws, n)
        source = OUT / f"control_{name}_h{height}.json"
        agrees = {}
        if source.exists():
            original = json.loads(source.read_text())
            published = {
                "top words": original["top words"],
                "top bound": original["top bound"],
                "laws needed at the top": original["laws needed at the top"],
                "laws forced by the others": original["laws forced by the others"],
                "middle crossings bound": [r["bound"] for r in original["middle layers"]],
                "pair-connected": original["pair-connected"],
            }
            computed = {
                "top words": len(reading["top words"]),
                "top bound": reading["top bound"],
                "laws needed at the top": len(reading["laws individually needed at top"]) if reading["top bound"] else None,
                "laws forced by the others": len(reading["laws forced by all the others"]),
                "middle crossings bound": [r["bound crossings"] for r in reading["middle layers"]],
                "pair-connected": len(components) == 1,
            }
            agrees = {key: [published[key], computed[key]] for key in published if published[key] != computed[key]}
        elapsed = perf_counter() - start
        print(name, height, len(laws), len(components[0]), len(reading["laws individually needed at top"]),
              len(reading["laws needed for any middle crossing"]), len(reading["laws forced by all the others"]),
              round(elapsed, 3), flush=True)
        rows.append({
            "pattern": name,
            "height": height,
            "laws": len(laws),
            "declared distinctions": n,
            "held distinctions": len(held),
            "sizes of pair components": [len(order) for order in components],
            "out-of-component laws on the founder component's distinctions": potentially_implied_outside,
            "disagreement with control output": agrees,
            **reading,
            "seconds": round(elapsed, 6),
        })
    return {
        "base truth tables": {name: classify_base(PATTERNS[name]) for name in sorted({name for name, _ in cases})},
        "controls": rows,
    }


def growth(pattern, height, prefix_limit=None):
    laws, _ = stage(pattern, height)
    components = pair_orders(laws)
    held = {0}
    known = set(laws[0])
    first_refusal = None
    laid = births = most = opportunities = queries = 0
    with Minisat22(bootstrap_with=nae(tuple(v + 1 for v in laws[0]))) as solver:
        for j in components[0][1:prefix_limit]:
            if j in held:
                continue
            births += 1
            held.add(j)
            known.update(laws[j])
            solver.append_formula(nae(tuple(v + 1 for v in laws[j])))
            implied = []
            for i, law in enumerate(laws):
                if i in held or not all(v in known for v in law):
                    continue
                queries += 1
                if not solver.solve(assumptions=[-v - 1 for v in law]):
                    implied.append(i)
            if implied:
                opportunities += 1
                if first_refusal is None:
                    first_refusal = {"birth after founder": births, "proposed knot including founder": births + 1,
                                     "proposed law ID": j, "implied law IDs": implied}
                held.update(implied)
                laid += len(implied)
                most = max(most, len(implied))
    return {
        "laws": len(laws),
        "founder pair component": len(components[0]),
        "first refusal on supplied pair order": first_refusal,
        "births after founder": births,
        "implied knots": laid,
        "births with implied knots": opportunities,
        "largest number laid at one birth": most,
        "candidate implications tested": queries,
        "held laws": len(held),
        "held law IDs outside founder pair component": sorted(held.difference(components[0])),
    }


def greedy_refusing(pattern):
    """Enumerate every currently pair-legal choice from each lowest-law prefix."""
    held = [0]
    rejections = 0
    while True:
        held_pairs = set(pair for i in held for pair in combinations(pattern[i], 2))
        for j, law in enumerate(pattern):
            if j in held or held_pairs.isdisjoint(combinations(law, 2)):
                continue
            trial = [*held, j]
            known = set().union(*(set(pattern[i]) for i in trial))
            allowed = [w for w in CENSUS9 if all(holds(w, pattern[i]) for i in trial)]
            forced = [
                i for i, target in enumerate(pattern)
                if i not in trial and set(target) <= known and all(holds(w, target) for w in allowed)
            ]
            if forced:
                rejections += 1
            else:
                held.append(j)
                break
        else:
            return {"held law IDs": held, "eligible proposals refused": rejections}


def eight_law_certificate():
    """Give the eight-law obstruction in the height-three founder part after deleting law 4."""
    laws, _ = stage(PATTERNS["T7-4"], 3)
    by_coordinate = ((T7[2], T7[5]), (T7[1], T7[2]), (T7[0], T7[1]))
    targets = [
        tuple(sum(3 ** (2 - d) * (letter[g] % 3) for d, letter in enumerate(word)) + 27 * g
              for g in range(3))
        for word in product(*by_coordinate)
    ]
    ids = sorted(laws.index(law) for law in targets)
    assert set(ids) <= set(pair_orders(laws)[0])
    distinctions = sorted(set().union(*map(set, targets)))
    local_targets = [tuple(distinctions.index(v) for v in law) for law in targets]
    words = tuple(product((0, 1), repeat=len(distinctions)))
    violations = [
        min(sum(not holds(w, law) for law in local_targets) for w in words if not holds(w, t))
        for t in local_targets
    ]
    return {
        "law IDs": ids,
        "law triples": [laws[i] for i in ids],
        "distinct held distinctions": len(distinctions),
        "assignments tested": len(words),
        "minimum number of laws violated when violating each law": sorted(violations),
    }


def audit_growth(cases, prefix_limit):
    rows = []
    for name, height in cases:
        assert classify_base(PATTERNS[name])["faithful by exhaustive words on every triple"]
        start = perf_counter()
        row = growth(PATTERNS[name], height, prefix_limit)
        if prefix_limit is None:
            published = json.loads((OUT / f"control_{name}_h{height}.json").read_text())
            if "taking-up rule" in published:
                laying = published["taking-up rule"]
                assert row["births after founder"] == laying["births"]
                assert row["implied knots"] == laying["laws taken up"]
                assert row["largest number laid at one birth"] == laying["most at one birth"]
                refusal = row["first refusal on supplied pair order"]
                knots = refusal["proposed knot including founder"] if refusal else None
                assert published["refusing rule"]["first refusal on the breadth-first order (knots)"] == knots
            if (name, height) == ("K27", 1):
                row["lowest-law refusing replay"] = greedy_refusing(K27)
            if (name, height) == ("T7-4", 3):
                row["eight-law obstruction to growing the founder component by refusal"] = eight_law_certificate()
        print(name, height, row["births after founder"], row["implied knots"], row["held laws"],
              row["candidate implications tested"], round(perf_counter() - start, 3), flush=True)
        rows.append({"pattern": name, "height": height, **row, "seconds": round(perf_counter() - start, 6)})
    return {"order prefix limit including founder": prefix_limit, "controls": rows}


def audit_histories(histories, prefix_limit=None, depth4_read=False):
    results = []
    for file in histories:
        start = perf_counter()
        data = json.loads((OUT / file).read_text())
        height = data["height"]
        orig, n = stage(T7, height)
        founder = data.get("start set", [i for i in range(7 ** height) if i % 7 == 0] if data["start"] == "below" else [0])
        events = data["events"][:prefix_limit]
        born = set(founder)
        held = set(founder)
        implications = 0
        bad = []
        with Minisat22() as solver:
            for i in founder:
                solver.append_formula(nae(tuple(v + 1 for v in orig[i])))
            for j, implied in events:
                assert j not in held and not held.intersection(implied)
                assert j not in implied and len(implied) == len(set(implied))
                solver.append_formula(nae(tuple(v + 1 for v in orig[j])))
                born.add(j)
                held.update([j, *implied])
                for i in implied:
                    implications += 1
                    if solver.solve(assumptions=[-v - 1 for v in orig[i]]):
                        bad.append((j, i))
        reading = None
        complete = len(events) == len(data["events"])
        if complete and (height < 4 or depth4_read):
            reading = read_roster(T7, height, [orig[i] for i in sorted(born)], n, top_only=True)
        elapsed = perf_counter() - start
        needed = None if reading is None else [sorted(born)[i] for i in reading["laws individually needed at top"]]
        assert not bad
        if complete:
            assert len(held) == len(orig)
        print(file, len(events), len(born), implications, None if needed is None else len(needed),
              round(elapsed, 3), flush=True)
        row = {
            "history": file,
            "supplied start laws": len(founder),
            "births after start": len(events),
            "roster laws including start": len(born),
            "laid laws": implications,
            "laid laws tested against births alone at their event": implications,
            "failed implications": bad,
            "all events read": complete,
            "held laws": len(held),
            "top words": None if reading is None else reading["top words"],
            "individual top deletions checked": None if reading is None else reading["individual top deletions checked"],
            "born law IDs needed at top": needed,
            "seconds": round(elapsed, 6),
        }
        results.append(row)
    return {"histories": results, "event prefix limit": prefix_limit}


def parse_case(text):
    name, height = text.split(":")
    if name not in PATTERNS:
        raise argparse.ArgumentTypeError(f"unknown pattern {name}")
    return name, int(height)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["controls", "growth", "born"])
    parser.add_argument("--case", action="append", type=parse_case)
    parser.add_argument("--history", action="append", choices=HISTORIES)
    parser.add_argument("--prefix-limit", type=int)
    parser.add_argument("--depth4-read", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    if args.mode == "controls":
        result = audit_controls(args.case or [*ALL_CASES, ("T7", 4)])
    elif args.mode == "growth":
        result = audit_growth(args.case or ALL_CASES, args.prefix_limit)
    else:
        result = audit_histories(args.history or HISTORIES, args.prefix_limit, args.depth4_read)
    result["elapsed seconds"] = round(perf_counter() - start, 6)
    if args.output:
        args.output.write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
