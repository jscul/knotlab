"""Referee R1, checks 1, 3 and 4 on one history, with my own readers (reflib), against the study's nb_<law>_<seed>.json.

1. The gate: at sampled stages, for every held pair, growth.Held.bad_fan on a fresh offer against my co-follower test;
   every fresh birth's pair admitted just before it. The newborn lemma at sampled fresh births (words(O + {n}) at the
   birth = f(O, p, q) just before; old-name sets unchanged). Part 1 rows (made kinds): birth check, before-state of
   O + {p, q}, parents, after-birth, twins, stored-on-parents at 150 and 650.
3. Routes: first change, made-at, newborn or old write, and the route class of new kinds (all, or a seeded sample of
   MAXNEW); the deletion test on the same kinds and on the kinds at 150; standing offers at the 150-name read.
4. Compensators: every paying pair's and open offer pair's, and the per-admitted-pair compensators.
Usage: check_routes.py LAW SEED HISTFILE OUT.json [MAXNEW]
"""
from itertools import combinations
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as L  # noqa: E402

ROOT = HERE.parents[2]
STUDY = HERE.parent / 'out'
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'
STORED = ROOT / 'research/STRENGTHEN-20261209-001/out'
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))

law, seed, hf, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
MAXNEW = int(sys.argv[5]) if len(sys.argv) > 5 else 10 ** 9
if law == 'walk':
    sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
    import grow_walk  # noqa: F401,E402  (patches growth.Held as the walk law's runs did)
import growth  # noqa: E402

t0 = time.time()
start, acc, _ = L.load(hf)
H = L.Hist(start, acc)
END = len(acc)
S_ = L.Sel(H)
st = json.loads((STUDY / f'nb_{law}_{seed}.json').read_text())[0]
row = None
for f in RATE.glob(f'rate_{law}_*.json'):
    for r in json.loads(f.read_text())['rows']:
        if r['seed'] == seed:
            row = r
b150, b100 = row['reads']['150']['births'], row['reads']['100']['births']
stored = None
for f in STORED.glob(f'kinds_{law}_*.json'):
    for r in json.loads(f.read_text()):
        if r['seed'] == seed:
            stored = r
rng = random.Random(seed)
res = {'law': law, 'seed': seed}
pair_of = {i: tuple(sorted(set(acc[i - 1]) - {n})) for i, n in H.fresh.items()}


def state(m, S):
    w = S_.words(m, S)
    n = len(S)
    free = all(len(S_.words(m, [u for u in S if u != v])) == 2 ** (n - 1) for v in S) if len(w) < 2 ** n else True
    g = L.grade(w) if n == 5 else None
    return {'allowed': len(w), 'implied_knot': free and len(w) < 2 ** n, 'kind': bool(g) and g[0] != 'odd'}


# ---- 1a. the gate: growth.Held.bad_fan on a fresh offer against my co-follower test
gate_cmp = {'pairs_tested': 0, 'disagree': 0, 'fresh_pair_refused_before_birth': 0}
G = L.Gate(start)
probe = set(rng.sample(range(1, END + 1), 6))
for i in range(1, END + 1):
    if i in H.fresh:
        p, q = pair_of[i]
        gate_cmp['fresh_pair_refused_before_birth'] += G.refused(p, q)
    if i in probe:
        hd = growth.Held(start + acc[:i - 1])
        n = hd.n
        for (p, q) in list(hd.pairs):
            t = (p, q, n)
            hd.add(t)
            bad = hd.bad_fan([t])
            hd.undo(n)
            gate_cmp['pairs_tested'] += 1
            gate_cmp['disagree'] += (bad != G.refused(p, q))
    G.add(acc[i - 1])
res['gate'] = gate_cmp

# ---- 1b. the newborn lemma at sampled fresh births
lemma = {'births': 0, 'sets': 0, 'f_fail': 0, 'nontrivial_f': 0, 'old_sets': 0, 'old_changed': 0}
fresh_list = sorted(i for i in H.fresh if H.names_after[i - 1] >= 8)
for i in rng.sample(fresh_list, min(8, len(fresh_list))):
    n = H.fresh[i]; p, q = pair_of[i]
    lemma['births'] += 1
    old = [v for v in range(H.names_after[i - 1])]
    near = sorted({v for k in H.knots(i - 1) if p in k or q in k for v in k} - {p, q})
    for t in range(6):
        pool = near if (t % 2 == 0 and len(near) >= 4) else old
        O = sorted(rng.sample(pool, 4))
        if t == 5:
            pool2 = [v for v in (near if len(near) >= 4 else old) if v not in (p, q)]
            O = sorted(set(rng.sample(pool2, 3) + [p]))     # a parent in O
            if len(O) < 4:
                continue
        S = sorted(O + [n])
        fw = L.f_newborn(S_, i - 1, O, p, q)
        got = L.to_last(S, n, S_.words(i, S))
        lemma['sets'] += 1
        lemma['f_fail'] += fw != got
        lemma['nontrivial_f'] += len(fw) < 32
    for t in range(3):
        S = sorted(rng.sample(old, 5))
        lemma['old_sets'] += 1
        lemma['old_changed'] += S_.words(i - 1, S) != S_.words(i, S)
