"""Ticket A, collection: the preparation of design.md on both histories from the one seed.

Run from the repository root:
    prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/collect.py
Writes collect.json beside this file.  Every assertion below is a check of a claim made in
collection.md; a failed assertion stops the run at the first step that does not fit.
"""
from fractions import Fraction as Q
from itertools import product, combinations
from pathlib import Path
import json
import resource
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare as P  # noqa: E402
from prepare import law  # noqa: E402

OUT = Path(__file__).with_name('collect.json')


# ---------------------------------------------------------------------------
# 1. The law, checked against its plain statement on small states.
# ---------------------------------------------------------------------------
def words_of(h, names):
    """All missing words of h as tuples over names (names in increasing order)."""
    pos = {n: j for j, n in enumerate(names)}
    out = set()
    acc = [0] * len(names)

    def walk(n):
        if n == 0:
            return
        if n == 1:
            out.add(tuple(acc))
            return
        i, a, b = law.nodes[n]
        acc[pos[i]] = 0
        walk(a)
        acc[pos[i]] = 1
        walk(b)
        acc[pos[i]] = 0
    walk(h)
    return out


def split(missing, names, x, y):
    """Group missing words by their letters off the pair: rest -> set of payer fillings."""
    ix, iy = names.index(x), names.index(y)
    keep = [j for j in range(len(names)) if j not in (ix, iy)]
    by_rest = {}
    for w in missing:
        by_rest.setdefault(tuple(w[j] for j in keep), set()).add((w[ix], w[iy]))
    return [names[j] for j in keep], by_rest


def plain_pay(missing, names, x, y, fresh):
    """The update as stated: (s, w) is missing afterwards exactly when w is mixed and
    (s, p) was missing for both payer fillings p of parity 1 + parity(w)."""
    rest, by_rest = split(missing, names, x, y)
    out = set()
    for s, fills in by_rest.items():
        for w in product((0, 1), repeat=len(fresh)):
            k = sum(w)
            if k in (0, len(fresh)):
                continue
            need = [(0, 1), (1, 0)] if k % 2 == 0 else [(0, 0), (1, 1)]
            if all(f in fills for f in need):
                out.add(s + w)
    return rest + list(fresh), out


def plain_legal(missing, names, x, y):
    """Two missing words differ exactly on the pair."""
    _, by_rest = split(missing, names, x, y)
    return any({(0, 0), (1, 1)} <= f or {(0, 1), (1, 0)} <= f for f in by_rest.values())


def law_check():
    """The seed and its first two payments, against the plain statement of the law:
    every missing word, full one-letter erasures, and the legality of every pair."""
    names = list(range(1, 9))
    missing = {w for w in product((0, 1), repeat=8) if sum(w) in (2, 4, 6)}
    h = law.seed()
    assert words_of(h, names) == missing
    record = []
    for j, pair in enumerate([(1, 2), (3, 9), None]):
        for w in missing:
            for i in range(len(names)):
                v = list(w)
                v[i] ^= 1
                assert tuple(v) not in missing, 'two missing words differ at one name'
        adj = law.menu(h)[0]
        legal = 0
        for a, b in combinations(names, 2):
            pl = plain_legal(missing, names, a, b)
            assert pl == bool(adj[a] >> b & 1) == bool(law.pay(h, a, b, 10000)), (a, b)
            legal += pl
        entry = dict(names=len(names), missing=len(missing), pairs_tested=len(names) * (len(names) - 1) // 2,
                     legal_pairs=legal)
        record.append(entry)
        if pair is None:
            break
        x, y = pair
        fresh = list(range(9 + 6 * j, 15 + 6 * j))
        names2, missing2 = plain_pay(missing, names, x, y, fresh)
        h, row = law.step(h, (x, y), fresh[0])
        names_sorted = sorted(names2)
        perm = [names2.index(n) for n in names_sorted]
        missing2 = {tuple(w[k] for k in perm) for w in missing2}
        assert words_of(h, names_sorted) == missing2, ('the update differs from its plain statement', j)
        entry['then_paid'] = [x, y]
        names, missing = names_sorted, missing2
    return record


