"""Tabulate the ready-write probe: per checkpoint, the ready writes, their hazard and expected draws, and the checks.

Run from the repository root: .venv/bin/python -B research/READY-DEPTH-TWO-20261208-001/analyze.py
Writes analysis.json beside this file.
"""
from collections import Counter
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/histories'))
from prefix import reading, tape  # noqa: E402

TAPES = (('A', 2, 100), ('A', 6, 100), ('A', 8, 100), ('A', 2, 200), ('B47', 1, 100))


def raw_index(law, seed):
    path = HERE / 'rawdraws' / f'{law}_s{seed}.json'
    return json.loads(path.read_text())['raw_draw_at_birth'] if path.exists() else None


def main():
    out = {'tapes': [], 'pooled_failures': {}, 'ready_writes': []}
    pooled = Counter()
    for law, seed, W in TAPES:
        files = sorted((HERE / 'probes').glob(f'{law}_s{seed}_W{W}_cp*.json.gz'))
        if not files:
            continue
        start, births = tape(law, seed)
        r = reading(start, births, W)
        first = r['first'] - r['start_knots']
        raw = raw_index(law, seed)
        rows, actual_tally, actual_writes, expected = [], Counter(), 0, 0.0
        distinct, pairs_of_parts, held_together = {}, set(), 0
        for f in files:
            d = json.loads(gzip.decompress(f.read_bytes()))
            cp = d['checkpoint_result']
            lo, hi = d['stretch']
            draws = None
            if raw is not None:
                a, b = first + hi, min(first + hi + (hi - lo), len(raw))
                draws = (raw[b - 1] - raw[a - 1]) if b > a else 0
                expected += cp['hazard_per_raw_draw'] * draws
            for a_ in d['actual_writes']:
                actual_writes += 1
                actual_tally.update(a_['tally'])
            pooled.update({k: v for k, v in cp['tally'].items() if k not in ('parts', 'live_parts')})
            for rec in cp['ready']:
                key = tuple(rec['write'])
                distinct.setdefault(key, []).append(cp['births'])
                pairs_of_parts.add(tuple(sorted(rec['outputs'])))
                held_together += bool(rec['outputs_held_together'])
            rows.append({'checkpoint': d['checkpoint'] + 1, 'births': cp['births'], 'names': cp['names'],
                         'live_parts': cp['tally'].get('live_parts'), 'pairs': cp['tally'].get('pairs', 0),
                         'compatible_pairs': cp['tally'].get('compatible_pairs', 0),
                         'legal_offers': cp['legal_offers_tested'], 'ready_writes': cp['ready_writes'],
                         'hazard_per_raw_draw': cp['hazard_per_raw_draw'], 'raw_draws_next_stretch': draws,
                         'actual_ready': sum(len(a_['ready']) for a_ in d['actual_writes'])})
        verified = HERE / 'verified' / f'{law}_s{seed}_W{W}.json'
        ver = json.loads(verified.read_text()) if verified.exists() else []
        for key, at in distinct.items():
            v = [x for x in ver if tuple(x['write']) == key]
            out['ready_writes'].append({'tape': f'{law}_s{seed}_W{W}', 'write': key, 'ready_at_births': at,
                                        'rechecked': bool(v) and all(all(x['recheck'][k] for k in (
                                            'allowed_before', 'absent_after', 'prime', 'panel_full_before',
                                            'exactly_the_pair_lost', 'causes_return_the_word')) for x in v),
                                        'separate_upper_ancestry': bool(v) and all(not x['recheck']['upper_ancestry_shared'] for x in v),
                                        'reader': [x['reader'] for x in v][:1]})
        out['tapes'].append({'tape': f'{law}_s{seed}_W{W}', 'checkpoints': rows,
                             'distinct_ready_writes': len(distinct),
                             'output_pairs': len(pairs_of_parts), 'ready_records_with_outputs_held_together': held_together,
                             'expected_ready_draws': expected if raw is not None else None,
                             'actual_old_writes_tested': actual_writes, 'actual_tally': dict(actual_tally)})
    out['pooled_failures'] = dict(pooled)
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    for t in out['tapes']:
        print(t['tape'], 'distinct ready', t['distinct_ready_writes'], 'pairs', t['output_pairs'], 'expected',
              t['expected_ready_draws'], 'actual tested', t['actual_old_writes_tested'])
    print(json.dumps(out['pooled_failures']))
    for w in out['ready_writes']:
        print(w)


if __name__ == '__main__':
    main()
