"""Reconstruct the sample, replay its growth and compare ordered stage laws."""
from collections import Counter, defaultdict
import argparse
import gzip
import json
from pathlib import Path
import random
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REC = HERE.parent / 'out'
EARLY = ROOT / 'research/OUTSIDE-TAKE-20261201-001/referee-R1'
ENGINE = ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'
sys.path.insert(0, str(ENGINE))
import pm


def lines(path):
    with gzip.open(path, 'rt') as stream:
        for line in stream:
            yield json.loads(line)


def initial(census_row):
    count, held, loose = census_row
    rows = [[] for _ in range(count)]
    name = 0
    for a, b, copies in held:
        for _ in range(copies):
            rows[a].append(name)
            rows[b].append(name)
            name += 1
    for row, n in zip(rows, loose):
        row.extend(range(name, name + n))
        name += n
    return pm.from_stars(rows)


def key(r):
    return r['form'], r['start'], r['round']


def run(pilot):
    begin = perf_counter()
    census = json.loads((ROOT / 'research/FORBID-EDITS-20261126-001/starts.json').read_text())
    sample = set(random.Random(20261202).sample(range(len(census)), 1000))
    wanted = set()
    represented = set()
    for row in lines(EARLY / 'first_layer_stages.jsonl.gz'):
        if row['form'] == 'MN':
            represented.add(row['start'])
            if any(h['alone'] and any(j >= row['n_start'] for j in h['needed']) for h in row['hits']):
                wanted.add(row['start'])
    assert sample == represented
    stored_panel = json.loads((REC / 'mn_positive_starts.json').read_text())
    assert sorted(wanted) == stored_panel
    early_stage = {key(r):r for r in lines(EARLY / 'stages.jsonl.gz') if r['form']=='MN' and r['start'] in wanted}
    later_stage = {key(r):r for r in lines(REC / 'later_stages.jsonl.gz')}
    witness = json.loads((REC / 'hold_witness.json').read_text())
    covered = set()
    visits = Counter()
    terminal = defaultdict(list)
    hist = defaultdict(Counter)
    examples = {}
    jobs = [('MN', i) for i in sorted(wanted)[:3 if pilot else None]]
    jobs.extend([('MC-HOLD',1297), ('MC',1297)])
    for form, i in jobs:
        newest = form == 'MN'
        state = initial(census[i])
        settings = pm.Law(take='MET', treatment='CANCEL-OFFSHOOT', ration='FLOOR0',
                          choice='NEWEST' if newest else 'BY-COUNT',
                          release='HOLD' if form=='MC-HOLD' else 'RELEASE')
        births = {}
        hold_history = []
        for r in range(1, 7 if form=='MC' else 13):
            step = pm.round_step(state, settings)
            ordered = [list(state.places[j]) for j in state.knots()]
            ident = form,i,r
            visits[form] += 1
            if newest and r <= 6:
                assert early_stage[ident]['stage'] == ordered
            elif form != 'MC':
                assert later_stage[ident]['n_start'] == state.n_start
                assert later_stage[ident]['stage'] == ordered
                covered.add(ident)
                names = set().union(*ordered)
                h = hist[f'{form} round {r}']
                h['present'] += 1
                h['within original cap' if len(names)<=63 else 'over original cap'] += 1
            if not newest:
                for b in step['births']:
                    births[b['id']] = dict(round=r, kind=b['kind'], parents=b['parents'], loose=b['loose'],
                                           given_shared=b['given_shared'],takes=b['rule_takes'],fresh=b['fresh'])
                hold_history.append(step.get('kept_by_hold'))
                if r==6:
                    ref = witness[settings.release]
                    assert sorted(map(sorted, ordered)) == sorted(ref['stage'])
                    assert json.loads(json.dumps(hold_history)) == ref['kept by hold per round']
                    shared = sorted({x for pair in ref['pairs'] for x in pair['X']})
                    holders = {str(x): [[j,births.get(j)] for j,k in enumerate(ordered) if x in k] for x in shared}
                    assert json.loads(json.dumps(holders)) == ref['holders of the shared block']
                    examples[form] = dict(laws=len(ordered), shared_block=shared,
                                          holder_counts=[len(holders[str(x)]) for x in shared],
                                          number_kept_each_round=[sum(map(len,v.values())) for v in hold_history])
            reason = ('stopped' if step['stopped'] else 'residual stall' if step['residual_stall'] else
                      'no births' if not step['births'] else None)
            if reason:
                terminal[f'{form} round {r}, {reason}'].append(i)
                break
    if not pilot:
        assert covered==set(later_stage)
    return dict(pilot=pilot, census_size=len(census), sample_size=len(sample), sample_seed=20261202,
                starts_with_sufficient_birth_needed_triple=len(wanted), stored_positive_list_matches=True,
                ordered_stage_comparisons_by_form=visits, distinct_later_stage_rows_compared=len(covered),
                original_width_by_round=hist, stopped_starts_by_round=terminal,
                matched_round_six_witness_fields=examples, seconds=round(perf_counter()-begin,3))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true')
    opt=p.parse_args()
    ans=run(opt.pilot)
    (HERE/('panel_pilot.json' if opt.pilot else 'panel.json')).write_text(json.dumps(ans,indent=2)+'\n')
    print(ans['distinct_later_stage_rows_compared'], ans['seconds'])
