"""Pool the census outputs by width band and class, as the frozen instrument reads them.
Run from the repository root: .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/reader/summary.py
"""
from collections import Counter
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
C = HERE.parent / 'census'


def band(n):
    return 'to300' if n <= 300 else '300-600' if n <= 600 else '600-1200' if n <= 1200 else 'over1200'


def main():
    pooled, tapes, strict = Counter(), [], Counter()
    for f in sorted(C.glob('*.json')):
        if f.name == 'summary.json':
            continue
        d = json.loads(f.read_text())
        c = Counter()
        for r in d['closings']:
            cls = f"{r['depth']}:{'re' if r['held_before'] else 'new'}"
            for k in ('all', cls):
                c[(k, band(r['n']))] += 1
            if d['lower'] == 47:
                for k in ('all', cls):
                    pooled[(k, band(r['n']))] += 1
            if r.get('sibling') is not None:
                strict[(all(v >= d['lower'] for v in r['operands']), r['sibling'], r['four_to_three'])] += 1
        a, b = c[('all', '300-600')], c[('all', '600-1200')]
        last = d['windows'][-1]
        tapes.append({'tape': f.stem, 'lower': d['lower'], 'births': d['births'], 'to300': c[('all', 'to300')],
                      '300-600': a, '600-1200': b, 'ratio': round(b / a, 3) if a else None,
                      'support_coverage_end': f"{last['upper_born_with_support']}/{last['upper_born']}"})
    classes = sorted({k for k, _ in pooled})
    table = {k: {bd: pooled[(k, bd)] for bd in ('to300', '300-600', '600-1200')} for k in classes}
    for k in classes:
        a, b = table[k]['300-600'], table[k]['600-1200']
        table[k]['ratio'] = round(b / a, 3) if a else None
        table[k]['readable'] = a >= 100
    below = sum(1 for t in tapes if t['lower'] == 47 and t['ratio'] is not None and t['ratio'] < 1)
    out = {'tapes': tapes, 'pooled_47': table, 'tapes_with_ratio_below_one': below,
           'strict_sample': [[*k, v] for k, v in sorted(strict.items())],
           'strict_sample_fields': ['both_operands_upper_born', 'sibling', 'four_to_three', 'count']}
    (C / 'summary.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
