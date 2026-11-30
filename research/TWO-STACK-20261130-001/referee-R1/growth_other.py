"""Look for a strict three-block cover a single-founder rule can grow and substitute."""
import argparse
from collections import deque
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.card import CardEnc
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
SUPPORTS = list(product(range(3), range(3, 6), range(6, 9)))
BAD_WORDS = [w for w in range(512) if all(sum((w >> i) & 1 for i in row) <= 1
             for row in (range(3), range(3, 6), range(6, 9)))]
VIOLATIONS = [[i + 1 for i, k in enumerate(SUPPORTS) if len({(w >> v) & 1 for v in k}) == 1]
              for w in BAD_WORDS]


def overlap_order(knots):
    """Components and a birth order sharing a pair at every step after a founder."""
    supports = [set(k) for k in knots]
    rest = set(range(len(knots)))
    result = []
    while rest:
        first = min(rest)
        rest.remove(first)
        seq = [first]
        queue = deque([first])
        while queue:
            i = queue.popleft()
            for j in sorted(rest):
                if len(supports[i] & supports[j]) == 2:
                    rest.remove(j)
                    queue.append(j)
                    seq.append(j)
        result.append(seq)
    return result


def templates(k, limit):
    """Minimality via a private word per selected law; connectivity via valid cuts."""
    clauses = [list(v) for v in VIOLATIONS]
    clauses.append([1])
    for x in range(9):
        clauses.append([i + 1 for i, law in enumerate(SUPPORTS) if x in law])
    nxt = len(SUPPORTS)
    for i in range(1, len(SUPPORTS) + 1):
        witnesses = []
        for eligible in VIOLATIONS:
            if i in eligible:
                nxt += 1
                witnesses.append(nxt)
                clauses.extend([[-nxt, -j] for j in eligible if i != j])
        clauses.append([-i, *witnesses])
    count = CardEnc.equals(list(range(1, len(SUPPORTS) + 1)), bound=k, top_id=nxt)
    found, cuts, models = [], 0, 0
    with Solver(bootstrap_with=clauses + count.clauses) as solver:
        while len(found) < limit and solver.solve():
            model = set(solver.get_model())
            idx = [i for i in range(len(SUPPORTS)) if i + 1 in model]
            knots = [SUPPORTS[i] for i in idx]
            components = overlap_order(knots)
            models += 1
            if len(components) == 1:
                found.append(knots)
                solver.add_clause([-(i + 1) for i in idx])
                continue
            for c in components[1:]:
                parts = [knots[j] for j in c]
                boundary = [i + 1 for i, e in enumerate(SUPPORTS)
                            if e not in parts and any(len(set(e) & set(f)) == 2 for f in parts)]
                for j in c:
                    solver.add_clause([-(idx[j] + 1), *boundary])
                    cuts += 1
    return found, dict(connected=len(found), solver_models=models, connectivity_clauses=cuts,
                       exhaustive=len(found) < limit)


def nae_clauses(knots):
    return [[sign * (v + 1) for v in e] for e in knots for sign in (-1, 1)]


def raw_faithful(knots, n):
    """Crossing triples use constant-group witnesses for the six unequal words."""
    used = set(knots)
    side = n // 3
    with Solver(bootstrap_with=nae_clauses(knots)) as s:
        missing = [e for e in product(range(side), range(side, 2 * side), range(2 * side, n))
                   if e not in used and not s.solve(assumptions=[-x - 1 for x in e])]
    return missing


def lift(template):
    return [tuple(9 * g + 3 * (a % 3) + b % 3 for g, (a, b) in enumerate(zip(upper, lower)))
            for upper in template for lower in template]


def read_clauses():
    clauses = []
    for out, first in [(27 + i, 3 * i) for i in range(9)] + [(36 + i, 27 + 3 * i) for i in range(3)]:
        for a, b in combinations(range(first + 1, first + 4), 2):
            clauses.extend(([-a, -b, out + 1], [a, b, -(out + 1)]))
    return clauses


def candidate(template, checked_route=False):
    raw_misses = raw_faithful(template, 9)
    out = dict(template=template, one_level_implied_missing=raw_misses)
    if raw_misses:
        return out
    knots = lift(template)
    n = len(knots)
    read = read_clauses()
    needed = []
    with Solver(bootstrap_with=read) as s:
        for i, e in enumerate(knots):
            for row in nae_clauses([e]):
                s.add_clause([*row, -(40 + i)])
        all_laws = list(range(40, 40 + n))
        out["top_000_with_all"] = s.solve(assumptions=all_laws + [-37, -38, -39])
        own = []
        for i in range(n):
            active = all_laws[:i] + all_laws[i + 1:]
            needed.append(s.solve(assumptions=active + [-37, -38, -39]))
            row = template[i // len(template)]
            own.append(s.solve(assumptions=active + [-28 - x for x in row]))
        out["needed_for_own_upper_triple"] = sum(own)
        if checked_route:
            upper = [w for w in range(512) if all(len({(w >> x) & 1 for x in e}) > 1 for e in template)]
            image = [w for w in range(512) if s.solve(assumptions=all_laws +
                [(1 if w >> i & 1 else -1) * (28 + i) for i in range(9)])]
            assert image == upper
            out["nine_word_image_equals_upper_laws"] = True
            out["image_size"] = len(image)
            reads_at_one_law = []
            for j, e in enumerate(knots):
                for i in range(12):
                    for vals in product((0, 1), repeat=3):
                        raw = [(1 if b else -1) * (v+1) for v, b in zip(e, vals)]
                        if all(s.solve(assumptions=all_laws + raw + [sign * (28+i)]) for sign in (-1, 1)):
                            break
                    else:
                        reads_at_one_law.append([i,j])
            out["readings_at_one_law"] = reads_at_one_law
    out["needed_laws"] = sum(needed)
    out["laws"] = n
    out["pair_components"] = [len(p) for p in overlap_order(knots)]
    if checked_route or all(needed):
        out["raw_implied_missing"] = raw_faithful(knots, 27)
        out["birth_order"] = [knots[i] for i in overlap_order(knots)[0]]
        order = out["birth_order"]
        with Solver() as s:
            for j, e in enumerate(knots):
                for row in nae_clauses([e]):
                    s.add_clause(row + [-(40+j)])
            out["individually_necessary_raw_laws"] = sum(
                s.solve(assumptions=[40+i for i in range(n) if i != j] + [-x-1 for x in e])
                for j, e in enumerate(knots))
        # Each pair-supported prefix must pass the recorded faithfulness gate.
        out["prefixes_passing_faithfulness"] = sum(not raw_faithful(order[:j],27)
                                                  for j in range(1, len(order)+1))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--sizes", type=int, nargs="+", default=list(range(6, 9)))
    args = ap.parse_args()
    data = {}
    for k in (args.sizes[:1] if args.pilot else args.sizes):
        t = perf_counter()
        match, counts = templates(k, 1 if args.pilot else args.limit)
        checks = []
        for i, template in enumerate(match):
            rr = candidate(template, checked_route=(i == 0))
            checks.append(rr)
            if rr.get("laws") and rr["needed_laws"] == rr["laws"] and not rr["raw_implied_missing"]:
                break
        data[k] = dict(**counts, candidate_checks=checks, seconds=perf_counter() - t)
        print(k, counts, [(c.get("needed_laws"), c.get("laws")) for c in checks], data[k]["seconds"],
              flush=True)
    path = HERE / ("growth_other_pilot.json" if args.pilot else "growth_other.json")
    path.write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
