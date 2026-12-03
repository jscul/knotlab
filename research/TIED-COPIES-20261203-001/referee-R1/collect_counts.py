"""Collect the short referee counts from the separately reproducible checks."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_bytes())


def select(data,keys):
    return {k:data[k] for k in keys}


def compact():
    counts=read('recount.json')
    replay=read('samples.json')
    slot=read('slots_results.json')
    joined=read('joined_replay.json')
    pair=read('perturb_pairtie_rows.json')['summary']
    exchange=read('perturb_exchange_summary.json')
    second=read('perturb_retie_rows.json')['summary']
    stress=read('copy_claim.json')['summary']
    counterexample=read('pair_scope.json')['(0, 1, 2)']
    return {
        'archive files':len(counts['input files']),
        'stored sample stages re-read, before the 64 pair lifts':sum(row['replayed'] for row in replay['files'].values()),
        'disagreements with compared archived scientific fields':len(replay['archived field differences']),
        'exchanges':select(exchange,['exchanges','off-copy exchanges','archive match','counts']),
        'pair samples':select(pair,['replayed','archive recount','copy restricted in both members of resampled pair']),
        'pair projections in the five archived samples':{'both copies restricted':3,'one copy restricted':2},
        'whole-layer candidates':{k:select(v,['samples','strict','gate true','strict and gate','groups strict'])
                                  for k,v in counts['per file'].items() if k.startswith('layer_')},
        'four copies resampled with a third pair frozen':{k:select(v,['samples','kept a joining knot','strict','strict and gate'])
                                  for k,v in counts['per file'].items() if k.startswith('mix_')},
        'all three pairs resampled':counts['per file']['pairtie_P6_both_2.json'],
        'joining samples':counts['joining by weighting'],
        'the sixteen selected starts and the additional diagnostic':joined['summary'],
        'unrestricted copies in all 546 accepted strict P6 samples with joining knots':replay['number of unrestricted copies per sample in the 546'],
        'completeness and pool eligibility':read('compare_parts.json'),
        'height three from the 64 accepted tied pairs':counts['height 3 from pairs'],
        'second tie regenerated':select(second,['height 3 rows replayed','height 3 strict','height 3 strict and through gate','height 3 through gate','mismatches']),
        'new height-three offers':counts['height 3 new offers'],
        'additional copying stress test by source':stress,
        'colourings':{r:{'certified one-way parts':slot[r]['slot census']['parts not reached'],
                         'certified two-way splits':slot[r]['slot census']['two-way splits'],
                         'exact plain two-way at heights one and two':[slot[r][field]['two-way splits'] for field in ('height 1 projections','height 2 projections')]}
                      for r in ('P6','S6','F5','C7')},
        'strict 39-knot check':{**select(counterexample,['strict','gate','top need count','crossings','work groups','knots with mismatched first two slots']),
                    'original pairs unrestricted':[p['T does not reach S'] for p in counterexample['original parts'] if p['mask'] in (9,18,36)],
                    'enlarged pairs two-way':[p['two-way'] for p in counterexample['enlarged pairs']]},
    }


if __name__=='__main__':
    (HERE/'counts.json').write_text(json.dumps(compact(),indent=2)+'\n')
