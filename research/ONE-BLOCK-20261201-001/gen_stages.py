"""gen_stages.py OUT.jsonl.gz [--from A --to B] [--limit K]: stages of later rounds, in the reader's feed format.
ONE-BLOCK-20261201-001, background check (direction 2 of OUTSIDE-TAKE-20261201-001).
- MN (the meeting rule, newest eligible distinction, fresh only as the arity needs, short members cancelled with
  offshoots, release), rounds A..B, on the 245 census starts that carry a first layer by round 6 under MN
  (out/mn_positive_starts.json, from the outside-take referee's completed panel);
- MC-HOLD (by-count choice with the release rule changed to HOLD), rounds 1..B, on census entry 1297, the one grown
  stage with two bound triples sharing exactly one block (the outside-take referee's law_sign_witness.json)."""
import sys, json, gzip
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
import pm, forbid as F
args = sys.argv[2:]; out = sys.argv[1]
get = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
A, B, K = get('--from', 7), get('--to', 12), get('--limit', 10 ** 6)
starts = F.census()
CASES = [('MN', dict(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='NEWEST'), i, A)
         for i in json.load(open(Path(__file__).parent / 'out/mn_positive_starts.json'))[:K]]
CASES.append(('MC-HOLD', dict(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='BY-COUNT',
                              release='HOLD'), 1297, 1))
with gzip.open(out, 'wt') as f:
    for form, kw, i, a in CASES:
        law = pm.Law(**kw); S = pm.from_stars(F.supports_of(starts[i]))
        for t in range(1, B + 1):
            try:
                r = pm.round_step(S, law)
            except pm.GuardStop:
                break
            if t >= a:
                ks = S.knots()
                f.write(json.dumps({'form': form, 'start': i, 'round': t, 'n_start': S.n_start, 'origin': 'read',
                                    'stage': [list(S.places[u]) for u in ks]}) + '\n')
            if r['stopped'] or r['residual_stall'] or not r['births']:
                break
