"""Referee R1: claims 1, 2 and 4 recomputed with engine.py (own code).

1. Regenerate THIRD-KNOT's 2,112 states (canonical histories, L1-legal under W0, cap three) with the count engine and
   compare with the study's list.
2. At each state: the exact flip menu F under the odd rule (count engine) against rule S (spans), name pairs by
   multiplicity; d of each legal pair; pairs with different holder sets; the missing-word count against 2^L - 2^(L-c);
   F under W0; I1 and I2 (by spans).
3. J: groups of equal labelled hank data (THIRD-KNOT referee's keys) and whether F tells their histories apart, also
   history by history.
4. F's own canonical histories (exact F under O) at caps 2, 3, 4 through four births; reach set against the 2,112.
usage: python -B r1_states.py OUT.json
"""
import sys, os, json, time
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine import _chi

ROOT = '/home/jscul/p-vs-np-contact-first/research'
O = {1, 3, 5, 7}; W0 = {0, 1, 3, 5, 7, 8}
t0 = time.time()
res = {}

# 1. regenerate the state list under W0 / L1
states = []


def visit_w0(s, depth=4):
    states.append(s)
    if len(s.pairs) == depth:
        return
    t = Table(s, W0)
    m, _ = t.flip_menu(want_l1=True)
    for x, y in canonical_children(s, lambda i, j: m[(i, j)][1]):
        visit_w0(s.copy().birth(x, y), depth)


visit_w0(St(3))
mine = {norm(s.pairs) for s in states}
theirs = set()
for l in open(f'{ROOT}/FLIP-MENU-20261218-001/bench/out/hist4_w0_list.jsonl'):
    r = json.loads(l)
    if not r.get('summary'):
        theirs.add(norm(r['pairs']))
res['regenerated_states_by_births'] = dict(Counter(len(s.pairs) for s in states))
res['regenerated_equals_study_list'] = mine == theirs
res['n_states'] = len(states)
print('enumerated', len(states), mine == theirs, round(time.time() - t0, 1), flush=True)

# 2. per state
ref = {}
for l in open(f'{ROOT}/THIRD-KNOT-20261218-001/referee-R1/out/hist4.jsonl'):
    r = json.loads(l)
    ref[norm(r['pairs_hist'])] = (r['hank1'], r['hank2'])

tab = Counter()
legal_by_d = Counter(); diff_by_d = Counter()
far_states_by_b = Counter()
sig = {}
inv_states = set()
far_inv = 0
viol = []
for s in states:
    b = len(s.pairs)
    av = s.classes(True)
    tO = Table(s, O)
    mO, depO = tO.flip_menu()
    sm, key = s_menu_classes(s)
    sp = Span(s)
    c = s.K - sp.rank()
    L = tO.L
    tab['states'] += 1
    tab['missing count = 2^L - 2^(L-c)'] += tO.missing_count() == (1 << L) - (1 << (L - c))
    adj = knot_graph(s)
    far = 0
    legal_names = []
    for (i, j), (f, _) in mO.items():
        n = class_pair_count(av, i, j)
        tab['name pairs'] += n
        if f != sm[(i, j)]:
            tab['name pairs F != S'] += n
            if len(viol) < 10:
                viol.append(dict(pairs=s.pairs, classes=[av[i][0], av[j][0]], F=f, S=sm[(i, j)]))
        if f:
            tab['F legal name pairs'] += n
            d = dist(adj, av[i][0], av[j][0])
            legal_by_d[d] += n
            if av[i][0] != av[j][0]:
                diff_by_d[d] += n
            if d >= 1:
                far += n
            A, B = av[i][1], av[j][1]
            legal_names += ([(x, y) for a, x in enumerate(A) for y in A[a + 1:]] if i == j
                            else [tuple(sorted((x, y))) for x in A for y in B])
    tab['states with a pair at d >= 1'] += far > 0
    far_states_by_b[b] += far > 0
    sig[norm(s.pairs)] = tuple(sorted(legal_names))
    # W0 flip menu
    tW = Table(s, W0)
    mW, _ = tW.flip_menu()
    nW = sum(class_pair_count(av, i, j) for (i, j), (f, _) in mW.items() if f)
    tab['W0: states with F nonempty'] += nW > 0
    tab['W0: F legal name pairs'] += nW
    # I1, I2 by spans
    kc = [sp.canon(1 << v) for v in range(s.K)]
    i1 = all(kc) and len(set(kc)) == len(kc)
    cls = defaultdict(list)
    for n_ in s.live:
        cls[sp.canon(_chi(s.holders[n_]))].append(n_)
    i2 = True
    for n_ in s.live:
        k_ = sp.canon(_chi(s.holders[n_]))
        if len(s.holders[n_]) >= 2 and k_:
            g = cls[k_]
            if len(g) != 2 or k_ in kc or s.holders[g[0]] != s.holders[g[1]]:
                i2 = False
    if i1 and i2:
        inv_states.add(norm(s.pairs))
        far_inv += far > 0
