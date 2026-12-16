"""Coordinator's own check of the referee's notes on the four-payment reader and the copy, and of its
counterexample to the summary sentence on ancestors. Written from the definitions with explicit boolean
tables of missing words. It imports nothing from the study or from the referee.

Law (q fresh names, here six): paying two living names keeps a word (s, y) missing exactly when y is mixed and
(s, p) was missing for both payer fillings p of parity 1 + parity(y). A payment is legal exactly when two
missing words differ on exactly its pair.

Part 1  the reader (1,2), (3,4), (5,7), trial (6,13) on a six that stands alone, of both kinds, and on a six
        whose parity is tied to a pair of other names (run on the whole table of 24 names).
Part 2  the copy (1,2), (3,4), then (7,13) across or (7,8) within, then (5,6), on the same three starts:
        which of its intact births have an odd word in a missing word (the study's "admits an odd word"),
        total parities, and the settings of the pair it keeps.
Part 3  the one-fresh-name parity rules: no later payment has exactly the m marked ancestors when the start
        has m + 1 names, and one exists after exactly m - 2 earlier payments when it has m + 2.

At each setting of the other names an intact six misses nothing, every odd word, or the mixed even words
(counted below as none, all_odd_missing, mixed_even_missing; anything else as other).

A reading of an issue inside a larger table is computed two ways where the whole table is small enough
(directly, and setting by setting of the other names) and setting by setting otherwise. The second way is
exact, not an approximation: the update reads the two payer letters at fixed values of every other letter,
so settings of names that the reading never spends evolve separately, and a payment is legal on the whole
table exactly when it is supported at one of them.
"""
import itertools, json, sys, time

import numpy as np

Q = 6
WORDS6 = list(itertools.product((0, 1), repeat=6))
ODD = np.array([sum(w) % 2 == 1 for w in WORDS6])
MIXED_EVEN = np.array([sum(w) in (2, 4) for w in WORDS6])


def classes(H, names, i, j):
    a, b = names.index(i), names.index(j)
    Hm = np.moveaxis(H, (a, b), (-2, -1))
    return Hm[..., 0, 0] & Hm[..., 1, 1], Hm[..., 0, 1] & Hm[..., 1, 0]


def pay(H, names, i, j, nxt, q=Q):
    """One payment. Returns (supported, new table, new names, fresh names)."""
    e, o = classes(H, names, i, j)
    ok = bool(e.any() or o.any())
    new = np.zeros(e.shape + (2,) * q, dtype=bool)
    for y in itertools.product((0, 1), repeat=q):
        s = sum(y)
        if 0 < s < q:
            new[(Ellipsis,) + y] = e if s % 2 else o
    fresh = list(range(nxt, nxt + q))
    return ok, new, [n for n in names if n not in (i, j)] + fresh, fresh


def rows(H, names, X):
    """The table as one row of 64 per setting of the names outside the issue X."""
    idx = [names.index(x) for x in X]
    n = len(names)
    return np.moveaxis(H, idx, list(range(n - 6, n))).reshape(-1, 64)


def kinds(H, names, X):
    R = rows(H, names, X)
    none = ~R.any(axis=1)
    odd = (R == ODD).all(axis=1)
    even = (R == MIXED_EVEN).all(axis=1)
    return dict(settings=int(R.shape[0]), none=int(none.sum()), all_odd_missing=int(odd.sum()),
                mixed_even_missing=int(even.sum()),
                other=int(R.shape[0] - none.sum() - odd.sum() - even.sum()))


def reader_direct(H, names, X, nxt):
    """The four payments on the whole table; the reading ends at the first refusal."""
    x = list(X)
    flags = []
    ok, H, names, A = pay(H, names, x[0], x[1], nxt); flags.append(ok)
    if not ok: return flags, H, names
    ok, H, names, B = pay(H, names, x[2], x[3], nxt + 6); flags.append(ok)
    if not ok: return flags, H, names
    ok, H, names, C = pay(H, names, x[4], A[0], nxt + 12); flags.append(ok)
    if not ok: return flags, H, names
    ok, H, names, E = pay(H, names, x[5], B[0], nxt + 18); flags.append(ok)
    return flags, H, names


def reader_by_settings(H, names, X):
    """The same reading, one distinct row at a time. A row at which a payment has no support becomes empty."""
    R = rows(H, names, X)
    overall = [False] * 4
    distinct = 0
    for row in np.unique(R, axis=0):
        if not row.any():
            continue
        distinct += 1
        h, nm = row.reshape((2,) * 6).copy(), [1, 2, 3, 4, 5, 6]
        ok1, h, nm, A = pay(h, nm, 1, 2, 7)
        ok2, h, nm, B = pay(h, nm, 3, 4, 13)
        ok3, h, nm, C = pay(h, nm, 5, 7, 19)
        ok4, h, nm, E = pay(h, nm, 6, 13, 25)
        for k, ok in enumerate((ok1, ok2, ok3, ok4)):
            overall[k] = overall[k] or ok
    return overall, distinct


