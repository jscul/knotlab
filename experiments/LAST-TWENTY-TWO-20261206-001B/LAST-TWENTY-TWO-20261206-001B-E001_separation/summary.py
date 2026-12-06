"""Compare archived separation, hidden names and size by whole lower history."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

from job import CELL_ORDER, HERE, OUT, ROOT, publish, study_inputs
from archive import ART_D, RES_D, old_draws
from collision import require
from incidence import FLAGS


MODELS = ('required_knots_separated','retained_measurements_separated','no_hidden_measurement_after_fixing',
          'no_hidden_measurement_including_fixed','no_shared_hidden_identity',
          'short_direct_certificate','short_direct_or_two_certificate','nearest_original_name_count','history_mean')


def blob(path):
    data = path.read_bytes()
    return json.loads(decompress(data)),{'file':str(path.relative_to(ROOT)),'sha256':sha256(data).hexdigest()}


def tables(raw, previous):
    result = raw['results']
    combos = defaultdict(Counter)
    for _fixed, grade, flags, count in result['groups_by_shared_original_grade_flags']:
        known = dict(zip(result['flag_order'],flags,strict=True))
        y = grade=='full'
        facts = {'required_knots_separated':known['required_knots_separated'],
                 'retained_measurements_separated':known['retained_measurements_separated'],
                 'no_hidden_measurement_after_fixing':not known['hidden_measured_by_other_exclusive'],
                 'no_hidden_measurement_including_fixed':not known['hidden_measured_by_other'],
                 'short_direct_certificate':grade=='direct','short_direct_or_two_certificate':grade in ('direct','two')}
        for feature, value in facts.items():
            combos[feature][value,y] += count
    total = result['compared_roles']
    outcomes = Counter()
    for _r, grade, _v, count in result['groups_by_shared_original_grade_flags']:
        outcomes[grade] += count
    require(sum(outcomes.values())==total,'bad archive exposure total')
    if raw['depth']==3:
        require(previous['signed']==total and total-previous['blocked']==outcomes['full'],'changed eight-cause original completeness')
        zero = previous['without_shared_original']['0']
        categories = combos['no_shared_hidden_identity']
        categories[False,True] = zero['signed']-zero['blocked']
        categories[False,False] = zero['blocked']
        categories[True,True] = outcomes['full']-categories[False,True]
        categories[True,False] = total-outcomes['full']-categories[False,False]
        require(min(categories.values())>=0 and sum(categories.values())==total,'bad earlier hidden-identity margin')
    return dict(outcomes),dict(combos)


def read_frames(archive):
    previous = archive.read(RES_D/'size_and_steps.json')
    earlier = {(row['stream'],row['size']):row for row in previous}
    observed,combos,references = {},{},{}
    for cell in CELL_ORDER:
        raw,ref = blob(OUT/f'{cell}.json.gz')
        references[cell] = ref
        history = raw['frame']['history']
        target = raw['frame']['target']
        is_d3 = raw['depth']==3
        start = earlier[history,raw['names']] if is_d3 else None
        total = raw['results']['compared_roles']
        if cell=='d3-1-34':
            origin = archive.read(RES_D/'referee/complete_34.json.gz')['source']
            raw_eligible = sum(row['eight_distinct'] for row in archive.read(RES_D/'referee/complete_34.json.gz')['by_family'].values())
        elif cell=='d3-2-39':
            origin = archive.read(ART_D/'group_distance_2_39.json.gz')['source_receipt']
            raw_eligible = raw['frame']['complete_aligned_eight_distinct']
        else:
            _,record,_ = old_draws(archive,history,'thinned' if target=='thinned-additions' else target)
            origin = record['base_source']
            raw_eligible = raw['frame'].get('complete_aligned_eight_distinct')
        outcomes,features = tables(raw,start)
        observed[cell] = {'cell':cell,'depth':raw['depth'],'history':history,'target':target,'names':raw['names'],'knots':raw['knots'],
                          'seed':start['seed'] if is_d3 else origin['seed'],'original_source':origin,
                          'all_aligned_eight_distinct':raw_eligible,'compared_roles':total,'earlier_archive_frame':raw['frame'],
                          'original_full_fraction':outcomes.get('full',0)/total,'grade_counts_of_compared_roles':outcomes,
                          'grade_counts_of_archive_population':raw['results']['population_grade_counts'],
                          'features':{name:[[x,y,count] for (x,y),count in sorted(groups.items()) if count] for name,groups in features.items()},
                          'observed_shared_originals':len(raw['results']['component_original_indices_by_fixed_index']),
                          'fixed_names_with_one_component':sum(len(parts)==1 for parts in raw['results']['component_original_indices_by_fixed_index'].values()),
                          'elapsed_s':raw['elapsed_s'],'peak_rss_kib':raw['peak_rss_kib']}
        combos[cell] = features
    return observed,combos,references,previous


def history_groups(frames):
    result = defaultdict(list)
    for frame in frames:
        result[frame['history']].append(frame)
    return result


def history_mean(frames):
    histories = history_groups(frames)
    return mean(mean(frame['original_full_fraction'] for frame in rows) for rows in histories.values())


def measured_support(train, model, combos):
    combined = Counter()
    for rows in history_groups(train).values():
        for row in rows:
            pairs = combos[row['cell']][model]
            scale = 1/(len(rows)*row['compared_roles'])
            for key,count in pairs.items():
                combined[key] += scale*count
    return {value:combined[value,True]/total for value in (False,True)
            if (total:=sum(combined[value,y] for y in (True,False)))}


def evaluate(frames, model, combos):
    folds = []
    is_binary = model not in ('nearest_original_name_count','history_mean')
    for history,testing in sorted(history_groups(frames).items()):
        training = [row for row in frames if row['history']!=history]
        if not training:
            return {'folds':[],'role_brier':None,'mean_fraction_squared_error':None,'status':'no_other_history'}
        baseline = history_mean(training)
        weights = measured_support(training,model,combos) if is_binary else None
        results = []
        for row in testing:
            exposed = row['compared_roles']
            used_fallback = 0
            closest = None
            if is_binary:
                categories = combos[row['cell']][model]
                guesses = {value:weights.get(value,baseline) for value in (False,True)}
                rate = sum(guesses[value]*n for (value,_),n in categories.items())/exposed
                brier = sum((guesses[value]-y)**2*n for (value,y),n in categories.items())/exposed
                used_fallback = sum(n for (value,_),n in categories.items() if value not in weights)
            else:
                rate = baseline
                if model=='nearest_original_name_count':
                    dif = min(abs(row['names']-t['names']) for t in training)
                    nearest = [t for t in training if abs(row['names']-t['names'])==dif]
                    closest = [t['cell'] for t in nearest]
                    rate = mean(t['original_full_fraction'] for t in nearest)
                observed = row['original_full_fraction']
                brier = (1-rate)**2*observed+rate**2*(1-observed)
            results.append({'test_frame':row['cell'],'test_roles':exposed,'predicted_fraction':rate,'role_brier':brier,
                            'mean_fraction_squared_error':(rate-row['original_full_fraction'])**2,
                            'test_roles_using_fallback':used_fallback,'nearest_training_frames':closest})
        folds.append({'held_history':history,'training_frames':[h['cell'] for h in training],
                      'training_model_support':None if weights is None else [[value,p] for value,p in sorted(weights.items())],
                      'training_history_mean':baseline,'tests':results,
                      'role_brier':mean(r['role_brier'] for r in results),
                      'mean_fraction_squared_error':mean(r['mean_fraction_squared_error'] for r in results)})
    support = ({flag for row in frames for (flag,_),n in combos[row['cell']][model].items() if n} if is_binary else None)
    return {'status':'constant_binary_feature' if support is not None and len(support)==1 else 'held_history_comparison',
            'observed_binary_categories':sorted(support) if support is not None else None,'folds':folds,
            'role_brier':mean(fold['role_brier'] for fold in folds),
            'mean_fraction_squared_error':mean(fold['mean_fraction_squared_error'] for fold in folds)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--runner',type=Path,required=True,help='directory with the shared runner completion state')
    args = parser.parse_args()
    design, archive = study_inputs()
    observed,combos,refs,old = read_frames(archive)
    controlled,control_ref = blob(OUT/'controls.json.gz')
    all_d3 = [frame for frame in observed.values() if frame['depth']==3]
    cohorts = {'all_mixed_signed_frames':all_d3,'native_only':[row for row in all_d3 if row['target']!='thinned'],
               'thinned_only':[row for row in all_d3 if row['target']=='thinned']}
    fits = {name:{model:evaluate(rows,model,combos) for model in MODELS} for name,rows in cohorts.items()}
    for group in fits.values():
        baseline = group['history_mean']
        for report in group.values():
            if report['status']=='constant_binary_feature':
                require(abs(report['role_brier']-baseline['role_brier'])<1e-12,'constant feature must recover the training history mean')

    timer = (args.runner/'state.json').read_bytes()
    status = json.loads(timer)
    require(status['complete'] and status['counts']['ok']==len(CELL_ORDER), 'the full component run did not complete cleanly')
    runner = [json.loads(line) for line in (args.runner/'results.jsonl').read_text().splitlines()]
    require(len(runner)==len(CELL_ORDER) and all(row['result']['sha256']==refs[row['case']]['sha256'] for row in runner),
            'a component receipt differs from its timed run')
    ancillary = {'original_36_aliases':[{'history':row['stream'],'names':36,'same_roles_and_component_flags_as':f"d3-{row['stream']}-39",
                                         'weight':0,'signed':row['signed']} for row in old if row['size']==36],
                 'earlier_complete_zero_signed':[{'history':row['stream'],'names':row['size'],'original_open_fraction':None}
                                                for row in old if row['signed']==0]}
    data = {'design_seal':design.seal,'source_seal':archive.seal,'new_physical_proposals':0,'original_archives_sha256':archive.reads,
            'fit_rule':'equal histories, equal distinct frames within history, physical-spelling weights within frame',
            'binary_unseen_category':'substitute training history mean',
            'nearest_size':'closest other-history number of appearing originals, tie mean over distinct frames',
            'sample_depth4':'midpoint eligible positions, exclusively an all-failing diagnostic',
            'source_frame_observations':observed,'fit_comparisons':fits,'alias_and_empty_groups':ancillary,
            'control_input':control_ref,'control_flags':controlled['certified_paid_comparison']['paid_stage_flag_counts'],
            'timed_runner':{'job':json.loads((args.runner/'job.json').read_bytes()),'state':status,'results':runner},
            'frames':refs,'analysis_sha256':sha256((HERE/'summary.py').read_bytes()).hexdigest()}
    receipt = publish(OUT/'summary.json.gz',data)
    print(json.dumps(receipt|{'frames':len(observed),'population_roles':sum(x['compared_roles'] for x in observed.values() if x['depth']==3),
                             'depth4_diagnostic':sum(x['compared_roles'] for x in observed.values() if x['depth']==4)},sort_keys=True))


if __name__=='__main__':
    main()
