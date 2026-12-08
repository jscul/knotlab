"""Read the missing cells: the pairing ladder on every finished census, the recheck of every pairing passing all six
tests, and the counts per cell. Runs the frozen ladder (pairings.py, into rows_frozen/) and the rerun that checks the
full panel over every word first (ladder_v2.py, into rows/; the table reported), then the separate-code recheck
(recheck.py) on rows/. Run from the repository root:
  .venv/bin/python -B research/MISSING-CELLS-20261208-001/read_cells.py [--ladder]
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
U = ROOT / 'research/UNPAID-READINGS-20261208-001'


def cell(name):
    lower, arm, seed = name.split('_')
    return f'{lower}_{arm}', int(seed[1:])


def main():
    p = ArgumentParser()
    p.add_argument('--ladder', action='store_true', help='run the ladders on censuses not yet laddered')
    a = p.parse_args()
    if a.ladder:
        for c in sorted(glob.glob(str(HERE / 'census/*.json'))):
            name = Path(c).name
            for script, out in (('pairings.py', 'rows_frozen'), ('ladder_v2.py', 'rows')):
                o = HERE / out / name
                if o.exists() and o.stat().st_mtime > Path(c).stat().st_mtime:
                    continue
                subprocess.run(['prlimit', '--as=4294967296', '--', sys.executable, '-B', str(U / script), c, str(o)],
                               check=True, stdout=subprocess.DEVNULL)
        sys.path.insert(0, str(U))
        import recheck
        recheck.HERE = HERE
        recheck.main()
    cells = defaultdict(lambda: {'tapes': 0, 'complete': 0, 'births': [], 'names': [], 'credits_by_depth': Counter(),
                                 'nominal_two': 0, 'first_failing': Counter(), 'frozen_first_failing': Counter(),
                                 'paid': [], 'tapes_with_paid': 0, 'tapes_with_parents_rung': 0})
    for c in sorted(glob.glob(str(HERE / 'census/*.json'))):
        name = Path(c).stem
        key, seed = cell(name)
        cen = json.loads(Path(c).read_text())
        rec = cells[key]
        rec['tapes'] += 1
        rec['complete'] += bool(cen.get('complete'))
        rec['births'].append(cen['births'])
        rec['names'].append(cen['windows'][-1]['names'] if cen['windows'] else None)
        for r in cen['closings']:
            rec['credits_by_depth'][r['depth']] += 1
        rows = HERE / 'rows' / (name + '.json')
        if rows.exists():
            rr = json.loads(rows.read_text())['rows']
            rec['nominal_two'] += len(rr)
            paid_here, parents_here = False, False
            for r in rr:
                rec['first_failing'][r['first_failing'] or 'all_six'] += 1
                if r['first_failing'] is None:
                    rec['paid'].append({'tape': name, 'birth': r['birth'], 'n': r['n'], 'write': r['write'],
                                        'reader_depth': r['reader_depth'], 'best': r['best']})
                    paid_here = True
                if r['first_failing'] in (None, 'four_three'):
                    parents_here = True
            rec['tapes_with_paid'] += paid_here
            rec['tapes_with_parents_rung'] += parents_here
        fz = HERE / 'rows_frozen' / (name + '.json')
        if fz.exists():
            for r in json.loads(fz.read_text())['rows']:
                rec['frozen_first_failing'][r['first_failing'] or 'all_six'] += 1
    rc = json.loads((HERE / 'recheck.json').read_text()) if (HERE / 'recheck.json').exists() else []
    out = {}
    for k, v in sorted(cells.items()):
        for pd in v['paid']:
            m = [x for x in rc if x['file'] == pd['tape'] + '.json' and x['birth'] == pd['birth']]
            pd['recheck'] = m[0]['passes'] if m else None
        v['credits_by_depth'] = dict(sorted(v['credits_by_depth'].items()))
        v['first_failing'] = dict(v['first_failing'])
        v['frozen_first_failing'] = dict(v['frozen_first_failing'])
        v['births_range'] = [min(v['births']), max(v['births'])] if v['births'] else None
        v['names_range'] = [min(x for x in v['names'] if x), max(x for x in v['names'] if x)] if v['names'] else None
        del v['births'], v['names']
        out[k] = v
    (HERE / 'cells.json').write_text(json.dumps(out, indent=1) + '\n')
    for k, v in out.items():
        print(k, {kk: vv for kk, vv in v.items() if kk != 'paid'}, 'paid:', [(pd['tape'], pd['birth'], pd['recheck']) for pd in v['paid']])


if __name__ == '__main__':
    main()
