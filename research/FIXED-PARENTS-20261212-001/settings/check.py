"""Check full projected missing words, identical settings of the other names and later trials."""
from argparse import ArgumentParser
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from math import comb
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[2] / "LOSS-DEPENDENCE-20261212-001/settings/check.py"
spec = spec_from_file_location("fixed_name_tools", SOURCE)
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
rules, old = prior.rules, prior.old
Q, B, C, D = prior.Q, prior.B, prior.C, prior.D
R, E = (49, 50), tuple(range(69, 75))
MIDDLE = (43, 44, 47, 48)
TAIL = ((51, 52), (53, 54), (75, 76), (55, 77))
WATCH = (81, 87)


def full_formula(d, old_missing, first):
    """Both old exteriors and the conditional internal table, all physical names fixed."""
    contexts = []
    for s in (0, 1):
        pin = dict(zip(Q, (1, 1-s, 0, 0, 0, 0), strict=True))
        outside = rules.fixed(d, old_missing, pin)
        factors = [outside, d.parity(R+B+C+D+E, 1-s)]
        factors.extend(d.weight(group, range(1, 6)) for group in (B, C, D, E))
        r_or_c = d.either(d.parity(R, 1), d.parity(C, 0))
        if first in ((43, 44), (47, 48)):
            q_child, a_child = (D, E) if first == (43, 44) else (E, D)
            factors.append(d.either(r_or_c, d.parity(a_child, 0)))
            if s == 0:
                factors.append(d.either(d.parity(B, 0), d.parity(q_child, 0)))
        else:
            factors.append(r_or_c)
            if s == 0:
                factors.append(d.parity(B, 0))
        contexts.append(d.all(factors))
    assert not d.both(*contexts)
    return d.either(*contexts)


def by_multiplicity(s, crossing):
    """Count assignments outside B, once per setting, using letter counts only."""
    counts = [0, 0]
    for r, c, q, a in product(range(3), range(1, 6), range(1, 6), range(1, 6)):
        b = (1+s+r+c+q+a) % 2
        if r != 1 and c % 2 and (crossing or a % 2):
            continue
        if s == 0 and b and (crossing or q % 2):
            continue
        counts[b] += comb(2,r)*comb(6,c)*comb(6,q)*comb(6,a)
    return counts


def probe(d, root, pins):
    """An actual earlier even setting, opposite R, C odd, D and E mixed even."""
    other = pins | {x: int(x in (49, 57, 63, 64, 69, 70)) for x in R+C+D+E}
    f = rules.fixed(d, root, other)
    words = [w for w in product((0,1), repeat=6) if rules.fixed(d, f, dict(zip(B,w))) == 1]
    assert all(sum(w) % 2 for w in words)
    return len(words)


def subset_counts(d, tables, live):
    x = tables[(43,47)]
    assert all(tables[t] == x for t in tables if t[0] <= 44 < t[1])
    delta = {}
    for pair in ((43,44),(47,48)):
        y = tables[pair]
        assert d.both(x,y) == x
        added = d.count(d.both(y,d.negate(x)),live)
        # Negative control: reversing the proposed inclusion must fail.
        assert added > 0 and d.both(y,x) != y
        delta[str(pair)] = added
    return delta


