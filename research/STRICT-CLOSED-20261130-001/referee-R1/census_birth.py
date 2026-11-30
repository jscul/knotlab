"""Find census predecessors under the recorded free-growth move and replay actual draws."""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
from time import perf_counter

from last_round import ONE_PAIR, STOCK

HERE = Path(__file__).resolve().parent
STARTS = HERE.parents[1] / 'FORBID-EDITS-20261126-001' / 'starts.json'
BIASES = (0.3, 0.6, 0.9)


def names(ks):
    return set().union(*ks)


@cache
def canonical(ks):
    """The census representation up to renaming of knots and distinctions."""
    held = defaultdict(list)
    for i, k in enumerate(ks):
        for x in k:
            held[x].append(i)
    if any(len(h) > 2 for h in held.values()):
        return None
    pairs = Counter(tuple(h) for h in held.values() if len(h) == 2)
    loose = Counter(h[0] for h in held.values() if len(h) == 1)
    def key(p):
        counts = tuple(sorted((*sorted((p[a], p[b])), n) for (a, b), n in pairs.items()))
        return (len(ks), counts, tuple(loose[p.index(i)] for i in range(len(p))))
    return min(map(key, permutations(range(len(ks)))))


def expand(row):
    n, meetings, loose = row
    ks = [[] for _ in range(n)]
    x = 0
    for i, j, count in meetings:
        for _ in range(count):
            ks[i].append(x)
            ks[j].append(x)
            x += 1
    for k, count in zip(ks, loose):
        k.extend(range(x, x + count))
        x += count
    return tuple(map(tuple, ks))


@cache
def faithful(ks):
    universe = sorted(names(ks))
    masks = {subset: sum(1 << universe.index(x) for x in subset)
             for n in (1, 2, 3) for subset in combinations(universe, n)}
    laws = [masks[tuple(sorted(k))] for k in ks]
    allowed = [s for s in range(1 << len(universe)) if all(s & m not in (0, m) for m in laws)]
    imposed = set(map(tuple, map(sorted, ks)))
    for subset, mask in masks.items():
        seen = {s & mask for s in allowed}
        required = (1 << len(subset)) - (2 if subset in imposed else 0)
        if len(seen) != required:
            return False
    return True


def predecessor_paths(target):
    """A free proposal retains old knots and uses a co-knotted pair and one third name."""
    result = defaultdict(list)

    def visit(current, forward):
        assert faithful(current)
        if forward:
            result[canonical(current)].append(dict(knots=current, births=forward))
        for i, birth in enumerate(current):
            old = current[:i] + current[i+1:]
            if not old or not any(len(set(k) & set(birth)) == 2 for k in old):
                continue
            if faithful(old):
                visit(old, (birth,) + forward)
    visit(target, ())
    return result


def first_draws(ks, bias, seed, steps):
    """Test consecutive proposals, stopping at the first that cannot reach a two-holder target."""
    rng = random.Random(20261115 + 100 * BIASES.index(bias) + seed)
    initial = ks
    occupied = Counter(x for k in ks for x in k)
    for _ in range(steps):
        pool = sorted({p for k in ks for p in combinations(sorted(k), 2)})
        x, y = rng.choice(pool)
        total = max(occupied) + 1
        z = rng.randrange(total) if rng.random() < bias and total > 3 else total
        birth = tuple(sorted((x, y, z)))
        if len(set(birth)) != 3 or any(occupied[u] >= 2 for u in birth) or birth in ks:
            return None
        ks += (birth,)
        occupied.update(birth)
        if max(occupied) > 8 or len(occupied) > 9:
            return None
    if len(occupied) != 9 or min(occupied.values()) != 2:
        return None
    for step in range(len(initial), len(ks) + 1):
        if not faithful(ks[:step]):
            return None
    return ks


def run(pilot):
    census = json.loads(STARTS.read_text())
    lookup = {(n, tuple(map(tuple, m)), tuple(l)): i for i, (n, m, l) in enumerate(census)}
    systems = [('three doubled pairs', STOCK), ('one doubled pair', ONE_PAIR)]
    out = {}
    for label, target in systems[:1 if pilot else 2]:
        paths = predecessor_paths(target)
        key = canonical(target)
        rows = []
        for predecessor, examples in sorted(paths.items(), key=lambda item: item[0]):
            if predecessor not in lookup:
                continue
            i = lookup[predecessor]
            stage = expand(census[i])
            assert canonical(stage) == predecessor
            checks = []
            # Search seeds in ascending order for a witness, counted only if all
            # proposals succeed immediately. No rejections or repairs are skipped.
            for bias in BIASES:
                budget = 16 if pilot else 4096
                for seed in range(budget):
                    grown = first_draws(stage, bias, seed, len(target) - len(stage))
                    if grown is not None and canonical(grown) == key:
                        checks.append(dict(bias=bias, first_seed=seed, draws=grown[len(stage):]))
                        break
                else:
                    checks.append(dict(bias=bias, seeds_checked=budget, consecutive_hit=False))
            rows.append(dict(census_entry=i, start=stage, routes_in_named_target=len(examples),
                             one_reverse_witness=examples[0], unaided_draws=checks))
        out[label] = rows
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    begin = perf_counter()
    results = run(args.pilot)
    duration = perf_counter() - begin
    print({k: [(r['census_entry'], r['unaided_draws']) for r in rows] for k, rows in results.items()}, duration)
    if not args.pilot:
        (HERE / 'census_birth.json').write_text(json.dumps(dict(results=results, seconds=duration),
                                                            indent=2) + '\n')
