"""Referee R1, own code: recount the race census of PATTERN-RATE-20261208-001 on the stored histories it names.

Imports nothing from the study. For every name y >= 4 the races of its attempt are read off the accepted knots by a
forward scan: the first knot after the race's start that meets the enrolled set D ends the race. Also reports:
  - the size_1 control (open launches at name W against PROTECTED-SETS' size_1 at W = 250, 500),
  - a window test of the launch decline (resolution by birth index lam * j0, births with lam * j0 inside the history),
  - the success share by the delay of resolution (ln of end index over birth index),
  - old writes per name at names 250 and 500,
  - the largest number of attempts a name is enrolled in (pattern (y,z,u),(y,z,v),(y,u,v)),
  - which knot completed a fourth race with an old write inside.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/PATTERN-RATE-20261208-001/referee-R1/r_census.py
"""
from collections import Counter, defaultdict
from math import log
from pathlib import Path
import gzip
import json

ROOT = Path(__file__).resolve().parents[3]
SL = ROOT / 'research/SELF-LAYER-LAW-20261208-001/histories'
OL = ROOT / 'research/ONE-LAW-CHANCE-20261208-001/histories'
PR = ROOT / 'research/PATTERN-RATE-20261208-001/histories'
ARMS = {
    'walk_c0.5': [SL / f'W0.5_c0.5_s{s}_b900.json.gz' for s in range(16)],
    'walk_c0.9': [SL / f'W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10, 11, 14, 16, 17, 21, 24, 31, 33)],
    'lawA_c0.5': [OL / f'A_c0.5_s{s}_b1200.json.gz' for s in range(16)],
    'L1_c0.5': sorted(PR.glob('L1_c0.5_s*_b900.json.gz')),
    'L2_c0.5': sorted(PR.glob('L2_c0.5_s*_b900.json.gz')),
}
COUNTS = {'walk_c0.5': 'walk_c0.5_s0.5.json', 'walk_c0.9': 'walk_c0.9_s0.5.json', 'lawA_c0.5': 'lawA_c0.5.json'}


def load(path):
    h = json.loads(gzip.decompress(path.read_bytes()))
    if h['stalled_after_births'] is not None:
        return None
    ks = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    return ks


def births(ks):
    """Birth index of every name; check names are numbered in birth order and each knot has at most one new name."""
    born = {}
    for j, k in enumerate(ks):
        new = [v for v in k if v not in born]
        if j > 0:
            assert len(new) <= 1, (j, k)
        for v in new:
            born[v] = j
    order = sorted(born, key=lambda v: (born[v], v))
    assert order == list(range(len(order))), 'names not in birth order'
    return born


def first_meeting(ks, D, start):
    for j in range(start + 1, len(ks)):
        if D.intersection(ks[j]):
            return j
    return None


def kind(ks, born, j):
    """('fresh', pair, new) or ('old', knot, None)."""
    k = ks[j]
    new = [v for v in k if born[v] == j]
    if new:
        return 'fresh', frozenset(v for v in k if v != new[0]), new[0]
    return 'old', frozenset(k), None


def attempt(ks, born, y):
    rec = {'y': y, 'born': born[y], 'ends': {}}
    enrolled = {y}
    j = first_meeting(ks, {y}, born[y])
    if j is None:
        rec['launch'] = 'open'
        return rec, enrolled
    rec['ends']['launch'] = j
    t, pair, z = kind(ks, born, j)
    if not (t == 'fresh' and y in pair):
        rec['launch'] = 'fail'
        return rec, enrolled
    rec['launch'] = 'ok'
    enrolled.add(z)
    j2 = first_meeting(ks, {y, z}, j)
    if j2 is None:
        rec['race2'] = 'open'
        return rec, enrolled
    rec['ends']['race2'] = j2
    t, pair, u = kind(ks, born, j2)
    if not (t == 'fresh' and pair == frozenset((y, z))):
        rec['race2'] = 'other'
        return rec, enrolled
    rec['race2'] = 'u'
    enrolled.add(u)
    D = {y, z, u}
    j3 = first_meeting(ks, D, j2)
    if j3 is None:
        rec['race3'] = 'open'
        return rec, enrolled
    rec['ends']['race3'] = j3
    t, pair, v = kind(ks, born, j3)
    if t == 'fresh' and pair == frozenset((y, z)):
        rec['race3'] = 'v_on_yz'
    elif t == 'fresh' and pair <= D:
        rec['race3'] = 'fresh_inside'
    elif t == 'old' and pair <= D:
        rec['race3'] = 'old_inside'
    else:
        rec['race3'] = 'other'
    if rec['race3'] != 'v_on_yz':
        return rec, enrolled
    enrolled.add(v)
    D = {y, z, u, v}
    j4 = first_meeting(ks, D, j3)
    if j4 is None:
        rec['race4'] = 'open'
        return rec, enrolled
    rec['ends']['race4'] = j4
    t, pair, w = kind(ks, born, j4)
    if t == 'old' and pair <= D:
        rec['race4'] = 'old_inside'
        rec['race4_knot'] = ('y,u,v' if pair == frozenset((y, u, v)) else
                             'z,u,v' if pair == frozenset((z, u, v)) else str(sorted(pair)))
    elif t == 'fresh' and pair <= D:
        rec['race4'] = 'fresh_inside'
    else:
        rec['race4'] = 'other'
    return rec, enrolled


def main():
    out = {}
    for arm, paths in ARMS.items():
        tot = defaultdict(Counter)
        thirds = defaultdict(Counter)
        window = {lam: defaultdict(Counter) for lam in (1.5, 2.0, 3.0)}
        delay = defaultdict(Counter)
        knots_used = Counter()
        old_per_name = {250: [], 500: []}
        open_vs_size1 = []
        max_enrolled = 0
        nhist = 0
        for p in paths:
            ks = load(p)
            if ks is None:
                continue
            nhist += 1
            born = births(ks)
            nk = len(ks)
            enrolled_in = Counter()
            recs = []
            for y in range(4, max(born) + 1):
                rec, enr = attempt(ks, born, y)
                recs.append(rec)
                for x in enr:
                    enrolled_in[x] += 1
                for race in ('launch', 'race2', 'race3', 'race4'):
                    if race in rec:
                        tot[race][rec[race]] += 1
                        thirds[(race, min(2, 3 * rec['born'] // nk))][rec[race]] += 1
                if 'race4_knot' in rec:
                    knots_used[rec['race4_knot']] += 1
                # window test on the launch: only births whose window ends inside the history
                j0 = rec['born']
                for lam, tab in window.items():
                    end = lam * j0
                    if end <= nk - 1 and j0 >= 30:
                        jl = rec['ends'].get('launch')
                        res = 'open' if jl is None or jl > end else rec['launch']
                        # thirds of the eligible birth range
                        third = min(2, int(3 * j0 / ((nk - 1) / lam)))
                        tab[third][res] += 1
                if 'launch' in rec['ends'] and j0 >= 30:
                    d = log(rec['ends']['launch'] / j0)
                    delay[min(4, int(d / 0.1))][rec['launch']] += 1
            max_enrolled = max(max_enrolled, max(enrolled_in.values()))
            for W in (250, 500):
                if W in born:
                    cut = born[W]
                    old = sum(1 for j in range(1, cut) if all(born[v] < j for v in ks[j]))
                    old_per_name[W].append(old / W)
                    # open launches at the stage read when W is born: names 4..W-1 with no knot after birth before cut
                    opn = sum(1 for r in recs if r['y'] < W and (r['ends'].get('launch') is None
                                                                  or r['ends']['launch'] >= cut))
                    deg_one = Counter(v for k in ks[:cut] for v in k)
                    single = sum(1 for v, c in deg_one.items() if c == 1)
                    single_low = sum(1 for v, c in deg_one.items() if c == 1 and v < 4)
                    open_vs_size1.append((p.name, W, opn, single, single_low))
        share = lambda c, key: (c[key], sum(v for k, v in c.items() if k != 'open'))
        res = {'histories': nhist,
               'races': {r: dict(c) for r, c in tot.items()},
               'shares': {'launch ok': share(tot['launch'], 'ok'), 'race2 u': share(tot['race2'], 'u'),
                          'race3 v_on_yz': share(tot['race3'], 'v_on_yz'),
                          'race4 old_inside': share(tot['race4'], 'old_inside')},
               'by_third': {f'{r} {t}': share(thirds[(r, t)], key) for r, key in
                            (('launch', 'ok'), ('race2', 'u'), ('race3', 'v_on_yz')) for t in range(3)},
               'window': {str(lam): {t: dict(tab[t]) for t in range(3)} for lam, tab in window.items()},
               'launch_share_by_delay': {f'ln(end/birth) in [{d / 10:.1f},{(d + 1) / 10:.1f})' if d < 4 else '>=0.4':
                                         dict(delay[d]) for d in sorted(delay)},
               'race4_old_knots': dict(knots_used),
               'old_writes_per_name': {W: round(sum(v) / len(v), 3) if v else None for W, v in old_per_name.items()},
               'max_attempts_enrolling_one_name': max_enrolled,
               'open_vs_size1': open_vs_size1}
        if arm in COUNTS:
            cnt = json.loads((ROOT / 'research/PROTECTED-SETS-20261208-001/counts' / COUNTS[arm]).read_text())
            size1 = {(r['history'], W): r[f'W{W}']['size_1'] for r in cnt for W in (250, 500) if r[f'W{W}']}
            agree = [(h, W, o, s, s1, size1.get((h, W))) for h, W, o, s, s1 in open_vs_size1]
            res['size1_control'] = {
                'stages': len(agree),
                'open_equals_size1_minus_low': sum(1 for h, W, o, s, s1, ps in agree if ps is not None and o == ps - s1),
                'open_equals_size1': sum(1 for h, W, o, s, s1, ps in agree if o == ps),
                'own_single_equals_size1': sum(1 for h, W, o, s, s1, ps in agree if s == ps),
                'missing': sum(1 for a in agree if a[-1] is None),
                'rows': agree}
        out[arm] = res
        print(arm, nhist, json.dumps(res['shares']), flush=True)
        print('  thirds', json.dumps(res['by_third']), flush=True)
        print('  races', json.dumps(res['races']), flush=True)
        print('  window', json.dumps(res['window']), flush=True)
        print('  delay', json.dumps(res['launch_share_by_delay']), flush=True)
        print('  race4 old knots', res['race4_old_knots'], 'old/name', res['old_writes_per_name'],
              'max enrolled', max_enrolled, flush=True)
        if 'size1_control' in res:
            c = res['size1_control']
            print('  size1', {k: v for k, v in c.items() if k != 'rows'}, flush=True)
    (Path(__file__).resolve().parent / 'r_census.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
