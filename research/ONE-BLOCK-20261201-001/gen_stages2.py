"""gen_stages2.py OUT.jsonl.gz: stages for the background check after the one-block result.  ONE-BLOCK-20261201-001.
- MN on every one of its 245 first-layer starts, rounds 7..12, keeping only stages over 63 distinctions (the ones the
  first reading could not read);
- MN on the starts with the sign by round 12 (out/sign_starts.json), rounds 13..16;
- MO, MC, M1 and N1 on their own first-layer starts (out/positive_starts_by_form.json, from the outside-take referee's
  completed panel), rounds 7..12: does the lockstep sign belong to the newest choice alone?"""
import sys, json, gzip
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
import pm, forbid as F
FORMS = {'MO': dict(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='OLDEST'),
         'MN': dict(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='NEWEST'),
         'MC': dict(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='BY-COUNT'),
         'M1': dict(ration='FLOOR1', treatment='CANCEL-OFFSHOOT', take='MET', choice='OLDEST'),
         'N1': dict(ration='FLOOR1', treatment='CANCEL-OFFSHOOT', take='MET', choice='NEWEST')}
pos = json.load(open(HERE / 'out/positive_starts_by_form.json')); sign = json.load(open(HERE / 'out/sign_starts.json'))
jobs = [('MN', i, 7, 12, 'wide only') for i in pos['MN']] + [('MN', i, 13, 16, 'all') for i in sign] + \
       [(f, i, 7, 12, 'all') for f in ('MO', 'MC', 'M1', 'N1') for i in pos[f]]
starts = F.census()
with gzip.open(sys.argv[1], 'wt') as out:
    for form, i, a, b, keep in jobs:
        law = pm.Law(**FORMS[form]); S = pm.from_stars(F.supports_of(starts[i]))
        for t in range(1, b + 1):
            try:
                r = pm.round_step(S, law)
            except pm.GuardStop:
                break
            if t >= a:
                stage = [list(S.places[u]) for u in S.knots()]
                n = len({x for k in stage for x in k})
                if keep == 'all' or n > 63:
                    out.write(json.dumps({'form': form, 'start': i, 'round': t, 'n_start': S.n_start, 'origin': 'read',
                                          'stage': stage}) + '\n')
            if r['stopped'] or r['residual_stall'] or not r['births']:
                break
