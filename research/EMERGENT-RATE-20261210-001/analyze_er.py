"""Tally the emergent-rate study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/EMERGENT-RATE-20261210-001/analyze_er.py

Part 1 (the late-kinds study's stored reads, every held pin at 150, 300, 600 and 1,200 names; no new read): per history and
size, the relations witnessed by a kind (distinct event keys of held-pin kinds), their rank under each pin (classes named by
their least names), the kind sets, all forced pinned parities (the reads' tally), the relations whose least-name member is
itself a kind, and the relations not present at the size before (keys can drift as classes merge). Pooled per-history means,
normalised by names, held pins, old writes and knots; the pooled ratio per doubling with a bootstrap over histories (4,000
draws, seed 20261210), the per-history median ratio, and the ratio without the 1, 3 and 5 histories with most relations at
1,200.
Part 2 (out/win_*.json): the bits each fixed set hides, split by part size, by size and growth rule.
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import random
import statistics

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LK = ROOT / 'research/LATE-KINDS-20261209-001'
SIZES = ('150', '300', '600', '1200')
ARMS = {'A': 'law A', 'W': 'walk law', 'D': 'arm D', 'T': 'tree start'}


def rank(vecs):
    basis = []
    for v in vecs:
        for b in basis:
            v = min(v, v ^ b)
        if v:
            basis.append(v)
    return len(basis)


def old_writes(h, births):
    seen = {v for k in h['start'] for v in k}
    old = 0
    for k in h['accepted'][:births]:
        if all(v in seen for v in k):
            old += 1
        seen |= set(k)
    return old


def per_history(arm):
    rows = []
    for f in sorted(LK.glob(f'out/read_big_{arm}_*.json')):
        d = json.loads(f.read_text())
        h = json.loads(gzip.open(LK / f"histories/{arm}_{d['seed']}.json.gz").read())
        row = {'seed': d['seed']}
        prev = set()
        for N in SIZES:
            r = d['reads'].get(N)
            if not r or 'tally' not in r:
                continue
            held = [k for k in r['kinds'] if k.get('family') == 'held']
            ev = {tuple(k['event']) for k in held}
            sets = {tuple(k['set']) for k in held}
            by_pin = defaultdict(list)
            for e in ev:
                by_pin[e[:3]].append(e[3:])
            rk = 0
            for ks in by_pin.values():
                ids = {c: i for i, c in enumerate(sorted({c for k in ks for c in k}))}
                rk += rank([sum(1 << ids[c] for c in k) for k in ks])
            fp = sum(v[3] for key, v in r['tally'].items() if key.startswith('held'))
            kev = sum(v[5] for key, v in r['tally'].items() if key.startswith('held'))
            least = sum(1 for e in ev if tuple(sorted(e[:2] + e[3:])) in sets)
            row[N] = {'names': r['names'], 'knots': r['knots'], 'held_pins': r['held_pins'],
                      'old_writes': old_writes(h, r['births']), 'relations': len(ev), 'relations_tally': kev,
                      'rank': rk, 'kind_sets': len(sets), 'forced_parities': fp, 'least_name_witness': least,
                      'new_relations': len(ev - prev)}
            prev = ev
        rows.append(row)
    return rows


def ratio_stats(rows, q, N1, N2, rng):
    pairs = [(r[N1][q], r[N2][q]) for r in rows if N1 in r and N2 in r]
    if not pairs:
        return None
    s1, s2 = sum(a for a, _ in pairs), sum(b for _, b in pairs)
    boots = []
    for _ in range(4000):
        smp = [pairs[rng.randrange(len(pairs))] for _ in pairs]
        a, b = sum(x for x, _ in smp), sum(y for _, y in smp)
        if a:
            boots.append(b / a)
    boots.sort()
    per = [b / a for a, b in pairs if a]
    out = {'pooled': round(s2 / s1, 3) if s1 else None,
           'interval_95': [round(boots[int(0.025 * len(boots))], 3), round(boots[int(0.975 * len(boots))], 3)] if boots else None,
           'per_history_median': round(statistics.median(per), 3) if per else None, 'histories': len(pairs)}
    if q == 'relations':
        order = sorted(range(len(pairs)), key=lambda i: -pairs[i][1])
        for k in (1, 3, 5):
            keep = [p for i, p in enumerate(pairs) if i not in order[:k]]
            a, b = sum(x for x, _ in keep), sum(y for _, y in keep)
            out[f'without_top_{k}'] = round(b / a, 3) if a else None
    return out


def main():
    rng = random.Random(20261210)
    res = {}
    for arm, label in ARMS.items():
        rows = per_history(arm)
        means = {}
        for N in SIZES:
            rs = [r[N] for r in rows if N in r]
            if not rs:
                continue
            m = {q: round(sum(x[q] for x in rs) / len(rs), 2) for q in rs[0]}
            m['histories'] = len(rs)
            for q in ('relations', 'rank', 'kind_sets', 'forced_parities'):
                for d in ('names', 'held_pins', 'old_writes', 'knots'):
                    tot_d = sum(x[d] for x in rs)
                    m[f'{q}_per_{d}'] = round(sum(x[q] for x in rs) / tot_d, 6) if tot_d else None
            m['kind_share_of_forced_parities'] = round(sum(x['relations'] for x in rs) / max(1, sum(x['forced_parities'] for x in rs)), 4)
            means[N] = m
        doublings = {}
        for N1, N2 in zip(SIZES, SIZES[1:]):
            doublings[f'{N1}->{N2}'] = {q: ratio_stats(rows, q, N1, N2, rng)
                                        for q in ('relations', 'rank', 'kind_sets', 'forced_parities', 'knots', 'old_writes')}
        res[label] = {'histories': len(rows), 'means': means, 'per_doubling': doublings,
                      'defects': {'relations differ from the tally': sum(1 for r in rows for N in SIZES if N in r
                                                                        and r[N]['relations'] != r[N]['relations_tally'])}}
        # Part 2: fixed sets
        wins = [json.loads(f.read_text()) for f in sorted((HERE / 'out').glob(f'win_{arm}_*.json'))]
        wt = {}
        for name in ('first 16', 'from 100', 'from 300'):
            for N in SIZES:
                xs = [w['reads'][N]['windows'][name] for w in wins if w['reads'].get(N) and w['reads'][N]['windows'].get(name)]
                if not xs:
                    continue
                wt[f'{name} @ {N}'] = {
                    'histories': len(xs),
                    **{t: round(sum(x[t] for x in xs) / len(xs), 3) for t in
                       ('seen_by_pairs', 'three', 'four', 'five', 'wider', 'hidden_from_pairs', 'total', 'knots_inside')},
                    'five_and_wider_positive': sum(1 for x in xs if x['five'] + x['wider'] > 1e-9),
                    'no_knot_inside': sum(1 for x in xs if x['knots_inside'] == 0)}
        rises = {}
        for name in ('first 16', 'from 100'):
            a = [(w['reads']['600']['windows'][name]['total'], w['reads']['1200']['windows'][name]['total']) for w in wins
                 if w['reads'].get('600') and w['reads'].get('1200') and w['reads']['600']['windows'].get(name)
                 and w['reads']['1200']['windows'].get(name)]
            rises[name] = f"{sum(1 for x, y in a if y > x + 1e-9)} of {len(a)} rise from 600 to 1,200"
        res[label]['fixed_sets'] = wt
        res[label]['fixed_sets_rise'] = rises
        res[label]['fixed_sets_defects'] = sum(1 for w in wins for N, r in w['reads'].items() if r for v in r['windows'].values()
                                               if v and min(v['three'], v['four'], v['five'], v['wider']) < -1e-9)
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
