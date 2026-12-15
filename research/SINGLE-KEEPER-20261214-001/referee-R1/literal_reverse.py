"""Read the projection of literal eight-name predicates on the original names.

For a missing word, the six new bits must be mixed. Its two old bits have
two permitted fillings, (t, t xor 1 xor parity(six)). BOTH predecessors
must be missing. Thus all later switches t are quantified universally.
An earlier six can be constant for SOME switches exactly when its six
linear equations are consistent. Eliminating just the switch columns leaves
a test on the current unpaid names. The seed is missing iff even and mixed.
Bit 0 is the affine constant, physical names and switches occupy other bits.
"""
import argparse
from functools import cache, reduce
from hashlib import sha256
import json
from operator import xor
from time import perf_counter

from pysat.solvers import Solver
from tapes import HERE
from replay_literal import LiteralDiagram, fresh, SEED

def forbidden(equations, boundary):
    """Eliminate existential switches from one conjunction of equalities to zero."""
    pivots = {}
    for value in equations:
        while value > 1 and value.bit_length() in pivots:
            value ^= pivots[value.bit_length()]
        if value == 1:
            return None  # This constant cannot occur under any assignment.
        if value:
            pivots[value.bit_length()] = value
    return tuple(eq for eq in pivots.values() if eq.bit_length() <= boundary)

def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit

def make_constraints(pairs, omit):
    live = set(SEED)
    rows = []
    for birth, (x, y) in enumerate(pairs, 1):
        if birth in omit:
            continue
        issued = fresh(birth)
        assert x != y and {x, y} <= live and live.isdisjoint(issued)
        live.difference_update((x, y))
        live.update(issued)
        rows.append((birth, x, y, issued))
    boundary = max(live) + 1
    expr = {n: 1 << n for n in live}
    conditions = set()
    def require_mixed(names):
        words = tuple(expr[n] for n in names)
        for value in (0, 1):
            excluded = forbidden((w ^ value for w in words), boundary)
            if excluded is not None:
                conditions.add(tuple(sorted(excluded)))
    for birth, x, y, issued in reversed(rows):
        require_mixed(issued)
        switch = 1 << (boundary + birth)
        expr[x] = switch
        expr[y] = reduce(xor, (expr.pop(n) for n in issued), switch ^ 1)
    assert expr.keys() == set(SEED)
    require_mixed(SEED)
    parity = reduce(xor, expr.values())
    assert parity == (sum(1 << n for n in live) | (len(rows) % 2))
    return live, parity, conditions

def read(constraints, pair):
    live, parity, forbidden_systems = constraints
    assert len(set(pair)) in (0, 2) and set(pair) <= live
    flip = sum(1 << n for n in pair)
    truth = max(live) + 1
    last = truth
    clauses = [[truth]]
    @cache
    def parity_var(mask):
        nonlocal last
        if not mask:
            return -truth
        if mask & (mask - 1) == 0:
            return mask.bit_length() - 1
        # Divide by name ranges, so different equations reuse identical subexpressions.
        low_bit = (mask & -mask).bit_length() - 1
        high_bit = mask.bit_length() - 1
        width = 1 << ((low_bit ^ high_bit).bit_length() - 1)
        cutoff = (high_bit // width) * width
        low_mask = mask & ((1 << cutoff) - 1)
        a, b = parity_var(low_mask), parity_var(mask ^ low_mask)
        last += 1
        out = last
        clauses.extend(([-a, -b, -out], [a, b, -out], [a, -b, out], [-a, b, out]))
        return out
    def literal(eq):
        var = parity_var(eq & ~1)
        return -var if eq & 1 else var
    clauses.append([-literal(parity)])
    flipped_systems = 0
    for group in sorted(forbidden_systems):
        base = [literal(eq) for eq in group]
        clauses.append(base)
        mirror = [-v if (eq & flip).bit_count() % 2 else v for eq, v in zip(group, base)]
        if mirror != base:
            clauses.append(mirror)
            flipped_systems += 1
    with Solver(name="g4", bootstrap_with=clauses) as solver:
        ok = solver.solve()
        word = sum(1 << n for n in solver.get_model() if n in live) if ok else None
    if ok:
        for w in (word, word ^ flip):
            assert ((w | 1) & parity).bit_count() % 2 == 0
            assert all(any(((w | 1) & eq).bit_count() % 2 for eq in group) for group in forbidden_systems)
    return {"pair": pair, "meets": ok, "missing_word_hex": hex(word) if ok else None,
            "solver_clauses": len(clauses), "flipped_systems": flipped_systems}

def full_predicate_check(pairs):
    d = LiteralDiagram()
    allowed = d.primitive(SEED)
    for count in range(len(pairs)+1):
        if count:
            pair = pairs[count-1]
            issued = fresh(count)
            assert d.meet(allowed, pair)
            allowed = d.exists(d.and_(allowed, d.primitive(tuple(pair) + issued)), set(pair))
        _, parity, constraints = make_constraints(pairs[:count], set())
        @cache
        def parity_bdd(mask):
            if mask < 2:
                return mask
            lowest = (mask & ~1) & -(mask & ~1)
            n = lowest.bit_length() - 1
            lo = parity_bdd(mask ^ lowest)
            return d.node(n, lo, d.negate(lo))
        missing = d.negate(parity_bdd(parity))
        for group in sorted(constraints):
            all_zero = 1
            for eq in group:
                all_zero = d.and_(all_zero, d.negate(parity_bdd(eq)))
            missing = d.and_(missing, d.negate(all_zero))
        assert missing == d.negate(allowed), count
    return len(pairs) + 1

def measure(pairs, omitted, probes):
    constraints = make_constraints(pairs, omitted)
    live, _, groups = constraints
    assert all(set(p) <= live for p in probes)
    return {"live_count": len(live), "forbidden_systems": len(groups),
            "queries": [read(constraints, p) for p in [(), *probes]]}

def run(data, omitted, prefix=None):
    start = perf_counter()
    pairs = data["pairs"][:prefix]
    probes = data["losses"] if prefix is None else []
    before = measure(pairs[:-1], omitted, probes)
    after = measure(pairs, omitted, probes)
    # If a retained prefix had no legal payment at a recorded row, its
    # missing set then and forever after would be empty.
    assert before["queries"][0]["meets"] and after["queries"][0]["meets"]
    return {"seed":data["seed"], "birth":len(pairs), "omitted":sorted(omitted),
            "before":before, "after":after, "elapsed_seconds": round(perf_counter()-start, 3)}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("seed", type=int)
    ap.add_argument("--prefix", type=int)
    ap.add_argument("--validation-prefix", type=int)
    ap.add_argument("--omit", type=int, nargs="*", default=[])
    ap.add_argument("--save")
    args = ap.parse_args()
    raw = (HERE / f"tape_{args.seed}.json").read_bytes()
    data = json.loads(raw)
    if args.validation_prefix:
        print("Full predicate comparisons", full_predicate_check(data["pairs"][:args.validation_prefix]))
    else:
        result = run(data, set(args.omit), args.prefix)
        result["tape_sha256"] = sha256(raw).hexdigest()
        if args.save:
            assert "/" not in args.save
            (HERE / args.save).write_text(json.dumps(result, indent=1) + "\n")
        print(result["seed"], result["birth"], result["omitted"], result["elapsed_seconds"])
        for stage in ("before", "after"):
            print(stage, [row["meets"] for row in result[stage]["queries"]])
