"""Referee R1, check 5: one scaffold-arm history against the study's arm_<chance>_<seed>.json, with my own census and
first-change reader. Usage: check_arm.py CHANCE SEED HISTFILE OUT.json"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as L  # noqa: E402

chance, seed, hf, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
t0 = time.time()
start, acc, h = L.load(hf)
H = L.Hist(start, acc)
END = len(acc)
st = json.loads((HERE.parent / 'out' / f'arm_{chance}_{seed}.json').read_text())[0]
res = {'chance': chance, 'seed': seed, 'stalled_mine': h['stalled_after_births'], 'stalled_study': st['stalled_after_births']}
if h['stalled_after_births'] is None:
    S_ = L.Sel(H)
    k = L.census(H.knots(END), random.Random(3000 + seed))
    mine = {tuple(sorted(s)): v for s, v in k.items()}
    study = {tuple(x['set']): x for x in st['kinds']}
    res.update(names_mine=H.N, names_study=st['names'], fresh_mine=len(H.fresh), fresh_study=st['fresh_births'],
               kinds_mine=len(mine), kinds_study=len(study),
               only_mine=[list(s) for s in mine if s not in study], only_study=[list(s) for s in study if s not in mine])
    rows = []
    for s, x in study.items():
        S = list(s)
        fc = S_.first_change(S, 0, END)
        mk = S_.first_at_most(S, 24, END)
        nb = fc in H.fresh
        later = any(H.fresh[fc] in acc[c - 1] for c in S_.changes(S, END)[1:]) if nb else False
        g = L.grade(S_.words(END, S, drop=len(start) + fc - 1))
        rows.append({'set': S, 'fc': [fc, x['first_change']], 'mk': [mk, x['made_at']], 'nb': [nb, x['first_is_newborn']],
                     'later': [later, x['later_writes_hold_newborn']], 'del': [bool(g) and g[0] != 'odd', x['kind_without_first_knot_end']],
                     'class': [mine.get(s, (None,))[0], x['class']]})
    res['rows'] = rows
    res['mismatch'] = {f: sum(1 for r in rows if r[f][0] != r[f][1]) for f in ('fc', 'mk', 'nb', 'later', 'del', 'class')}
    res['tally_mine'] = {'kinds': len(rows), 'begun_at_newborn': sum(r['nb'][0] for r in rows),
                         'one_write': sum(r['fc'][0] == r['mk'][0] for r in rows),
                         'nb_later_hold': sum(r['nb'][0] and r['later'][0] for r in rows),
                         'survive_delete_nb': sum(r['del'][0] for r in rows if r['nb'][0]),
                         'survive_delete_old': sum(r['del'][0] for r in rows if not r['nb'][0])}
res['seconds'] = round(time.time() - t0, 1)
Path(outp).write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps({k: v for k, v in res.items() if k != 'rows'}))