def copy(H, names, X, nxt, choice):
    x = list(X)
    ok1, H, names, A = pay(H, names, x[0], x[1], nxt)
    ok2, H, names, B = pay(H, names, x[2], x[3], nxt + 6)
    pair = (A[0], B[0]) if choice == 'across' else (A[0], A[1])
    ok3, H, names, C = pay(H, names, pair[0], pair[1], nxt + 12)
    ok4, H, names, D = pay(H, names, x[4], x[5], nxt + 18)
    return [ok1, ok2, ok3, ok4], H, names, dict(A=A, B=B, C=C, D=D)


def parities_of_missing(H, lead=0):
    """Total parities, over all names after the first `lead`, that occur among missing words,
    listed for each setting of the first `lead` names."""
    flat = H.reshape(2 ** lead, -1)
    n = flat.shape[1]
    k = np.arange(n, dtype=np.uint32)
    par = np.zeros(n, dtype=np.uint8)
    while k.any():
        par ^= (k & 1).astype(np.uint8)
        k >>= 1
    return [sorted(set(par[r].tolist())) for r in flat]


def lone(kind):
    return (ODD if kind == 'all_odd_missing' else MIXED_EVEN).reshape((2,) * 6).copy(), [1, 2, 3, 4, 5, 6]


def tied():
    """Names 1-6 are the six and 7, 8 a pair: at pair parity 0 the six misses every odd word, at pair
    parity 1 the mixed even words. It is what one payment makes of four names missing every even word."""
    H = np.zeros((2,) * 8, dtype=bool)
    for w in itertools.product((0, 1), repeat=8):
        six, pr = w[:6], w[6:]
        if sum(pr) % 2 == 0:
            H[w] = sum(six) % 2 == 1
        else:
            H[w] = sum(six) in (2, 4)
    return H, [1, 2, 3, 4, 5, 6, 7, 8]


def one_letter_ok(H):
    """No two missing words differ at exactly one name."""
    return not any(bool((H.take(0, axis=a) & H.take(1, axis=a)).any()) for a in range(H.ndim))


out = dict(part1={}, part2={}, part3={})
t0 = time.time()

# the tied start is one payment's issue
H4 = np.zeros((2,) * 4, dtype=bool)
for w in itertools.product((0, 1), repeat=4):
    H4[w] = sum(w) % 2 == 0
ok, Hb, nb, fresh = pay(H4, [101, 102, 7, 8], 101, 102, 1)
Ht, nt = tied()
out['part1']['tied_start_is_one_issue'] = bool(ok and nb == [7, 8, 1, 2, 3, 4, 5, 6]
                                               and (np.moveaxis(Hb, (0, 1), (-2, -1)) == Ht).all())

# Part 1
for kind in ('all_odd_missing', 'mixed_even_missing'):
    H, names = lone(kind)
    assert one_letter_ok(H)
    flags, H2, names2 = reader_direct(H, names, [1, 2, 3, 4, 5, 6], 7)
    by, distinct = reader_by_settings(*lone(kind), [1, 2, 3, 4, 5, 6])
    out['part1']['lone_' + kind] = dict(direct=flags, by_settings=by, names_after=len(names2))
H, names = tied()
assert one_letter_ok(H)
out['part1']['tied_kinds_at_start'] = kinds(H, names, [1, 2, 3, 4, 5, 6])
by, distinct = reader_by_settings(H, names, [1, 2, 3, 4, 5, 6])
flags, H2, names2 = reader_direct(H, names, [1, 2, 3, 4, 5, 6], 9)
assert names2[:2] == [7, 8]
support = H2.reshape(4, -1).any(axis=1).tolist()
out['part1']['tied'] = dict(direct=flags, by_settings=by, distinct_rows=distinct, names_after=len(names2),
                            pair_settings_with_missing_words_after=dict(zip(('00', '01', '10', '11'), support)),
                            one_letter_ok_after=one_letter_ok(H2))
del H2

# Part 2
tables = {}
for kind in ('all_odd_missing', 'mixed_even_missing'):
    for choice in ('across', 'within'):
        H, names = lone(kind)
        legal, Hc, nc, births = copy(H, names, [1, 2, 3, 4, 5, 6], 7, choice)
        tables[kind, choice] = Hc
        rec = dict(copy_payments=legal, names_after=len(nc), missing_words=int(Hc.sum()),
                   total_parities_of_missing_words=parities_of_missing(Hc)[0])
        intact = ['C', 'D'] + (['B'] if choice == 'within' else [])
        for b in intact:
            k = kinds(Hc, nc, births[b])
            reading, distinct = reader_by_settings(Hc, nc, births[b])
            rec[b] = dict(kinds=k, odd_word_in_a_missing_word=k['all_odd_missing'] > 0, reading=reading)
            assert k['other'] == 0 and reading[3] == (k['all_odd_missing'] > 0)
        out['part2']['lone_%s_%s' % (kind, choice)] = rec