res['lemma'] = lemma


# ---- 1c / 3. route of a kind begun at a newborn (my code)
def followers(p, q, m):
    G2 = L.Gate(H.knots(m))
    return sorted(G2.fol.get((p, q), set()))


def route(S, R, mk):
    n = H.fresh[R]; p, q = pair_of[R]
    O = [v for v in S if v != n]
    fR = L.f_newborn(S_, R - 1, O, p, q)
    twins = [z for z in followers(p, q, R - 1) if z not in S and state(R - 1, sorted(O + [z]))['kind']]
    parents = {v: state(R - 1, sorted(O + [v])) for v in (p, q) if v not in O}
    weak = [n0 for i0, n0 in H.fresh.items() if i0 < R and pair_of[i0] == (p, q) and L.f_newborn(S_, i0 - 1, O, p, q) == fR]
    one = mk == R
    cls = ('(a1)' if twins else '(a2)' if any(x['kind'] for x in parents.values()) else '(b)') if one else ('(c1)' if weak else '(c2)')
    return {'newborn': n, 'pair': [p, q], 'twins': [sorted(O + [z]) for z in twins], 'parent_copy': any(x['kind'] for x in parents.values()),
            'weak': weak, 'class': cls, 'birth_is_f': L.to_last(S, n, S_.words(R, S)) == fR,
            'parents': {str(k): v for k, v in parents.items()}}


def study_class(e):
    if not e['first_is_newborn']:
        return '(d)'
    if e['made_at'] == e['first_change']:
        return '(a1)' if e.get('twin_of') else '(a2)' if e.get('parent_copy') else '(b)'
    return '(c1)' if e.get('weak_twin_of_newborns') else '(c2)'


# Part 1 rows (made kinds)
p1 = []
for e in st['made']:
    S = e['set']; R = e['birth']
    fc = S_.first_change(S, 0, b150)
    mk = S_.first_at_most(S, 24, b150)
    r = route(S, R, mk)
    n = r['newborn']; p, q = r['pair']; O = [v for v in S if v != n]
    T = O + [v for v in (p, q) if v not in O]
    bef = state(R - 1, T)
    p1.append({'set': S, 'first_change_mine': fc, 'study_birth': R, 'made_mine': mk, 'made_study': e['made_at'],
               'newborn_agree': n == e['newborn'] and [p, q] == e['pair'], 'birth_is_f': r['birth_is_f'],
               'knot_names_in_set': len(set(acc[R - 1]) & set(S)), 'study_knot_names': e['knot_names_in_set'],
               'before_implied_mine': bef['implied_knot'], 'before_implied_study': e['before']['implied_knot'],
               'before_allowed_mine': bef['allowed'], 'before_allowed_study': e['before']['allowed'],
               'after_allowed_mine': len(S_.words(R, S)), 'after_allowed_study': e['after_birth']['allowed'],
               'twins_mine': r['twins'], 'twins_study': e['twin_of'], 'parent_copy_mine': r['parent_copy'],
               'parent_copy_study': e['parent_copy'], 'weak_mine': r['weak'], 'weak_study': e['weak_twin_of_newborns'],
               'parents_mine': r['parents'],
               'stored150_mine': L.to_last(S, n, S_.words(b150, S)) == L.f_newborn(S_, b150, O, p, q),
               'stored150_study': e['stored_on_parents_150'],
               'storedend_mine': L.to_last(S, n, S_.words(END, S)) == L.f_newborn(S_, END, O, p, q),
               'storedend_study': e['stored_on_parents_end'],
               'kind_end_mine': state(END, S)['kind'], 'kind_end_study': e['state_end']['kind'],
               'later_newborns_mine': sorted(H.fresh[i] for i in H.fresh if i > R and pair_of[i] == (p, q)),
               'later_newborns_study': sorted(l['newborn'] for l in e['later_newborns_on_pair']),
               'later_kind_at_birth_mine': [state(i, sorted(O + [H.fresh[i]]))['kind'] for i in sorted(H.fresh) if i > R and pair_of[i] == (p, q)],
               'later_kind_at_birth_study': [l['at_birth']['kind'] for l in sorted(e['later_newborns_on_pair'], key=lambda l: l['birth'])],
               'comp_study': e['compensator_after_birth']})
