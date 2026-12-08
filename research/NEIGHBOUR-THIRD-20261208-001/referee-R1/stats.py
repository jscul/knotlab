"""Referee's counting tests on the recounted bands (own code; reads recount.json).
Run from the repository root: .venv/bin/python -B research/NEIGHBOUR-THIRD-20261208-001/referee-R1/stats.py
"""
import json, os, itertools, random, math
from scipy import stats
H = os.path.dirname(os.path.abspath(__file__))
rc = json.load(open(os.path.join(H, 'recount.json')))
G = rc['groups']
def ab(name):
    c = rc['tapes'][name]['counts']
    return c.get('all|300-600', 0), c.get('all|600-1200', 0)
groups = {g: list(G[g]['per_tape'].keys()) for g in G}
out = {}
def ratio(names):
    a = sum(ab(n)[0] for n in names); b = sum(ab(n)[1] for n in names)
    return b / a
for label, gn, gu in (('bare', 'neighbour bare', 'uniform bare'), ('after_ten', 'neighbour after-ten', 'uniform after-ten'), ('pooled', 'neighbour all', 'uniform all')):
    N, U = groups[gn], groups[gu]
    na = sum(ab(n)[0] for n in N); nb = sum(ab(n)[1] for n in N)
    ua = sum(ab(n)[0] for n in U); ub = sum(ab(n)[1] for n in U)
    tab = [[na, nb], [ua, ub]]
    chi, p, _, _ = stats.chi2_contingency(tab, correction=False)
    chiy, py, _, _ = stats.chi2_contingency(tab, correction=True)
    _, pf = stats.fisher_exact(tab)
    # tape heterogeneity within each arm (are tapes binomially homogeneous in their band split?)
    het = {}
    for arm, names in (('neighbour', N), ('uniform', U)):
        t = [list(ab(n)) for n in names]
        if len(t) > 1:
            c2, ph, dof, _ = stats.chi2_contingency(t, correction=False)
            het[arm] = {'chi2': round(c2, 2), 'dof': dof, 'p': round(ph, 3)}
    row = {'table': tab, 'ratios': (round(nb / na, 3), round(ub / ua, 3)), 'chi2': round(chi, 3), 'p': round(p, 4),
           'chi2_yates': round(chiy, 3), 'p_yates': round(py, 4), 'fisher_p': round(pf, 4), 'tape_heterogeneity': het}
    # tape-level exact permutation test of the pooled-ratio difference; stratified by start for 'pooled'
    obs = ratio(N) - ratio(U)
    if label != 'pooled':
        allt = N + U; k = len(N); tot = 0; ge = 0; ge1 = 0
        for comb in itertools.combinations(range(len(allt)), k):
            s = set(comb)
            x = [allt[i] for i in s]; y = [allt[i] for i in range(len(allt)) if i not in s]
            d = ratio(x) - ratio(y); tot += 1
            ge += abs(d) >= abs(obs) - 1e-12; ge1 += d >= obs - 1e-12
        row['perm'] = {'relabelings': tot, 'two_sided_p': round(ge / tot, 4), 'one_sided_p': round(ge1 / tot, 4)}
        rN = [ab(n)[1] / ab(n)[0] for n in N]; rU = [ab(n)[1] / ab(n)[0] for n in U]
        mw = stats.mannwhitneyu(rN, rU, alternative='two-sided', method='exact')
        row['mann_whitney_tape_ratios'] = {'U': float(mw.statistic), 'p_two_sided': round(mw.pvalue, 4), 'neighbour': [round(v, 3) for v in rN], 'uniform': [round(v, 3) for v in rU]}
    else:
        NB = [n for n in N if 'bare' in n]; NA = [n for n in N if 'after_ten' in n]
        UB = [n for n in U if n.startswith('run_47')]; UA = [n for n in U if n.startswith('after10')]
        Bt = NB + UB; At = NA + UA
        tot = ge = ge1 = 0
        for cb in itertools.combinations(range(8), 4):
            sb = set(cb); xb = [Bt[i] for i in sb]; yb = [Bt[i] for i in range(8) if i not in sb]
            for ca in itertools.combinations(range(16), 8):
                sa = set(ca); xa = [At[i] for i in sa]; ya = [At[i] for i in range(16) if i not in sa]
                d = ratio(xb + xa) - ratio(yb + ya); tot += 1
                ge += abs(d) >= abs(obs) - 1e-12; ge1 += d >= obs - 1e-12
        row['perm_stratified'] = {'relabelings': tot, 'two_sided_p': round(ge / tot, 4), 'one_sided_p': round(ge1 / tot, 4)}
        rng = random.Random(20261207); diffs = []
        for _ in range(4000):
            x = [rng.choice(NB) for _ in NB] + [rng.choice(NA) for _ in NA]
            y = [rng.choice(UB) for _ in UB] + [rng.choice(UA) for _ in UA]
            diffs.append(ratio(x) - ratio(y))
        diffs.sort()
        row['stratified_bootstrap_diff_95'] = (round(diffs[100], 3), round(diffs[3899], 3))
        row['stratified_bootstrap_share_above_0'] = round(sum(d > 0 for d in diffs) / len(diffs), 3)
    # unstratified bootstrap by the referee's own seed, for comparison with differences.json
    rng = random.Random(4242); diffs = []
    for _ in range(4000):
        x = [rng.choice(N) for _ in N]; y = [rng.choice(U) for _ in U]
        diffs.append(ratio(x) - ratio(y))
    diffs.sort()
    row['bootstrap_diff_95_referee_seed'] = (round(diffs[100], 3), round(diffs[3899], 3))
    row['observed_diff'] = round(obs, 3)
    out[label] = row
# group bootstraps of the ratio (referee seed)
gb = {}
for g, names in groups.items():
    rng = random.Random(99); rs = sorted(ratio([rng.choice(names) for _ in names]) for _ in range(4000))
    gb[g] = (round(rs[100], 3), round(rs[3899], 3))
out['group_bootstrap_95_referee_seed'] = gb
json.dump(out, open(os.path.join(H, 'stats.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