def six_with(parity):
    """A separate six on names 3..8 whose missing words are the mixed words of one parity."""
    return law.place(tuple(int(w % 2 == parity and 0 < w < 6) for w in range(7)), 8)


def odd_tests():
    out = {}
    for parity in (0, 1):
        for kind in ('five', 'reader'):
            plan = P.Plan(next_birth=1)
            X = tuple(range(3, 9))
            getattr(plan, kind)(X, kind)
            r = P.Run(six_with(parity), next_birth=1)
            ok = r.run(plan.steps)
            out['%s on %s six' % (kind, 'odd' if parity else 'even')] = dict(
                passes=ok, steps=len(r.rows), refused_at=None if ok else len(r.rows))
    assert out['five on odd six']['passes'] and not out['five on even six']['passes']
    assert out['reader on odd six']['passes'] and not out['reader on even six']['passes']
    return out


def seed_knot_checks():
    sys.path.insert(0, str(P.ROOT / 'ISSUE-SIZE-20261216-001'))
    from control import check
    seed = {format(k, '08b') for k in range(256) if bin(k).count('1') in (2, 4, 6)}
    join = {format(k, '08b') for k in range(256) if bin(k).count('1') % 2 == 0 and bin(k).count('1') not in (0, 8)}
    return {'seed (missing: even words with two, four or six ones)': check(8, seed),
            'joining rule on 2+6 names (missing: mixed even words)': check(8, join)}


# ---------------------------------------------------------------------------
# 2. The two histories
# ---------------------------------------------------------------------------
def groups_of(h):
    """Living names grouped by birth."""
    g = {}
    for x in law.labels(h):
        g.setdefault(P.birth(x), []).append(x)
    return {k: sorted(v) for k, v in sorted(g.items())}


def part_parities(h):
    """Each part of the menu partition and the set of total parities it takes."""
    ps = P.menu_parts(h)
    proj = P.parity_projection(h, [sorted(p) for p in ps])
    out = []
    for j, p in enumerate(ps):
        out.append(dict(size=len(p), first=min(p), parities=sorted({v[j] for v in proj})))
    return out, proj


def build(history):
    d = P.preparation(history)
    plan = d['plan']
    r = P.Run()
    assert r.run(plan.steps)
    return d, r


