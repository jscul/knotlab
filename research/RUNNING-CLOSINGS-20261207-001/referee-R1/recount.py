"""Referee recount of the band counts from census/*.json (own code; imports nothing of the author's).

Run from the repository root:
  .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/referee-R1/recount.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent
CENSUS = HERE.parent / 'census'


def band(n):
    if n <= 300:
        return 'le300'
    if n <= 600:
        return '300-600'
    if n <= 1200:
        return '600-1200'
    return 'gt1200'


BANDS = ('le300', '300-600', '600-1200', 'gt1200')


def main():
    files = sorted(p for p in CENSUS.glob('*.json') if p.name != 'summary.json')
    pooled = defaultdict(Counter)
    per_tape = {}
    depth2 = []
    checks = []
    strict = Counter()
    total_credited = 0
    for f in files:
        d = json.loads(f.read_text())
        V = d['lower']
        assert V == 47, f
        c = Counter()
        # consistency: closings rows vs old_writes rows
        cred_births = {r['birth'] for r in d['closings']}
        ow_cred = {w[0] for w in d['old_writes'] if w[3] == 1}
        checks.append((f.stem, cred_births == ow_cred, len(cred_births), len(d['closings'])))
        # consistency: window counts vs closings rows
        win_total = sum(sum(w['credited'].values()) for w in d['windows'])
        checks.append((f.stem + ':windows', win_total == len(d['closings']), win_total, len(d['closings'])))
        for r in d['closings']:
            total_credited += 1
            b = band(r['n'])
            n_orig = sum(1 for v in r['operands'] if v < V)
            cls = f"d{r['depth']}:{'re' if r['held_before'] else 'new'}"
            assert r['free'] >= V
            assert r['free'] not in r['axes'][:-1] and r['axes'][-1] == r['free']
            assert len(r['axes']) - 1 <= 13
            for k in ('all', cls, f'orig_operands={n_orig}', f'depth={r["depth"]}'):
                pooled[k][b] += 1
            c[b] += 1
            if r['depth'] >= 2:
                depth2.append((f.stem, r['birth'], r['n'], r['depth'], r['operands'], r['free'], r['held_before']))
            if r.get('sibling') is not None:
                strict[(all(v >= V for v in r['operands']), r['sibling'], r['four_to_three'])] += 1
        lo, hi = c['300-600'], c['600-1200']
        per_tape[f.stem] = {**{bd: c[bd] for bd in BANDS}, 'ratio': round(hi / lo, 3) if lo else None,
                            'end_names': d['windows'][-1]['names'],
                            'coverage_end': f"{d['windows'][-1]['upper_born_with_support']}/{d['windows'][-1]['upper_born']}"}
    table = {}
    for k, cnt in sorted(pooled.items()):
        lo, hi = cnt['300-600'], cnt['600-1200']
        table[k] = {**{bd: cnt[bd] for bd in BANDS}, 'ratio': round(hi / lo, 3) if lo else None}
    below = sum(1 for t in per_tape.values() if t['ratio'] is not None and t['ratio'] < 1)
    bare = [t for k, t in per_tape.items() if k.startswith('run_47')]
    aft = [t for k, t in per_tape.items() if k.startswith('after10')]
    sub = {}
    for name, grp in (('bare', bare), ('after10', aft)):
        lo = sum(t['300-600'] for t in grp)
        hi = sum(t['600-1200'] for t in grp)
        sub[name] = {'300-600': lo, '600-1200': hi, 'ratio': round(hi / lo, 3)}
    # leave-one-tape-out pooled ratio and a tape bootstrap (seed 1), descriptive only
    keys = list(per_tape)
    loo = {}
    for k in keys:
        lo = sum(per_tape[j]['300-600'] for j in keys if j != k)
        hi = sum(per_tape[j]['600-1200'] for j in keys if j != k)
        loo[k] = round(hi / lo, 3)
    rng = random.Random(1)
    boots = []
    for _ in range(10000):
        pick = [rng.choice(keys) for _ in keys]
        lo = sum(per_tape[j]['300-600'] for j in pick)
        hi = sum(per_tape[j]['600-1200'] for j in pick)
        boots.append(hi / lo)
    boots.sort()
    out = {'tapes': per_tape, 'pooled': table, 'tapes_ratio_below_one': below, 'by_start': sub,
           'depth_two_or_more': depth2, 'consistency_checks': checks,
           'strict_sample': [[*k, v] for k, v in sorted(strict.items())],
           'strict_sample_size': sum(strict.values()), 'total_credited': total_credited,
           'leave_one_tape_out_ratio': loo,
           'tape_bootstrap_ratio_2.5_50_97.5': [round(boots[250], 3), round(boots[5000], 3), round(boots[9750], 3)]}
    (HERE / 'recount.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
