"""Recount the uniform and faithful co-knotted-pair laws against recorded finite targets."""
import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, islice, product
import json
from math import comb, factorial, prod
from random import Random
from time import perf_counter

from pysat.solvers import Solver

from growth_other import HERE, SUPPORTS, nae_clauses, overlap_order

POOL = list(combinations(range(27), 3))


def candidate_three():
    # A_i and B_i share one index; the integer lists distinguish the two C blocks.
    codes = (0, 3, 4, 4, 2, 0, 2, 4, 5)
    return [(3 * i + p, 9 + 3 * i + q, 18 + 3 * ((i + c // 3) % 3) + c % 3)
            for i in range(3) for p, q in product(range(3), repeat=2)
            for c in [codes[3 * p + q]]]


def local_cover_counts(pilot):
    # Bit j is a raw nine-bit word whose three majorities are zero.
    words = [w for w in range(512) if all(sum((w >> i) & 1 for i in range(a, a+3)) < 2 for a in (0, 3, 6))]
    bad = {k: sum(1 << j for j, w in enumerate(words) if len({(w >> x) & 1 for x in k}) == 1) for k in SUPPORTS}
    all_bad = (1 << len(words)) - 1
    count, representatives, tested = {}, {}, {}
    for k in [4, 6]:
        histogram = Counter()
        totals = 0
        for ks in islice(combinations(SUPPORTS, k), 600 if pilot else None):
            totals += 1
            covered = 0
            for e in ks:
                covered |= bad[e]
            if covered != all_bad or max(Counter(x for e in ks for x in e).values()) > 2:
                continue
            minimal = True
            for skip in ks:
                remainder = 0
                for e in ks:
                    if e != skip:
                        remainder |= bad[e]
                if remainder == all_bad:
                    minimal = False
            if minimal:
                d = sum(len(set(a) & set(b)) == 2 for a, b in combinations(ks, 2))
                histogram[d] += 1
                representatives.setdefault((k, d), ks)
        count[k] = dict(sorted(histogram.items()))
        tested[k] = totals
    return count, representatives, tested


def graph_of(knots):
    names = sorted(set(x for k in knots for x in k))
    v = len(names)
    nbr = [set() for _ in range(v + len(knots))]
    for i, k in enumerate(knots, v):
        for x in k:
            a = names.index(x)
            nbr[i].add(a)
            nbr[a].add(i)
    return tuple(tuple(sorted(x)) for x in nbr), (0,) * v + (1,) * len(knots), v


def matching(nbr, col_a, col_b):
    # Simultaneous equitable refinement, followed by exact individualization.
    while True:
        palette = {}
        prev = len(set(col_a))
        def refine(cs):
            return tuple(palette.setdefault((col, tuple(sorted(cs[v] for v in nbr[i]))), len(palette))
                         for i, col in enumerate(cs))
        a, b = refine(col_a), refine(col_b)
        if Counter(a) != Counter(b):
            return False
        if len(palette) == prev:
            break
        col_a, col_b = a, b
    by_color = Counter(a)
    if all(n == 1 for n in by_color.values()):
        target = {c:i for i, c in enumerate(b)}
        return all({target[a[x]] for x in vs} == set(nbr[target[a[i]]]) for i, vs in enumerate(nbr))
    _, group = min((n, c) for c, n in by_color.items() if n > 1)
    first = a.index(group)
    extra = max(a) + 1
    left = list(a)
    left[first] = extra
    for j, c in enumerate(b):
        if c == group:
            right = list(b)
            right[j] = extra
            if matching(nbr, left, right):
                return True
    return False


def stabilizers(knots, pilot=False):
    # The images possible for one additional fixed distinction give its orbit.
    nbr, initial, n = graph_of(knots)
    colors = list(initial)
    orbits = []
    for i in range(1 if pilot else n):
        options = []
        for j in range(i, n):
            if len(nbr[i]) != len(nbr[j]):
                continue
            a = colors[:]
            b = colors[:]
            a[i] = b[j] = i + 2
            if matching(nbr, a, b):
                options.append(j)
        assert i in options
        orbits.append(len(options))
        colors[i] = i + 2
    return orbits


def fraction(x):
    return {"fraction": str(x), "approximate": float(x)}


def uniform_weights(n4, n6, upper, horizon):
    parts = factorial(27) // (factorial(3) ** 9 * factorial(9))
    rows = []
    total_exact = Fraction()
    total_in_prefix = Fraction()
    for six in range(7):
        k = 24 + 2 * six
        placements = parts * upper * comb(6, six) * n4 ** (6-six) * n6 ** six
        weight = Fraction(placements, comb(len(POOL), k))
        prefix = weight * comb(horizon, k)
        total_exact += weight
        total_in_prefix += prefix
        rows.append(dict(six_law_covers=six, knots=k, placements_upper=placements,
                         uniform_k_sets=comb(len(POOL), k), exact_stage_upper=fraction(weight),
                         containment_by_57_upper=fraction(prefix)))
    return dict(partitions=parts, upper_choices=upper, rows=rows, through_sizes=fraction(total_exact),
                containment_by_57=fraction(total_in_prefix))


def support_test(ks, pilot):
    # All eight raw words modulo global complement. A listed support needs six;
    # every other triple on these 27 names must allow all eight.
    available = {tuple(sorted(k)) for k in ks}
    bad = []
    bad_pairs = []
    tested = Counter()
    with Solver(bootstrap_with=nae_clauses(ks)) as s:
        for count in (1, 2, 3):
            for e in islice(combinations(range(27), count), 50 if pilot else None):
                tested[count] += 1
                absent = []
                for bits in product((0, 1), repeat=count-1):
                    word = (0, *bits)
                    if not s.solve(assumptions=[(1 if b else -1) * (x+1) for x, b in zip(e, word)]):
                        absent.append(word)
                expected = [(0, 0, 0)] if e in available else []
                if absent != expected:
                    row = {"distinctions": e, "missing_words_starting_in_zero": absent}
                    (bad if count == 3 else bad_pairs).append(row)
    return dict(number_tested=dict(tested), failing_triples=bad, failing_singles_or_pairs=bad_pairs)


def uniform_trace(seed, population, before, length):
    rng = Random(seed)
    draws = []
    present = set(before)
    while len(draws) < length:
        e = tuple(sorted(rng.sample(range(population), 3)))
        if e not in present:
            present.add(e)
            draws.append(e)
    return draws


def co_draw(seed, before, bias=0.6):
    rng = Random(20261115 + 100 + seed)   # free proposal; the second of the three registered biases
    return co_proposal(rng, before, bias)


def co_proposal(rng, before, bias):
    pairs = sorted({p for row in before for p in combinations(sorted(row), 2)})
    first = rng.choice(pairs)
    n = max(x for e in before for x in e) + 1
    z = rng.randrange(n) if rng.random() < bias and n > 3 else n
    return tuple(sorted((*first, z)))


def prepared(ks, check, pilot):
    groups = overlap_order(ks)
    initial = [ks[g[0]] for g in groups]
    rest = [ks[i] for g in groups for i in g[1:]]
    result = dict(component_sizes=sorted(map(len, groups)), initial=initial, proposed_order=rest)
    # Each omitted law must be capable of failing on the union with that law removed.
    essential = []
    for j, law in enumerate(ks):
        with Solver(bootstrap_with=nae_clauses(ks[:j]+ks[j+1:])) as s:
            essential.append(s.solve(assumptions=[-(v+1) for v in law]))
    result["all_imposed_laws_can_fail_upon_deletion"] = all(essential)
    result["raw_law_deletions_restoring_000"] = sum(essential)
    result["raw_faithful"] = not check["failing_singles_or_pairs"] and not check["failing_triples"] if not pilot else None
    # Prefixes of a faithful, irredundant target are faithful. Audit the actual
    # number of common pairs and that each proposed step introduces at most one name.
    previous = list(initial)
    details = []
    for row in rest:
        old_names = {v for e in previous for v in e}
        choices = [p for p in combinations(row, 2) if any(set(p) <= set(e) for e in previous)]
        assert choices and len(set(row) - old_names) <= 1
        details.append({"support": row, "previous_pairs":choices, "fresh":sorted(set(row)-old_names)})
        previous.append(row)
    result["prepared_path_checks"] = details
    deleted = next((ks[i] for g in groups if len(g) > 1 for i in g[-1:]), ks[0])
    before = [e for e in ks if e != deleted]
    result["named_deletion"] = deleted
    result["uniform_next_probability"] = fraction(Fraction(1, len(POOL) - len(before)))
    seed_limit = 20 if pilot else 30000
    seed = next((seed for seed in range(seed_limit) if uniform_trace(seed, 27, before, 1) == [deleted]), None)
    result["uniform_first_draw_seed"] = seed
    if result["raw_faithful"] and len(groups) < len(ks):
        seed = next((seed for seed in range(seed_limit) if co_draw(seed, before) == deleted), None)
        pairs = {p for e in before for p in combinations(e, 2)}
        choices = len(set(combinations(deleted,2)) & pairs)
        n = max(x for e in before for x in e)+1
        result["co_knotted_next_raw_proposal"] = dict(bias="3/5", seed=seed, available_pairs=len(pairs),
              choices=choices, probability=fraction(Fraction(3*choices, 5*len(pairs)*n)))
    return result


def run(pilot):
    t = perf_counter()
    counts, reps, tests = local_cover_counts(pilot)
    output = {"pilot":pilot,"local_cover_counts_by_size_and_doubled_pairs":counts,
              "candidate_subsets_enumerated":tests, "local_cover_seconds":perf_counter()-t}
    known = [(726, [(4,5,6),(1,3,6),(1,2,3),(0,5,8),(0,4,7),(2,7,8)]),
             (285117, [(3,4,7),(0,3,5),(0,2,5),(4,7,8),(1,2,6),(1,6,8)])]
    replay = {seed: uniform_trace(seed, 9, [], 6) == saved for seed,saved in known}
    assert all(replay.values())
    output["archived_uniform_traces_matched"] = replay
    archive = HERE.parents[1] / "STRICT-CLOSED-20261130-001/referee-R1/census_birth.json"
    controls = {}
    for rows in json.loads(archive.read_text())["results"].values():
        for r in rows:
            stored = next(v for v in r["unaided_draws"] if v["bias"] == 0.6)
            rng = Random(20261115 + 100 + stored["first_seed"])
            stage = list(map(tuple, r["start"]))
            generated = []
            for _ in stored["draws"]:
                added = co_proposal(rng, stage, 0.6)
                generated.append(list(added))
                stage.append(added)
            controls[r["census_entry"]] = generated == stored["draws"]
    assert all(controls.values())
    output["archived_pair_proposal_traces_matched"] = controls
    upper_classes = {}
    for (k, d), ks in reps.items():
        if k != 6:
            continue
        orbits = stabilizers(ks)
        upper_classes[d] = factorial(9) // prod(orbits)
    output["labelled_upper_classes"] = upper_classes
    if not pilot:
        assert counts == {4: {0:54}, 6: {1:324, 3:108}}
        assert upper_classes == {3:7560, 1:45360}
        output["uniform_nine"] = dict(successful=sum(upper_classes.values()), six_sets=comb(84,6),
                                     probability=fraction(Fraction(sum(upper_classes.values()),comb(84,6))))
        output["family_bound"] = uniform_weights(sum(counts[4].values()), sum(counts[6].values()),
                                                  sum(upper_classes.values()),57)
    cases = {name:[tuple(e) for e in json.loads((HERE.parent / "out" / (name+".json")).read_text())["knots"]]
             for name in ["four", "six"]}
    cases["three_holders"] = candidate_three()
    output["variants"] = {}
    for name, ks in cases.items():
        begin = perf_counter()
        orbits = stabilizers(ks, pilot)
        check = support_test(ks, pilot)
        row = dict(incidence_stabilizer_orbits=orbits, faithfulness=check, growth=prepared(ks,check,pilot),
                   seconds=perf_counter()-begin)
        if not pilot:
            images = factorial(27) // prod(orbits)
            row.update(automorphisms=prod(orbits), labelled_placements=images,
                       exact_uniform_probability=fraction(Fraction(images,comb(len(POOL),len(ks)))))
        output["variants"][name] = row
    output["seconds"] = perf_counter()-t
    return output


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    data = run(args.pilot)
    path = HERE / ("growth_reach_pilot.json" if args.pilot else "growth_reach.json")
    path.write_text(json.dumps(data, indent=2) + "\n")
    print("seconds", data["seconds"], "variant seconds", {s: v["seconds"] for s,v in data["variants"].items()})
