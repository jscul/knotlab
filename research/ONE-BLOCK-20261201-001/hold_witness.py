"""hold_witness.py: the one grown stage with two bound triples sharing exactly one block (census entry 1297, by-count
choice, release rule HOLD, round 6; found by the outside-take referee), against the same start under the registered
release rule.  For each sign pair: the triples, their needed laws, the holders of the shared block's distinctions and
the births that made them.  ONE-BLOCK-20261201-001."""
import sys, json, itertools, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
sys.path.insert(0, str(Path(__file__).parent))
import pm, forbid as F, reader as RD
starts = F.census()
out = {}
for release in ('HOLD', 'RELEASE'):
    law = pm.Law(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='BY-COUNT', release=release)
    S = pm.from_stars(F.supports_of(starts[1297])); recs = []
    for t in range(1, 7):
        recs.append(pm.round_step(S, law))
    ks = S.knots(); stage = tuple(tuple(sorted(S.places[u])) for u in ks)
    r = RD.read_stage(stage, S.n_start)
    H = [(tuple(sorted(tuple(sorted(b)) for b in h['blocks'])), h['needed']) for h in r['hits']]
    pairs = []
    for (t1, n1), (t2, n2) in itertools.combinations(H, 2):
        common = set(t1) & set(t2)
        if len(common) == 1:
            X = next(iter(common))
            if not (set().union(*[b for b in t1 if b != X]) & set().union(*[b for b in t2 if b != X])):
                pairs.append({'X': X, 't1': t1, 'N1': n1, 't2': t2, 'N2': n2})
    hold = collections.defaultdict(list)
    for j, k in enumerate(stage):
        for x in k: hold[x].append(j)
    births = {}
    for rec in recs:
        for b in rec['births']:
            births[b['id']] = {'round': rec['round'], 'kind': b['kind'], 'parents': b['parents'], 'loose': b['loose'],
                               'given_shared': b['given_shared'], 'takes': b['rule_takes'], 'fresh': b['fresh']}
    kept = [rec.get('kept_by_hold') for rec in recs]
    X = pairs[0]['X'] if pairs else None
    out[release] = {'knots': len(stage), 'strict triples': len(H), 'sign pairs': len(pairs), 'pairs': pairs[:10],
                    'stage': stage, 'holders of the shared block': {x: [(j, births.get(j)) for j in hold[x]] for x in (X or [])},
                    'kept by hold per round': kept}
    print(release, 'knots', len(stage), 'triples', len(H), 'sign pairs', len(pairs))
    if pairs:
        for p in pairs[:4]: print('  ', p)
        for x in X: print('   holders of', x, [(j, births.get(j)) for j in hold[x]])
        print('   kept', kept)
(Path(__file__).parent / 'out/hold_witness.json').write_text(json.dumps(out, indent=1, default=list))
