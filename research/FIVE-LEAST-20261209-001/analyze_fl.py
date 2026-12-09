"""Tally the run into analysis.json. Run from the repository root:
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/analyze_fl.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import math

D = Path(__file__).resolve().parent / 'out'


def upper95(k, n):
    """One-sided 95% upper bound on a rate with k events in n trials (exact for k = 0, else the Wilson bound)."""
    if n == 0:
        return None
    if k == 0:
        return 1 - 0.05 ** (1 / n)
    p = k / n; z = 1.645
    return (p + z * z / (2 * n) + z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def main():
    res = {'cells': {}, 'classes': {}}
    for f in sorted((D / 'cells').glob('*.jsonl')):
        c = json.loads(f.read_text().splitlines()[0])
        key = f.stem
        parts = sorted((D / 'checks').glob(f'{key}_p*.json'))
        rows = [r for p in parts for r in json.loads(p.read_text())]
        ordered = [r for r in rows if r['pair_rule_order'] is not None]
        att = json.loads((D / 'attach' / f'{key}.json').read_text()) if (D / 'attach' / f'{key}.json').exists() else None
        res['cells'][key] = {
            'class': c['class'], 'n': c['n'], 'sat': c['sat'], 'stages': c['stage_count'],
            'enumeration_complete': c['enumeration_complete'], 'solve_seconds': c['solve_seconds'],
            'all_class_ok': all(s['class_ok'] for s in c['stages']), 'all_brute_faithful': all(s['brute_faithful'] for s in c['stages']),
            'checked': len(rows), 'ordered': len(ordered), 'order_search_cut': sum(r['order_search_cut'] for r in rows),
            'fewest_knots': min((r['knots'] for r in rows), default=None),
            'fewest_ordered_knots': min((r['knots'] for r in ordered), default=None),
            'forced_dims': dict(Counter(r['forced_dim'] for r in rows)),
            'unordered_in_pieces': sum(1 for r in rows if r['pair_rule_order'] is None and not r['pair_joined']),
            'unordered_joined': sum(1 for r in rows if r['pair_rule_order'] is None and r['pair_joined']),
            'deletion_minimal': sum(1 for r in rows if r.get('deletion_minimal')),
            'deletion_minimal_read': sum(1 for r in rows if r.get('deletion_minimal') is not None),
            'fewest_knot_ordered_stages': att.get('fewest_knot_ordered_stages') if att else None,
            'attach_read': len(att['stages']) if att else 0,
            'attachable_on_some_pair': sum(bool(s['attachable_pairs']) for s in att['stages']) if att else 0,
            'attachable_on_every_held_pair': sum(len(s['attachable_pairs']) == s['held_pairs'] for s in att['stages']) if att else 0,
        }
    for cls in ('eq_same', 'eq_opp', 'neq'):
        cs = sorted((v for v in res['cells'].values() if v['class'] == cls), key=lambda v: v['n'])
        res['classes'][cls] = {
            'least_n_with_stage': next((v['n'] for v in cs if v['sat']), None),
            'least_n_with_ordered_stage': next((v['n'] for v in cs if v['ordered']), None),
            'unsat_complete_below': [v['n'] for v in cs if not v['sat']],
        }
    res['nolex_nulls'] = {f.stem: {k: v for k, v in json.loads(f.read_text().splitlines()[0]).items() if k != 'stages'}
                          for f in sorted((D / 'nolex').glob('*.jsonl')) if not f.stem.endswith('_all')}
    nat = json.loads((D / 'native.json').read_text())
    by = defaultdict(list)
    for r in nat:
        by[r['history']].append(r)
    res['native'] = {
        'sets': len(nat), 'classes_by_law': {f'{k[0]} {k[1]}': v for k, v in Counter((r['law'], r['classes'][0][0] if len(r['classes']) == 1 else 'several') for r in nat).items()},
        'first_birth_by_history': {h: {'first': min(x['completing_birth'] for x in v), 'names_then': min(v, key=lambda x: x['completing_birth'])['names_then'],
                                       'sets': len(v), 'births_to_read_200': v[0]['births_to_read_200']} for h, v in sorted(by.items())},
        'first_birth_by_class': {c: min((r['completing_birth'] for r in nat if r['classes'][0][0] == c), default=None) for c in ('eq_same', 'eq_opp', 'neq')},
        'classes_by_pin': {f'{k[0]} {k[1]}': v for k, v in Counter((r['law'], r['classes'][0][0]) for r in
                           {(r['history'], tuple(r['pin'][:2]), r['pin'][2], r['classes'][0][0]): r for r in nat}.values()).items()},
        'earliest_set_by_law': {law: min(((r['completing_birth'], r['history'], r['set'], r['classes'][0][0]) for r in nat if r['law'] == law), default=None)
                                for law in ('A', 'walk')},
    }
    for law in ('A', 'walk'):
        hs = [h for h in by if h.startswith('A' if law == 'A' else 'W')]
        births = sum(by[h][0]['births_to_read_200'] for h in hs)
        res['native'][f'sets_per_100_births_{law}'] = round(100 * sum(len(by[h]) for h in hs) / births, 3) if births else None
    samp = defaultdict(Counter); found = defaultdict(list)
    for f in sorted((D / 'sample').glob('*.json')):
        d = json.loads(f.read_text())
        samp[d['law']].update(d['stats'])
        found[d['law']].extend({'seed': r['seed'], 'stalled': r['stalled'],
                                'reads': {k: v.get('sets', []) for k, v in r['reads'].items()}} for r in d['histories_with_kind'])
    res['sample'] = {}
    for law, st in samp.items():
        reads = {}
        for c in ('20', '40', '60'):
            for tag in ('growing', 'stalled'):
                n, k = st.get(f'read_{c}_{tag}', 0), st.get(f'with_kind_{c}_{tag}', 0)
                reads[f'{c} {tag}'] = {'read': n, 'with_kind': k, 'unread': st.get(f'unread_{c}_{tag}', 0),
                                       'other_candidates': st.get(f'other_candidates_{c}_{tag}', 0), 'upper95': upper95(k, n)}
        res['sample'][law] = {'histories': st['histories'], 'stalled': st['stalled'], 'reads': reads, 'found': found[law]}
    ctl = D / 'controls.json'
    res['controls'] = json.loads(ctl.read_text()) if ctl.exists() else None
    (D.parent / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res['classes'], indent=1))


if __name__ == '__main__':
    main()
