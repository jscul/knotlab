"""Claim 3 and 4 recomputed with the referee's engine.  Usage: nogo.py DEPTH [W0FILTER]
DEPTH: payments (4 = the study's test bed; 5 = one size past).  W0FILTER=1 keeps only histories legal and growing under W0."""
import sys, os, json, itertools, time, pickle
from collections import Counter, defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, SEED, all_histories, legal, wmask, is_knot, FULL, wset, wiring_key, knot_canon, general_canon, twin_classes

DEPTH = int(sys.argv[1]); W0F = len(sys.argv) > 2 and sys.argv[2] == '1'
OUT = os.path.join(HERE, '..', f'nogo_d{DEPTH}{"_w0" if W0F else ""}')
os.makedirs(OUT, exist_ok=True)
W0 = wmask([0, 1, 3, 5, 7, 8])
VALID = list(range(1, FULL))
KNOT = [w for w in VALID if is_knot(w)]
t0 = time.time()

if W0F:
    def keep(st, a, b):
        m = ~st.allowed_direct(W0)
        if not legal(m, st.l)[a, b]:
            return False
        return (~st.pay(a, b).allowed_direct(W0)).any()
    hs = all_histories(DEPTH, keep)
else:
    hs = all_histories(DEPTH)
print('states', len(hs), Counter(len(k) for k in hs), round(time.time() - t0, 1), flush=True)

# missing tables for all 512 W: store per state
miss = {}
for i, (k, st) in enumerate(hs.items()):
    miss[k] = ~st.allowed_all()
    if i % 200 == 0:
        print('tables', i, round(time.time() - t0, 1), flush=True)
# cross-check zeta tables against the direct per-W engine on a sample
rng = np.random.default_rng(7)
ks = list(hs)
for j in rng.choice(len(ks), size=min(25, len(ks)), replace=False):
    k = ks[j]; st = hs[k]; M = st.masks()
    for w in list(rng.choice(VALID, size=40, replace=False)) + [W0]:
        assert np.array_equal(miss[k][w], ~st.allowed_direct(int(w), M)), (k, w)
print('zeta vs direct: ok', flush=True)

nonempty = {k: miss[k].reshape(512, -1).any(axis=1) for k in hs}
leg = {}
for k, st in hs.items():
    if len(k) == DEPTH:
        continue
    L = np.zeros((512, st.R, st.R), dtype=bool)
    for w in VALID:
        L[w] = legal(miss[k][w], st.l)
    leg[k] = L
print('legal done', round(time.time() - t0, 1), flush=True)

# growth (ii): along each history, every pair legal in its pre-state and the table nonempty after it
grow = {}
for k in hs:
    if len(k) < 3:
        continue
    ok = np.ones(512, dtype=bool)
    for j, (a, b) in enumerate(k):
        ok &= leg[k[:j]][:, a, b]
        ok &= nonempty[k[:j + 1]]
    grow[k] = ok

# wiring keys
wk = {k: wiring_key(st) for k, st in hs.items()}

summary = dict(depth=DEPTH, w0_filter=W0F, states=len(hs), by_len=dict(Counter(len(k) for k in hs)),
               wirings_by_len={p: len({wk[k] for k in hs if len(k) == p}) for p in range(DEPTH + 1)})

# (iii) groups by the W0 table: knot renamings (study) and every renaming (referee)
res = {}
for mode, canon in (('knot', knot_canon), ('general', general_canon)):
    groups = defaultdict(list)
    for k, st in hs.items():
        if len(k) < 3:
            continue
        groups[(len(k), canon(miss[k][W0], st.l))].append(k)
    multi = []
    for g, mem in groups.items():
        reps = {}
        for k in mem:
            reps.setdefault(wk[k], k)
        if len(reps) > 1:
            multi.append((g[0], mem, list(reps.values())))
    sep = {}
    for w in VALID:
        cnt = 0; ex = None
        for p, mem, reps in multi:
            cs = {canon(miss[k][w], hs[k].l) for k in reps}
            if len(cs) > 1:
                cnt += 1
                if ex is None:
                    ex = reps
        sep[w] = (cnt, ex)
    res[mode] = dict(groups=[(p, len(mem), len(reps)) for p, mem, reps in multi], sep=sep)
    kn_sep = [(wset(w), sep[w][0], sep[w][1]) for w in KNOT if sep[w][0]]
    print(mode, 'W0 groups with >1 wiring:', len(multi), [(p, a, b) for p, a, b in res[mode]['groups']], flush=True)
    print(mode, 'knot rules separating a group:', len(kn_sep), kn_sep[:5], flush=True)
    summary[mode] = dict(groups=res[mode]['groups'], knot_rules_separating=[(x[0], x[1]) for x in kn_sep],
                         knot_examples=[(x[0], x[2]) for x in kn_sep[:10]])

