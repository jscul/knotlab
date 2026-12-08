"""Referee R1: validate my whole-stage gate (rlib.gate) against the law's own decisions on one tape, at late stages too.

My replay (replay.replay, the earlier referee run's draw replay, which I read) gives every refused offer and its stage.
Refused offers are split by my own three-held-laws check (a permanently lost mixed word certified by three displayed
laws, written from the law's docstring) into fan refusals and word-scan refusals; the word-scan ones are the real test.
Accepted old offers must pass. Usage: python -B gatecheck.py --law A --seed 2 --per-kind 6
"""
from argparse import ArgumentParser
import json
import random
import sys
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rlib import load_tape, gate  # noqa: E402
from replay import replay  # noqa: E402


def three_law(knots, t):
    """True when knots + [t] hold (x,y,u),(x,y,v),(u,v,w) with w outside {x,y}, one of them t."""
    ks = set(knots) | {t}
    fans = {}
    for a, b, c in ks:
        for p, z in (((a, b), c), ((a, c), b), ((b, c), a)):
            fans.setdefault(p, set()).add(z)
    for (x, y), us in fans.items():
        for u in us:
            for v in us:
                if u < v:
                    for w in fans.get((u, v), ()):
                        if w not in (x, y):
                            laws = {tuple(sorted((x, y, u))), tuple(sorted((x, y, v))), tuple(sorted((u, v, w)))}
                            if t in laws:
                                return True
    return False


def main():
    p = ArgumentParser()
    p.add_argument('--law', default='A')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--per-kind', type=int, default=6)
    p.add_argument('--min-stage', type=int, default=1500)
    a = p.parse_args()
    start, births, _ = load_tape(a.law, a.seed)
    at, rejected, repeats = replay(start, births, a.seed)
    width = []
    n = max(max(k) for k in start) + 1
    for k in births:
        width.append(n)
        n = max(n, k[-1] + 1)
    rng = random.Random(99)
    old_rej = [(i, t) for i, t, fresh in rejected if not fresh and i >= a.min_stage]
    rng.shuffle(old_rej)
    fan, scan = [], []
    for i, t in old_rej:
        if len(fan) >= 2 and len(scan) >= a.per_kind:
            break
        is_fan = three_law(start + births[:i], tuple(t))
        if is_fan and len(fan) < 2:
            fan.append((i, tuple(t)))
        elif not is_fan and len(scan) < a.per_kind:
            scan.append((i, tuple(t)))
    acc = [i for i in range(a.min_stage, len(births)) if births[i][-1] < width[i]]
    acc = rng.sample(acc, a.per_kind)
    rows = []
    for kind, items in (('refused_fan', fan), ('refused_word_scan', scan), ('accepted_old', [(i, births[i]) for i in acc])):
        for i, t in items:
            t0 = perf_counter()
            ok, info = gate(start + births[:i] + [tuple(t)], seed=i)
            rows.append({'kind': kind, 'stage_births': i, 'offer': list(t), 'my_gate': ok, 'lost': info['lost'],
                         'n': info['n'], 'sat_calls': info['sat_calls'], 'seconds': round(perf_counter() - t0, 1)})
            print(json.dumps(rows[-1]), flush=True)
    agree = all(r['my_gate'] == (r['kind'] == 'accepted_old') for r in rows)
    out = {'law': a.law, 'seed': a.seed, 'raw_draws': at[-1], 'repeats': repeats, 'rejected': len(rejected),
           'old_rejected_after_min_stage': len(old_rej), 'rows': rows, 'agree': agree}
    (HERE / f'gatecheck_{a.law}_s{a.seed}.json').write_text(json.dumps(out, indent=1) + '\n')
    print('agree' if agree else 'DISAGREE', flush=True)


if __name__ == '__main__':
    main()
