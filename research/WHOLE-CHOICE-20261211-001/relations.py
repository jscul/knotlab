"""Query all pairs of completed outputs. The decision never inspects their maker inputs."""
import argparse
from functools import cache
from itertools import product
import json
from pathlib import Path
from random import Random
import sys
from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'CANDIDATE-BINDINGS-20261211-001'))
from extra import Trace, selected, read_knots, formulas, check_knot


def all_bindings(sources, available, closes):
    """Evaluate all ordered pairs by batching possible conclusions for each premise."""
    matches = set()
    base = closes(sources)
    for w in available:
        required = sources | {w}
        # Omitting any one premise must break the implication to the conclusion.
        forced = (closes(required) & available) - base - {w}
        if not forced:
            continue
        for u in sources:
            forced -= closes(required - {u})
            if not forced:
                break
        for c in forced:
            # No missing premise may follow from all other names including c.
            if all(u not in closes((required - {u}) | {c}) for u in required):
                matches.add((w, c))
    return matches


def select(matches):
    ends = {c for w, c in matches}
    return ends - {c for w, c in matches if w in ends}


def closure_service(implications):
    # The implementation of the query reads production information.
    # The reader calling it only gets the set forced by its positive premises.
    def close(given):
        true = set(given)
        for u, v, r in implications:
            if u in true and v in true:
                true.add(r)
        return true
    return close


@cache
def expected(width):
    check_knot(width)
    return {'0'+'1'*(width-2)+'0', '1'+'0'*(width-2)+'1'}


def check_all_words(physical, names):
    assert len(names) == len(set(names))
    omitted = set()
    for letters in product('01', repeat=len(names)):
        signed = [n if b == '1' else -n for n, b in zip(names, letters)]
        if not physical.solve(assumptions=signed):
            omitted.add(''.join(letters))
    assert omitted == expected(len(names)), (names, omitted)
    # Every assignment on every one-name deletion extends to at least one word.
    for i in range(len(names)):
        assert all(w[:i]+str(1-int(w[i]))+w[i+1:] not in omitted for w in omitted)
    return sorted(omitted)


def replay(core, t):
    tr = Trace(cyclic=core == 5).line(t.bit_length(), off_branch=True)
    name = tr.name
    e, j, x = selected(t)
    y = tr.birth[x].inputs[1]
    z = tr.advance(y)
    u = tr.advance(x)
    u2 = tr.advance(u)
    p, q = ('P'+str(e), t, j), ('Q'+str(e), t, j)
    h = name(('H', t, 0))
    xs = [name(selected(1 << i)[2]) for i in range(t.bit_length()-1)]
    initial = name(('A', 1, 5))
    roots = {initial, *xs}
    old = {tr.a, h, name(('H', t//2, 0)), name(('H', 1, 0)), *xs}
    for i in range(t.bit_length()-1):
        b = 1 << i
        role, j0, _ = selected(b)
        old.update(name(('R'+str(role), b+d, (b-d)*(j0//b))) for d in (1, 2) if d < b)
    first = sorted((k for k in tr.raw if max(k) < name(x)-1), key=max)
    first.extend(tr.birth[('A', 2, 8)].knots)
    # Locate both knots of each physical producer, with no role tests.
    links = {occ.knots[1]: occ.knots[0] for occ in tr.birth.values()}
    seen = set()
    result = []

    def observe(label, rows):
        assert label not in seen
        seen.add(label)
        implications = []
        known = {tr.a, tr.b, *range(3, 3+core)}
        written = set()
        for k in rows:
            if k in links:
                u0, v0, d = links[k]
                assert (u0, v0, d) in written and u0 in known and v0 in known
                assert k[:2] == (d, tr.a) and k[2] not in known
                implications.append((u0, v0, k[2]))
                known.add(k[2])
            written.add(k)
        completed = {r for _, _, r in implications}
        available = completed - old
        assert roots <= known and old <= known
        matches = all_bindings(roots, available, closure_service(implications))
        survivors = select(matches)
        permutation = sorted(known)
        Random(3539+core+t).shuffle(permutation)
        perm = dict(zip(sorted(known), permutation))
        shifted = [tuple(perm[v] for v in row) for row in implications]
        check = all_bindings(set(map(perm.get, roots)), set(map(perm.get, available)),
                             closure_service(shifted))
        assert check == {(perm[w], perm[c]) for w, c in matches}
        assert select(check) == set(map(perm.get, survivors))
        with Solver(name='cadical153', bootstrap_with=formulas(rows)) as sat:
            for w, c in matches:
                check_all_words(sat, [tr.a, initial, *xs, w, c])
        # Scoring happens separately, on all offered physical pairs.
        legal = read_knots(rows, seed_count=core)
        assert len(legal.assignments) == 1
        assert set(legal.assignments[0].producers) == completed
        partners = {v for pair in legal.pairs if h in pair for v in pair if v != h}
        assert partners <= available
        result.append(dict(stage=label, knots=len(rows), candidates=len(available),
                           ordered_pairs=len(available)*(len(available)-1),
                           bindings=sorted(matches), selected=sorted(survivors),
                           actual=sorted(partners), correct=survivors == partners))

    def extend(rows, birth, labels):
        out = rows.copy()
        for k, label in zip(tr.birth[birth].knots, labels, strict=True):
            assert frozenset(k[:2]) in read_knots(out, seed_count=core).pairs
            assert all(k[2] not in row for row in out)
            out.append(k)
            if label:
                observe(label, out)
        return out

    saved = extend(first, x, ('X pending', 'saved'))
    extend(saved, z, ('Y advance pending', 'Y advance'))
    after_p = extend(saved, p, ('P pending', 'P finished'))
    after_q = extend(after_p, q, ('Q pending', 'Q finished'))
    after_u = extend(saved, u, ('X advance pending', 'X advance'))
    extend(after_u, u2, ('second advance pending', 'second advance'))
    extend(after_q[:-1], u, ('Q and X advance pending', 'X advance with Q pending'))
    return dict(start=core, T=t, old=sorted(old), sources=sorted(roots), H=h,
                names={tag:name(value) for tag,value in
                       [('V', ('V', t, j)), ('X',x), ('Y',y), ('Z',z), ('P',p), ('Q',q), ('U',u), ('U2',u2)]},
                width=len(roots)+3, exclusions=sorted(expected(len(roots)+3)), stages=result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    opts = parser.parse_args()
    grid = [(5,4)] if opts.pilot else [(s, t) for t in (4,8,16) for s in (5,6)]
    print(json.dumps([replay(s, t) for s, t in grid], indent=2))
