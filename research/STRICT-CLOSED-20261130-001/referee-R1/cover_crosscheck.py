"""Decide the essential-unread-part cases by independent Boolean feasibility checks."""

import argparse
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
import resource
from time import perf_counter

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
BLOCKS = ((0, 1, 2), (3, 4, 5), (6, 7, 8))


def raw_words():
    return [bits for bits in product((0, 1), repeat=9)
            if all(sum(bits[x] for x in block) < 2 for block in BLOCKS)]


@lru_cache(maxsize=None)
def tree_possible(side_a, side_b):
    """18 read occurrences allow at most 16 knots, with both signs represented by knots."""
    for a in range(max(1, *side_a), 16):
        # Arity on side A gives a lower bound on the population of B.
        b = max(1, *side_b, 2 * a + 1 - sum(side_a))
        if a + b <= 16 and 2 * b + 1 <= a + sum(side_b):
            return True
    return False


def component_types(words):
    # Start with forbidden raw words and their restrictions to every nonempty support.
    # Overall-complement representatives have 0 at the least numbered named distinction.
    exclusions = {}
    for size in range(1, 10):
        for support in combinations(range(9), size):
            for i, state in enumerate(words):
                pattern = tuple(state[x] ^ state[support[0]] for x in support)
                exclusions.setdefault((support, pattern), []).append(i)
    direct, tree = [], []
    for (support, pattern), omitted in exclusions.items():
        sides = tuple([set(x for x, b in zip(support, pattern) if b == mark) for mark in (0, 1)])
        base = [[len(side.intersection(block)) for block in BLOCKS] for side in sides]
        if not sides[1] and base[0] == [1, 1, 1]:
            direct.append((support, (), omitted))
        least = []
        for n in range(len(support) + 1):
            for extra in combinations(support, n):
                if any(old.issubset(extra) for old in least):
                    continue
                counts = [row.copy() for row in base]
                for x in extra:
                    counts[int(x in sides[1])][x // 3] += 1
                if tree_possible(tuple(counts[0]), tuple(counts[1])):
                    least.append(frozenset(extra))
                    tree.append((support, extra, omitted))
    return direct, tree


def flags(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


class Residual:
    def __init__(self, components, nwords):
        self.components = components
        self.cover = []
        self.by_word = [0] * nwords
        self.by_member = [0] * 9
        self.by_repeat = [0] * 9
        self.calls = 0
        self.formulas = 0
        for j, (support, repeats, excluded) in enumerate(components):
            self.cover.append(sum(1 << w for w in excluded))
            for w in excluded:
                self.by_word[w] |= 1 << j
            for x in support:
                self.by_member[x] |= 1 << j
            for x in repeats:
                self.by_repeat[x] |= 1 << j
        self.all = (1 << len(components)) - 1
        self.solve = lru_cache(maxsize=16384)(self.solve_step)

    def with_capacity(self, left):
        allowed = self.all
        for x, cap in enumerate(left):
            if cap == 0:
                allowed &= ~self.by_member[x]
            elif cap == 1:
                allowed &= ~self.by_repeat[x]
        return allowed

    def sat(self, choices, needed, left):
        """One clause per unexcluded word and occurrence-count bounds for the remaining choices."""
        self.formulas += 1
        pool = list(flags(choices))
        word_clauses = [[j for j, option in enumerate(pool, start=1) if (self.cover[option] >> w) & 1]
                        for w in flags(needed)]
        n = len(pool)
        with Solver(bootstrap_with=word_clauses) as solver:
            for x, cap in enumerate(left):
                lits = []
                for j, option in enumerate(pool, start=1):
                    support, twice, _ = self.components[option]
                    if x in support:
                        lits.append(j)
                    if x in twice:
                        lits.append(j)
                if len(lits) > cap:
                    clauses = CardEnc.atmost(lits=lits, bound=cap, top_id=n, encoding=EncType.seqcounter)
                    solver.append_formula(clauses.clauses)
                    n = max(n, clauses.nv)
            return solver.solve()

    def solve_step(self, needed, left):
        self.calls += 1
        if not needed:
            return True
        permitted = self.with_capacity(left)
        possibilities = [self.by_word[w] & permitted for w in flags(needed)]
        options = min(possibilities, key=int.bit_count)
        if not options:
            return False
        # Small residual catalogues go to a Boolean solver. Branch on a still-missing
        # word otherwise. No candidate is removed for a stronger competitor or by orbit.
        if permitted.bit_count() <= 64:
            return self.sat(permitted, needed, left)
        for j in flags(options):
            support, twice, _ = self.components[j]
            budget = list(left)
            for x in (*support, *twice):
                budget[x] -= 1
            if self.solve(needed & ~self.cover[j], tuple(budget)):
                return True
        return False


def feasible(direct, trees, words, k, primary_tree, limit=None):
    private = tuple(int(x % 3 == 0 and x // 3 < k) for x in range(9))
    word_id = words.index(private)
    candidates = [r for r in (trees if primary_tree else direct) if word_id in r[2]]
    others = [r for r in (direct + trees if primary_tree else direct) if word_id not in r[2]]
    residual = Residual(others, len(words))
    found = []
    chosen = candidates[:limit]
    for i, (support, twice, omitted) in enumerate(chosen):
        left = [2] * 9
        for x in (*support, *twice):
            left[x] -= 1
        needed = sum(1 << w for w in range(len(words)) if w not in omitted)
        if residual.solve(needed, tuple(left)):
            found.append(i)
    answer = dict(private_one_blocks=k, candidates=len(candidates), checked=len(chosen),
                  alternatives=len(others), residuals=residual.calls, boolean_formulas=residual.formulas,
                  covers=found)
    residual.solve.cache_clear()
    return answer


def relaxed_positive():
    # Replace the first law (x,y,z) of the closed three-doubled-pair example by
    # NAE(a,b,c), NAE(a,x,y), NAE(b,y,z), NAE(c,z,x). Its projection is NAE(x,y,z).
    # It spends two holdings each of x,y,z, hence three in total with the remaining laws.
    original = [(0, 3, 6), (0, 3, 7), (1, 4, 7), (1, 4, 8), (2, 5, 8), (2, 5, 6)]
    x, y, z = original[0]
    expanded = [(9, 10, 11), (9, x, y), (10, y, z), (11, z, x), *original[1:]]
    assert all(len(set(block).intersection(law)) <= 1 for law in expanded for block in BLOCKS)
    counts = [0] * 8
    deletions = [[0] * 8 for _ in expanded]
    observations = [[{} for _ in BLOCKS] for _ in expanded]
    for bits in product((0, 1), repeat=12):
        word = sum((sum(bits[i] for i in b) >= 2) << j for j, b in enumerate(BLOCKS))
        failed = [j for j, law in enumerate(expanded) if len({bits[x] for x in law}) == 1]
        if not failed:
            counts[word] += 1
            for law, columns in zip(expanded, observations):
                local = tuple(bits[x] for x in law)
                for j, values in enumerate(columns):
                    values[local] = values.get(local, 0) | (1 << ((word >> j) & 1))
        elif len(failed) == 1:
            deletions[failed[0]][word] += 1
    return dict(laws=expanded, holders=[sum(x in law for law in expanded) for x in range(12)],
                states_by_upper_word=counts,
                equal_words_after_each_deletion=[[v[0], v[7]] for v in deletions],
                reading_against_knot_checks=len(expanded) * len(BLOCKS),
                determined_by_one_knot=[[i, j] for i, columns in enumerate(observations)
                                        for j, values in enumerate(columns) if 3 not in values.values()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    words = raw_words()
    direct, tree = component_types(words)
    result = dict(raw_words=len(words), direct_types=len(direct), tree_types=len(tree),
                  catalogue_seconds=round(perf_counter() - started, 6), cases=[],
                  three_holder_control=relaxed_positive())
    for k in range(4):
        row_start = perf_counter()
        controls = feasible(direct, [], words, k, primary_tree=False)
        tree_case = feasible(direct, tree, words, k, primary_tree=True, limit=12 if args.pilot else None)
        row = dict(direct_control=controls, essential_tree=tree_case, seconds=round(perf_counter() - row_start, 6))
        print(k, "direct", len(controls["covers"]), "tree", len(tree_case["covers"]),
              "residuals", tree_case["residuals"], "Boolean checks", tree_case["boolean_formulas"],
              row["seconds"], flush=True)
        result["cases"].append(row)
    result["seconds"] = round(perf_counter() - started, 6)
    result["maximum_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    output = HERE / ("cover_crosscheck_pilot.json" if args.pilot else "cover_crosscheck.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(output.name, result["seconds"], result["maximum_rss_kib"])


if __name__ == "__main__":
    main()
