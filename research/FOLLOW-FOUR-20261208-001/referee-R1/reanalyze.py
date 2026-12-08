"""Referee R1: recompute the frozen decision, the checks and the finding's numbers from out/*.json, with the referee's own code
(nothing imported from analyze_ff.py or stock.py).

  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/referee-R1/reanalyze.py
writes referee-R1/reanalysis.json.
"""
import glob
import gzip
import json
import math
import statistics
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
PAIRINGS = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]
A_SEEDS = (0, 2, 6, 8, 9, 10, 15, 16)
W_SEEDS = (1, 3, 4, 6, 7, 8, 9, 10)


def hist_path(tag):
    s = tag.split('_s')[1]
    if tag.startswith('A'):
        return f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz'
    return f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz'


def knots(tag):
    h = json.loads(gzip.decompress((ROOT / hist_path(tag)).read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]


def cut_at(kn, read):
    return next(i for i, k in enumerate(kn) if max(k) >= read)


def lots(missing):
    M = set(missing)
    out = []
    for pi, (p, q) in enumerate(PAIRINGS):
        for e1, e2 in product((True, False), repeat=2):
            ws = [w for w in (''.join(x) for x in product('01', repeat=4)) if (w[p[0]] == w[p[1]]) == e1 and (w[q[0]] == w[q[1]]) == e2]
            if all(w in M for w in ws):
                out.append((pi, e1, e2))
    return out


def expected_how(S, missing):
    """The pins that tie S, from its missed lots: pinning one pair of a missed lot's pairing equal (or unequal, as the lot says)
    forces the exclusive-or of the other pair. Returned as a set of ((x, y), kind)."""
    out = set()
    for pi, e1, e2 in lots(missing):
        p, q = PAIRINGS[pi]
        out.add(((S[p[0]], S[p[1]]), 'eq' if e1 else 'ne'))
        out.add(((S[q[0]], S[q[1]]), 'eq' if e2 else 'ne'))
    return out


def perm_p(x, y):
    """Two-sided exact permutation p of the difference in mean log(1 + count), x minus y, over all equal splits."""
    f = [math.log1p(v) for v in x + y]
    n, m = len(x), len(y)
    obs = sum(f[:n]) / n - sum(f[n:]) / m
    tot = sum(f)
    hits = total = 0
    for mask in range(1 << (n + m)):
        if bin(mask).count('1') != n:
            continue
        s = sum(f[i] for i in range(n + m) if mask >> i & 1)
        d = s / n - (tot - s) / m
        total += 1
        hits += abs(d) >= abs(obs) - 1e-9
    return obs, hits / total, total


def main():
    J = {}
    for f in glob.glob(str(STUDY / 'out' / '*.json')):
        name = Path(f).name[:-5]
        tag, rest = name.split('_r')
        read, lo = rest.split('_w')
        J[(tag, int(read), int(lo))] = json.loads(Path(f).read_text())
    res = {'jobs': len(J)}
    tags = [f'A_s{s}' for s in A_SEEDS] + [f'W_s{s}' for s in W_SEEDS]
    expected_jobs = {(t, r, lo) for t in tags for r in (200, 400, 600) for lo in range(0, r, 100)}
    res['jobs_match_plan'] = set(J) == expected_jobs
    res['wide_by_law'] = dict(Counter((k[0][0], j['summary']['wide'], j['samples'], j['seed']) for k, j in J.items()).items()).__repr__()
    allrows = [(k, r) for k, j in J.items() for r in j['rows']]
    res['rows'] = len(allrows)
    res['four_pair_rows'] = sum(1 for _, r in allrows if r['pairs'] >= 4)
    res['tied_both_ways_rows'] = sum(1 for _, r in allrows if r['tied_both_ways'])
    res['tied_both_ways_not_kept'] = sum(len(j['summary']['tied_both_ways_not_kept']) for j in J.values())
    res['faithfulness_mismatches'] = sum(j['summary']['faithfulness_mismatches'] for j in J.values())
    res['pin_unsat'] = sum(j['stats'].get('pin_unsat', 0) for j in J.values())
    # structure of every row: one parity; the lots; the pins match the lots exactly; in_window flag
    st = Counter()
    for (tag, read, lo), r in allrows:
        S, m = r['set'], r['missing']
        st['one_parity'] += len({w.count('1') % 2 for w in m}) == 1
        st['flip_closed'] += set(m) == {''.join('1' if c == '0' else '0' for c in w) for w in m}
        L = lots(m)
        st[f"{r['pairs']} pairs: {len(L)} lots"] += 1
        how = {(tuple(p), kind) for p, kind, _ in r['how']}
        exp = expected_how(S, m)
        st['how_equals_lot_pins'] += how == exp
        st['how_subset_lot_pins'] += how <= exp
        st['in_window_flag_right'] += r['in_window'] == all(lo <= v < lo + 100 for v in S)
        st['pin_in_window_all'] += all(lo <= p[0] < lo + 100 and lo <= p[1] < lo + 100 for p, _, _ in r['how'])
        st['parts_free'] += r['parts_free']
    res['row_structure'] = dict(st)
    # stock in window
    stock = defaultdict(Counter)
    for (tag, read, lo), r in allrows:
        if r['in_window']:
            stock[(tag[0], read, lo)][f"{r['pairs']}:{r['class']}"] += 1
    res['stock_in_window'] = {f'{k[0]} read {k[1]} window {k[2]}': dict(v) for k, v in sorted(stock.items())}

    def cnt(tag, read, los, pairs=2):
        return sum(1 for lo in los for r in J[(tag, read, lo)]['rows'] if r['in_window'] and r['pairs'] == pairs)
    A = [f'A_s{s}' for s in A_SEEDS]; W = [f'W_s{s}' for s in W_SEEDS]
    dec = {}
    for cell, (read, los) in {'cohort 0 at read 200': (200, [0]), 'later cohorts at read 600': (600, [100, 200, 300, 400, 500])}.items():
        xa = [cnt(t, read, los) for t in A]; xw = [cnt(t, read, los) for t in W]
        d, p, n = perm_p(xw, xa)
        dec[cell] = {'law A': xa, 'walk': xw, 'd': round(d, 4), 'p': round(p, 4), 'splits': n,
                     'verdict': ('walk law higher' if d > 0 else 'law A higher') if p < 0.05 else 'not separated'}
    res['decision'] = dec
    # numbers quoted in finding.md
    num = {}
    num['cohort0_r600_two_pair_A'] = [cnt(t, 600, [0]) for t in A]
    num['cohort0_r600_two_pair_W'] = [cnt(t, 600, [0]) for t in W]
    num['cohort0_r600_median_A'] = statistics.median(num['cohort0_r600_two_pair_A'])
    num['cohort0_r200_median_A'] = statistics.median(dec['cohort 0 at read 200']['law A'])
    num['cohort0_r200_median_W'] = statistics.median(dec['cohort 0 at read 200']['walk'])
    num['three_pair_cohort0_r600_A_histories'] = sum(1 for t in A if cnt(t, 600, [0], 3) > 0)
    per_window_later = {f'{k[0]} r{k[1]} w{k[2]}': sum(1 for r in J[k]['rows'] if r['in_window']) for k in J if k[2] > 0}
    num['later_window_in_window_max'] = max(per_window_later.values())
    num['later_window_nonzero'] = {k: v for k, v in per_window_later.items() if v}
    num['later_by_history_reads_400_600_summed'] = {t: sum(cnt(t, r, [lo for lo in range(100, r, 100)], p) for r in (400, 600) for p in (2, 3, 4)) for t in A + W}
    num['walk_histories_with_later_two_pair_r600'] = sum(1 for t in W if cnt(t, 600, [100, 200, 300, 400, 500]) > 0)
    num['walk_histories_with_later_two_pair_any_read'] = sum(1 for t in W if any(cnt(t, r, list(range(100, r, 100))) > 0 for r in (200, 400, 600)))
    num['A_three_pair_in_later_window_any_read'] = sum(cnt(t, r, list(range(100, r, 100)), 3) for t in A for r in (200, 400, 600))
    num['three_pair_rows_with_a_name_100_plus'] = sum(1 for _, r in allrows if r['pairs'] == 3 and max(r['set']) >= 100)
    for L, tl in (('A', A), ('W', W)):
        for read in (200, 400, 600):
            c = Counter()
            for t in tl:
                for r in J[(t, read, 0)]['rows']:
                    if r['in_window'] and r['pairs'] == 2:
                        c[str(r['class'])] += 1
            num[f'share_22_{L}_r{read}'] = round(c['[2, 2]'] / sum(c.values()), 4)
    res['finding_numbers'] = num
    # wide rows: where their names sit
    wide = Counter(); wide_sets = {}
    for (tag, read, lo), r in allrows:
        if tag.startswith('A') and not r['in_window']:
            wide_sets[(tag, read, tuple(r['set']))] = r
    for (tag, read, S), r in wide_sets.items():
        coh = tuple(sorted(Counter(v // 100 for v in S).values(), reverse=True))
        wide[(read, coh, 'all names < 100 except' if min(S) < 100 else 'no name in cohort 0', sum(1 for v in S if v >= 100))] += 1
    res['wide_distinct_sets'] = len(wide_sets)
    res['wide_row_entries'] = sum(1 for (tag, read, lo), r in allrows if tag.startswith('A') and not r['in_window'])
    res['wide_by_cohort_pattern'] = {str(k): v for k, v in sorted(wide.items())}
    res['wide_names_outside_cohort0'] = dict(Counter(sum(1 for v in S if v >= 100) for (_, _, S) in wide_sets))
    res['wide_with_no_name_in_cohort0'] = sum(1 for (_, _, S) in wide_sets if min(S) >= 100)
    # known answers: 16-to-12 census sets (0 -> 2 pairs) on law-A histories inside one cohort
    ka = Counter(); ka_missing = []
    for t in A:
        s = t.split('_s')[1]
        ex = json.loads((ROOT / f'research/SIXTEEN-TWELVE-20261208-001/exactness/A_c0.9_s{s}.json').read_text())
        kn = knots(t)
        ka['rows_0_to_2'] += sum(1 for r in ex['rows'] if r['pairs_before'] == 0 and r['pairs_after'] == 2)
        for r in ex['rows']:
            if not (r['pairs_before'] == 0 and r['pairs_after'] == 2):
                continue
            S = tuple(r['set'])
            if len({v // 100 for v in S}) != 1:
                ka['not_in_one_cohort'] += 1
                continue
            lo = 100 * (S[0] // 100)
            assert kn[r['birth'] + 1] == tuple(sorted(r['write']))
            for read in (200, 400, 600):
                c = cut_at(kn, read)
                if c < r['birth'] + 2 or (t, read, lo) not in J:
                    ka['skipped_read_before_write'] += 1
                    continue
                ka['checked'] += 1
                rows = {tuple(x['set']): x for x in J[(t, read, lo)]['rows']}
                if S in rows and rows[S]['pairs'] >= 2:
                    ka['present'] += 1
                elif any(set(k) <= set(S) for k in kn[:c]):
                    ka['ended_by_written_knot'] += 1
                else:
                    ka_missing.append([t, read, list(S)])
    res['known_answers'] = dict(ka); res['known_answers_missing'] = ka_missing
    # lives
    lv = Counter(); reached = Counter()
    for t in A + W:
        kn = knots(t)
        for lo in range(0, 600, 100):
            reads = [r for r in (200, 400, 600) if (t, r, lo) in J]
            for r1, r2 in zip(reads, reads[1:]):
                a = {tuple(x['set']): x['pairs'] for x in J[(t, r1, lo)]['rows'] if x['in_window']}
                b = {tuple(x['set']): x['pairs'] for x in J[(t, r2, lo)]['rows'] if x['in_window']}
                c = cut_at(kn, r2)
                for S, p in a.items():
                    lv['followed'] += 1
                    if S not in b:
                        lv['gone'] += 1
                        lv['gone_by_written_knot'] += any(set(k) <= set(S) for k in kn[:c])
                    elif b[S] > p:
                        lv['gained'] += 1; reached[b[S]] += 1
                    elif b[S] < p:
                        lv['lost_pairs'] += 1
                lv['new_at_later_read'] += sum(1 for S in b if S not in a)
    res['lives'] = dict(lv); res['lives_reached'] = dict(reached)
    # coverage of a full class at read 200 under law A: every four names below 200 have two in one cohort (pigeonhole)
    res['law_A_read200_full_class_coverage'] = 'complete for the whole stage (2 cohorts, 4 names: two share a cohort; wide pool is every name)'
    (HERE / 'reanalysis.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k not in ('stock_in_window', 'wide_by_cohort_pattern')}, indent=1, default=str))


if __name__ == '__main__':
    main()
