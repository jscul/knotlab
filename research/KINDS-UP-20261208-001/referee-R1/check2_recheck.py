"""Item 2: recheck implied knots of varied kinds on their stages with the referee's own code, and the three controls.

(a) A hand-picked panel of rows (choice with 1, 2 and 4 pairs; 'other' with 3, 4, 5 and 6 pairs; the check), each read
    directly: allowed words on S, every (n-1)-name projection enumerated on the stage, kind, groups, least check,
    upper-born count, D1 and D2 (the bare lower read on S).
(b) A broad sample: every row with three or more pairs, five two-pair rows and ten further rows per stage (seed 20261208),
    rechecked for missed words, pairs, kind, groups, check weight, upper-born count, D1 and D2.
(c) Controls: the founder fixture, the J lower's eight-name set, {0, 2, 3, 5} on the bare 94-original lower.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check2_recheck.py
"""
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R   # noqa: E402

ROWS = json.loads((HERE.parent / 'implied_knots.json').read_text())


def pick_panel():
    want = [('choice', 1, 'lower'), ('choice', 1, 'upper'), ('choice', 1, 'mixed'), ('choice', 2, 'lower'), ('choice', 2, 'upper'),
            ('choice', 2, 'mixed'), ('choice', 4, None), ('other', 3, 'lower'), ('other', 3, 'mixed'), ('other', 4, 'lower'),
            ('other', 4, 'mixed'), ('other', 5, None), ('other', 6, None), ('check', 4, None)]
    rng = random.Random(7)
    panel = []
    for kind, pairs, d1 in want:
        cand = [r for r in ROWS if r['kind'] == kind and r['pairs'] == pairs and (d1 is None or r['d1'] == d1)]
        if cand:
            panel.append(rng.choice(cand))
    # one D2-lower row with two pairs, if any
    cand = [r for r in ROWS if r['d2'] == 'lower' and r['pairs'] >= 2]
    if cand:
        panel.append(rng.choice(cand))
    return panel


def pick_broad():
    rng = random.Random(20261208)
    by_stage = defaultdict(list)
    for r in ROWS:
        by_stage[r['stage']].append(r)
    out = [r for r in ROWS if r['pairs'] >= 3]
    for st, rs in sorted(by_stage.items()):
        two = [r for r in rs if r['pairs'] == 2]
        out += rng.sample(two, min(5, len(two)))
        rest = [r for r in rs if r['pairs'] == 1]
        out += rng.sample(rest, min(10, len(rest)))
    seen, uniq = set(), []
    for r in out:
        k = (r['stage'], tuple(r['set']))
        if k not in seen:
            seen.add(k); uniq.append(r)
    return uniq


def recheck(rows, direct_projections=False):
    specs = {name: (arm, spec) for arm, name, spec in R.stage_specs()}
    by_stage = defaultdict(list)
    for r in rows:
        by_stage[r['stage']].append(r)
    results = []
    for st, rs in by_stage.items():
        arm, spec = specs[st]
        V, base, stage, _ = R.load_spec(spec)
        B, L = R.Board(stage), R.Board(base)
        for r in rs:
            S = r['set']
            mine = R.read_set(B, S)
            res = {'stage': st, 'set': S, 'authors': {k: r[k] for k in ('size', 'pairs', 'kind', 'groups', 'check_weight', 'upper_born', 'd1', 'd2')}}
            if mine is None:
                res['mine'] = None
                res['agree'] = False
                results.append(res)
                continue
            up = sum(v >= V for v in S)
            d1 = 'lower' if up == 0 else ('upper' if up == len(S) else 'mixed')
            lower_miss = L.missing(S) if up == 0 else None
            d2 = 'lower' if (up == 0 and lower_miss == mine['missing']) else 'upper'
            m = {'size': mine['size'], 'pairs': mine['pairs'], 'kind': mine['kind'], 'groups': mine['groups'],
                 'check_weight': mine['check_weight'], 'upper_born': up, 'd1': d1, 'd2': d2}
            res['mine'] = m
            res['missing_same'] = mine['missing'] == sorted(r['missing'])
            res['agree'] = res['missing_same'] and all(m[k] == res['authors'][k] for k in m)
            res['bare_lower_missing'] = lower_miss
            if direct_projections:
                res['proper_projections_full'] = all(len(B.allowed([x for x in S if x != y])) == 2 ** (len(S) - 1) for y in S)
                res['missing'] = mine['missing']
            results.append(res)
        B.close(); L.close()
    return results


