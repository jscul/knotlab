"""Referee R1, item 3: recount cells.json from the census and ladder outputs with my own code (JSON only, nothing of
the authors' imported), and recount the stalls of the seed lists.
Run from the repository root:
  .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/referee-R1/r1_cells.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import gzip, glob, json

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]


def main():
    cells = defaultdict(lambda: defaultdict(Counter))
    per = defaultdict(dict)
    detail = []
    for c in sorted(glob.glob(str(STUDY / 'census/*.json'))):
        name = Path(c).stem
        arm = name.rsplit('_', 1)[0]
        cen = json.loads(Path(c).read_text())
        tape = json.loads((ROOT / cen['tape']).read_text())
        k = cells[arm]
        k['n']['tapes'] += 1
        k['n']['complete'] += int(bool(cen['complete']))
        for r in cen['closings']:
            k['depth'][r['depth']] += 1
            k['nominal'][r['nominal_depth']] += 1
        nom2 = [r for r in cen['closings'] if r['nominal_depth'] >= 2]
        d2 = [r for r in cen['closings'] if r['depth'] >= 2]
        rows = json.loads((STUDY / 'rows' / (name + '.json')).read_text())['rows']
        rowsf = json.loads((STUDY / 'rows_frozen' / (name + '.json')).read_text())['rows']
        assert sorted(r['birth'] for r in rows) == sorted(r['birth'] for r in nom2), name
        assert sorted(r['birth'] for r in rowsf) == sorted(r['birth'] for r in nom2), name
        for r in rows:
            k['first'][r['first_failing'] or 'all_six'] += 1
        for r in rowsf:
            k['frozen_first'][r['first_failing'] or 'all_six'] += 1
        paid = [r['birth'] for r in rows if r['first_failing'] is None]
        paid_f = [r['birth'] for r in rowsf if r['first_failing'] is None]
        last = cen['windows'][-1]
        detail.append({'tape': name, 'complete': cen['complete'], 'births_read': last['births'], 'tape_births': len(tape['accepted']),
                       'names_read': last['names'], 'credited': len(cen['closings']), 'old_writes': len(cen['old_writes']),
                       'reader_depth_two': [r['birth'] for r in d2], 'nominal_two': len(nom2), 'paid_v2': paid, 'paid_frozen': paid_f,
                       'rows_with_pairings': sum(1 for r in rows if r['pairings'] > 0)})
        k['n']['with_reader_depth_two'] += int(bool(d2))
        k['n']['with_paid'] += int(bool(paid))
        k['n']['nominal_two'] += len(nom2)
        k['n']['old_writes'] += len(cen['old_writes'])
        k['n']['credited'] += len(cen['closings'])
    out = {}
    for arm, k in sorted(cells.items()):
        out[arm] = {kk: dict(sorted(v.items(), key=lambda x: str(x[0]))) for kk, v in k.items()}
        out[arm]['births_read'] = [min(d['births_read'] for d in detail if d['tape'].startswith(arm + '_')),
                                   max(d['births_read'] for d in detail if d['tape'].startswith(arm + '_'))]
        out[arm]['names_read'] = [min(d['names_read'] for d in detail if d['tape'].startswith(arm + '_')),
                                  max(d['names_read'] for d in detail if d['tape'].startswith(arm + '_'))]
        out[arm]['cut'] = [(d['tape'], d['births_read'], d['tape_births'], d['names_read']) for d in detail
                           if d['tape'].startswith(arm + '_') and not d['complete']]
    # compare with cells.json
    cj = json.loads((STUDY / 'cells.json').read_text())
    cmp = {}
    for arm, v in cj.items():
        m = out[arm]
        cmp[arm] = {
            'tapes': v['tapes'] == m['n']['tapes'], 'complete': v['complete'] == m['n']['complete'],
            'credits_by_depth': {str(a): b for a, b in v['credits_by_depth'].items()} == {str(a): b for a, b in m['depth'].items()},
            'nominal_two': v['nominal_two'] == m['n']['nominal_two'],
            'first_failing': v['first_failing'] == m['first'], 'frozen_first_failing': v['frozen_first_failing'] == m['frozen_first'],
            'tapes_with_paid': v['tapes_with_paid'] == m['n'].get('with_paid', 0), 'paid_empty': v['paid'] == [],
            'births_range': v['births_range'] == m['births_read'], 'names_range': v['names_range'] == m['names_read']}
    # stalls: the 9/10 seed rule
    surv = json.loads((ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/histories/survivors.json').read_text())
    old = {r['seed']: r['stalled_after_births'] for r in surv['checked_seeds']}
    new = {}
    for f in sorted(glob.glob(str(STUDY / 'histories/A_c0.9_s*_b1600.json.gz'))):
        h = json.loads(gzip.decompress(Path(f).read_bytes()))
        new[h['seed']] = h['stalled_after_births']
    grow_old = [s for s in sorted(old) if old[s] is None][:8]
    grow_new = [s for s in sorted(new) if s >= 17 and new[s] is None][:8]
    stalls = {'one_history_seeds_checked': old, 'first_eight_growing_0_16': grow_old, 'seeds_17_on': new,
              'next_eight_growing_from_17': grow_new,
              'stalled_17_to_last_used': [s for s in sorted(new) if s <= max(grow_new) and new[s] is not None],
              'used_9_10': sorted(int(Path(c).stem.split('_s')[1]) for c in glob.glob(str(STUDY / 'census/A_c0.9_s*.json')))}
    res = {'cells': out, 'compare_with_cells_json': cmp, 'detail': detail, 'stalls': stalls}
    (HERE / 'r1_cells.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps({'cells': out, 'compare': cmp, 'stalls': stalls}, indent=1, default=str))
    for d in detail:
        if d['reader_depth_two'] or d['paid_v2'] or d['paid_frozen'] or not d['complete']:
            print(d)


if __name__ == '__main__':
    main()
