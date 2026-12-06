"""Fit the frozen occupancies to completed archived frames, by whole history."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from gzip import decompress
from hashlib import sha256
from itertools import product
import json
from math import exp, isclose
from pathlib import Path
import resource
from statistics import mean
from time import perf_counter

from pysat.solvers import Glucose4
from scipy.optimize import minimize_scalar
from scipy.stats import beta

from archive import Archive, B_E, FRAMES, OLD, OLD_SEAL, RES_D, d4_new, d4_old, old_draws
from collision import Comparison, Rollup, Source, part_from_proof, require
from observe import DESIGN, HERE, OUT, ROOT, TICKET, publish
from occupancy import PREDICTORS, basic, first_clear_size, probability


TARGETS = (0.01,0.1,0.5)
FITTED = ('cross_including_shared','cross_exclusive','nominated_direct',
          'all_knots_direct_uniform','all_knots_direct_conditioned')


def freeze(value):
    return tuple(map(freeze,value)) if isinstance(value,list) else value


def within_frame_interval(count,total):
    return [float(beta.ppf(0.025,count,total-count+1)) if count else 0.0,
            float(beta.ppf(0.975,count+1,total-count)) if count<total else 1.0]


def load_frames():
    design = Archive(ROOT,DESIGN)
    for name in ('preregistration.md','fit_design.md'):
        design.blob(Path('research')/TICKET/name)
    archive = Archive(ROOT,OLD_SEAL)
    previous = archive.read(RES_D/'size_and_steps.json')
    small = archive.read(RES_D/'referee/complete_34.json.gz')
    frames, chunks = {},{}
    for cell in FRAMES:
        path = OUT/f'{cell}.json.gz'
        raw = path.read_bytes()
        data = json.loads(decompress(raw))
        require(data['cell']==cell and data['design_seal']==design.seal and data['registration_sha256']==design.reads,
                ('archival cell does not bind the frozen design',cell))
        require(not data['new_physical_growth_proposals'] and data['source_seal']==archive.seal,
                ('archival source authority changed',cell))
        recipe, stage = data['frame'],data['stage']
        history,n,k = recipe['history'],stage['names'],stage['knots']
        table = data['results']['statistics']['all']
        blockers = table['blocker_classes']
        total = table['physical_pairs']
        require(total and total==sum(blockers.values()) and not blockers.get('unknown'), ('ungraded fit denominator',cell))
        if data['depth']==3:
            old, = [r for r in previous if r['size']==n and r['stream']==history]
            require(total==old['signed'] and total-blockers.get('full',0)==old['blocked'], ('closed old margin changed',cell))
        else:
            old = None
            require(total==recipe['eligible_reported'], ('closed depth-four margin changed',cell))
        if cell=='d3-1-34':
            recipe['complete_aligned_eight_distinct'] = sum(row['eight_distinct'] for row in small['by_family'].values())
            recipe['complete_raw_intact_before_eight_returns'] = sum(row['intact_physical'] for row in small['by_family'].values())
        shapes = [(freeze(shape),count) for shape,count in table['shape_counts']]
        require(sum(count for _,count in shapes)==total, ('changed physical shape weights',cell))
        frame = {'cell':cell,'depth':data['depth'],'history':history,'names':n,'knots':k,'denominators':recipe,
                 'authority_for_blockage':None if old is None else old['authority'],
                 'archived_sample_interval_for_blockage':None if old is None else old.get('exact_95'),
                 'archived_sample_simultaneous_interval_for_blockage':None if old is None else old.get('simultaneous_95'),
                 'blocker_classes':blockers,'physical_pairs':total,'distinct_measured_unions':table['distinct_measured_unions'],
                 'observed':{'any_blocked':(total-blockers.get('full',0))/total,'direct':blockers.get('direct',0)/total},
                 'counts':table['counts'],'directional_overlap_by_blocker':table['directional_overlap_by_blocker'],
                 'distinct_forcing_contexts_checked_two_signs':data['results']['distinct_forcing_contexts_checked_two_signs'],
                 'original_A_measurement_sensitivity':data['results']['original_A_measurement_sensitivity'],
                 'predicted_clear_at_recorded_size':table['predicted_clear_at_recorded_size']}
        if data['depth']==4:
            frame['physical_subsets'] = {name:{'eligible':group['physical_pairs'],'blocker_classes':group['blocker_classes']}
                                         for name,group in data['results']['statistics'].items() if name!='all'}
            if cell=='d4-2-thinned-additions':
                for name in ('all_sixteen_literal_signed_returns','all_crossing_necessary_conditions'):
                    frame['physical_subsets'].setdefault(name,{'eligible':0,'blocker_classes':{}})
        if old is not None and old['authority']=='sample':
            frame['pointwise_95_conditional_on_a_signed_nominal_draw'] = {
                'direct':within_frame_interval(blockers.get('direct',0),total),
                'any_hidden_to_other':within_frame_interval(table['counts']['any_hidden_to_other'],total),
                'exclusive_hidden_to_other':within_frame_interval(table['counts']['some_exclusive_hidden_to_other'],total)}
        frames[cell] = frame,shapes,data
        chunks[cell] = {'path':str(path.relative_to(ROOT)),'sha256':sha256(raw).hexdigest(),
                        'seconds':data['elapsed_seconds'],'peak_rss_kib':data['peak_rss_kib']}
    return frames,chunks,previous,archive,design


def exhausted_small_frames(archive, previous):
    outputs = []
    for row in previous:
        if row['signed']:
            continue
        history,width = row['stream'],row['size']
        if width==30:
            name = 'full_signed_1_30.json.gz' if history==1 else f'screen-stream-{history}-30.json.gz'
            path = Path('artifacts')/(OLD+'B')/B_E/name
            report = archive.read(path)['counts']
            require(report.get('signed_unopened',0)==0 and report.get('signed_passes_saved',0)==0,
                    ('not an exhausted zero denominator',path))
            aligned,intact = report['raw_eight_distinct'],report['signed_intact']
        else:
            path = Path('research')/OLD/'referee'/'interpolation'/f'first-{width}-stream-{history}.json.gz'
            report = archive.read(path)
            counted = report['registered_group_census']['compared']
            require(report['status']=='exhausted negative' and not report['counts']['signed_cuts_pass'] and
                    all(group['exhausted'] for group in counted.values()), ('not an exhausted zero denominator',path))
            aligned,intact = (sum(group.get(label,0) for group in counted.values())
                              for label in ('aligned_eight_distinct','compatible_intact'))
        outputs.append({'history':history,'names':width,'signed_population':0,'complete_aligned_eight_distinct':aligned,
                        'complete_raw_intact_before_eight_returns':intact,'blockage_fraction':None,'archive':str(path)})
    require(sum(row['complete_aligned_eight_distinct'] for row in outputs if row['names']<34)==214247959,
            'smaller exact raw denominators changed')
    return outputs


def weight_by_history(frames):
    histories = defaultdict(list)
    for frame in frames:
        histories[frame['history']].append(frame)
    return histories


def equal_history(frames, evaluate):
    return mean(mean(evaluate(row) for row in by_history) for by_history in weight_by_history(frames).values())


def powered(q, alpha):
    if q in (0,1):
        return q
    return q**alpha


def histogram(shapes, width, knots, model):
    values = Counter()
    for shape,count in shapes:
        value = probability(width,knots,shape,model)
        if value is None:
            return None
        values[value] += count
    return tuple((value,count) for value,count in sorted(values.items()))


def estimate(values, total, alpha):
    return 1-sum(count*powered(q,alpha) for q,count in values)/total


def optimize(frames, predictors, outcome):
    """Minimize frame risk, with the two exact one-sided model limits."""
    if any(predictors[row['cell']] is None for row in frames):
        return {'status':'undefined_predictor','alpha':None,'mse':None}
    histories = weight_by_history(frames)
    cases = [(predictors[row['cell']],row['physical_pairs'],row['observed'][outcome],1/(len(histories)*len(rows)))
             for rows in histories.values() for row in rows]

    def risk(alpha):
        return sum(weight*(estimate(values,total,alpha)-y)**2 for values,total,y,weight in cases)

    high = float('inf')
    if all(all(q in (0,1) for q,_ in values) for values,_,_,_ in cases):
        return {'status':'alpha_unidentifiable_constant_predictions','alpha':None,'evaluation_alpha':1,'mse':risk(1)}
    if all(estimate(values,total,high)<=y for values,total,y,_ in cases):
        return {'status':'infinite_boundary','alpha':None,'mse':risk(high)}
    if all(estimate(values,total,0)>=y for values,total,y,_ in cases):
        return {'status':'zero_boundary','alpha':0.0,'mse':risk(0)}

    grid = tuple(i/4 for i in range(-96,97))
    scores = [risk(exp(x)) for x in grid]
    candidates = [(risk(0),0.0),(risk(high),high)]
    for i in range(1,len(grid)-1):
        if scores[i]<=scores[i-1] and scores[i]<=scores[i+1] and scores[i-1]!=scores[i+1]:
            best = minimize_scalar(lambda x:risk(exp(x)),bounds=(grid[i-1],grid[i+1]),method='bounded',options={'xatol':1e-10})
            require(best.success, 'one-parameter risk refinement did not converge')
            candidates.append((float(best.fun),exp(best.x)))
    loss,alpha = min(candidates)
    if alpha==high:
        return {'status':'infinite_boundary','alpha':None,'mse':loss}
    if not alpha:
        return {'status':'zero_boundary','alpha':0.0,'mse':loss}
    return {'status':'finite','alpha':alpha,'mse':loss}


def evaluation_alpha(fit):
    if fit['status']=='infinite_boundary':
        return float('inf')
    return fit.get('evaluation_alpha',fit['alpha'])


def fit_rows(frames, predictors, outcome):
    fit = optimize(frames,predictors,outcome)
    alpha = evaluation_alpha(fit)
    fit['per_frame_blocked_prediction'] = {row['cell']:estimate(predictors[row['cell']],row['physical_pairs'],alpha)
                                           for row in frames} if alpha is not None else None
    same_size = {row['cell']:estimate(predictors[row['cell']],row['physical_pairs'],1) for row in frames
                 if predictors[row['cell']] is not None}
    fit['unfitted_equal_history_mse'] = equal_history(frames,lambda row:(row['observed'][outcome]-same_size[row['cell']])**2) if len(same_size)==len(frames) else None
    histories = weight_by_history(frames)
    folds = []
    for history, rows in sorted(histories.items()):
        other = [row for row in frames if row['history']!=history]
        if not other:
            continue
        training = optimize(other,predictors,outcome)
        trained = evaluation_alpha(training)
        baseline = equal_history(other,lambda row:row['observed'][outcome])
        predictions = {row['cell']:estimate(predictors[row['cell']],row['physical_pairs'],trained) for row in rows
                       if trained is not None and predictors[row['cell']] is not None}
        folds.append({'held_out_history':history,'training_fit':training,'training_cells':[row['cell'] for row in other],
                      'model_predicted_blocked':predictions,'baseline_predicted_blocked':baseline,
                      'model_mse':mean((row['observed'][outcome]-predictions[row['cell']])**2 for row in rows) if len(predictions)==len(rows) else None,
                      'baseline_mse':mean((row['observed'][outcome]-baseline)**2 for row in rows)})
    fit['leave_history_out'] = {'folds':folds,
                                'model_mse':mean(row['model_mse'] for row in folds) if folds and all(row['model_mse'] is not None for row in folds) else None,
                                'baseline_mse':mean(row['baseline_mse'] for row in folds) if folds else None}
    return fit


def thresholds_at(function, floor_value, *, fixed_limit=1):
    result = {}
    for target in TARGETS:
        size = first_clear_size(function,target,floor_value)
        if size is None:
            result[str(target)] = {'names':None,'status':'no_finite_attainment' if target>=fixed_limit else 'beyond_search_cap'}
            continue
        preceding = function(size-1) if size>floor_value else None
        achieved = function(size)
        require(achieved>=target and (preceding is None or preceding<target), ('not an integer first crossing',target,size,preceding,achieved))
        result[str(target)] = {'names':size,'clear_before':preceding,'clear_at':achieved,'status':'finite'}
    return result


def limiting_clear(shape, model):
    if model=='cross_including_shared':
        return not shape[5]
    if model=='nominated_direct':
        return bool(shape[7] and shape[8])
    if model=='all_knots_direct_conditioned':
        return not shape[6]
    return True


def shape_thresholds(shapes, knots, model, alpha):
    smallest = max(shape[-1] for shape,_ in shapes)
    total = sum(count for _,count in shapes)
    limit = sum(count for shape,count in shapes if limiting_clear(shape,model))/total

    def clear(width):
        values = histogram(shapes,width,knots,model)
        return None if values is None else sum(count*powered(q,alpha) for q,count in values)/total

    return {'smallest_feasible_names_for_all_observed_shapes':smallest,'fixed_distinct_old_knots':knots,
            'limiting_clear':limit,'thresholds':thresholds_at(clear,smallest,fixed_limit=limit)}


def control_projection(source, axes):
    axes = tuple(sorted(set(axes)))
    clauses = [tuple(sign*(v+1) for v in row) for row in source.base for sign in (-1,1)]
    with Glucose4(bootstrap_with=clauses) as board:
        words = [bits for bits in product((0,1),repeat=len(axes)-1)
                 if board.solve(assumptions=[-(axes[0]+1),*((v+1)*(2*b-1) for v,b in zip(axes[1:],bits,strict=True))])]
    return {'axes':axes,'possible_words':2*len(words),'total_words':1<<len(axes)}


def fixture_controls(arch, frames):
    path = Path('artifacts')/(OLD+'B')/B_E/'screen-seek-paired-positive-fixture-first-signed-CC.json.gz'
    known = arch.read(path)
    source = Source(known['base'],range(known['n']))
    candidate, = known['passing_candidates']
    parts = [part_from_proof({'parents':[part],'signed_original_pins':part['original_pins'],'physical_variant_indices':[i]},source)
             for i,part in zip(candidate['physical_variant_indices'],candidate['parents'],strict=True)]
    test = Comparison(source)
    test.compare(*parts,True,ref=[str(path),candidate['case_id']])
    tally = test.report()['statistics']['all']
    projection = control_projection(source,[u for u,_ in candidate['signed_original_pins']])
    require(not tally['counts']['any_hidden_to_other'] and projection['possible_words']==projection['total_words'],
            'the disjoint-copy reference was not separately free')
    outputs = [{'fixture':'disjoint copy','archived_case':candidate['case_id'],'projection':projection,
                'measured_hidden_cross':False,'older_certificate':None}]
    for cell in ('d3-0-51','d3-2-51','d3-2-thinned','d3-0-thinned'):
        frame,_shapes,data = frames[cell]
        selected = [example for grade,a,b,_force,example in data['results']['examples'] if grade=='full']
        if not selected:
            continue
        source,_,_ = old_draws(arch,frame['history'],frame['denominators']['target'])
        for example in selected:
            actual = control_projection(source,sum(example['retained_originals'],[]))
            require(actual['possible_words']==actual['total_words'], ('an archived native-original full case failed readback',cell))
            outputs.append({'fixture':'originally full native archived pair','cell':cell,'archive_reference':example['raw_archive_ref'],
                            'projection':actual,'measured_hidden_cross':any(t['cross_hidden_names'] for t in example['directions']),
                            'older_certificate':None})
    return outputs


def exclusive_supplement(arch, frames):
    """Add exact blocker crosses outside the sole shared name where they differ."""
    saved = Rollup.record
    output = {}
    for cell,(frame,_shapes,data) in frames.items():
        counts = frame['counts']
        if not counts['some_shared_hidden']:
            output[cell] = {'all':frame['directional_overlap_by_blocker']}
            continue
        require(frame['depth']==4,'a signed depth-three cell also has shared-only hits')
        rollups = defaultdict(Counter)

        def record(self,panel,category,left,right,observed,placement):
            rollups[self][(bool(left['exclusive_cross_hidden_names']),bool(right['exclusive_cross_hidden_names']),category)] += 1
            return saved(self,panel,category,left,right,observed,placement)

        Rollup.record = record
        try:
            _, comparison, _ = d4_new(arch) if cell=='d4-2-thinned-additions' else d4_old(arch,frame['history'],frame['denominators']['target'])
        finally:
            Rollup.record = saved
        output[cell] = {label:[[a,b,block,n] for (a,b,block),n in sorted(rollups[rollup].items())]
                        for label,rollup in comparison.statistics.items()}
        for label,rows in output[cell].items():
            expected = data['results']['statistics'][label]
            require(sum(n for _,_,_,n in rows)==expected['physical_pairs'] and
                    sum(n for a,b,_,n in rows if a or b)==expected['counts'].get('some_exclusive_hidden_to_other',0),
                    ('the exclusive confirmations changed the physical counts',cell,label))
    return output


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=OUT/'collision_summary.json.gz')
    args = parser.parse_args()
    started = perf_counter()
    frames,chunks,previous,archive,design = load_frames()
    trace = RES_D/'trace_51.json'
    traced = archive.read(trace)
    partial = Path('artifacts')/(OLD+'B')/B_E/'grouped_stream2_51_partial.json.gz'
    prefix = archive.read(partial)
    require(not prefix['fully_classified_signed_menu'], 'the old capped prefix is not representative of a complete role census')
    receipt = {'frames':{cell:row for cell,(row,_,_) in frames.items()},'physical_receipts':chunks,
               'design_seal':design.seal,'source_seal':archive.seal,'registration_sha256':design.reads,
               'zero_signed_frames':exhausted_small_frames(archive,previous),
               'selected_replay_not_a_population_rate':{'archive':str(trace),'population_denominator':None,
                    'retained_bounds':[traced['stages'][0]['retained_birth'],traced['stages'][-1]['retained_birth']],
                    'appearing_bounds':[traced['stages'][0]['appearing'],traced['stages'][-1]['appearing']],
                    'first_lawful_retained_birth':traced['first_legal_retained_birth'],'scope':traced['scope']},
               'earlier_capped_51_census':{'archive':str(partial),'stop':prefix['stop'],'exact_signed_population':None,
                    'raw_group_edge_denominator':prefix['entire_group_edge_denominator'],
                    'measured_prefix':prefix['last_completed_emitted_prefix'],'used_for_fit':False},
               'new_physical_growth_proposals':0}
    receipt['exclusive_directions_by_blocker'] = exclusive_supplement(archive,frames)
    receipt['control_projections'] = fixture_controls(archive,frames)
    aliases = {}
    for history in (0,2):
        row,shapes,_ = frames[f'd3-{history}-39']
        old, = [r for r in previous if r['size']==36 and r['stream']==history]
        require(old['signed']==row['physical_pairs'] and old['fraction']==row['observed']['any_blocked'], 'transported 36-name margin changed')
        aliases[f'd3-{history}-36'] = {'physical_receipt':row['cell'],'physical_pairs':old['signed'],'names':36,'knots':row['knots']-1,
                                      'observed':row['observed'],'fit_weight':0,
                                      'hypothetical_clear_probability':{model:1-estimate(hist,row['physical_pairs'],1) for model in PREDICTORS
                                          if (hist:=histogram(shapes,36,row['knots']-1,model)) is not None}}
    transport_proof = Path('proofs')/(OLD+'T')/(OLD+'T-P001_isolated_original')/'proof.md'
    archive.blob(transport_proof)
    receipt['transported_aliases'] = aliases
    receipt['transport_authority'] = str(transport_proof)

    models = {}
    for cell,(row,shapes,_) in frames.items():
        models[cell] = {model:histogram(shapes,row['names'],row['knots'],model) for model in FITTED}
        for model,distribution in models[cell].items():
            if distribution is not None:
                require(isclose(1-estimate(distribution,row['physical_pairs'],1),row['predicted_clear_at_recorded_size'][model],abs_tol=1e-12),
                        ('shape-probability weighting changed at the measured width',cell,model))
    primary_frames = list(receipt['frames'].values())
    fitting_groups = {'eight_cause_all':[r for r in primary_frames if r['depth']==3],
                      'eight_cause_native':[r for r in primary_frames if r['depth']==3 and r['denominators']['target']!='thinned'],
                      'eight_cause_thinned':[r for r in primary_frames if r['depth']==3 and r['denominators']['target']=='thinned'],
                      'sixteen_cause_old_old':[r for r in primary_frames if r['depth']==4 and r['denominators']['target']!='thinned-additions'],
                      'sixteen_cause_new_involving':[receipt['frames']['d4-2-thinned-additions']]}
    fits = {label:{'included_cells':[row['cell'] for row in rows],
                   'outcomes':{outcome:{model:fit_rows(rows,{c:p[model] for c,p in models.items()},outcome) for model in FITTED}
                               for outcome in ('any_blocked','direct')}} for label,rows in fitting_groups.items()}
    receipt['fits'] = fits
    receipt['simple_thresholds'] = {f'{hidden}_hidden_{measured}_measured_{mode}':{
        'thresholds':thresholds_at(lambda n:basic(n,measured,hidden,replacement=(mode=='with_replacement')),max(measured,hidden)),
        'clear_on_recorded_widths':{n:basic(n,measured,hidden,replacement=(mode=='with_replacement')) for n in (34,36,39,51,80,81)}}
        for hidden,measured in ((16,20),(8,20),(8,10)) for mode in ('without_replacement','with_replacement')}

    for cell,(row,shapes,_) in frames.items():
        label = 'eight_cause_all' if row['depth']==3 else ('sixteen_cause_new_involving' if cell.endswith('additions') else 'sixteen_cause_old_old')
        selected = fits[label]['outcomes']
        row['relabelling_thresholds'] = {'unfitted':{model:shape_thresholds(shapes,row['knots'],model,1)
                                                   for model in ('cross_including_shared','cross_exclusive','nominated_direct')}}
        for outcome,model in (('any_blocked','cross_including_shared'),('any_blocked','nominated_direct'),
                              ('direct','nominated_direct'),('direct','all_knots_direct_conditioned')):
            fit = selected[outcome][model]
            alpha = evaluation_alpha(fit)
            row['relabelling_thresholds'][f'fitted_{outcome}_{model}'] = {'fit_status':fit['status'],'alpha':fit['alpha'],
                'model_curve':shape_thresholds(shapes,row['knots'],model,alpha) if alpha is not None and alpha!=float('inf') and fit['status']!='alpha_unidentifiable_constant_predictions' else None}
    receipt['additional_source_sha256'] = archive.reads
    receipt['fit_parameters'] = {'weight':'equal histories, equal distinct frames within history, equal physical spellings within frame',
                                 'loss':'squared frame error','observed_rate':'blocked physical spellings divided by classified frame',
                                 'estimate':'1 - mean(q_clear**alpha)','exponent_domain':'0 through infinity, with one-sided limits',
                                 'search':'log alpha -24..24 by 0.25, locally refine with bounded scalar optimization, compare both exact limits',
                                 'held_out_baseline':'mean of training history means','size_limit':10**12,
                                 'size_interpretation':'hypothetical available labels at fixed observed role mixture and fixed old knot count'}
    receipt['fit_code_sha256'] = sha256((HERE/'fit_prediction.py').read_bytes()).hexdigest()
    receipt['elapsed_seconds'] = perf_counter()-started
    receipt['peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    sha = publish(args.output,receipt)
    print(json.dumps({'output':str(args.output),'sha256':sha,'elapsed_seconds':receipt['elapsed_seconds'],
                      'peak_rss_kib':receipt['peak_rss_kib'],'cells':len(frames)},sort_keys=True))


if __name__=='__main__':
    main()
