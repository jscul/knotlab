"""Item 3 and part of item 4: the frozen decision recomputed from implied_knots.json with the referee's own code (exact
fractions), the class counts behind each tape's sign, and a permutation null for the sign test.

Frozen rule (instrument.md, Decision): per tape, implied knots of 4 to 8 names; in each class the share missing two or more
pairs, each knot weighted by 1/pairs; at each size present in both classes the difference upper - lower; average weighted by
the lesser count. Up if > 0, down if < 0. An arm changes going up when >= 7 of 8 tapes go up under both D1 and D2; going
down likewise; 'about the layer definition' when only one definition gives 7 of 8 (either direction); else no change seen.

Null calibration (referee's addition): within each tape and size, the class labels of the pooled lower+upper sets are
permuted (counts kept), giving each tape's chance of going up, down or zero when class does not matter; the chance of the
observed 7-of-8 outcomes then follows from the eight tapes' independent chances (Poisson-binomial).
Run from the repository root:
  .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check3_decision.py
"""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import json
import random

HERE = Path(__file__).resolve().parent
ROWS = json.loads((HERE.parent / 'implied_knots.json').read_text())
AUTH = json.loads((HERE.parent / 'analysis.json').read_text())
PERMS = 4000


def share(pairs_list):
    w = sum(Fraction(1, p) for p in pairs_list)
    if not w:
        return None
    return sum(Fraction(1, p) for p in pairs_list if p >= 2) / w


def tape_value(strata):
    """strata: {size: (lower pairs list, upper pairs list)}"""
    num, den = Fraction(0), 0
    for n, (lo, up) in strata.items():
        if lo and up:
            wgt = min(len(lo), len(up))
            num += (share(up) - share(lo)) * wgt
            den += wgt
    return None if den == 0 else num / den


def sign(x):
    return None if x is None else (1 if x > 0 else (-1 if x < 0 else 0))


def poisson_binomial_at_least(ps, k):
    dist = [1.0]
    for p in ps:
        new = [0.0] * (len(dist) + 1)
        for i, q in enumerate(dist):
            new[i] += q * (1 - p)
            new[i + 1] += q * p
        dist = new
    return sum(dist[k:])


