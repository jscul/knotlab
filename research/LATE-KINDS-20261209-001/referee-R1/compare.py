"""Referee R1: compare ref_reader outputs with the study's out/read_big_A_<seed>.json (held family).
Usage: .venv/bin/python -B compare.py REF.json [REF.json ...]
"""
import json
import sys

D = 'research/LATE-KINDS-20261209-001'


def main():
    for p in sys.argv[1:]:
        ref = json.load(open(p))
        st = json.load(open(f"{D}/out/read_big_{ref['arm']}_{ref['seed']}.json"))
        for N, rr in ref['reads'].items():
            sd = st['reads'][str(N)]
            mine = {(tuple(x['set']), x['class'], tuple(x['pair'])) for x in rr['kinds']}
            theirs = {(tuple(x['set']), x['class'], tuple(x['pair'])) for x in sd['kinds'] if x['family'] == 'held'}
            if rr['pins']:
                pins = {tuple(p) for p in rr['pins']}
                theirs = {t for t in theirs if tuple(sorted(t[2])) in pins}
            assert rr['knots'] == sd['knots'], (rr['knots'], sd['knots'])
            print(ref['seed'], N, 'knots', rr['knots'], 'pins read', rr['pins_read'], 'mine', len(mine), 'theirs',
                  len(theirs), 'both', len(mine & theirs), 'only mine', sorted(mine - theirs)[:5],
                  'only theirs', sorted(theirs - mine)[:5], 'not-allowed relations', rr['not_allowed'])


if __name__ == '__main__':
    main()
