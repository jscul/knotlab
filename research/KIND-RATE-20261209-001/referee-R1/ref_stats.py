"""Referee R1: recompute every tally, interval and test of KIND-RATE-20261209-001 from the stored rows (out/rate_*.json read
as data), with the referee's own code (no import of analyze_kr). Prints a JSON summary.
Usage (repository root): .venv/bin/python -B research/KIND-RATE-20261209-001/referee-R1/ref_stats.py OUT.json
"""
from collections import Counter
from math import comb
from pathlib import Path
import json
import sys

from scipy.stats import beta, binom

D = Path(__file__).resolve().parents[1] / 'out'


def cp(k, n):
    """Clopper-Pearson two-sided 95%, by bisection on the binomial tails (independent of the beta form)."""
    def solve(f, lo=0.0, hi=1.0):
        for _ in range(200):
            mid = (lo + hi) / 2
            if f(mid):
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2
    lo = 0.0 if k == 0 else solve(lambda p: binom.sf(k - 1, n, p) >= 0.025)
    hi = 1.0 if k == n else solve(lambda p: binom.cdf(k, n, p) <= 0.025)
    return [round(lo, 5), round(hi, 5)]


def fisher_two_sided(a, b, c, d):
    """Two-sided Fisher exact p by summing hypergeometric probabilities no larger than the observed (exact integers)."""
    r1, c1, n = a + b, a + c, a + b + c + d
    tot = comb(n, c1)
    def pr(x):
        return comb(r1, x) * comb(n - r1, c1 - x)
    obs = pr(a)
    lo, hi = max(0, c1 - (n - r1)), min(r1, c1)
    s = sum(pr(x) for x in range(lo, hi + 1) if pr(x) * 10 ** 7 <= obs * (10 ** 7 + 1))
    return s / tot


def median(v):
    v = sorted(v); m = len(v)
    return v[m // 2] if m % 2 else (v[m // 2 - 1] + v[m // 2]) / 2


def main():
    out = {}
    for law in ('A', 'walk'):
        rows = [r for f in sorted(D.glob(f'rate_{law}_*.json')) for r in json.loads(f.read_text())['rows']]
        seeds = [r['seed'] for r in rows]
        stalled = [r for r in rows if r['stalled']]
        growing = [r for r in rows if not r['stalled']]
        res = {'histories': len(rows), 'distinct_seeds': len(set(seeds)), 'seed_range': [min(seeds), max(seeds)],
               'stalled': len(stalled), 'stalled_births': dict(Counter(r['births'] for r in stalled)),
               'growing': len(growing), 'growing_births': dict(Counter(r['births'] for r in growing))}
        sizes = (40, 70, 100, 150)
        by = {}
        per_hist = {}
        for N in sizes:
            k = n = sets = 0; cls = Counter(); hist_cls = Counter(); pin_cls = Counter(); short_growing = 0
            names_ok = True
            lst = []
            for r in rows:
                v = r['reads'][str(N)]
                if 'sets' not in v:
                    if not r['stalled']:
                        short_growing += 1
                    continue
                n += 1
                if v['names'] > N or v['names'] < N:
                    names_ok = False
                if v['sets']:
                    k += 1; lst.append(len(v['sets']))
                sets += len(v['sets'])
                for x in v['sets']:
                    cls[x['class']] += 1
                for c in {x['class'] for x in v['sets']}:
                    hist_cls[c] += 1
                for c, p in {(x['class'], tuple(sorted(x['pair']))) for x in v['sets']}:
                    pin_cls[c] += 1
            per_hist[N] = lst
            by[N] = {'read': n, 'with_kind': k, 'share': k / n if n else None, 'cp95': cp(k, n), 'sets': sets,
                     'classes_by_set': dict(cls), 'classes_by_history': dict(hist_cls), 'classes_by_pin': dict(pin_cls),
                     'median_sets_per_holding': median(lst) if lst else None,
                     'upper_median_sets_per_holding': sorted(lst)[len(lst) // 2] if lst else None,
                     'growing_short': short_growing, 'every_read_has_exactly_N_names': names_ok}
        res['by_size'] = by
        # first size, endings, new, direct reads
        first = Counter(); ends = Counter(); kept = Counter(); new = Counter(); ended_direct = Counter()
        miss = 0; listed_not24 = 0; nonmono = 0; formed_direct_check = Counter(); rows_with_direct = 0
        for r in rows:
            reads = {int(N): v for N, v in r['reads'].items() if 'sets' in v}
            order = sorted(reads)
            wk = [N for N in order if reads[N]['sets']]
            if wk:
                first[wk[0]] += 1
            dr = r.get('direct', {})
            if dr:
                rows_with_direct += 1
            allsets = sorted({' '.join(map(str, x['set'])) for v in reads.values() for x in v['sets']})
            for N in order:
                listed = {' '.join(map(str, x['set'])) for x in reads[N]['sets']}
                for S in allsets:
                    c = dr[str(N)][S]
                    if c == 24 and S not in listed:
                        miss += 1
                    if S in listed and c != 24:
                        listed_not24 += 1
            for S in allsets:
                cs = [dr[str(N)][S] for N in order]
                if any(b > a for a, b in zip(cs, cs[1:])):
                    nonmono += 1
            for N1, N2 in zip(order, order[1:]):
                s1 = {' '.join(map(str, x['set'])) for x in reads[N1]['sets']}
                s2 = {' '.join(map(str, x['set'])) for x in reads[N2]['sets']}
                ends[(N1, N2)] += len(s1 - s2); kept[(N1, N2)] += len(s1 & s2); new[(N1, N2)] += len(s2 - s1)
                for S in s1 - s2:
                    ended_direct[(N1, N2, dr[str(N2)][S])] += 1
                for S in s2 - s1:
                    formed_direct_check[(N1, N2, dr[str(N1)][S])] += 1
        res['first_size_with_kind'] = dict(first)
        res['between_reads'] = {f'{a}->{b}': {'ended': ends[(a, b)], 'kept': kept[(a, b)], 'new': new[(a, b)]}
                                for a, b in sorted(set(ends) | set(kept) | set(new))}
        res['ended_sets_direct_words_at_later_read'] = {f'{a}->{b} words={w}': c for (a, b, w), c in sorted(ended_direct.items())}
        res['new_sets_direct_words_at_earlier_read'] = {f'{a}->{b} words={w}': c for (a, b, w), c in sorted(formed_direct_check.items())}
        res['direct_24_not_listed'] = miss
        res['listed_but_direct_not_24'] = listed_not24
        res['direct_counts_not_monotone'] = nonmono
        total_ended = sum(ends.values()); base = sum(by[N]['sets'] for N in (40, 70, 100))
        res['pooled_end_share'] = [total_ended, base, total_ended / base if base else None]
        out[law] = res
    a, w = out['A']['by_size'][150], out['walk']['by_size'][150]
    out['fisher_150'] = fisher_two_sided(a['with_kind'], a['read'] - a['with_kind'], w['with_kind'], w['read'] - w['with_kind'])
    pins = out['A']['by_size'][150]['classes_by_pin']
    out['A_eq_pin_share_150'] = (pins.get('eq_same', 0) + pins.get('eq_opp', 0)) / sum(pins.values())
    out['A_neq_set_share_150'] = out['A']['by_size'][150]['classes_by_set'].get('neq', 0) / out['A']['by_size'][150]['sets']
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