def main():
    rng = random.Random(20261208)
    strata = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: ([], []))))   # [scaffold][(arm, stage)][size]
    for r in ROWS:
        if not 4 <= r['size'] <= 8:
            continue
        for s in ('d1', 'd2'):
            c = r[s]
            if c == 'lower':
                strata[s][(r['arm'], r['stage'])][r['size']][0].append(r['pairs'])
            elif c == 'upper':
                strata[s][(r['arm'], r['stage'])][r['size']][1].append(r['pairs'])
    stages = sorted({(r['arm'], r['stage']) for r in ROWS})
    arms = sorted({a for a, _ in stages})
    out = {'arms': {}}
    for arm in arms:
        tapes = [st for a, st in stages if a == arm]
        res = {}
        for s in ('d1', 'd2'):
            per, null = {}, {}
            for st in tapes:
                S = strata[s][(arm, st)]
                v = tape_value(S)
                matched = {n: {'lower': len(lo), 'lower_multi': sum(p >= 2 for p in lo), 'upper': len(up), 'upper_multi': sum(p >= 2 for p in up)}
                           for n, (lo, up) in sorted(S.items()) if lo and up}
                # permutation null within size
                cnt = {1: 0, -1: 0, 0: 0, None: 0}
                if v is not None:
                    for _ in range(PERMS):
                        P = {}
                        for n, (lo, up) in S.items():
                            if lo and up:
                                pool = lo + up
                                rng.shuffle(pool)
                                P[n] = (pool[:len(lo)], pool[len(lo):])
                        cnt[sign(tape_value(P))] += 1
                per[st] = {'value': None if v is None else float(v), 'sign': sign(v), 'matched_sizes': matched,
                           'null_p_up': cnt[1] / PERMS if v is not None else None, 'null_p_down': cnt[-1] / PERMS if v is not None else None,
                           'null_p_zero': cnt[0] / PERMS if v is not None else None}
            vals = [per[t]['sign'] for t in tapes]
            up, down, none = vals.count(1), vals.count(-1), vals.count(None)
            pu = [per[t]['null_p_up'] or 0.0 for t in tapes]
            pd = [per[t]['null_p_down'] or 0.0 for t in tapes]
            res[s] = {'up': up, 'down': down, 'zero': vals.count(0), 'none': none, 'per_tape': per,
                      'null_P(>=7 up)': poisson_binomial_at_least(pu, 7), 'null_P(>=7 down)': poisson_binomial_at_least(pd, 7),
                      'null_P(>= observed down)': poisson_binomial_at_least(pd, down) if down else 1.0,
                      'null_P(>= observed up)': poisson_binomial_at_least(pu, up) if up else 1.0,
                      'max_possible_up': len(tapes) - none}
        if res['d1']['up'] >= 7 and res['d2']['up'] >= 7:
            verdict = 'the kind changes going up'
        elif res['d1']['down'] >= 7 and res['d2']['down'] >= 7:
            verdict = 'the kind changes going down'
        elif max(res['d1']['up'], res['d1']['down']) >= 7 or max(res['d2']['up'], res['d2']['down']) >= 7:
            verdict = 'about the layer definition'
        else:
            verdict = 'no change seen'
        res['verdict'] = verdict
        a = AUTH['arms'][arm]
        res['matches_analysis_json'] = (verdict == a['verdict'] and all(res[s][k] == a[s][k] for s in ('d1', 'd2') for k in ('up', 'down', 'none'))
                                        and all((res[s]['per_tape'][t]['value'] is None and a[s]['per_tape'][t] is None) or
                                                (a[s]['per_tape'][t] is not None and res[s]['per_tape'][t]['value'] is not None and
                                                 abs(round(res[s]['per_tape'][t]['value'], 3) - a[s]['per_tape'][t]) < 1e-9)
                                                for s in ('d1', 'd2') for t in tapes))
        out['arms'][arm] = res
    # other analysis.json fields
    out['checks'] = [(r['stage'], r['set'], r['check_weight'], r['d1'], r['d2']) for r in ROWS if r['kind'] == 'check']
    out['others'] = sum(r['kind'] == 'other' for r in ROWS)
    out['others_matches'] = out['others'] == AUTH['others']
    out['affine_4plus'] = {k: sum(1 for r in ROWS if r['pairs'] >= 4 and r['kind'] == k) for k in ('choice', 'check')}
    out['four_plus_pairs_with_upper_born_by_arm'] = {arm: sum(1 for r in ROWS if r['arm'] == arm and r['pairs'] >= 4 and r['upper_born'] > 0) for arm in arms}
    out['four_plus_pairs_with_upper_born_matches'] = all(out['four_plus_pairs_with_upper_born_by_arm'][a] == AUTH['kinds'][a]['four_or_more_pairs_with_an_upper_born_name'] for a in arms)
    (HERE / 'check3_decision.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
    for arm, res in out['arms'].items():
        print(f"{arm}: {res['verdict']} (matches analysis.json: {res['matches_analysis_json']})")
        for s in ('d1', 'd2'):
            r = res[s]
            print(f"   {s}: up {r['up']} down {r['down']} zero {r['zero']} none {r['none']}  null P(>=7 up) {r['null_P(>=7 up)']:.4f}"
                  f"  P(>=7 down) {r['null_P(>=7 down)']:.4f}  P(>=obs down) {r['null_P(>= observed down)']:.4f}  max possible up {r['max_possible_up']}")
            for t, p in r['per_tape'].items():
                print(f"      {t}: {p['value'] if p['value'] is None else round(p['value'], 4)}  null up/down/zero "
                      f"{p['null_p_up']}/{p['null_p_down']}/{p['null_p_zero']}  matched {p['matched_sizes']}")
    print('checks', out['checks'], 'others', out['others'], out['others_matches'], 'affine 4+', out['affine_4plus'],
          '4+ with upper-born', out['four_plus_pairs_with_upper_born_by_arm'], out['four_plus_pairs_with_upper_born_matches'])


if __name__ == '__main__':
    main()
