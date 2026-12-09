"""Referee R1: compare the referee's census outputs with the study's stored census and control outputs (read as data).

Run from the repository root:
  .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/compare.py
"""
from pathlib import Path
import glob
import json

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'


def study(kind):
    rows = {}
    pats = {'census': 'census_*.json', 'matched': 'control_matched_*_A.json'}
    if kind == 'census':
        pats['census'] = 'census_*_*.json'
    for f in sorted(glob.glob(str(OUT / pats[kind]))):
        for r in json.loads(Path(f).read_text()):
            rows[r['seed']] = r
    return rows


def main():
    for mine_f, kind in (('census_A_g1.json', 'census'), ('census_A_g2.json', 'census'), ('census_A_g3.json', 'census'),
                         ('census_walk_nb.json', 'census'), ('matched_A2.json', 'matched')):
        p = HERE / 'out' / mine_f
        if not p.exists():
            print(mine_f, 'missing'); continue
        st = study(kind)
        for r in json.loads(p.read_text()):
            s = st[r['seed']]
            mine4 = {tuple(x['S']) for x in r['sets'] if any(v[3] == 'four classes' for v in x['via'])}
            mine2 = {tuple(x['S']) for x in r['sets'] if all(v[3] != 'four classes' for v in x['via'])}
            theirs = {tuple(x['set']) for x in s['sets']}
            # events: the study's groups of sets against the referee's (four-class events, sets deduplicated)
            t_ev = sorted(sorted(map(tuple, e['sets'])) for e in s['events'])
            seen = set(); m_ev = []
            for e in r['events']:
                if e['family'] != 'four classes':
                    continue
                g = [tuple(x) for x in e['sets'] if tuple(x) not in seen]
                seen |= set(g)
                if g:
                    m_ev.append(sorted(g))
            m_ev = sorted(m_ev)
            tB = sum(1 for e in s['events'] if e['testB_pair']); mB = sum(1 for e in r['events'] if e['family'] == 'four classes' and e.get('B_first_pass_index') is not None)
            print(r['law'], r['seed'], 'pin pairs mine/theirs', r['tally']['pin pairs'], s['tally']['pin pairs'],
                  '| class quads', r['tally'].get('class quads'), s['tally'].get('forced four-class parities'),
                  '| sets mine/theirs', len(mine4), len(theirs), 'same', mine4 == theirs,
                  '| events', len(m_ev), len(t_ev), 'same grouping', m_ev == t_ev,
                  '| test B passes', mB, tB, '| width-2 sets', len(mine2), sorted(mine2))


if __name__ == '__main__':
    main()
