"""One size past: every history of five payments (28 names), with a third engine (incremental count-level projection,
no D): paying a name of knot a and one of knot b gives
  allowed'(c', f) = OR_{bx,by} allowed(c' + bx e_a + by e_b) and (f + bx + by in W)      (f = ones among the six fresh)
for all 512 W at once.  Checked against eng.py (D-based) on every state through four payments.
Tests, for the knot rules: (iii) unlabeled groups (W0 tables equal under every renaming, >1 wiring), the same renaming
test equivariantly, the labeled test, the automorphism test and the twin test."""
import sys, os, json, itertools, time
from collections import defaultdict, Counter
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, SEED, legal, wmask, is_knot, FULL, wset, wiring_key, knot_canon, general_canon, twin_classes

DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 5
W0 = wmask([0, 1, 3, 5, 7, 8])
VALID = list(range(1, FULL))
KNOT = [w for w in VALID if is_knot(w)]
KI = {w: i for i, w in enumerate(KNOT)}
K = np.zeros((512, 3, 7), dtype=bool)
for w in range(512):
    for s in range(3):
        for f in range(7):
            K[w, s, f] = bool(w >> (f + s) & 1)
t0 = time.time()


def pay_all(A, l, a, b):
    """A: (512, *(l+1)) allowed.  Returns allowed after paying one name of a and one of b."""
    R = len(l)
    nl = list(l); nl[a] -= 1; nl[b] -= 1
    out = np.zeros((512,) + tuple(x + 1 for x in nl) + (7,), dtype=bool)
    combos = [(s, s) for s in range(3)] if a == b else [(bx, by) for bx in (0, 1) for by in (0, 1)]
    for p, q in combos:
        sl = [slice(None)] * (R + 1)
        if a == b:
            s = p
            sl[1 + a] = slice(s, s + l[a] - 1)
        else:
            s = p + q
            sl[1 + a] = slice(p, p + l[a])
            sl[1 + b] = slice(q, q + l[b])
        sub = A[tuple(sl)]
        kk = K[:, s, :].reshape((512,) + (1,) * R + (7,))
        out |= sub[..., None] & kk
    return out, tuple(nl) + (6,)


A_seed = np.zeros((512, 9), dtype=bool)
for w in range(512):
    A_seed[w] = [bool(w >> t & 1) for t in range(9)]

rec = {}            # key -> dict
legal_at = {}       # key -> (512, R, R) for depth < DEPTH
nonempty = {}
checked = 0


def visit(key, A, l, links):
    global checked
    M = ~A
    ne = M.reshape(512, -1).any(axis=1)
    nonempty[key] = ne
    st = St(l, links)
    if len(key) <= 4:
        # check against the D engine
        if len(key) <= 4:
            Z = st.allowed_all()
            assert np.array_equal(Z, A), key
            checked += 1
    r = dict(l=l, links=links)
    r['w0'] = M[W0].copy()
    r['knot'] = np.packbits(M[KNOT].reshape(len(KNOT), -1), axis=1)
    rec[key] = r
    if len(key) < DEPTH:
        L = np.zeros((512, len(l), len(l)), dtype=bool)
        for w in VALID:
            L[w] = legal(M[w], l)
        legal_at[key] = L
        R = len(l)
        for a in range(R):
            for b in range(a, R):
                if (a == b and l[a] < 2) or l[a] < 1 or l[b] < 1:
                    continue
                A2, l2 = pay_all(A, l, a, b)
                visit(key + ((a, b),), A2, l2, links + ((a, R), (b, R)))
    if len(rec) % 300 == 0:
        print('states', len(rec), round(time.time() - t0, 1), flush=True)


visit((), A_seed, (8,), ())
print('states', len(rec), 'checked vs D engine', checked, round(time.time() - t0, 1), flush=True)


def tab(key, w):
    r = rec[key]
    if w == W0:
        return r['w0']
    shape = tuple(x + 1 for x in r['l'])
    n = int(np.prod(shape))
    return np.unpackbits(r['knot'][KI[w]])[:n].astype(bool).reshape(shape)


# growth and W0-legality per history
def grows(key):
    ok = np.ones(512, dtype=bool)
    for j, (a, b) in enumerate(key):
        ok &= legal_at[key[:j]][:, a, b]
        ok &= nonempty[key[:j + 1]]
    return ok


G = {k: grows(k) for k in rec if len(k) >= 3}
w0legal = {k: bool(G[k][W0]) for k in G}
S = dict(depth=DEPTH, states=len(rec), by_len=dict(Counter(len(k) for k in rec)),
         w0_legal_by_len=dict(Counter(len(k) for k in G if w0legal[k])))
for p in range(3, DEPTH + 1):
    hp = [k for k in G if len(k) == p]
    S[f'knot_grow_some_{p}'] = sum(1 for w in KNOT if any(G[k][w] for k in hp))
    S[f'knot_grow_all_{p}'] = sum(1 for w in KNOT if all(G[k][w] for k in hp))
    S[f'knot_grow_all_w0legal_{p}'] = sum(1 for w in KNOT if all(G[k][w] for k in hp if w0legal[k]))
    S[f'nonknot_grow_some_{p}'] = sum(1 for w in VALID if not is_knot(w) and any(G[k][w] for k in hp))
