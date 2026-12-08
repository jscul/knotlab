"""Referee R1, claim 4 detail: on the planted constructions whose two parts exist, why the last close's joined word is not
prime: is the joined reading J alone (without the free name) lost by the last close? And the smallest lost sub-word."""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census_check import load_sample, frozen, lit
from zero_check import Oracle
d = json.load(open(HERE / 'results/construct_many.json'))
out = []
for key, recs in d['records'].items():
    seed, W = int(key.split('_')[0][1:]), int(key.split('_W')[1])
    for r in recs:
        if 'last_close' not in r:
            continue
        knots = load_sample(seed)
        _, lower, _ = frozen(knots, W, 11.5)
        births = [tuple(b) for b in r['births']]
        m = births[0][2]
        O = Oracle(lower)
        for k in births[:7]:
            O.add(k)
        w = O.write(births[7])
        J = [lit(o, b) for o, b in r['info']['J']]
        word = J + [lit(m, 0)]
        T = list(word)
        for x in list(T):
            trial = [y for y in T if y != x]
            if trial and not O.sat(trial, w, True):
                T = trial
        rec = {'case': key, 'stretch': r['stretch'], 'J_allowed_before': O.sat(J), 'J_allowed_after_last_close': O.sat(J, w, True),
               'word_allowed_before': O.sat(word), 'word_lost_after': not O.sat(word, w, True),
               'smallest_lost_subword': [(abs(x) - 1, int(x > 0)) for x in T], 'contains_free_name_m': any(abs(x) - 1 == m for x in T)}
        out.append(rec)
        print(rec)
(HERE / 'results/construct_why.json').write_text(json.dumps(out, indent=1) + '\n')
