"""Tally the rate-by-size study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/KIND-RATE-20261209-001/analyze_kr.py
"""
from collections import Counter
from pathlib import Path
import json

from scipy.stats import beta, fisher_exact

D = Path(__file__).resolve().parent / 'out'


def ci(k, n):
    if n == 0:
        return None
    lo = beta.ppf(0.025, k, n - k + 1) if k else 0.0
    hi = beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return [round(float(lo), 5), round(float(hi), 5)]


def main():
    res = {'rate': {}, 'native_last': None}
    for law in ('A', 'walk'):
        st = Counter(); first = Counter(); per = Counter(); classes = Counter(); hist = 0; grew = 0; ends = Counter(); kept = Counter()
        news = Counter(); by_pin = Counter(); by_hist = Counter(); per_hist = {}; short_growing = Counter(); least_rows = []
        direct_end = Counter()
        for f in sorted(D.glob(f'rate_{law}_*.json')):
            d = json.loads(f.read_text())
            st.update(d['stats'])
            for r in d['rows']:
                hist += 1
                reads = {int(k): v for k, v in r['reads'].items()}
                if not r['stalled']:
                    grew += 1
                with_kind = [N for N in sorted(reads) if reads[N].get('sets')]
                if with_kind:
                    first[with_kind[0]] += 1
                order = sorted(N for N in reads if 'sets' in reads[N])
                for N in reads:
                    if reads[N].get('short') and not r['stalled']:
                        short_growing[N] += 1
                    if reads[N].get('least_rows') is not None:
                        least_rows.append(reads[N]['least_rows'])
                for N1, N2 in zip(order, order[1:]):
                    s1 = {tuple(x['set']) for x in reads[N1]['sets']}; s2 = {tuple(x['set']) for x in reads[N2]['sets']}
                    ends[(N1, N2)] += len(s1 - s2); kept[(N1, N2)] += len(s1 & s2); news[(N1, N2)] += len(s2 - s1)
                    dr = r.get('direct', {})
                    for S in s1 - s2:
                        key = ' '.join(map(str, S))
                        if str(N2) in dr:
                            direct_end[(N1, N2, dr[str(N2)][key] == 24)] += 1
                for N in order:
                    sets = reads[N]['sets']
                    if sets:
                        per_hist.setdefault(N, []).append(len(sets))
                        for c in {x['class'] for x in sets}:
                            by_hist[(N, c)] += 1
                        for c, pr in {(x['class'], tuple(sorted(x['pair']))) for x in sets}:
                            by_pin[(N, c)] += 1
                for N, v in reads.items():
                    if v.get('sets'):
                        per[(N, len(v['sets']))] += 1
                        for x in v['sets']:
                            classes[(N, x['class'])] += 1
        sizes = sorted({int(k.split('_')[1]) for k in st if k.startswith('read_')})
        res['rate'][law] = {
            'histories': hist, 'stalled': st['stalled'], 'growing': grew,
            'by_size': {N: {'read': st[f'read_{N}'], 'with_kind': st[f'with_kind_{N}'], 'share': (st[f'with_kind_{N}'] / st[f'read_{N}']) if st[f'read_{N}'] else None,
                            'ci95': ci(st[f'with_kind_{N}'], st[f'read_{N}']), 'sets': st[f'sets_{N}'], 'short': st[f'short_{N}'],
                            'classes': {c: classes[(N, c)] for c in ('eq_same', 'eq_opp', 'neq')}} for N in sizes},
            'first_size_with_kind': dict(first), 'seconds': st['seconds'],
            'sets_ending_between_reads': {f'{a}->{b}': {'ended': ends[(a, b)], 'kept': kept[(a, b)], 'new': news[(a, b)]} for a, b in sorted(set(ends) | set(kept))},
            'ended_sets_direct_read_still_24': {f'{a}->{b} {flag}': v for (a, b, flag), v in sorted(direct_end.items())},
            'direct_24_not_listed': st['direct_24_not_listed'],
            'classes_by_history': {f'{N} {c}': v for (N, c), v in sorted(by_hist.items())},
            'classes_by_pin': {f'{N} {c}': v for (N, c), v in sorted(by_pin.items())},
            'sets_per_holding_history_median': {N: sorted(v)[len(v) // 2] for N, v in sorted(per_hist.items())},
            'growing_but_short': dict(short_growing),
            'least_rows_min': min(least_rows) if least_rows else None,
        }
    a, w = res['rate'].get('A'), res['rate'].get('walk')
    if a and w and 150 in a['by_size'] and 150 in w['by_size']:
        ka, na = a['by_size'][150]['with_kind'], a['by_size'][150]['read']
        kw, nw = w['by_size'][150]['with_kind'], w['by_size'][150]['read']
        res['fisher_150'] = {'law A': [ka, na], 'walk': [kw, nw], 'p': float(fisher_exact([[ka, na - ka], [kw, nw - kw]])[1])}
    ctl = sorted(D.glob('control_*.json'))
    if ctl:
        cs = [json.loads(f.read_text()) for f in ctl]
        res['control_native'] = {'histories': len(cs), 'native': sum(c['native'] for c in cs), 'native_found': sum(c['native_found'] for c in cs),
                                 'listed_beyond_native': sum(c['listed_beyond_native'] for c in cs), 'missed': [m for c in cs for m in c['missed']]}
    nl = D / 'native_last.json'
    if nl.exists():
        x = json.loads(nl.read_text())
        res['native_last'] = {R: dict(Counter(f"{r['law']} {r[f'read_{R}']['allowed'] if isinstance(r[f'read_{R}'], dict) else r[f'read_{R}']}" for r in x))
                              for R in (400, 600)}
    (D.parent / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
