"""Independent certificates for signed block readings. Run with --trial first."""

import argparse
from itertools import combinations, product
import json
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver


def tower(pattern):
    fields = ((0, 1), (1, 2), (2, 0)) if pattern == "P6" else ((0, 1), (0, 1), (0, 2))
    allowed = [tuple(3 * x + y for x, y in product(fields[i], fields[j]))
               for i, j in product(range(3), repeat=2)]
    return [(1 + i, 10 + i, 19 + q) for i, words in enumerate(allowed) for q in words]


def reading_certificates():
    return [tuple(3 * i + u for u in a) + tuple(3 * j + v for v in b)
            for i, j in combinations(range(3), 2)
            for a, b in product(combinations(range(3), 2), repeat=2)]


def build(pattern, mode):
    base = tower(pattern)
    if mode == "all certificates":
        covers = reading_certificates()
        cycles = (tuple(range(13)), (0, *range(13, 27)))
    else:
        covers = [[q - 19 for a, _, q in tower("P6") if a == 1 + i] for i in range(9)]
        cycles = ((0, 1, 4, 5, 6), (0, 2, 3, 7, 8))
    count = len(covers)
    shared = mode == "old rows"
    first = 1 if shared else 28
    oa = list(range(first, first + count))
    ob = [a + count for a in oa]
    output = 28 if shared else ob[-1] + 1
    fresh_rows = [] if shared else [(a, b, 19 + q) for a, b, group in zip(oa, ob, covers) for q in group]
    row_output = [(a, b, output) for a, b in zip(oa, ob)]
    if not shared:
        row_output.extend((a, a + 9, output) for a in range(1, 10))
    cycle_knots = []
    for tag, cycle in enumerate(cycles):
        for index, (i, j) in enumerate(zip(cycle, cycle[1:] + cycle[:1])):
            endpoints = (oa, ob)[(index + tag) % 2]
            cycle_knots.append((endpoints[i], endpoints[j], output))
    return base, [fresh_rows, row_output, cycle_knots], output


def clauses(knots):
    return [clause for triple in knots for clause in (triple, tuple(-v for v in triple))]