def check_history(history, d, r):
    steps = d['plan'].steps
    rec = {}
    states = r.states  # states[j] is the table after j payments

    # Opening: after the seed double and four crosses (5 payments).
    h5 = states[5]
    W, V, S, T = (d['opening'][k] for k in 'WVST')
    rows, rests = P.by_weights(h5, [list(W), list(V), list(S), list(T)], symmetry_samples=100)
    sizes5 = sorted(len(p) for p in P.menu_parts(h5))
    rec['after opening'] = dict(
        parts=sizes5,
        WVST_signs=sorted({P.sign(w) for w in rows}),
        WVST_all_mixed=all(0 < x < 6 for w in rows for x in w),
        WVST_part_separate=len(rests) == 1)
    pw, prest = P.words_on(h5, [7, 8, 13, 14])
    rec['after opening']['pairs 7,8 and 13,14'] = sorted(''.join(map(str, w)) for w in pw)
    assert rec['after opening']['WVST_signs'] == sorted(s for s in map(''.join, product('01', repeat=4)) if s.count('1') % 2)

    # After the odd test on W (10 payments): its whole residue separates; V,S,T even total.
    h10 = states[10]
    ps10 = P.menu_parts(h10)
    residue = set(d['opening']['Wtest']['residue'])
    rows, rests = P.by_weights(h10, [list(V), list(S), list(T)], symmetry_samples=100)
    rec['after odd test on W'] = dict(
        parts=sorted(len(p) for p in ps10),
        residue=sorted(residue),
        residue_is_a_whole_part=frozenset(residue) in ps10,
        VST_signs=sorted({P.sign(w) for w in rows}),
        VST_all_mixed=all(0 < x < 6 for w in rows for x in w),
        VST_separate=len(rests) == 1)
    assert rec['after odd test on W']['residue_is_a_whole_part']
    assert rec['after odd test on W']['VST_signs'] == ['000', '011', '101', '110']

    # After the six earlier payments (16 payments): parity projection of the groups.
    h16 = states[16]
    B = d['births']
    groups16 = [[V[4]], [V[5]]] + [list(b) for b in B] + [[S[4]], [S[5]], [T[4]], [T[5]]]
    proj = P.parity_projection(h16, groups16)
    rec['after the six earlier payments'] = dict(
        parts=sorted(len(p) for p in P.menu_parts(h16)),
        groups=['25', '26', 'A', 'B', 'C', 'D', 'E', 'F', '31', '32', '37', '38'],
        parity_vectors=sorted(''.join(map(str, v)) for v in proj))

    # Each pair conversion.  Before its crosses take the parity relation R of
    # (rest, pi(A), pi(B)); after its 20 payments take the relation of (rest, x+y).
    # Prediction: the survivors carry the joint parity t = pi(A)+pi(B), and the first
    # cross restores both orientations of its payers, which toggles pi(A) and pi(B)
    # together, so (rest, t) survives exactly when some (rest, a, t+a) and
    # (rest, a+1, t+a+1) are both in R.
    conv = []
    start = 16
    for i in range(3):
        a, b = B[2 * i], B[2 * i + 1]
        x, y = d['payers'][i + 1]
        end = start + 20
        hb, ha = states[start], states[end]
        rest_groups = [[V[4]], [V[5]]] + [list(B[k]) for k in range(2 * i + 2, 6)]
        rest_groups += [[d['payers'][k + 1][0]] for k in range(i)] + [[d['payers'][k + 1][1]] for k in range(i)]
        rest_groups += [[S[4]], [S[5]], [T[4]], [T[5]]]
        before = P.parity_projection(hb, rest_groups + [list(a), list(b)])
        after = {v[:-2] + ((v[-2] + v[-1]) % 2,) for v in P.parity_projection(ha, rest_groups + [[x], [y]])}
        plain = {v[:-2] + ((v[-2] + v[-1]) % 2,) for v in before}
        predicted = {v[:-2] + ((v[-2] + v[-1]) % 2,) for v in before
                     if v[:-2] + (1 - v[-2], 1 - v[-1]) in before}
        guard = sorted(''.join(map(str, v[:2])) + ':' + str(v[-1]) for v in plain - predicted)
        new_parts = [p for p in P.menu_parts(ha) if min(p) >= P.first_name(17 + 20 * i)]
        conv.append(dict(pair='ABCDEF'[2 * i:2 * i + 2], survivors=[x, y],
                         survivors_carry_joint_parity_with_both_orientations=after == predicted,
                         joint_relation_unchanged=after == plain,
                         removed_by_the_restored_orientations=sorted(set(guard)),
                         relation_size_before=len(plain), relation_size_after=len(after),
                         cleared_parts=sorted(len(p) for p in new_parts if not ({x, y} & p))))
        assert after == predicted, ('the joint parity is not carried to the survivors', i)
        start = end
    rec['pair conversions'] = conv

    # Before collection: the eight final payers form one separate part.
    hc = states[d['collect_at']]
    ps = P.menu_parts(hc)
    payer_names = sorted(sum(map(list, d['payers']), []))
    pw, prest = P.words_on(hc, payer_names)
    assert len(prest) == 1, 'the eight payers are not a separate factor'
    assert frozenset(payer_names) in ps
    words = set(pw)
    idx = {n: j for j, n in enumerate(payer_names)}

    def sums(w):
        return [w[idx[a]] ^ w[idx[b]] for a, b in d['payers']]
    other = 1 + history  # P on the first history, Q on the second
    formula = {w for w in product((0, 1), repeat=8)
               if sum(sums(w)) % 2 == 0 and (sums(w)[0] or sums(w)[other - 1])}
    rec['before collection'] = dict(
        parts=sorted(len(p) for p in ps),
        payers=[list(p) for p in d['payers']],
        payers_one_whole_part=True,
        payer_words=len(words),
        payer_formula='pair sums s_V,s_AB,s_CD,s_EF of even total, and s_V or s_%s equal to one' % ('AB' if history == 1 else 'CD'),
        payer_formula_exact=words == formula,
        predicted_signs=P.predicted_signs(words, d['payers']),
        exterior=next(iter(prest)))
    assert words == formula

    # After collection: the receiving factor.
    h = r.h
    groups = [list(g) for g in d['receivers']]
    rows, rests = P.by_weights(h, groups, symmetry_samples=500, seed=history)
    signs = sorted({P.sign(w) for w in rows})
    full = all((w in rows) == (all(0 < x < 6 for x in w) and P.sign(w) in signs)
               for w in product(range(7), repeat=4))
    psf = P.menu_parts(h)
    rnames = frozenset(sum(groups, []))
    rec['after collection'] = dict(
        parts=sorted(len(p) for p in psf),
        receivers={k: list(g) for k, g in zip('UPQR', d['receivers'])},
        receiver_part_is_exactly_the_24=rnames in psf,
        separate_factor=len(rests) == 1,
        every_issue_mixed_and_table_is_mixed_words_with_listed_signs=full,
        signs=signs,
        exterior=next(iter(rests)),
        living=len(law.labels(h)))
    assert len(rests) == 1 and full and rnames in psf
    assert signs == rec['before collection']['predicted_signs']

    # One common older setting: one missing word of the final table and each group's
    # weight in it; every part has one fixed total parity.
    w = P.one_word(h)
    gr = groups_of(h)
    parities, _ = part_parities(h)
    rec['one common setting'] = dict(
        weights_by_birth={str(k): sum(w[x] for x in v) for k, v in gr.items()},
        part_total_parities=parities,
        every_part_has_one_parity=all(len(p['parities']) == 1 for p in parities))
    assert rec['one common setting']['every_part_has_one_parity']
    return rec


