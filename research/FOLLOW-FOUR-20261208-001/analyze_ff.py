"""The stock census's decision and checks, written to analysis.json. Run from the repository root after the jobs:
  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/analyze_ff.py
"""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import gzip
import json
import math

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load_jobs():
    out = {}
    for line in (HERE / 'jobs.txt').read_text().split('\n'):
        if not line.strip():
            continue
        path, read, lo, f = line.split()[:4]
        name = Path(f).name.split('_r')[0]
        out[(name, int(read), int(lo))] = json.loads((ROOT / f).read_text())
    return out


def exact_p(xs, ys):
    """Two-sided exact permutation p for the difference in means of log(1 + count), over every split."""
    f = [math.log1p(v) for v in xs + ys]
    n = len(xs)
    obs = sum(f[:n]) / n - sum(f[n:]) / len(ys)
    tot = sum(f); hits = 0; allc = 0
    for idx in combinations(range(len(f)), n):
        a = sum(f[i] for i in idx)
        d = a / n - (tot - a) / len(ys)
        allc += 1
        if abs(d) >= abs(obs) - 1e-12:
            hits += 1
    return round(obs, 4), hits / allc, allc


def main():
    J = load_jobs()
    hists = sorted({k[0] for k in J})
    law = {h: ('law A' if h.startswith('A_') else 'walk law') for h in hists}
    res = {'jobs': len(J)}
    # full classes, faithfulness, assertions recorded by the jobs
    res['full_classes'] = [dict(history=k[0], read=k[1], window=k[2], **r) for k, j in sorted(J.items()) for r in j['summary']['full_classes']]
    res['tied_both_ways_not_kept'] = sum(len(j['summary']['tied_both_ways_not_kept']) for j in J.values())
    res['faithfulness_mismatches'] = sum(j['summary']['faithfulness_mismatches'] for j in J.values())
    # stock tables, in-window, by law, read and cohort
    tab = defaultdict(lambda: defaultdict(Counter))
    for (h, read, lo), j in J.items():
        for r in j['rows']:
            if r['in_window']:
                tab[law[h]][(read, lo)][f"{r['pairs']}:{r['class']}"] += 1
    res['stock_in_window'] = {L: {f'read {k[0]} window {k[1]}': dict(v) for k, v in sorted(t.items())} for L, t in tab.items()}
    wide = defaultdict(Counter)
    for (h, read, lo), j in J.items():
        wide[law[h]][read] += j['summary']['implied_two_plus']
    res['wide_kept_by_read'] = {L: dict(v) for L, v in wide.items()}
    # the decision: two cells, per-history counts of two-pair facts inside windows
    def cnt(h, read, los):
        return sum(sum(1 for r in J[(h, read, lo)]['rows'] if r['in_window'] and r['pairs'] == 2) for lo in los)
    A = [h for h in hists if law[h] == 'law A']; W = [h for h in hists if law[h] == 'walk law']
    cells = {'cohort 0 at read 200': (200, [0]), 'later cohorts at read 600': (600, [100, 200, 300, 400, 500])}
    res['decision'] = {}
    for name, (read, los) in cells.items():
        xa = [cnt(h, read, los) for h in A]; xw = [cnt(h, read, los) for h in W]
        d, p, n = exact_p(xw, xa)
        knots_a = [J[(h, read, 0)]['summary']['stage_knots'] for h in A]; knots_w = [J[(h, read, 0)]['summary']['stage_knots'] for h in W]
        verdict = ('walk law higher' if d > 0 else 'law A higher') if p < 0.05 else 'not separated'
        res['decision'][name] = {'law A': xa, 'walk law': xw, 'mean log1p walk minus law A': d, 'p': round(p, 4), 'splits': n,
                                 'verdict': verdict, 'stage knots law A': knots_a, 'stage knots walk law': knots_w,
                                 'per 1000 knots law A': [round(1000 * x / k, 2) for x, k in zip(xa, knots_a)],
                                 'per 1000 knots walk law': [round(1000 * x / k, 2) for x, k in zip(xw, knots_w)]}
    # known answers: 16-to-12 census rows inside one cohort (law A, all eight histories) must persist or end by a written knot
    ka = {'checked': 0, 'present': 0, 'ended_by_written_knot': 0, 'missing': []}
    for h in A:
        seed = h.split('_s')[1]
        ex = json.loads((ROOT / f'research/SIXTEEN-TWELVE-20261208-001/exactness/A_c0.9_s{seed}.json').read_text())
        hist = json.loads(gzip.decompress((ROOT / f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{seed}_b3000.json.gz').read_bytes()))
        kn = [tuple(sorted(k)) for k in hist['start']] + [tuple(k) for k in hist['accepted']]
        for r in ex['rows']:
            if not (r['pairs_before'] == 0 and r['pairs_after'] == 2):
                continue
            S = r['set']; lo = 100 * (S[0] // 100)
            if any(100 * (v // 100) != lo for v in S):
                continue
            made = r['birth'] + 2   # start knot plus births through the write
            for read in (200, 400, 600):
                cut = next(i for i, k in enumerate(kn) if max(k) >= read)
                if cut < made or (h, read, lo) not in J:
                    continue
                ka['checked'] += 1
                rows = {tuple(x['set']): x for x in J[(h, read, lo)]['rows']}
                if tuple(S) in rows and rows[tuple(S)]['pairs'] >= 2:
                    ka['present'] += 1
                elif any(set(k) <= set(S) for k in kn[:cut]):
                    ka['ended_by_written_knot'] += 1
                else:
                    ka['missing'].append([h, read, S])
    res['known_answers'] = ka
    # lives: an in-window set present at one read and absent at the next must have a knot written on three of its names
    lives = {'followed': 0, 'gone': 0, 'gone_by_written_knot': 0, 'gained_pairs': 0, 'reached': Counter()}
    for h in hists:
        path = next(l.split()[0] for l in (HERE / 'jobs.txt').read_text().split('\n') if l and Path(l.split()[3]).name.startswith(h + '_r'))
        hist = json.loads(gzip.decompress((ROOT / path).read_bytes()))
        kn = [tuple(sorted(k)) for k in hist['start']] + [tuple(k) for k in hist['accepted']]
        for lo in range(0, 600, 100):
            reads = [r for r in (200, 400, 600) if (h, r, lo) in J]
            for r1, r2 in zip(reads, reads[1:]):
                a = {tuple(x['set']): x['pairs'] for x in J[(h, r1, lo)]['rows'] if x['in_window']}
                b = {tuple(x['set']): x['pairs'] for x in J[(h, r2, lo)]['rows'] if x['in_window']}
                cut = next(i for i, k in enumerate(kn) if max(k) >= r2)
                for S, p in a.items():
                    lives['followed'] += 1
                    if S not in b:
                        lives['gone'] += 1
                        lives['gone_by_written_knot'] += any(set(k) <= set(S) for k in kn[:cut])
                    elif b[S] > p:
                        lives['gained_pairs'] += 1; lives['reached'][b[S]] += 1
    lives['reached'] = dict(lives['reached'])
    res['lives'] = lives
    # how many pin entries per in-window row, by pairs (2, 6, 12 expected for 2, 3, 4 pairs)
    hc = Counter()
    for j in J.values():
        for r in j['rows']:
            if r['in_window']:
                hc[f"{r['pairs']} pairs: {len(r['how'])} entries"] += 1
    res['pin_entries'] = dict(hc)
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k not in ('stock_in_window',)}, indent=1, default=str)[:4000])


if __name__ == '__main__':
    main()