def gate(knots):
    named = {tuple(sorted(k)) for k in knots}
    names = sorted(set().union(*named))
    assert len(named) == len(knots)
    with Solver(bootstrap_with=clauses(knots)) as solver:
        assert solver.solve()
        # All knots and allowed assignments commute with global complementation.
        # One representative of each complementary pair of words suffices.
        for a, b in combinations(names, 2):
            assert solver.solve(assumptions=[-a, -b]) and solver.solve(assumptions=[-a, b]), (a, b)
        for a, b, c in combinations(names, 3):
            for bv, cv in product((False, True), repeat=2):
                legal = solver.solve(assumptions=[-a, b if bv else -b, c if cv else -c])
                expected = bv or cv or (a, b, c) not in named
                assert legal == expected, ((a, b, c), (0, bv, cv), expected)
    return {"distinctions": len(names), "knots": len(named),
            "triples read": len(names) * (len(names) - 1) * (len(names) - 2) // 6}


def majority_network(start):
    cl = []
    next_var = start
    def majority(children):
        nonlocal next_var
        next_var += 1
        for a, b in combinations(children, 2):
            cl.extend([[-a, -b, next_var], [a, b, -next_var]])
        return next_var
    mids = [majority(range(1 + i, 4 + i)) for i in range(0, 27, 3)]
    tops = [majority(mids[i:i+3]) for i in (0, 3, 6)]
    return cl, tops


def state_projection(pattern, mode):
    """Count complete tower assignments. In each equal row all of its Cs must be opposite."""
    raw_rows = [{q - 19 for a, _, q in tower(pattern) if a == 1 + i} for i in range(9)]
    outside_sets = (reading_certificates() if mode == "all certificates" else
                    [{q - 19 for a, _, q in tower("P6") if a == 1 + i} for i in range(9)])
    tower_total = 0
    retained = 0
    for word in product(range(2), repeat=9):
        const_rows = sum(len({word[q] for q in s}) == 1 for s in raw_rows)
        weight = 3 ** const_rows * 2 ** (9 - const_rows)
        tower_total += weight
        if any(len({word[q] for q in s}) == 1 for s in outside_sets):
            retained += weight
    if mode == "old rows":
        # In the orientation o=1, a row is covered by A or B, or neither is 1.
        # Every uncovered row forces all its C words to 1, and only those.
        _, parts, _ = build(pattern, mode)
        retained = 0
        for row_values in product((0, 1, 2), repeat=9):
            ones = {i+1 if value == 1 else i+10 for i, value in enumerate(row_values) if value}
            if any(a in ones and b in ones for a, b, _ in parts[-1]):
                continue
            forced = set().union(*(raw_rows[i] for i, v in enumerate(row_values) if v == 0))
            retained += 2 * 2 ** (9 - len(forced))
    return {"original tower states": tower_total, "original tower states with an extension": retained}


def next_copy_check():
    base, parts, _ = build("P6", "old rows")
    offset = 27
    embed = lambda v: (82 if v == 28 else (v-1)//9 * offset + (v-1)%9 + 1)
    grown = []
    digits = ((0, 1), (1, 2), (2, 0))
    for i, j, k in product(range(3), repeat=3):
        p = 9*i + 3*j + k
        for u, v, w in product(digits[i], digits[j], digits[k]):
            grown.append((1+p, 28+p, 55 + 9*u + 3*v + w))
    assert all(tuple(map(embed, t)) in grown for t in base)
    full = grown + [tuple(map(embed, t)) for batch in parts for t in batch]
    witness = (19, 46, 82)  # p=200 shares C prefix 0 with the chosen copy
    assert witness not in {tuple(sorted(t)) for t in full}
    with Solver(bootstrap_with=clauses(full)) as s:
        words = [w for w in product(range(2), repeat=3)
                 if s.solve(assumptions=[v if b else -v for v, b in zip(witness, w)])]
    assert len(words) == 6 and (0, 0, 0) not in words and (1, 1, 1) not in words
    return {"copy": "first law of P6", "new row in ternary": "200",
            "unlaid triple (one-based)": witness, "words": words}

def batch_deletions(base, batches):
    prefix = list(base)
    supporting = set().union(*base)
    batch_witnesses = []
    for batch in batches:
        final_batch = prefix + batch
        for j, knot in enumerate(batch, len(prefix)):
            assert supporting.intersection(knot)
            supporting.update(knot)
            rest = final_batch[:j] + final_batch[j+1:]
            with Solver(bootstrap_with=clauses(rest)) as s:
                assert s.solve(assumptions=list(knot)), ("implied in own batch", knot)
        batch_witnesses.append(len(batch))
        prefix = final_batch
    return batch_witnesses


def height_three(pattern, prefix):
    choices = ((0, 1), (1, 2), (2, 0)) if pattern == "P6" else ((0, 1), (0, 1), (0, 2))
    def raw(digits):
        return 55 + digits[0]*9 + digits[1]*3 + digits[2]
    base = []
    bridges = []
    first, second, output = 82, 91, 100
    for i, row in enumerate(product(range(3), repeat=3)):
        firsts = [choices[k] for k in row]
        for q in product(*firsts):
            base.append((1 + i, 28 + i, raw(q)))
        if all(letter in firsts[j] for j, letter in enumerate(prefix)):
            bridges.append((1 + i, 28 + i, output))
    fresh_inputs = []
    new_matches = []
    for i, (x, y) in enumerate(product(range(3), repeat=2)):
        choices_xy = [(x, (x+1) % 3), (y, (y+1) % 3)]
        sets = [(v,) for v in prefix] + choices_xy + [(0, 1)] * (1 - len(prefix))
        fresh_inputs.extend((first+i, second+i, raw(q)) for q in product(*sets))
        new_matches.append((first+i, second+i, output))
    _, template, _ = build("P6", "old rows")
    cycles = [((first if a <= 9 else second) + (a-1) % 9,
               (first if b <= 9 else second) + (b-1) % 9, output)
              for a, b, _ in template[-1]]
    batches = [fresh_inputs, new_matches + bridges, cycles]
    full = base + [t for batch in batches for t in batch]
    full_gate = gate(full)
    witnesses = batch_deletions(base, batches)
    read_clauses = []
    variables = [raw(q) for q in product(range(3), repeat=3) if q[:len(prefix)] == prefix]
    next_var = output + 1
    while len(variables) > 1:
        parents = []
        for j in range(0, len(variables), 3):
            for a, b in combinations(variables[j:j+3], 2):
                read_clauses.extend([[-a, -b, next_var], [a, b, -next_var]])
            parents.append(next_var)
            next_var += 1
        variables = parents
    with Solver(bootstrap_with=clauses(full) + read_clauses) as s:
        equal = s.solve(assumptions=[output, variables[0]])
        opposite = s.solve(assumptions=[output, -variables[0]])
        assert equal and not opposite
    return {"pattern": pattern, "height": 3, "target C prefix": list(prefix),
            "target C layer": 3-len(prefix), "outside births": len(full)-len(base),
            "full gate": full_gate, "batch sizes with individual deletion witnesses": witnesses,
            "opposite output and C reading satisfiable": opposite, "equal output and C reading satisfiable": equal}


def recount(pattern, mode, every_prefix):
    base, batches, o = build(pattern, mode)
    born = [t for group in batches for t in group]
    full = base + born
    final = gate(full)
    batch_witnesses = batch_deletions(base, batches)
    pairs = {ij for knot in base for ij in combinations(sorted(knot), 2)}
    held_pair_births = 0
    for knot in born:
        knot_pairs = set(combinations(sorted(knot), 2))
        held_pair_births += bool(pairs & knot_pairs)
        pairs.update(knot_pairs)

    if every_prefix:
        for j in range(len(born)):
            gate(base + born[:j+1])

    majors, tops = majority_network(o)
    with Solver(bootstrap_with=clauses(full) + majors) as solver:
        equal = solver.solve(assumptions=[o, tops[2]])
        opposite = solver.solve(assumptions=[o, -tops[2]])
        assert equal and not opposite
        top_words = sum(solver.solve(assumptions=[v if f else -v for v, f in zip(tops, w)])
                        for w in product((0, 1), repeat=3))
        c_words = sum(solver.solve(assumptions=[19+i if f else -(19+i) for i, f in enumerate(w)])
                      for w in product((0, 1), repeat=9))
    needed = []
    for j in range(len(base)):
        with Solver(bootstrap_with=clauses(full[:j] + full[j+1:]) + majors) as s:
            if s.solve(assumptions=tops):
                needed.append(j)
    trigger = []
    prior = len(base)
    for batch in batches:
        needed_in_batch = 0
        for j in range(prior, prior + len(batch)):
            with Solver(bootstrap_with=clauses(full[:j] + full[j+1:]) + majors) as s:
                needed_in_batch += s.solve(assumptions=[o, -tops[2]])
        trigger.append(needed_in_batch)
        prior += len(batch)
    return {"pattern": pattern, "source": mode, "outside births": len(born),
            "full gate": final, "batch sizes with individual deletion witnesses": batch_witnesses,
            "prefixes read directly": len(born) if every_prefix else 0,
            "births sharing an already held pair": held_pair_births,
            "opposite output and C top satisfiable": opposite, "equal output and C top satisfiable": equal,
            "C words out of 512": c_words, "tower top words": top_words,
            "tower laws individually needed at its top": len(needed),
            "outside births individually needed for positive C equality by batch": trigger,
            **state_projection(pattern, mode)}


def local_checks():
    words = list(product((0, 1), repeat=4))
    def maj(w):
        return int(sum(w[:3]) >= 2)
    def read(rs, idx):
        return {tuple(w[i] for i in idx) for w in rs}
    def pairs_free(rs):
        return all(len(read(rs, ij)) == 4 for ij in combinations(range(4), 2))
    counts = {}
    for sign in ("positive", "negative"):
        representatives = [w for w in words if w[0] == 0 and w[3] == (maj(w) ^ (sign == "negative"))]
        tally = 0
        for mask in range(1 << len(representatives)):
            chosen = [w for j, w in enumerate(representatives) if mask >> j & 1]
            relation = chosen + [tuple(1 - b for b in w) for w in chosen]
            if not pairs_free(relation):
                continue
            tally += 1
            excluded = {(0, 0, 0), (1, 1, 1)} if sign == "negative" else {(0, 0, 1), (1, 1, 0)}
            for x, y in combinations(range(3), 2):
                assert set(product((0, 1), repeat=3)) - read(relation, (x, y, 3)) == excluded
        counts[sign] = tally
    lemma = [(0, 1, 2), (0, 1, 3), (2, 3, 4)]
    def states(n, laws):
        return [w for w in product(range(2), repeat=n) if all(len({w[i] for i in t}) == 2 for t in laws)]
    lr = states(5, lemma)
    excluded = set(product((0, 1), repeat=3)) - read(lr, (0, 1, 4))
    assert excluded == {(0, 0, 1), (1, 1, 0)}
    identified = states(4, [*lemma[:2], (2, 3, 0)])
    also_row = states(5, lemma + [(0, 1, 4)])
    assert len(read(lr, (0, 1))) == 4 and read(also_row, (0, 1)) == {(0, 1), (1, 0)}
    return {"free-pair signed majority subrelations": counts,
            "three local laws on five distinctions, states": len(lr),
            "excluded words on the matching pair and output": sorted(excluded),
            "fourth knot on matching pair and output, states": len(also_row),
            "local laws with output one endpoint, states": len(identified)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.trial:
        start = monotonic()
        base, parts, _ = build("S6", "nine fresh rows")
        print(gate(base + parts[0]), "seconds", round(monotonic() - start, 3))
        return
    results = [recount("P6", "old rows", every_prefix=True)]
    for pattern in ("P6", "S6"):
        for mode in ("nine fresh rows", "all certificates"):
            results.append(recount(pattern, mode, every_prefix=False))
    upper = [height_three(p, prefix) for p in ("P6", "S6") for prefix in ((), (2,))]
    record = {"local projections": local_checks(), "positive C witnesses at height two": results,
              "higher positive C witnesses": upper,
              "19 births held on the chosen copy at height three": next_copy_check()}
    body = json.dumps(record, indent=2) + "\n"
    if args.output:
        args.output.write_text(body)
    else:
        print(body)


if __name__ == "__main__":
    main()