def run(start, pilot):
    w = old.parity_contexts(start, Q)
    d = rules.Diagram()
    source = d.negate(start.dd.copy_to(start.allowed, d))
    ext = start.live - set(Q)
    pins = [{x: int(x in one) for x in ext} for one in old.EXTERIOR_ONES]
    tables, tapes, stats = {}, {}, {}
    for first in combinations(MIDDLE, 2):
        second = tuple(y for y in MIDDLE if y not in first)
        now = prior.advance(start, prior.PREFIX[:3] + (first,second))
        current = d.negate(now.dd.copy_to(now.allowed,d))
        assert current == full_formula(d,source,first)
        crossing = first[0] <= 44 < first[1]
        live = ext | set(R+B+C+D+E)
        assert now.live == live
        settings = [by_multiplicity(s,crossing) for s in (0,1)]
        for s, pin in enumerate(pins):
            conditional = rules.fixed(d, current, pin)
            _, actual = prior.count_settings(d,conditional,live-ext)
            assert actual == (settings[s] if w[s] else [0,0])
        _, aggregate = prior.count_settings(d,current,live)
        assert aggregate == [sum(w[s]*settings[s][p] for s in (0,1)) for p in (0,1)]
        count = probe(d,current,pins[0])
        assert count == (0 if crossing else 32)
        stats[str(first)] = dict(fifth=second, per_original_setting=[z if t else None for z,t in zip(settings,w)],
                                 all_settings=aggregate, missing_words=d.count(current,live),
                                 missing_B_words_at_probe=count)
        tables[first] = current
        tapes[first] = now
    # No common assignment to the full exterior changes the required B parity.
    sets = {key: prior.count_settings(d, t, live)[0] for key,t in tables.items()}
    for x,y in combinations(sets.values(), 2):
        assert not d.both(x[0],y[1]) and not d.both(x[1],y[0])
    # Algebraic control on the same cut-five tables. No new history is sampled.
    x = tables[(43,47)]
    odd_de = d.both(d.parity(D,1), d.parity(E,1))
    shared = d.both(x,odd_de)
    assert shared and all(d.both(y,odd_de) == shared for y in tables.values())
    shared_count = d.count(shared, live)
    odd_only = {}
    combinations_at_five = {}
    for name, pair, q_side in (("first", (43,44), D), ("second", (47,48), E)):
        # Proof corollary only: inspect the same missing list, without adding births.
        # Rows are B parity and columns are the parity of the six made within Q.
        table = []
        for s, pin in enumerate(pins):
            y = rules.fixed(d,tables[pair],pin)
            n = [[d.count(d.all([y,d.parity(B,b),d.parity(q_side,q)]), live-ext)
                  for q in (0,1)] for b in (0,1)]
            assert n[0][1] == n[1][0]
            assert [[bool(v) for v in row] for row in n] == [
                [bool(w[s]),bool(w[s])], [bool(w[s]),bool(w[s] and s)]]
            table.append(n)
        combinations_at_five[name] = table
        mask = d.parity(q_side,1)
        on_x = d.both(x,mask)
        on_y = d.both(tables[pair],mask)
        assert on_x and (on_x == on_y) == (w[1] == 0)
        # Compare the restrictions at each original setting available here.
        for s,pin in enumerate(pins):
            h = rules.fixed(d,on_x,pin)
            assert bool(h) == bool(w[s])
            assert bool(rules.fixed(d,shared,pin)) == bool(w[s])
            assert (h == rules.fixed(d,on_y,pin)) == (s == 0 or not w[s])
        odd_only[name] = dict(on_crosses=d.count(on_x,live), on_doubles=d.count(on_y,live),
                              identical=on_x == on_y)
    deltas = {5: subset_counts(d,tables,live)}
    if not pilot:
        for n, pair in enumerate(TAIL, 6):
            d = rules.Diagram()
            for first, tape in tapes.items():
                after = prior.advance(tape, (pair,))
                tables[first] = d.negate(after.dd.copy_to(after.allowed,d))
                if n == 9:
                    cnt = old.literal_counts(old.projected(tape,{}), pair, WATCH)
                    assert cnt.successor() == old.literal_successor(old.projected(after,{}),WATCH)
                    odd = stats[str(first)]["all_settings"][1]
                    assert sum(cnt.complete_orbits) == odd * 21600
                    stats[str(first)]["four_word_witnesses_81_87"] = sum(cnt.complete_orbits)
                tapes[first] = after
            assert all(t.live == after.live for t in tapes.values())
            deltas[n] = subset_counts(d,tables,after.live)
    return dict(original_settings=w, by_fourth_pair=stats,
                missing_after_doubles_only=deltas, same_odd_D_E_rows=shared_count,
                odd_Q_child=odd_only, B_and_Q_child_at_five=combinations_at_five)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    opts = parser.parse_args()
    arms = rules.initial()
    assert rules.first_round(arms)[1] == Q
    jobs = list(zip(rules.ARM_NAMES, arms, strict=True))
    print(json.dumps({k: run(t,opts.pilot) for k,t in (jobs[:1] if opts.pilot else jobs)},
                     sort_keys=True, indent=2))
