"""Tables for the family-shape confirmation from runs/main. Writes analysis.json beside this file.
Run from the repository root:  .venv/bin/python -B research/FAMILY-SHAPE-20261210-001/analyze_fs.py"""
from math import log2
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from longrun import load_results  # noqa: E402

FAMILY = {21: (220.0, 221.0), 27: (353.8, 370.3), 30: (442.4, 455.7)}   # records' seeds; referee's runs at 27 (~369) and 30 (455.7)


def main():
    R = {c: r['result'] for c, r in load_results(str(HERE / 'runs' / 'main')).items() if r['status'] == 'ok'}
    res = {'draws': {}, 'three_part_counts': {}}
    for n in (21, 27):
        rows = {c: v for c, v in R.items() if c.startswith(f'draw:{n}:')}
        res['draws'][n] = {c: {'start': v['start'], 'exactly_three_part': v['exactly_three_part'], 'members': v['members'],
                               'missing': v['missing'], 'splits_per_member': sorted(set(v['splits_per_member'])),
                               'split_switches': v['split_switches'], 'part_sizes': sorted({tuple(p) for p in v['part_sizes']})}
                           for c, v in sorted(rows.items())}
        tot = sum(v['members'] for v in rows.values())
        res['draws'][n]['pooled_share'] = sum(v['exactly_three_part'] for v in rows.values()) / tot if tot else None
    for n in (21, 27, 30):
        rows = {c: v for c, v in R.items() if c.startswith(f'tri:{n}:')}
        if not rows:
            continue
        vals = {c.split(':')[2]: v['log2_three_part_upper'] for c, v in rows.items()}
        top = max(vals.values())
        res['three_part_counts'][n] = {'by_type': vals, 'log2_sum': top + log2(sum(2 ** (x - top) for x in vals.values())),
                                       'largest_type': max(vals, key=vals.get), 'family_range': FAMILY.get(n)}
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1, sort_keys=True, default=list) + '\n')
    for n, d in res['draws'].items():
        print(n, 'pooled', round(d['pooled_share'], 3) if d['pooled_share'] is not None else None)
        for c, v in d.items():
            if c != 'pooled_share':
                print('  ', c, v['start'], v['exactly_three_part'], '/', v['members'], 'switches', v['split_switches'], 'splits', v['splits_per_member'], v['part_sizes'])
    for n, d in res['three_part_counts'].items():
        print(n, {k: round(x, 1) for k, x in d['by_type'].items()}, 'sum', round(d['log2_sum'], 1), 'family', d['family_range'])


if __name__ == '__main__':
    main()