for choice in ('across', 'within'):
    H, names = tied()
    legal, Hc, nc, births = copy(H, names, [1, 2, 3, 4, 5, 6], 9, choice)
    assert nc[:2] == [7, 8]
    same = {}
    for z, tag in enumerate(('00', '01', '10', '11')):
        kind = 'all_odd_missing' if tag in ('00', '11') else 'mixed_even_missing'
        same[tag] = bool((Hc.reshape((4,) + (2,) * 22)[z] == tables[kind, choice]).all())
    k = kinds(Hc, nc, births['D'])
    reading, distinct = reader_by_settings(Hc, nc, births['D'])
    out['part2']['tied_' + choice] = dict(
        copy_payments=legal, names_after=len(nc),
        pair_settings_with_missing_words_after=dict(zip(('00', '01', '10', '11'),
                                                        Hc.reshape(4, -1).any(axis=1).tolist())),
        slice_equals_lone_copy_of_its_kind=same,
        total_parities_of_the_22_new_names=dict(zip(('00', '01', '10', '11'), parities_of_missing(Hc, lead=2))),
        D=dict(kinds=k, reading=reading))
    del Hc

# Part 3: one fresh name, rule y = x1 + x2 + c, a payment must leave at least three names
def pay1(H, names, anc, i, j, c, nxt):
    e, o = classes(H, names, i, j)
    new = np.zeros(e.shape + (2,), dtype=bool)
    for y in (0, 1):
        new[..., y] = e if (c + y) % 2 == 0 else o
    rest = [n for n in names if n not in (i, j)]
    a2 = {n: anc[n] for n in rest}
    a2[nxt] = anc[i] | anc[j]
    return bool(new.any()) and len(rest) + 1 >= 3, new, rest + [nxt], a2


def routes(H, names, anc, c, M, depth=0, nxt=100):
    """Least number of earlier payments before a legal payment whose ancestors are exactly M, over every
    legal history; None if there is none."""
    best = None
    for i, j in itertools.combinations(names, 2):
        ok, H2, n2, a2 = pay1(H, names, anc, i, j, c, nxt)
        if not ok:
            continue
        if anc[i] | anc[j] == M:
            best = depth if best is None else min(best, depth)
            continue
        r = routes(H2, n2, a2, c, M, depth + 1, nxt + 1)
        if r is not None:
            best = r if best is None else min(best, r)
    return best


res = []
for m in (3, 4):
    for extra in (1, 2):
        N = m + extra
        for h in (0, 1):
            for ext in itertools.product((0, 1), repeat=extra):
                for c in (0, 1):
                    H = np.zeros((2,) * N, dtype=bool)
                    for w in itertools.product((0, 1), repeat=m):
                        if sum(w) % 2 == h:
                            H[w + ext] = True
                    names = list(range(1, N + 1))
                    anc = {n: frozenset([n]) for n in names}
                    res.append(dict(m=m, N=N, cls=h, exterior=list(ext), c=c,
                                    least_earlier_payments=routes(H, names, anc, c, frozenset(range(1, m + 1)))))
short = [r for r in res if r['N'] == r['m'] + 1]
longer = [r for r in res if r['N'] == r['m'] + 2]
out['part3'] = dict(
    cases_with_m_plus_1_names=len(short),
    of_them_with_a_route=sum(r['least_earlier_payments'] is not None for r in short),
    cases_with_m_plus_2_names=len(longer),
    of_them_with_a_route_after_exactly_m_minus_2=sum(r['least_earlier_payments'] == r['m'] - 2 for r in longer),
    cases=res)
out['seconds'] = round(time.time() - t0, 1)

json.dump(out, open(sys.argv[1], 'w'), indent=1)
p1, p2, p3 = out['part1'], out['part2'], out['part3']
print('tied start is one issue:', p1['tied_start_is_one_issue'])
print('reader, lone, all odd missing:', p1['lone_all_odd_missing'])
print('reader, lone, mixed even missing:', p1['lone_mixed_even_missing'])
print('reader, tied:', p1['tied'])
for k, v in p2.items():
    if k.startswith('lone'):
        print(k, v['copy_payments'], v['names_after'], v['missing_words'], v['total_parities_of_missing_words'],
              {b: (v[b]['odd_word_in_a_missing_word'], v[b]['reading'], v[b]['kinds']) for b in ('B', 'C', 'D') if b in v})
    else:
        print(k, v)
print('part 3:', {k: v for k, v in p3.items() if k != 'cases'})
print('seconds', out['seconds'])