def lineage(d):
    out = []
    for s in d['plan'].steps:
        x, y = s['pair']
        out.append(dict(birth=s['birth'], first=s['names'][0], label=s['label'], payers=[x, y],
                        payer_births=[P.birth(x), P.birth(y)],
                        payers_born_together=P.birth(x) == P.birth(y)))
    return out


def ancestry(lin, names):
    """All births that are ancestors of the given names, by payer links."""
    by_birth = {e['birth']: e for e in lin}
    todo = sorted({P.birth(n) for n in names})
    seen = set()
    while todo:
        k = todo.pop()
        if k in seen or k == 0:
            seen.add(k)
            continue
        seen.add(k)
        todo.extend(by_birth[k]['payer_births'])
    return seen


def main():
    t0 = time.time()
    out = {}
    out['law check on the seed and its first four payments'] = law_check()
    out['odd tests on a separate six'] = odd_tests()
    out['canonical K1-K3 check of the inputs'] = seed_knot_checks()
    hist = {}
    for history in (1, 2):
        d, r = build(history)
        hist[history] = (d, r)
        out['history %d' % history] = dict(
            schedule=[dict(label=s['label'], pair=list(s['pair']), birth=s['birth'], first=s['names'][0])
                      for s in d['plan'].steps],
            steps=r.rows,
            named=str(P.products(r.rows, 'named')),
            origins=str(P.products(r.rows, 'origins')),
            checks=check_history(history, d, r))
        print('history', history, 'done', round(time.time() - t0, 2), flush=True)
    d1, r1 = hist[1]
    d2, r2 = hist[2]
    c1, c2 = out['history 1']['checks'], out['history 2']['checks']
    # Comparison of the two histories.
    diff = []
    for j, (a, b) in enumerate(zip(r1.rows, r2.rows)):
        keys = [k for k in ('pair', 'payer_births', 'named', 'origins', 'slots', 'sizes', 'degrees', 'eligible', 'offers')
                if a[k] != b[k]]
        if keys:
            diff.append(dict(step=j + 1, differs_in=keys,
                             first={k: a[k] for k in keys}, second={k: b[k] for k in keys}))
    l1, l2 = lineage(d1), lineage(d2)
    birth_diff = [dict(birth=a['birth'], first=a['first'], history_1=dict(payers=a['payers'], payer_births=a['payer_births']),
                       history_2=dict(payers=b['payers'], payer_births=b['payer_births']))
                  for a, b in zip(l1, l2) if a['payers'] != b['payers']]
    rnames = sum(map(list, d1['receivers']), [])
    receivers_match = dict(
        receiving_names_equal=d1['receivers'] == d2['receivers'],
        final_payers_equal=d1['payers'] == d2['payers'],
        final_payer_births={'UPQR'[i]: [P.birth(x) for x in p] for i, p in enumerate(d1['payers'])},
        final_payer_births_equal=[[P.birth(x) for x in p] for p in d1['payers']] == [[P.birth(x) for x in p] for p in d2['payers']],
        pairs_born_together={'UPQR'[i]: P.birth(p[0]) == P.birth(p[1]) for i, p in enumerate(d1['payers'])},
        births_whose_payers_differ=birth_diff,
        ancestor_births_of_receivers_1=sorted(ancestry(l1, rnames)),
        ancestor_births_of_receivers_2=sorted(ancestry(l2, rnames)),
        living_names_equal_at_collection=law.labels(r1.h) == law.labels(r2.h),
        living_names_equal_before_collection=law.labels(r1.states[d1['collect_at']]) == law.labels(r2.states[d2['collect_at']]),
        exterior_equal_at_collection=c1['after collection']['exterior'] == c2['after collection']['exterior'],
        exterior_equal_before_collection=c1['before collection']['exterior'] == c2['before collection']['exterior'],
        menus_equal_before_and_at_collection=all(law.menu(r1.states[j])[0] == law.menu(r2.states[j])[0]
                                                 for j in range(d1['collect_at'], len(r1.states))),
        first_menu_difference=next((j for j in range(len(r1.states))
                                    if law.menu(r1.states[j])[0] != law.menu(r2.states[j])[0]), None),
        states_with_different_menus=[j for j in range(len(r1.states))
                                     if law.menu(r1.states[j])[0] != law.menu(r2.states[j])[0]],
        states_with_different_living_names=[j for j in range(len(r1.states))
                                            if law.labels(r1.states[j]) != law.labels(r2.states[j])],
        states_with_identical_tables=[j for j in range(len(r1.states)) if r1.states[j] == r2.states[j]],
        tables_equal_through_step=max(j for j in range(len(r1.states)) if all(r1.states[i] == r2.states[i] for i in range(j + 1))))
    out['comparison'] = dict(step_differences=diff, origins=receivers_match)
    # The frozen predictions.
    s1, s2 = c1['after collection']['signs'], c2['after collection']['signs']
    even = P.even_lists(4)
    out['predictions'] = {
        'U and P cannot be odd together on the first history': all(not (s[0] == '1' and s[1] == '1') for s in s1),
        'U and Q cannot be odd together on the second history': all(not (s[0] == '1' and s[2] == '1') for s in s2),
        'each issue can be odd on the first history': all(any(s[i] == '1' for s in s1) for i in range(4)),
        'each issue can be odd on the second history': all(any(s[i] == '1' for s in s2) for i in range(4)),
        'even total and exactly one extra exclusion, first': sorted(set(even) - set(s1)) == ['1100', '1111'],
        'even total and exactly one extra exclusion, second': sorted(set(even) - set(s2)) == ['1010', '1111'],
        'U and P can be odd together on the second history': any(s[0] == s[1] == '1' for s in s2),
        'U and Q can be odd together on the first history': any(s[0] == s[2] == '1' for s in s1),
        'exchanging the whole issues P and Q maps the first list onto the second':
            sorted(s[0] + s[2] + s[1] + s[3] for s in s1) == s2,
    }
    assert all(out['predictions'].values()), out['predictions']
    out['compute'] = dict(seconds=round(time.time() - t0, 2),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          diagram_nodes=len(law.nodes))
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + '\n')
    print(json.dumps(out['predictions'], indent=1))
    print(json.dumps({k: v for k, v in receivers_match.items() if k != 'births_whose_payers_differ'}, indent=1, default=list))
    print(out['compute'])


if __name__ == '__main__':
    main()
