"""Referee R1, check 4 on every history of one law: regrow, recompute with my own gate code every paying pair's and open
offer pair's compensator and realized newborns, split at the 150-name read, and the per-admitted-pair compensators.
Usage: comp_all.py LAW OUT.json"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as L  # noqa: E402

ROOT = HERE.parents[2]
STUDY = HERE.parent / 'out'
law, outp = sys.argv[1], sys.argv[2]
if law == 'walk':
    sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001')); import grow_walk as G0
    grow = lambda sd: G0.grow(sd, 650, 0.9, 0.5)
else:
    sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001')); import grow_chance as G0
    grow = lambda sd: G0.grow(sd, 650, 0.9)
rows = [r for f in sorted(STUDY.glob(f'nb_{law}_*.json')) for r in json.loads(f.read_text())]
out = []
t0 = time.time()
for r in rows:
    h = grow(r['seed'])
    start = [tuple(sorted(k)) for k in h['start']]; acc = [tuple(sorted(k)) for k in h['accepted']]
    H = L.Hist(start, acc)
    END, b150, b100 = len(acc), r['b150'], r['b100']
    pair_of = {i: tuple(sorted(set(acc[i - 1]) - {n})) for i, n in H.fresh.items()}
    # the drawn (paying) pair recorded by the grower equals the knot's two old names at every fresh birth
    payer_ok = all(tuple(sorted(h['payers'][i - 1])) == pair_of[i] for i in H.fresh)
    G = L.Gate(start)
    A_at, admitted_sets = {}, {}
    watch = {tuple(m['pair']) for m in r['made']} | {tuple(o['pair']) for o in r['offers'] if not o['refused']}
    adm = {pp: set() for pp in watch}
    for i in range(1, END + 1):
        if i in H.fresh:
            A_at[i] = G.admitted()
            for pp in watch:
                if pp in G.fol and not G.refused(*pp):
                    adm[pp].add(i)
        G.add(acc[i - 1])
    comp = lambda pp, lo, hi: sum(1 / A_at[i] for i in adm[pp] if lo < i <= hi)
    first = {}
    for m in r['made']:
        pp = tuple(m['pair'])
        if pp not in first or m['birth'] < first[pp]['birth']:
            first[pp] = m
    pays = []
    for pp, m in first.items():
        R = m['birth']
        pays.append({'pair': list(pp), 'birth': R, 'comp_pre': comp(pp, R, b150), 'comp_post': comp(pp, max(R, b150), END),
                     'real_pre': sum(1 for i in H.fresh if R < i <= b150 and pair_of[i] == pp),
                     'real_post': sum(1 for i in H.fresh if i > max(R, b150) and pair_of[i] == pp),
                     'study_comp': m['compensator_after_birth'], 'study_real': len({l['newborn'] for l in m['later_newborns_on_pair']})})
    opens = {}
    for o in r['offers']:
        if o['refused']:
            continue
        pp = tuple(o['pair'])
        opens[pp] = {'pair': list(pp), 'comp': comp(pp, b150, END), 'study_comp': o['compensator_150_to_end'],
                     'real': sum(1 for i in H.fresh if i > b150 and pair_of[i] == pp)}
    out.append({'seed': r['seed'], 'fresh_agree': sorted(H.fresh) == r['fresh_indices'], 'payer_ok': payer_ok,
                'pays': pays, 'opens': list(opens.values()),
                'cpa_150_end': sum(1 / A_at[i] for i in A_at if i > b150), 'study_cpa_150_end': r['compensator_per_admitted_pair_150_to_end'],
                'cpa_100_150': sum(1 / A_at[i] for i in A_at if b100 < i <= b150), 'study_cpa_100_150': r['compensator_per_admitted_pair_100_to_150'],
                'admitted_end': G.admitted(), 'study_admitted_end': r['admissible_pairs_end'], 'held_end': len(G.fol), 'study_held_end': r['held_pairs_end']})
pays = [p for o in out for p in o['pays']]
summ = {'law': law, 'histories': len(out), 'fresh_agree': sum(o['fresh_agree'] for o in out), 'payer_ok': sum(o['payer_ok'] for o in out),
        'paying_pairs': len(pays),
        'comp_pre': round(sum(p['comp_pre'] for p in pays), 3), 'real_pre': sum(p['real_pre'] for p in pays),
        'comp_post': round(sum(p['comp_post'] for p in pays), 3), 'real_post': sum(p['real_post'] for p in pays),
        'comp_total_mine': round(sum(p['comp_pre'] + p['comp_post'] for p in pays), 3), 'comp_total_study': round(sum(p['study_comp'] for p in pays), 3),
        'real_total_study': sum(p['study_real'] for p in pays),
        'max_comp_diff': max(abs(p['comp_pre'] + p['comp_post'] - p['study_comp']) for p in pays) if pays else 0,
        'open_pairs': sum(len(o['opens']) for o in out), 'open_comp': round(sum(x['comp'] for o in out for x in o['opens']), 3),
        'open_real': sum(x['real'] for o in out for x in o['opens']),
        'open_max_diff': max([abs(x['comp'] - x['study_comp']) for o in out for x in o['opens']] or [0]),
        'cpa_150_end_max_diff': max(abs(o['cpa_150_end'] - o['study_cpa_150_end']) for o in out),
        'cpa_100_150_max_diff': max(abs(o['cpa_100_150'] - o['study_cpa_100_150']) for o in out),
        'admitted_end_mismatch': sum(o['admitted_end'] != o['study_admitted_end'] for o in out),
        'held_end_mismatch': sum(o['held_end'] != o['study_held_end'] for o in out),
        'seconds': round(time.time() - t0, 1)}
Path(outp).write_text(json.dumps({'summary': summ, 'histories': out}, indent=1) + '\n')
print(json.dumps(summ, indent=1))
