"""Referee R1: compare my trajectories (out/traj_*.json) with the study's (../out/kinds_*.json), field by field.

  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/compare_traj.py
"""
from collections import Counter
from pathlib import Path
import json

R = Path(__file__).resolve().parent / 'out'
O = Path(__file__).resolve().parents[1] / 'out'

FIELDS = ('birth', 'allowed', 'implied_knot', 'conditions', 'lost', 'knot', 'knot_in_set', 'fresh_birth')


def main():
    res = {}
    for law, files in (('A', ['traj_A1.json', 'traj_A2.json']), ('walk', ['traj_walk.json'])):
        mine = {r['seed']: r for f in files if (R / f).exists() for r in json.loads((R / f).read_text())}
        theirs = {r['seed']: r for f in sorted(O.glob(f'kinds_{law}_*.json')) for r in json.loads(f.read_text())}
        c = Counter(); diffs = []
        for sd, m in mine.items():
            t = theirs[sd]
            c['histories'] += 1
            c['stage_ok'] += m['stage_ok']
            tm = {tuple(s['set']): s for s in t['sets']}
            for s in m['sets']:
                S = tuple(s['set'])
                ts = tm[S]
                c['sets'] += 1
                if s['initial_allowed'] != 32:
                    c['not_free_at_start'] += 1
                a, b = s['trajectory'], ts['trajectory']
                same = len(a) == len(b) and all(all(x[f] == y[f] for f in FIELDS) for x, y in zip(a, b))
                if same:
                    c['trajectory_equal'] += 1
                else:
                    diffs.append({'seed': sd, 'set': S, 'mine': a, 'theirs': b})
                ub = len(a) == len(b) and all(x['union_before'] == y['union_before'] for x, y in zip(a, b))
                c['union_before_equal'] += ub
                c['writes'] += len([x for x in a if x['birth'] <= m['b150']])
                c['writes_all'] += len(a)
                c['deletions_equal'] += s['deletions_at_150'] == ts['deletions_at_150']
                c['counts_at_reads_equal_theirs'] += s['count_at_reads'] == ts['direct_here']
                st = {k: v for k, v in s['stored_direct'].items() if v is not None}
                c['stored_compared'] += bool(st)
                c['counts_equal_stored'] += all(s['count_at_reads'][k] == v for k, v in st.items())
                c['allowed_150_fresh_is_24'] += s['allowed_at_150_fresh'] == 24
                for x in a:
                    if x['birth'] <= m['b150'] and not x['implied_knot']:
                        c['constrained_before_150'] += 1
                    if x['allowed'] == 30 and x['conditions'] != 4:
                        c['30_not_k4'] += 1
                    if x['allowed'] == 28 and x['conditions'] != 3:
                        c['28_not_k3'] += 1
                    if x['allowed'] == 26 and x['conditions'] is not None:
                        c['26_affine'] += 1
                    if x['knot_in_set'] == 3:
                        c['knot_holds_three'] += 1
                # later changes all constrain a part (maximality)
                for x in a:
                    if x['birth'] > m['b150'] and x['implied_knot']:
                        c['implied_after_150'] += 1
        res[law] = {'counts': dict(c), 'first_diffs': diffs[:5]}
    (R / 'compare_traj.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps({k: v['counts'] for k, v in res.items()}, indent=1))
    for k, v in res.items():
        if v['first_diffs']:
            print(k, json.dumps(v['first_diffs'][0])[:3000])


if __name__ == '__main__':
    main()