res['part1'] = p1

# kinds at 150: first change, made-at, newborn? and the deletion test at 150 (all stored kinds)
k150 = []
for x in stored['sets']:
    S = x['set']
    fc = S_.first_change(S, 0, b150)
    mk = S_.first_at_most(S, 24, b150)
    sr = next(k for k in st['kinds_150_routes'] if k['set'] == S)
    j = len(start) + fc - 1
    dele = L.grade(S_.words(b150, S, drop=j))
    k150.append({'set': S, 'fc_mine': fc, 'fc_study': sr['first_change'], 'mk_mine': mk, 'mk_study': sr['made_at'],
                 'nb_mine': fc in H.fresh, 'nb_study': sr['first_is_newborn'],
                 'del_mine': bool(dele) and dele[0] != 'odd', 'del_study': sr['kind_without_first_knot_150']})
res['kinds150'] = k150

# new kinds: routes and deletion at 650
newk = st['new_kinds']
if len(newk) > MAXNEW:
    newk = random.Random(seed + 7).sample(newk, MAXNEW)
nk = []
for e in newk:
    S = e['set']
    fc = S_.first_change(S, 0, END)
    mk = S_.first_at_most(S, 24, END)
    nb = fc in H.fresh
    mine = '(d)'
    rr = None
    if nb:
        rr = route(S, fc, mk)
        mine = rr['class']
    j = len(start) + fc - 1
    dele = L.grade(S_.words(END, S, drop=j))
    nk.append({'set': S, 'fc_mine': fc, 'fc_study': e['first_change'], 'mk_mine': mk, 'mk_study': e['made_at'],
               'nb_mine': nb, 'nb_study': e['first_is_newborn'], 'class_mine': mine, 'class_study': study_class(e),
               'twins_mine': rr['twins'] if rr else None, 'twins_study': e.get('twin_of'),
               'weak_mine': rr['weak'] if rr else None, 'weak_study': e.get('weak_twin_of_newborns'),
               'birth_is_f': rr['birth_is_f'] if rr else None,
               'later_holds_newborn_mine': (any(H.fresh[fc] in acc[c - 1] for c in S_.changes(S, END)[1:]) if nb else None),
               'later_holds_newborn_study': e.get('later_writes_hold_newborn'),
               'del_mine': bool(dele) and dele[0] != 'odd', 'del_study': e['kind_without_first_knot_end']})
res['new_kinds'] = nk
res['new_kinds_total'] = len(st['new_kinds'])

# ---- standing offers at the 150-name read
G150 = L.Gate(H.knots(b150))
offers, ex, rf = [], 0, 0
for x in stored['sets']:
    S = x['set']
    w = S_.words(b150, S)
    for v in S:
        Sx = [u for u in S if u != v]
        for (p, q) in sorted(G150.cen.get(v, ())):
            if p in S and q in S:
                continue
            ex += 1
            ref = G150.refused(p, q)
            rf += ref
            if L.f_newborn(S_, b150, Sx, p, q) == L.to_last(S, v, w):
                offers.append({'set': S, 'name': v, 'pair': [p, q], 'refused': ref})
# a looser count: pairs with both p, q in S skipped above (as the study does); confirm none would be an offer
res['offers150'] = {'examined_mine': ex, 'examined_study': st['follower_triples_examined_150'],
                    'refused_mine': rf, 'refused_study': st['follower_triples_refused_150'],
                    'offers_mine': sorted((tuple(o['set']), o['name'], tuple(o['pair']), o['refused']) for o in offers),
                    'offers_study': sorted((tuple(o['set']), o['name'], tuple(o['pair']), o['refused']) for o in st['offers']),
                    'held_mine': len(G150.fol), 'held_study': st['held_pairs_150'],
                    'admitted_mine': G150.admitted(), 'admitted_study': st['admissible_pairs_150']}
res['offers150']['agree'] = res['offers150']['offers_mine'] == res['offers150']['offers_study']