res.update(table=dict(tab), F_legal_by_d={str(k): v for k, v in sorted(legal_by_d.items())},
           F_legal_different_holders_by_d={str(k): v for k, v in sorted(diff_by_d.items())},
           states_with_far_pair_by_births=dict(far_states_by_b), I1_I2_states=len(inv_states),
           I1_I2_states_with_far_pair=far_inv, violations=viol)
print('per-state done', round(time.time() - t0, 1), flush=True)

# 3. J
for rd in (1, 2):
    groups = defaultdict(list)
    for s in states:
        if len(s.pairs) == 4:
            groups[ref[norm(s.pairs)][rd - 1]].append(norm(s.pairs))
    multi = [g for g in groups.values() if len(g) >= 2]
    sepd = [g for g in multi if len({sig[h] for h in g}) >= 2]
    hpairs = sum(len(g) * (len(g) - 1) // 2 for g in multi)
    hpairs_apart = sum(1 for g in multi for a in range(len(g)) for b_ in range(a + 1, len(g)) if sig[g[a]] != sig[g[b_]])
    fully = sum(1 for g in multi if len({sig[h] for h in g}) == len(g))
    res[f'J reading {rd}'] = dict(groups=len(groups), groups_of_two_or_more=len(multi),
                                  histories_in_them=sum(len(g) for g in multi), F_separating=len(sepd),
                                  groups_every_history_apart=fully, history_pairs=hpairs,
                                  history_pairs_told_apart=hpairs_apart)
print('J done', round(time.time() - t0, 1), flush=True)

# 4. F's own histories, exact F under O, caps 2, 3, 4, through four births
for cap in (2, 3, 4):
    own = []

    def visit_own(s):
        own.append(s)
        t = Table(s, O)
        m, _ = t.flip_menu()
        av = s.classes(True)
        adj = knot_graph(s)
        far = diff = legal = 0
        for (i, j), (f, _) in m.items():
            if f:
                n = class_pair_count(av, i, j)
                legal += n
                far += n * (dist(adj, av[i][0], av[j][0]) >= 1)
                diff += n * (av[i][0] != av[j][0])
        allp = len(s.live) * (len(s.live) - 1) // 2
        stat['states'] += 1
        stat['pairs at d >= 1'] += far
        stat['pairs with different holders'] += diff
        stat['states with every pair legal'] += legal == allp
        stat['states with an empty menu'] += legal == 0
        if len(s.pairs) == 4:
            return
        for x, y in canonical_children(s, lambda i, j: m[(i, j)][0]):
            visit_own(s.copy().birth(x, y))
    stat = Counter()
    visit_own(St(cap))
    out = dict(stat, by_births=dict(Counter(len(s.pairs) for s in own)))
    if cap == 3:
        rs = {norm(s.pairs) for s in own}
        out.update(reached_subset_of_2112=rs <= mine, reached_equals_I1_I2_set=rs == inv_states)
    res[f'own histories cap {cap}'] = out
    print('own', cap, out, round(time.time() - t0, 1), flush=True)

res['seconds'] = round(time.time() - t0, 1)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
print(json.dumps(res, indent=1))