# growth tallies
for p in range(3, DEPTH + 1):
    hp = [k for k in grow if len(k) == p]
    summary[f'knot_rules_growing_on_some_{p}'] = sum(1 for w in KNOT if any(grow[k][w] for k in hp))
    summary[f'knot_rules_growing_on_all_{p}'] = sum(1 for w in KNOT if all(grow[k][w] for k in hp))
    summary[f'histories_{p}'] = len(hp)
    summary[f'nonknot_growing_on_some_{p}'] = sum(1 for w in VALID if not is_knot(w) and any(grow[k][w] for k in hp))
h3 = [k for k in grow if len(k) == 3]
g3 = [w for w in VALID if not is_knot(w) and any(grow[k][w] for k in h3)]
for mode in ('knot', 'general'):
    summary[f'nonknot_growing3_and_separating_{mode}'] = sum(1 for w in g3 if res[mode]['sep'][w][0] > 0)
summary['knot_growth_profile'] = {str(wset(w)): [sum(1 for k in grow if len(k) == p and grow[k][w]) for p in range(3, DEPTH + 1)]
                                  for w in KNOT if any(grow[k][w] for k in grow)}
print(json.dumps({k: v for k, v in summary.items() if k != 'knot_growth_profile'}, default=str), flush=True)

# labeled test: same payment count, same labeled living counts, equal labeled W0 tables -> W tables equal (labeled)?
lab = defaultdict(list)
for k, st in hs.items():
    if len(k) >= 2:
        lab[(len(k), st.l, miss[k][W0].tobytes())].append(k)
labm = [mem for mem in lab.values() if len({wk[k] for k in mem}) > 1 or len(mem) > 1]
lab_sep = {}
for w in KNOT:
    c = 0; ex = None
    for mem in labm:
        if len({miss[k][w].tobytes() for k in mem}) > 1:
            c += 1
            if ex is None:
                ex = mem
    lab_sep[w] = (c, ex)
summary['labeled_groups'] = len(labm)
summary['labeled_groups_with_two_wirings'] = sum(1 for mem in labm if len({wk[k] for k in mem}) > 1)
summary['labeled_knot_rules_separating'] = [(wset(w), c) for w, (c, ex) in lab_sep.items() if c]
summary['labeled_examples'] = [(wset(w), ex[:4]) for w, (c, ex) in lab_sep.items() if c][:10]
print('labeled groups', len(labm), 'knot rules separating labeled:', summary['labeled_knot_rules_separating'][:10], flush=True)

# automorphism test: knot permutations fixing the W0 table (and living counts) that move a W table
aut = defaultdict(list)
for k, st in hs.items():
    if len(k) < 2:
        continue
    X0 = miss[k][W0]
    perms = []
    for p in itertools.permutations(range(st.R)):
        if p == tuple(range(st.R)) or any(st.l[p[i]] != st.l[i] for i in range(st.R)):
            continue
        if np.array_equal(np.transpose(X0, p), X0):
            perms.append(p)
    if not perms:
        continue
    for w in KNOT:
        X = miss[k][w]
        for p in perms:
            if not np.array_equal(np.transpose(X, p), X):
                aut[w].append((k, p))
                break
summary['automorphism_knot_rules_moved'] = {str(wset(w)): len(v) for w, v in aut.items()}
summary['automorphism_examples'] = {str(wset(w)): v[:3] for w, v in aut.items()}
print('automorphism: knot rules whose table a W0 knot-automorphism moves:', len(aut),
      sorted(((wset(w), len(v)) for w, v in aut.items()), key=lambda x: -x[1])[:12], flush=True)

# twin-class test: names W0 cannot tell apart (twins across knots) that a knot rule W can
tw = defaultdict(int); twx = {}
for k, st in hs.items():
    if len(k) < 2:
        continue
    c0 = twin_classes(miss[k][W0], st.l)
    for w in KNOT:
        cw = twin_classes(miss[k][w], st.l)
        # W0's partition must refine W's for W to keep nothing more
        finer = any(not any(set(a) <= set(b) for b in cw) for a in c0)
        if finer:
            tw[w] += 1
            twx.setdefault(w, (k, c0, cw))
summary['twin_knot_rules_finer_than_W0'] = {str(wset(w)): n for w, n in tw.items()}
summary['twin_examples'] = {str(wset(w)): twx[w] for w in list(twx)[:6]}
print('twins: knot rules splitting a W0 twin class:', len(tw), list(summary['twin_knot_rules_finer_than_W0'].items())[:10], flush=True)

with open(os.path.join(OUT, 'summary.json'), 'w') as f:
    json.dump(summary, f, default=str, indent=1)
with open(os.path.join(OUT, 'state.pkl'), 'wb') as f:
    pickle.dump(dict(keys=list(hs), living={k: hs[k].l for k in hs}, links={k: hs[k].links for k in hs}), f)
print('done', round(time.time() - t0, 1))