# ---- compensators (my own pass)
watch = {tuple(m['pair']) for m in st['made']} | {tuple(o['pair']) for o in st['offers'] if not o['refused']}
G = L.Gate(start)
A_at, adm = {}, {pp: set() for pp in watch}
for i in range(1, END + 1):
    if i in H.fresh:
        A_at[i] = G.admitted()
        for pp in watch:
            if pp in G.fol and not G.refused(*pp):
                adm[pp].add(i)
    G.add(acc[i - 1])


def comp(pp, lo, hi):
    return sum(1 / A_at[i] for i in adm[pp] if lo < i <= hi)


cm = []
for e in st['made']:
    pp = tuple(e['pair'])
    cm.append({'pair': list(pp), 'birth': e['birth'], 'mine': round(comp(pp, e['birth'], END), 4), 'study': e['compensator_after_birth'],
               'realized': sum(1 for i in H.fresh if i > e['birth'] and pair_of[i] == pp)})
co = []
for o in st['offers']:
    if o['refused']:
        continue
    pp = tuple(o['pair'])
    co.append({'pair': list(pp), 'mine': round(comp(pp, b150, END), 4), 'study': o['compensator_150_to_end'],
               'realized': sum(1 for i in H.fresh if i > b150 and pair_of[i] == pp)})
res['compensators'] = {'made': cm, 'open_offers': co,
                       'per_admitted_150_end_mine': round(sum(1 / A_at[i] for i in A_at if i > b150), 4),
                       'per_admitted_150_end_study': st['compensator_per_admitted_pair_150_to_end'],
                       'per_admitted_100_150_mine': round(sum(1 / A_at[i] for i in A_at if b100 < i <= b150), 4),
                       'per_admitted_100_150_study': st['compensator_per_admitted_pair_100_to_150'],
                       'fresh_after_150_mine': sum(1 for i in H.fresh if i > b150), 'fresh_after_150_study': st['fresh_after_150'],
                       'fresh_mine': len(H.fresh), 'fresh_study': st['fresh_births'],
                       'fresh_indices_agree': sorted(H.fresh) == st['fresh_indices']}
res['seconds'] = round(time.time() - t0, 1)
Path(outp).write_text(json.dumps(res, indent=1, default=list) + '\n')


def summary(res):
    s = {'gate': res['gate'], 'lemma': res['lemma']}
    p1 = res['part1']
    s['part1'] = {'rows': len(p1),
                  'mismatch': {k: sum(1 for r in p1 if r[k + '_mine'] != r[k + '_study']) for k in
                               ('before_implied', 'before_allowed', 'after_allowed', 'twins', 'parent_copy', 'weak',
                                'stored150', 'storedend', 'kind_end', 'later_newborns', 'later_kind_at_birth')},
                  'fc_vs_birth': sum(1 for r in p1 if r['first_change_mine'] != r['study_birth']),
                  'made': sum(1 for r in p1 if r['made_mine'] != r['made_study']),
                  'birth_not_f': sum(1 for r in p1 if not r['birth_is_f']),
                  'newborn_disagree': sum(1 for r in p1 if not r['newborn_agree'])}
    k = res['kinds150']
    s['kinds150'] = {'rows': len(k), **{f: sum(1 for r in k if r[f + '_mine'] != r[f + '_study']) for f in ('fc', 'mk', 'nb', 'del')}}
    k = res['new_kinds']
    s['new'] = {'rows': len(k), 'of': res['new_kinds_total'],
                **{f: sum(1 for r in k if r[f + '_mine'] != r[f + '_study']) for f in ('fc', 'mk', 'nb', 'class', 'del')},
                'later_hold': sum(1 for r in k if r['nb_mine'] and r['later_holds_newborn_mine'] != r['later_holds_newborn_study']),
                'classes': {c: sum(1 for r in k if r['class_mine'] == c) for c in ('(a1)', '(a2)', '(b)', '(c1)', '(c2)', '(d)')},
                'birth_not_f': sum(1 for r in k if r['birth_is_f'] is False)}
    o = res['offers150']
    s['offers150'] = {kk: o[kk] for kk in o if not kk.startswith('offers_')}
    s['offers150']['n_offers'] = len(o['offers_mine'])
    c = res['compensators']
    s['comp'] = {'made_max_diff': max([abs(r['mine'] - r['study']) for r in c['made']] or [0]),
                 'open_max_diff': max([abs(r['mine'] - r['study']) for r in c['open_offers']] or [0]),
                 **{kk: c[kk] for kk in c if kk not in ('made', 'open_offers')}}
    return s


print(json.dumps(summary(res), default=list))