S['knot_rules_growing_through_depth'] = [wset(w) for w in KNOT if any(G[k][w] for k in G if len(k) == DEPTH)]
print(json.dumps(S), flush=True)

wk = {k: wiring_key(St(rec[k]['l'], rec[k]['links'])) for k in rec if len(k) >= 3}
print('wirings', Counter(len(k) for k in wk), 'distinct', {p: len({wk[k] for k in wk if len(k) == p}) for p in range(3, DEPTH + 1)}, flush=True)

# unlabeled groups by the W0 table under every renaming; W0-legal histories, nonempty W0 table
res = {}
for scope in ('w0legal', 'all_nonempty'):
    groups = defaultdict(list)
    for k in wk:
        if len(k) < 3:
            continue
        if scope == 'w0legal' and not w0legal[k]:
            continue
        if not rec[k]['w0'].any():
            continue
        groups[(len(k), general_canon(rec[k]['w0'], rec[k]['l']))].append(k)
    multi = []
    for g, mem in groups.items():
        reps = {}
        for k in mem:
            reps.setdefault(wk[k], k)
        if len(reps) > 1:
            multi.append((g[0], len(mem), list(reps.values())))
    sep = defaultdict(int); ex = {}
    for p, n, reps in multi:
        for w in KNOT:
            cs = {general_canon(tab(k, w), rec[k]['l']) for k in reps}
            if len(cs) > 1:
                sep[w] += 1; ex.setdefault(w, reps)
    S[scope] = dict(groups=[(p, n, len(r)) for p, n, r in multi], knot_rules_separating={str(wset(w)): c for w, c in sep.items()},
                    examples={str(wset(w)): ex[w] for w in list(ex)[:5]})
    print(scope, 'W0 groups with >1 wiring', len(multi), Counter((p, len(r)) for p, n, r in multi),
          'knot rules separating', dict(list(S[scope]['knot_rules_separating'].items())[:10]), round(time.time() - t0, 1), flush=True)

# labeled test (W0-legal histories): same payment count, same labeled living counts, equal labeled W0 table
lab = defaultdict(list)
for k in wk:
    if w0legal[k]:
        lab[(len(k), rec[k]['l'], rec[k]['w0'].tobytes())].append(k)
labm = [m for m in lab.values() if len(m) > 1]
lsep = defaultdict(int); lex = {}
for m in labm:
    for w in KNOT:
        i = KI[w]
        if len({rec[k]['knot'][i].tobytes() for k in m}) > 1:
            lsep[w] += 1; lex.setdefault(w, m[:4])
S['labeled'] = dict(groups=len(labm), with_two_wirings=sum(1 for m in labm if len({wk[k] for k in m}) > 1),
                    knot_rules_separating={str(wset(w)): c for w, c in lsep.items()}, examples={str(wset(w)): lex[w] for w in list(lex)[:5]})
print('labeled', S['labeled']['groups'], S['labeled']['with_two_wirings'], dict(list(S['labeled']['knot_rules_separating'].items())[:10]), flush=True)

# automorphism and twin tests, one representative per wiring (both tests are invariant under renaming the history)
reps = {}
for k in wk:
    if w0legal[k]:
        reps.setdefault(wk[k], k)
aut = defaultdict(int); autx = {}; twn = defaultdict(int); twx = {}
for k in reps.values():
    l = rec[k]['l']; R = len(l); X0 = rec[k]['w0']
    perms = [p for p in itertools.permutations(range(R)) if p != tuple(range(R)) and all(l[p[i]] == l[i] for i in range(R))
             and np.array_equal(np.transpose(X0, p), X0)]
    c0 = twin_classes(X0, l)
    for w in KNOT:
        X = tab(k, w)
        for p in perms:
            if not np.array_equal(np.transpose(X, p), X):
                aut[w] += 1; autx.setdefault(w, (k, p)); break
        cw = twin_classes(X, l)
        if any(not any(set(a) <= set(b) for b in cw) for a in c0):
            twn[w] += 1; twx.setdefault(w, (k, c0, cw))
S['automorphism'] = dict(wirings=len(reps), knot_rules_moved={str(wset(w)): c for w, c in aut.items()},
                         examples={str(wset(w)): autx[w] for w in list(autx)[:5]})
S['twins'] = dict(knot_rules_splitting={str(wset(w)): c for w, c in twn.items()}, examples={str(wset(w)): twx[w] for w in list(twx)[:5]})
print('automorphism', len(reps), dict(list(S['automorphism']['knot_rules_moved'].items())[:10]), flush=True)
print('twins', dict(list(S['twins']['knot_rules_splitting'].items())[:10]), flush=True)
os.makedirs(os.path.join(HERE, '..', 'nogo_d5'), exist_ok=True)
with open(os.path.join(HERE, '..', f'nogo_d{DEPTH}', 'summary.json'), 'w') as f:
    json.dump(S, f, default=str, indent=1)
print('done', round(time.time() - t0, 1))
