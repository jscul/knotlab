"""Referee R1: tally the referee's own event tests over all its census and control outputs.
Run from the repository root:
  .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/rsummary.py
"""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def main():
    out = {}
    for name, files in (('census law A', ['census_A_g1.json', 'census_A_g2.json', 'census_A_g3.json']),
                        ('census walk', ['census_walk_nb.json']), ('matched law A', ['matched_A2.json'])):
        ev = []
        hist = 0
        for f in files:
            p = HERE / 'out' / f
            if not p.exists():
                continue
            for r in json.loads(p.read_text()):
                hist += 1
                for e in r['events']:
                    if e['family'] != 'four classes':
                        continue
                    ev.append((r['seed'], e))
        t = {'histories': hist, 'events': len(ev),
             'span': sum(e['span'] for _, e in ev),
             'A': sum(bool(e['testA']) for _, e in ev),
             'B (single pair, uncapped)': sum(e['B_first_pass_index'] is not None for _, e in ev),
             'B first pass index': [e['B_first_pass_index'] for _, e in ev if e['B_first_pass_index'] is not None],
             'B pairs available max': max((e['B_available'] for _, e in ev), default=0),
             'events with more than 400 pairs': [[sd, e['P1'], e['P2'], e['B_available']] for sd, e in ev if e['B_available'] > 400],
             'B union (all tie pins, ties, constants)': sum(e['B_union'] for _, e in ev),
             'B union without constants': sum(e['B_union_without_consts'] for _, e in ev),
             'B union but not B': [[sd, e['P1'], e['P2']] for sd, e in ev if e['B_union'] and e['B_first_pass_index'] is None],
             'C two-step (one pin kept and a tie of both)': sum(bool(e.get('C_two_step_count')) for _, e in ev),
             'neither A nor B': sum(not e['testA'] and e['B_first_pass_index'] is None for _, e in ev),
             'neither A, B, B union nor C': sum(not e['testA'] and e['B_first_pass_index'] is None and not e['B_union']
                                                and not e.get('C_two_step_count') for _, e in ev)}
        out[name] = t
        print(name, json.dumps(t))
    (HERE / 'out' / 'summary.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
