"""Tally the two-pin study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/TWO-PINS-20261209-001/analyze_tp.py
"""
from collections import Counter
from pathlib import Path
import json

D = Path(__file__).resolve().parent / 'out'


def main():
    res = {}
    b = json.loads((D / 'build.json').read_text())
    built = [r for r in b if r['result'] == 'built']
    res['build'] = {
        'choices': len(b), 'results': dict(Counter(r['result'] for r in b)),
        'built_112_parts_free': sum(r['allowed'] == 112 and min(r['six_parts_allowed']) == 64 for r in built),
        'built_with_pattern': sum(r['pattern'] is not None for r in built),
        'patterns': {str(k): v for k, v in Counter(tuple(r['pattern']) if r['pattern'] else None for r in built).items()},
        'full_without_F': sum(r['without_F'] == 128 for r in built), 'full_without_G': sum(r['without_G'] == 128 for r in built),
        'whole_attachable': sum(isinstance(r['whole_attachable_on'], list) for r in built),
        'by_classes': {f'{k[0]}+{k[1]}': v for k, v in Counter((r['F_class'], r['G_class']) for r in built).items()},
    }
    p = json.loads((D / 'plant.json').read_text())
    res['plant'] = {'plants': len(p), 'admitted': sum(r['refused_at'] is None for r in p),
                    'admitted_112_parts_free': sum(r.get('allowed') == 112 and min(r.get('six_parts', [0])) == 64 for r in p),
                    'by_history': dict(Counter(r['history'] for r in p if r['refused_at'] is None))}
    nat = {'A': Counter(), 'walk': Counter()}
    rows = {'A': [], 'walk': []}
    for f in sorted(D.glob('native_*.json')):
        d = json.loads(f.read_text())
        law = 'A' if d['history'].startswith('A') else 'walk'
        c = nat[law]
        c['histories'] += 1; c['kinds'] += d['kinds']
        c['in_a_row'] += len(d['in_a_row']); c['in_a_row_implied_112'] += sum(r['implied_knot'] for r in d['in_a_row'])
        for k, v in d['tally'].items():
            c[k] += v
        rows[law].extend({'history': d['history'], **r} for r in d['in_a_row'])
        for part in ('seeded', 'control'):
            for r in d[part]:
                for x in r['facts']['facts']:
                    if x['kind'] == 'parity' and x.get('implied_knot'):
                        rows[law].append({'history': d['history'], 'part': part, 'P1': r['P1'], 'P2': r['P2'], **x})
    res['native'] = {law: dict(c) for law, c in nat.items()}
    res['native_two_pin_parities_and_rows'] = rows
    (D.parent / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'native_two_pin_parities_and_rows'}, indent=1))


if __name__ == '__main__':
    main()
