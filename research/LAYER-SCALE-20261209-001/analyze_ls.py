"""Tally the layer-at-scale study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/LAYER-SCALE-20261209-001/analyze_ls.py
"""
from collections import Counter
from pathlib import Path
import json

D = Path(__file__).resolve().parent / 'out'


def main():
    res = {'census': {}, 'known': {}, 'first_names': {}}
    for law in ('A', 'walk'):
        rows = [r for f in sorted(D.glob(f'census_{law}_*.json')) for r in json.loads(f.read_text())]
        sets = [s for r in rows for s in r['sets']]
        t = Counter()
        for r in rows:
            t.update(r['tally'])
        events = [e for r in rows for e in r['events']]
        res['census'][law] = {
            'histories': len(rows), 'with_a_form_set': sum(bool(r['sets']) for r in rows), 'sets': len(sets),
            'events': len(events), 'events_in_span': sum(e['parity_in_span_of_single_pins'] for e in events),
            'events_testA': sum(bool(e['testA_kind']) for e in events),
            'events_testB': sum(bool(e['testB_pair']) for e in events),
            'events_neither': sum(not e['testA_kind'] and not e['testB_pair'] for e in events),
            'events_neither_testB_cut': sum(not e['testA_kind'] and not e['testB_pair'] and (e['testB_pairs_available'] or 0) > e['testB_pairs_tried'] for e in events),
            'histories_with_an_event_passing_neither': sum(any(not e['testA_kind'] and not e['testB_pair'] for e in r['events']) for r in rows),
            'with_a_form_set_by_pinned_pairs': {k: [sum(bool(r['sets']) for r in rows if r['pinned_pairs'] == k), sum(1 for r in rows if r['pinned_pairs'] == k)]
                                                for k in sorted({r['pinned_pairs'] for r in rows})},
            'by_shape': {f'{k[0]} names, pins share a name {k[1]}, pinned in parity {k[2]}': v
                         for k, v in sorted(Counter((s['size'], s['pins_share_a_name'], s['pinned_in_parity']) for s in sets).items())},
            'with_a_middle': sum(s['middle']['found'] for s in sets),
            'histories_with_a_set_without_middle': sum(any(not s['middle']['found'] for s in r['sets']) for r in rows),
            'sets_per_history': dict(sorted(Counter(len(r['sets']) for r in rows).items())),
            'tally': dict(t), 'seconds': round(sum(r['seconds'] for r in rows), 1),
            'kinds_per_history_with_vs_without': {
                'with': sorted(r['kinds'] for r in rows if r['sets']), 'without': sorted(r['kinds'] for r in rows if not r['sets'])},
        }
    assert res['census']['A']['histories'] == 146 and res['census']['walk']['histories'] == 41, 'a census job lost histories'
    res['controls'] = {}
    for f in sorted(D.glob('control_*.json')):
        d = json.loads(f.read_text())
        res['controls'][f.stem] = {'histories': len(d), 'with_a_form_set': sum(bool(x['sets']) for x in d),
                                   'sets': sum(len(x['sets']) for x in d), 'events': sum(len(x['events']) for x in d),
                                   'middles': sum(s['middle']['found'] for x in d for s in x['sets'])}
    for f in sorted(D.glob('known_*.json')):
        d = json.loads(f.read_text())
        res['known'][f.stem] = {'sets': [s['set'] for s in d['sets']], 'middles': [s['middle']['found'] for s in d['sets']],
                                'tally': d['tally']}
    for f in sorted(D.glob('first_*.json')):
        d = json.loads(f.read_text())
        out = {}
        for read, ws in d['reads'].items():
            if isinstance(ws, str):
                out[read] = ws; continue
            out[read] = {lo: len(v) for lo, v in ws.items()}
            out[read + ' least names'] = sorted({min(x['set']) for v in ws.values() for x in v})
        res['first_names'][d['history']] = out
    (D.parent / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'first_names'}, indent=1)[:6000])


if __name__ == '__main__':
    main()
