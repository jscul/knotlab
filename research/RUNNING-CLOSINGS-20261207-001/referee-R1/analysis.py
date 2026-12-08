"""Referee side analyses from census/*.json (own code; imports nothing of the author's).

  * old writes and credit rates per band, by the number of originals in the written knot;
  * panel widths of credited closings per band (is the 13-original cap near binding?);
  * support coverage per window;
  * tape bootstrap of the pooled ratio within each start (bare lower, after ten births), seed 1;
  * per-band credits per accepted birth and per old write.
Run from the repository root:
  .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/referee-R1/analysis.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent
CENSUS = HERE.parent / 'census'
STUDY = HERE.parent
ROOT = HERE.parents[2]
V = 47


def band(n):
    return 'le300' if n <= 300 else '300-600' if n <= 600 else '600-1200' if n <= 1200 else 'gt1200'


def tape_file(stem):
    if stem.startswith('after10'):
        return STUDY / f'tapes/{stem}.json'
    return ROOT / f'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/{stem}.json'


def main():
    files = sorted(p for p in CENSUS.glob('*.json') if p.name != 'summary.json')
    writes = defaultdict(Counter)       # (orig_in_knot) -> band -> old writes
    credits = defaultdict(Counter)
    births_in_band = Counter()
    widths = defaultdict(Counter)
    coverage = {}
    per_tape = {}
    for f in files:
        d = json.loads(f.read_text())
        acc = json.loads(tape_file(f.stem).read_text())['accepted']
        names_at, n = {}, V
        for j, (t, k) in enumerate(acc, 1):
            n += (k == 'fresh')
            names_at[j] = n
            births_in_band[band(n)] += 1
        for w in d['old_writes']:
            b = band(names_at[w[0]])
            writes[w[2]][b] += 1
            writes['all'][b] += 1
            if w[3]:
                credits[w[2]][b] += 1
                credits['all'][b] += 1
        for r in d['closings']:
            assert r['n'] == names_at[r['birth']]
            widths[band(r['n'])][r['width']] += 1
        coverage[f.stem] = [(w['names'], round(w['upper_born_with_support'] / w['upper_born'], 3)) for w in d['windows']]
        c = Counter(band(r['n']) for r in d['closings'])
        per_tape[f.stem] = (c['300-600'], c['600-1200'])
    rate = {}
    for k in writes:
        rate[str(k)] = {b: {'old_writes': writes[k][b], 'credited': credits[k][b],
                            'credit_rate': round(credits[k][b] / writes[k][b], 4) if writes[k][b] else None}
                        for b in ('le300', '300-600', '600-1200')}
    per_birth = {b: round(credits['all'][b] / births_in_band[b], 4) for b in ('le300', '300-600', '600-1200')}
    boots = {}
    for name, pref in (('bare', 'run_47'), ('after10', 'after10'), ('all', '')):
        keys = [k for k in per_tape if k.startswith(pref)]
        rng = random.Random(1)
        rs = []
        for _ in range(10000):
            pick = [rng.choice(keys) for _ in keys]
            lo = sum(per_tape[k][0] for k in pick)
            hi = sum(per_tape[k][1] for k in pick)
            rs.append(hi / lo if lo else float('inf'))
        rs.sort()
        boots[name] = {'tapes': len(keys), 'q2.5': round(rs[250], 3), 'median': round(rs[5000], 3),
                       'q97.5': round(rs[9750], 3), 'share_ge_0.8': round(sum(r >= 0.8 for r in rs) / len(rs), 4),
                       'share_gt_0.7': round(sum(r > 0.7 for r in rs) / len(rs), 4)}
    out = {'by_originals_in_knot': rate, 'credits_per_accepted_birth': per_birth,
           'accepted_births_in_band': dict(births_in_band),
           'credited_width_by_band': {b: dict(sorted(c.items())) for b, c in widths.items()},
           'coverage_by_window': coverage, 'bootstrap_by_start': boots}
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'coverage_by_window'}, indent=1))
    for k, v in coverage.items():
        print(k, v[0], v[len(v) // 2], v[-1])


if __name__ == '__main__':
    main()
