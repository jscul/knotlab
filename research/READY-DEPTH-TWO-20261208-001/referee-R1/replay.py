"""Referee R1: replay one law-A (or law-B) seed with my own draw (python random, the law's stated weighting) and
record the raw draw index of every accepted birth; compare with rawdraws/. Rejected offers are those draws that are
not repeats and not the next stored birth (the stage is unchanged after a refusal, so a refused triple cannot be the
next birth). Optionally test my gate on a sample of refused and accepted offers (validation of the gate).

Usage: python -B replay.py --law A --seed 2 [--gate-sample 20]
"""
from argparse import ArgumentParser
from bisect import insort
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rlib import STUDY, load_tape, gate  # noqa: E402


def replay(start, births, seed, b_old=0.9):
    rng = random.Random(seed)
    have = set(start)
    pairs = sorted({p for a, b, c in start for p in ((a, b), (a, c), (b, c))})
    pairset = set(pairs)
    n = max(max(k) for k in start) + 1
    count, idx, at, rejected, repeats = 0, 0, [], [], 0
    while idx < len(births):
        count += 1
        members = list(rng.choice(pairs))
        nxt = n
        while len(members) < 3:
            if rng.random() < b_old:
                members.append(rng.randrange(n))
            else:
                members.append(nxt)
                nxt += 1
        t = tuple(sorted(members))
        if len(set(t)) < 3 or t in have:
            repeats += 1
            continue
        if t == births[idx]:
            have.add(t)
            a, b, c = t
            for p in ((a, b), (a, c), (b, c)):
                if p not in pairset:
                    pairset.add(p)
                    insort(pairs, p)
            n = max(n, c + 1)
            at.append(count)
            idx += 1
        else:
            rejected.append((idx, t, t[-1] >= n))
    return at, rejected, repeats


def main():
    p = ArgumentParser()
    p.add_argument('--law', default='A')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--gate-sample', type=int, default=0)
    p.add_argument('--max-stage', type=int, default=1200)
    a = p.parse_args()
    start, births, d = load_tape(a.law, a.seed)
    at, rejected, repeats = replay(start, births, a.seed)
    theirs = json.loads((STUDY / 'rawdraws' / f'{a.law}_s{a.seed}.json').read_text())['raw_draw_at_birth']
    res = d.get('result') or {}
    out = {'law': a.law, 'seed': a.seed, 'births': len(at), 'raw_draws': at[-1], 'repeats': repeats,
           'rejected': len(rejected), 'rejected_fresh': sum(r[2] for r in rejected),
           'matches_rawdraws': at == theirs, 'stored_result_raw_offers': res.get('raw_offers'),
           'stored_result_repeat_offers': res.get('repeat_offers'), 'stored_result_rejected_offers': res.get('rejected_offers')}
    print(json.dumps(out), flush=True)
    if a.gate_sample:
        rng = random.Random(12345)
        old_rej = [r for r in rejected if not r[2] and r[0] <= a.max_stage]
        sample_rej = rng.sample(old_rej, min(a.gate_sample, len(old_rej)))
        acc_old = [i for i, k in enumerate(births) if i <= a.max_stage and max(k) < max(max(x) for x in start + births[:i]) + 1]
        sample_acc = rng.sample(acc_old, min(a.gate_sample, len(acc_old)))
        rows = []
        for idx, t, _ in sorted(sample_rej):
            ok, info = gate(start + births[:idx] + [t], seed=idx)
            rows.append({'kind': 'refused_by_law', 'stage_births': idx, 'offer': t, 'my_gate': ok, 'lost': info['lost'],
                         'seconds': info['seconds_total']})
            print(rows[-1], flush=True)
        for idx in sorted(sample_acc):
            ok, info = gate(start + births[:idx + 1], seed=idx)
            rows.append({'kind': 'accepted_by_law', 'stage_births': idx, 'offer': births[idx], 'my_gate': ok,
                         'lost': info['lost'], 'seconds': info['seconds_total']})
            print(rows[-1], flush=True)
        out['gate_validation'] = rows
        out['gate_agrees'] = all(r['my_gate'] == (r['kind'] == 'accepted_by_law') for r in rows)
    (HERE / f'replay_{a.law}_s{a.seed}.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print('agrees' if out.get('gate_agrees', True) and out['matches_rawdraws'] else 'DISAGREES', flush=True)


if __name__ == '__main__':
    main()
