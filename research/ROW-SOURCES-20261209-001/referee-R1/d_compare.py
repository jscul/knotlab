"""Referee R1, Part 2: compare own depth recursion (d_all.json) with the study's out/depth/*.json, and tally the readings.
Run from the repository root:
  .venv/bin/python -B research/ROW-SOURCES-20261209-001/referee-R1/d_compare.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HERE, STUDY   # noqa: E402


def main():
    mine = json.loads((HERE / 'd_all.json').read_text())
    p1 = {}
    for f in sorted((HERE / 'p1').glob('*.json')):
        d = json.loads(f.read_text())
        for r in d['rows']:
            p1[(d['stage'], tuple(r['set']))] = r
    theirs = {}
    for f in sorted((STUDY / 'out/depth').glob('*.json')):
        d = json.loads(f.read_text())
        for r in d['results']:
            theirs[(f.stem, tuple(r['set']))] = r
    assert len(mine) == len(theirs) == 389
    C = Counter(); diffs = []
    tab = defaultdict(Counter)
    bywrite = defaultdict(lambda: defaultdict(list))
    bounds = Counter()
    for r in mine:
        key = (r['stage'], tuple(r['set']))
        t = theirs[key]; pr = p1[key]
        grp = 'passing' if pr['passes'] else 'not passing'
        held = 'held' if pr['held'] else 'unheld'
        wkey = (r['stage'], tuple(r['write']))
        for v in ('0', '1'):
            x = r['by_value'][v]; y = t['by_value'][v]
            C['row-values'] += 1
            same = (x['study_reading']['depth'], x['study_reading']['status']) == (y['depth'], y['status'])
            C['study reading reproduced'] += same
            if not same:
                diffs.append((key, v, x['study_reading'], y['depth'], y['status']))
            if x['rounds_t'] != y.get('dist_t') or x['graph_steps_t'] != y.get('graph_dist_t'):
                diffs.append((key, v, 'dist'))
            if str(t['third']) in y['facts'] and y['facts'][str(t['third'])].get('fall') != x['fall_t']:
                diffs.append((key, v, 'fall_t', x['fall_t'], y['facts'][str(t['third'])].get('fall')))
            sd = x['study_reading']['depth']; rd = x['study_reading_reversed_walk']['depth']
            C['reversed walk gives the same depth'] += sd == rd
            C[grp + ': reversed walk gives the same depth'] += sd == rd
            C['reversed walk gives the same status'] += x['study_reading']['status'] == x['study_reading_reversed_walk']['status']
            C['t has no finite R_any (only loops)'] += x['R_any'] is None
            C['t cyclic-open (R_wf)'] += x['t_cyclic_open']
            C['study open, t without admissible carrier'] += (x['study_reading']['status'] == 'open' and not x['t_has_admissible_carrier'])
            C['stack-cut opens used (row-values with any)'] += x['study_reading']['stack_cut_opens'] > 0
            C['row-values with any cyclic-open fact reached'] += x['cyclic_open_facts'] > 0
            C['open facts reached'] += x['open_facts']
            C['open facts reached carried by a knot later'] += x['open_facts_with_a_later_carrier']
            C['cyclic-open facts reached'] += x['cyclic_open_facts']
            j_study = x['study_reading']['status'] == 'joined'; j_free = x['R_joined'] is not None
            C['joined (study) == closed derivation exists (R_joined)'] += j_study == j_free
            if j_study and j_free:
                C['joined: study depth == R_joined'] += sd == x['R_joined']
            if j_study:
                C['joined (study) row-values'] += 1
                C['joined (study): R_any smaller than study depth'] += (x['R_any'] is not None and x['R_any'] < sd)
            tab[grp]['study ' + str(sd)] += 1
            tab[grp]['R_wf ' + str(x['R_wf'])] += 1
            tab[grp]['R_any ' + str(x['R_any'])] += 1
            C[grp + ': R_wf < study'] += x['R_wf'] < sd
            C[grp + ': R_wf > study'] += x['R_wf'] > sd
            C[grp + ': R_wf == study'] += x['R_wf'] == sd
            bywrite[grp][wkey].append((sd, x['R_wf'], x['R_any'], x['study_reading']['status'], x['R_joined']))
            # the advisor's step bounds (f): rounds of one-knot propagation to t
            rt = x['rounds_t']
            if v == '1':
                lim = 4 if held == 'unheld' else 3
            else:
                lim = 2 if held == 'unheld' else None
            bounds[f'{held} v={v}: t reached by rounds'] += rt is not None
            bounds[f'{held} v={v}: rows'] += 1
            if lim is not None and rt is not None:
                bounds[f'{held} v={v}: bound {lim} holds where reached'] += rt >= lim
            bounds[f'{held} v={v}: graph steps ' + str(x['graph_steps_t'])] += 1
    # rows: rho >= 2 for some value; by writes
    rows = Counter()
    for r in mine:
        key = (r['stage'], tuple(r['set'])); grp = 'passing' if p1[key]['passes'] else 'not passing'
        xs = r['by_value'].values()
        rows[grp + ': rows'] += 1
        rows[grp + ': study rho>=2 some value'] += any(x['study_reading']['depth'] >= 2 for x in xs)
        rows[grp + ': R_wf rho>=2 some value'] += any(x['R_wf'] >= 2 for x in xs)
        rows[grp + ': R_any rho>=2 some value'] += any((x['R_any'] or 0) >= 2 for x in xs)
        rows[grp + ': closed derivation (R_joined) both values'] += all(x['R_joined'] is not None for x in xs)
        rows[grp + ': closed derivation (R_joined) one value'] += sum(x['R_joined'] is not None for x in xs) == 1
        rows[grp + ': study joined both'] += all(x['study_reading']['status'] == 'joined' for x in xs)
        rows[grp + ': study joined one'] += sum(x['study_reading']['status'] == 'joined' for x in xs) == 1
    W = {}
    for grp in ('passing',):
        ws = bywrite[grp]
        W['writes'] = len(ws)
        W['largest study depth by write'] = Counter(max(o[0] for o in v) for v in ws.values())
        W['largest R_wf by write'] = Counter(max(o[1] for o in v) for v in ws.values())
        W['largest R_any by write (None = only loops)'] = Counter(str(max((o[2] for o in v if o[2] is not None), default=None)) for v in ws.values())
        W['writes with largest study depth >= 4'] = sum(max(o[0] for o in v) >= 4 for v in ws.values())
        W['writes with largest R_wf >= 4'] = sum(max(o[1] for o in v) >= 4 for v in ws.values())
        W['writes with largest study depth >= 6'] = sum(max(o[0] for o in v) >= 6 for v in ws.values())
        W['writes with largest R_wf >= 6'] = sum(max(o[1] for o in v) >= 6 for v in ws.values())
    W = {k: (dict(sorted(v.items())) if isinstance(v, Counter) else v) for k, v in W.items()}
    res = {'tallies': dict(sorted(C.items())), 'rows': dict(sorted(rows.items())), 'passing writes': W,
           'depth tables': {g: dict(sorted(c.items())) for g, c in tab.items()},
           'advisor step bounds': dict(sorted(bounds.items())),
           'n_differences': len(diffs), 'differences': diffs[:40]}
    (HERE / 'd_compare.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps(res, indent=1, default=str))


if __name__ == '__main__':
    main()
