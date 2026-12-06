"""Evaluate the frozen archived lower-density comparisons in one short run."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from gzip import compress
from hashlib import sha256
import json
from pathlib import Path
import resource
from time import perf_counter

from inventory import (Archive, attach_fixed_tape, attach_paid_and_exact, build_growth, coordinate,
                       key_for, numbers, observation_status, original_screens, require, score_observations)
from predict import Frame, compare, subtract


ROOT = Path(__file__).resolve().parents[3]
TICKET = 'SIXTEEN-CAUSES-20261206-001C'
FAMILY = Path('artifacts')/TICKET/(TICKET+'-E001_density')
REGISTRATION = Path('research')/TICKET/'preregistration.md'
DESIGN = 'edd8fecd9afb301f825a23a00181b6f4d63b2e16'
SOURCES = 'a1d924f66ed025134d668843831dd7e9f6f01771'


def frame_amount(frame):
    return {'cell':frame.key, 'history':frame.stream, 'regime':frame.regime, 'chronological_age':frame.age,
            'names':frame.names, 'knots':frame.knots, 'rows':frame.rows, 'fraction':str(frame.fraction),
            'density':str(frame.feature('density')), 'simultaneous_response_bounds':frame.bounds, 'outcome_cohort':frame.cohort}


def threshold(pairs):
    """Does a monotone one-cut threshold fit all completely checked cells?"""
    positive = tuple(x for x, fits in pairs if fits)
    negative = tuple(x for x, fits in pairs if not fits)
    require(positive and negative, 'the early exact source existence control requires both outcomes')
    return {'increasing_threshold_can_fit': max(negative) < min(positive),
            'decreasing_threshold_can_fit': min(negative) > max(positive),
            'positives': [str(x) for x in sorted(positive)], 'negative_min_and_max': [str(min(negative)),str(max(negative))],
            'opposite_exact_outcomes_at_same_value': [str(x) for x in sorted(set(positive)&set(negative))]}


def controls(cells, first, thinned, frames, aliases):
    def selected_columns(row):
        return {k:row[k] for k in ('id','appearing_names','different_physical_knots','retained_roster_rows','distinct_per_name',
                                   'retained_rows_per_name','population_observation_status','blocked_fraction_observation')}

    exact_small = tuple(c for c in cells.values() if c['appearing_names']<=34 and c['blocked_fraction_observation'] is not None)
    require(exact_small and all(c['blocked_fraction_observation']['authority']=='complete' for c in exact_small),
            'early existence control needs complete frames')
    field = lambda c: c['blocked_fraction_observation']['signed']>0
    early = {'cells': len(exact_small), 'exact_positive': sum(field(c) for c in exact_small),
             'names': threshold(tuple((c['appearing_names'],field(c)) for c in exact_small)),
             'density': threshold(tuple((Fraction(c['distinct_per_name']),field(c)) for c in exact_small)),
             'retained_density': threshold(tuple((Fraction(c['retained_rows_per_name']),field(c)) for c in exact_small))}
    main = {row.key:row for row in frames}
    transport = []
    for saved, delegated in aliases.items():
        late = main[saved]
        require(late.fraction==delegated.fraction and late.bounds==delegated.bounds and late.age==delegated.age+1 and
                late.names==delegated.names+3 and late.knots==delegated.knots+1, 'transport alias has changed outcome or predecessor')
        transport.append({'same_archived_outcome':str(late.fraction), 'older':frame_amount(delegated), 'later':frame_amount(late)})
    same_size = []
    for n in (39, 51):
        a,b = (main[key_for(stream,n,cells,first,thinned)] for stream in (0,2))
        same_size.append({'original_names':n, 'history_0_density_minus_history_2':str(a.feature('density')-b.feature('density')),
                          'history_0_fraction_minus_history_2':str(a.fraction-b.fraction),
                          'simultaneous_fraction_contrast_bounds':subtract(a.bounds,b.bounds)})
    thinning = []
    for to in thinned.values():
        target = cells[to]
        pre = cells[target['native_parent']]
        thinning.append({'before':selected_columns(pre),'after':selected_columns(target),
                        'blocked_fraction_comparable_before_after':pre['blocked_fraction_observation'] is not None and
                                                                    target['blocked_fraction_observation'] is not None})
    fixed_tape = [dict(selected_columns(cells[coordinate(0,age)]), retained_birth=age, paid_evidence=cells[coordinate(0,age)]['paid_witnesses'])
                  for age in range(139,153)]
    return {'early_availability':early,'isolated_last_knot_transport':transport,'same_size':same_size,
            'thinning_pairs':thinning,'fixed_24_birth_comparison':fixed_tape}


def risks_delta(models):
    left, right = models['density'], models['names']
    if not (left['folds_complete'] and right['folds_complete']):
        return None
    return {'density_minus_names':left['mean_squared_error']-right['mean_squared_error'],
            'conservative_difference_bounds':subtract(left['squared_risk_bounds'],right['squared_risk_bounds']),
            'each_held_out_history':{s:left['per_history'][s]['mean_squared_error']-right['per_history'][s]['mean_squared_error']
                                     for s in left['per_history']}}


def write(path, value):
    blob = (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()
    if path.suffix=='.gz':
        blob = compress(blob, mtime=0)
    if path.is_file():
        require(path.read_bytes()==blob, ('existing partial output differs from this repeat', path))
    else:
        with path.open('xb') as stream:
            stream.write(blob)
    return {'path':str(path.relative_to(ROOT)), 'sha256':sha256(blob).hexdigest(), 'bytes':len(blob)}


def source_comparison(output):
    began = perf_counter()
    registration = Archive(ROOT, DESIGN)
    protocol_hash = registration.hash(REGISTRATION)
    archive = Archive(ROOT, SOURCES)
    cells, first, thinned, streams = build_growth(archive)
    interpolation = original_screens(archive,cells,first,thinned)
    frames, aliases = score_observations(archive,cells,first,thinned)
    attach_paid_and_exact(archive,cells,first,thinned)
    attach_fixed_tape(archive,cells)
    for cell in cells.values():
        cell['population_observation_status'] = observation_status(cell)
    tallies = Counter(row['population_observation_status'] for row in cells.values())
    inventory = {'sources_commit':archive.seal, 'sources_sha256':archive.sha, 'sources_ref':str(REGISTRATION), 'growth_histories':streams,
                 'interpolation_frames_and_stop':interpolation,'observation_status_counts':dict(tallies),
                 'retained_chronological_prefixes':sum(s['all_actual_prefixes'] for s in streams.values()),
                 'post_thinning_rows':len(thinned),'observed_original_rosters':len(cells),
                 'cells_with_duplicate_physical_knots':sum(bool(c['duplicate_physical_rows']) for c in cells.values()),
                 'rows':list(cells.values())}
    compared = compare(frames,aliases)
    read_controls = controls(cells,first,thinned,frames,aliases)
    deltas = {kind:{k:risks_delta(table) for k,table in set_.items()} for kind,set_ in compared.items()}
    inv_ref = write(output/'inventory.json.gz', inventory)
    receipt = {'design':{'commit':registration.seal,'path':str(REGISTRATION),'sha256':protocol_hash},'inventory':inv_ref,
               'analysis_code_sha256':{f.name:sha256(f.read_bytes()).hexdigest() for f in (
                   Path(__file__), Path(__file__).with_name('inventory.py'),Path(__file__).with_name('predict.py'))},
               'no_new_random_draws':True,'no_new_solver_calls':True,'independent_histories':len(streams),
               'unique_signed_denominator_frames':[frame_amount(f) for f in frames],
               'transport_aliases':[frame_amount(f) for f in aliases.values()], 'controls':read_controls,
               'fits':compared,'density_versus_names_risk_differences':deltas,
               'elapsed_seconds':perf_counter()-began, 'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    result = write(output/'result.json',receipt)
    return {'result':result,'inventory':inv_ref,'prefixes':inventory['retained_chronological_prefixes'],
            'all_original_rosters':len(cells),'population_observation_status':dict(tallies),'elapsed_seconds':receipt['elapsed_seconds']}


def self_test():
    require(numbers(((0,2,1),(1,2,0)))[1:3]==(2,1),'the knot count must ignore role ordering')
    rows = []
    for history in (0,2):
        for names,knots,response in ((39,101,Fraction(4,5)),(51,122,Fraction(3,5)),(80+history,165,Fraction(3,10))):
            ident = f'{history}/{names}'
            rows.append(Frame(ident,history,'thinned' if names>51 else 'native',names,names,knots,knots,response,
                              (float(response),float(response)),ident))
    rows.append(Frame('1/34',1,'native',65,34,65,65,Fraction(9,10),(0.9,0.9),'1/34'))
    alias = {f.key:replace(f,key=f'{f.stream}/36',age=38,names=36,knots=100,rows=100) for f in rows if f.names==39}
    result = compare(tuple(rows),alias)
    require(result['matched_change']['directional']['names']['mean_squared_error']==0,'matched secant did not predict a deterministic shift')
    for fits in result['nearest_other_history'].values():
        for title, model in fits.items():
            for row in model['predictions']:
                require(all(r['stream']!=row['stream'] for r in row['training_contributions']),'a whole held-out history leaked into the fit')
                if title=='other_history_mean':
                    require(abs(sum(float(Fraction(part['weight'])) for part in row['training_contributions'])-1)<1e-15,
                            'other-history mean was not normalized')
    require(threshold(((1,False),(1,True)))['opposite_exact_outcomes_at_same_value']==['1'],'same-value onset counterexample lost')
    return {'duplicate_physical_knots':'checked','synthetic_secants':'checked','whole_history_exclusion_and_aliases':'checked'}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--output',type=Path,default=FAMILY)
    args = parser.parse_args()
    if args.self_test:
        result = self_test()
    else:
        output = (ROOT/args.output).resolve()
        require(output.relative_to(ROOT).parts[:len(FAMILY.parts)]==FAMILY.parts,'use this experiment’s own artifact family')
        output.mkdir(parents=True,exist_ok=True)
        require(not (output/'result.json').exists(),'the retained result already exists')
        result = source_comparison(output)
    print(json.dumps(result,sort_keys=True),flush=True)


if __name__=='__main__':
    main()