def controls():
    out = {}
    # founder fixture: N(a,c,x); d on (a,x); b on (c,x); existing d on (b,x). a,b,c,d,x = 0,1,2,3,4
    a, b, c, d, x = range(5)
    knots = [(a, c, x), (a, d, x), (b, c, x), (b, d, x)]
    B = R.Board(knots)
    r = R.read_set(B, [a, b, c, d]); B.close()
    B = R.Board(knots[:3])
    r3 = R.Board(knots[:3]).missing([a, b, c, d])
    B.close()
    out['founder_fixture'] = {'knots(a=0,b=1,c=2,d=3,x=4)': knots, 'read': r, 'missing_before_last_knot': r3,
                              'expected': 'two pairs; 0110/1001 before, 0101/1010 added by (b,d,x); choice over groups {a,b},{c,d}'}
    # J lower: 59 retained writes, set (0,2,6,12,13,15,20,22)
    j = json.loads((R.ROOT / 'artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json').read_text())
    knots = [tuple(k) for k in j['attempts'][0]['record']['knots list']]
    S = [0, 2, 6, 12, 13, 15, 20, 22]
    B = R.Board(knots)
    r = R.read_set(B, S)
    seven = all(len(B.allowed([v for v in S if v != y])) == 128 for y in S)
    B.close()
    B = R.Board(knots[:54]); r54 = B.missing(S); B.close()
    B = R.Board(knots[:55]); r55 = B.missing(S); B.close()
    out['J_lower'] = {'knots': len(knots), 'set': S, 'read_at_59': r, 'seven_name_projections_full': seven,
                      'missing_at_54': r54, 'missing_at_55': r55,
                      'expected': '4 pairs, choice, groups {0,2,20,22},{12,13},{6,15}'}
    # {0,2,3,5} on the bare 94-original lower (every 94 tape stores the same base)
    V, base, _, _ = R.load_tape('research/MISSING-CELLS-20261208-001/tapes/l94_closed_s9.json', 0)
    B = R.Board(base)
    out['bare_94_lower_0235'] = {'read': R.read_set(B, [0, 2, 3, 5]), 'expected': 'two pairs (advisor 0.93)'}
    B.close()
    return out


def main():
    t0 = time.time()
    panel = pick_panel()
    pr = recheck(panel, direct_projections=True)
    broad = pick_broad()
    br = recheck(broad)
    ctl = controls()
    summary = {
        'panel_rows': len(pr), 'panel_agree': sum(r['agree'] for r in pr),
        'panel_proper_projections_full': sum(bool(r.get('proper_projections_full')) for r in pr),
        'broad_rows': len(br), 'broad_agree': sum(r['agree'] for r in br),
        'broad_by_kind_pairs': Counter(f"{r['authors']['kind']}|{r['authors']['pairs']}" for r in br),
        'disagreements': [r for r in pr + br if not r['agree']],
        'seconds': round(time.time() - t0, 1)}
    (HERE / 'check2_recheck.json').write_text(json.dumps({'summary': summary, 'panel': pr, 'controls': ctl,
                                                          'broad': br}, indent=1, default=str) + '\n')
    print(json.dumps(summary, indent=1, default=str))
    for r in pr:
        a, m = r['authors'], r['mine']
        print(r['stage'], r['set'], a['kind'], a['pairs'], a['groups'], a['check_weight'], a['d1'], a['d2'], '| mine', m and (m['kind'], m['pairs'], m['groups'], m['check_weight'], m['d1'], m['d2']), 'proj full', r.get('proper_projections_full'), 'agree', r['agree'])
    print(json.dumps(ctl, indent=1, default=str))


if __name__ == '__main__':
    main()
