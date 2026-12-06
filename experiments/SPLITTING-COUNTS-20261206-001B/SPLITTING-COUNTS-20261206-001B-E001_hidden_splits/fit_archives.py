"""Reconcile exact split counts and held-history prediction losses."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from gzip import decompress
from hashlib import sha256
import json
from statistics import mean

from score_archive import FRAMES, CONTROLLED, D4_COUNTS, HERE, LAST_OUT, OUT, ROOT, inputs, publish, require
from calibrate import all_five, canonical_copies, explicit_fixtures


BINS = ('0','1','2','3+','infinite')
PAID = 'existence_witness'
REFUSED = 'exact_whole_family_refusal'
UNKNOWN = 'bounded_negative_unopened_spellings_remain'


def bucket(value):
    if value=='infinite':
        return value
    return str(value) if value<3 else '3+'


def rational(value):
    return None if value is None else {'fraction':str(value),'value':float(value)}


def census_path(cell):
    path = OUT/f'{cell}.json.gz'
    raw = path.read_bytes()
    return json.loads(decompress(raw)),{'path':str(path.relative_to(ROOT)),'sha256':sha256(raw).hexdigest()}


def rounded_hist(data):
    return {category:{'full':data[category,True],'blocked':data[category,False]} for category in BINS}


def new_counters(raw):
    model = defaultdict(Counter)
    for h,p,ground,count in raw['results']['strata_hidden_protected_outcome_encounters']:
        y = ground=='full'
        model['hidden_count'][bucket(h),y] += count
        model['protected_count'][bucket(p),y] += count
        model['direct_cross_measured_contact'][str(p=='infinite'),y] += count
    return model


def previous_comparators(archive,cell):
    previous = archive.read(LAST_OUT/f'{cell}.json.gz')['results']
    h_index = previous['flag_order'].index('hidden_measured_by_other_exclusive')
    independent = Counter()
    for _r,grade,flags,count in previous['groups_by_shared_original_grade_flags']:
        independent[str(flags[h_index]),grade=='full'] += count
    return independent


def paid_from(raw):
    details = []
    signatures = raw['results']['signature_inventory']
    for identity,i,_grade,ref,mark,_scopes in raw['results']['occurrences'] or ():
        if mark is None:
            continue
        record = signatures[i]
        details.append({'role_identity':identity,'archived_ref':ref,'case_id':mark['case_id'],
                        'disposition':mark['disposition'],'hidden_count':record['minimum_hidden'],
                        'protected_count':record['protected_endpoints'],'signature_index0':i})
    return details


def read(archive,design):
    frames,payments,references = {},{},{}
    known_margins = archive.read(LAST_OUT/'summary.json.gz')['source_frame_observations']
    for cell in FRAMES:
        raw,ref = census_path(cell)
        old = known_margins[cell]
        features = new_counters(raw)
        frame = raw['frame']
        roles = raw['results']['physical_encounters']
        successes = sum(n for (_feature,y),n in features['hidden_count'].items() if y)
        require(raw['design_seal']==design.seal and raw['archive_seal']==archive.seal and not raw['new_growth_proposals'],
                ('wrong evidence boundary in receipt',cell))
        require(roles==sum(features['hidden_count'].values())==sum(features['protected_count'].values()),
                ('incorrect role total in count bins',cell))
        if cell.startswith('d3'):
            require(roles==old['compared_roles'] and successes==old['grade_counts_of_compared_roles'].get('full',0),
                    ('original archived enrollment changed',cell))
            features['fixed_shared_hidden_overlap'] = previous_comparators(archive,cell)
            require(sum(features['fixed_shared_hidden_overlap'].values())==roles,'old overlap frame has changed sample weighting')
        else:
            require(roles==D4_COUNTS[cell] and successes==0,'the finite depth-four banks are exclusively blocked')
        if cell in CONTROLLED:
            payments[cell] = paid_from(raw)
            require(len(payments[cell])==CONTROLLED[cell]==successes,'missing controlled original-full case')
        references[cell] = ref
        frames[cell] = {'cell':cell,'history':frame['history'],'target':frame['target'],'names':raw['names'],'roles':roles,
                        'distinct_measured_pairs':raw['results']['distinct_measured_role_pairs'],'positive':successes,
                        'features':features,'exact_result':raw['results']['strata_hidden_protected_outcome_encounters'],
                        'earlier_frame':old['original_source'],'elapsed_s':raw['elapsed_s'],'peak_rss_kib':raw['peak_rss_kib']}
        require(not features['protected_count']['0',True] and not features['protected_count']['0',False],
                ('a native original pair unexpectedly has no connecting route with protected endpoints',cell))
    require(sum(frames[c]['roles'] for c in frames if c.startswith('d3'))==3143048 and
            sum(frames[c]['roles'] for c in frames if c.startswith('d4'))==61096,'archived physical totals changed')
    return frames,payments,references


def by_history(frames):
    out = defaultdict(list)
    for row in frames:
        out[row['history']].append(row)
    return out


def avg_history(frames,operate):
    return mean(mean(operate(row) for row in distinct) for distinct in by_history(frames).values())


def rate(row):
    return Fraction(row['positive'],row['roles'])


def train(rows,feature):
    aggregate = Counter()
    for stages in by_history(rows).values():
        for row in stages:
            total = len(stages)*row['roles']
            for tag,n in row['features'][feature].items():
                aggregate[tag] += Fraction(n,total)
    return {k:aggregate[k,True]/m for k,_ in aggregate if (m:=aggregate[k,True]+aggregate[k,False])}


def run_folds(frames,model):
    folds = []
    for history,testing in sorted(by_history(frames).items()):
        fitted = [row for row in frames if row['history']!=history]
        if not fitted:
            return {'identified':False,'status':'no_other_eligible_training_history','role_brier':None,
                    'open_fraction_squared_error':None,'folds':[]}
        baseline = avg_history(fitted,rate)
        binned = model not in ('history_mean','nearest_size')
        trained = train(fitted,model) if binned else {}
        details,briers,stage_errors = [],[],[]
        for row in testing:
            missing = Counter()
            nearest = None
            if binned:
                exposed = row['features'][model]
                pred = sum(trained.get(k,baseline)*n for (k,_y),n in exposed.items())/row['roles']
                brier = sum((trained.get(k,baseline)-y)**2*n for (k,y),n in exposed.items())/row['roles']
                for (k,_),n in exposed.items():
                    if k not in trained:
                        missing[k] += n
            else:
                pred = baseline
                if model=='nearest_size':
                    best = min(abs(f['names']-row['names']) for f in fitted)
                    buckets = [f for f in fitted if abs(f['names']-row['names'])==best]
                    pred = mean(map(rate,buckets))
                    nearest = [r['cell'] for r in buckets]
                brier = rate(row)*(1-pred)**2+(1-rate(row))*pred**2
            error = (pred-rate(row))**2
            briers.append(brier)
            stage_errors.append(error)
            details.append({'cell':row['cell'],'predicted_rate':rational(pred),'brier':rational(brier),
                            'frame_error':rational(error),'unseen_class_counts':dict(missing),'closest_training_cells':nearest})
        folds.append((mean(briers),mean(stage_errors),{'held_history':history,'training_cells':[r['cell'] for r in fitted],
                      'fitted_bin_rates':{k:rational(p) for k,p in trained.items()},'training_history_mean':rational(baseline),
                      'tested':details}))
    exposed = sorted({k for row in frames for (k,_),n in row['features'][model].items() if n}) if binned else None
    return {'identified':True,'role_brier':rational(mean(row[0] for row in folds)),
            'open_fraction_squared_error':rational(mean(row[1] for row in folds)),'class_support':exposed,
            'constant_single_class':exposed is not None and len(exposed)==1,'folds':[row[2] for row in folds]}


def judge(fits,feature):
    candidate = fits[feature]
    baseline = fits['history_mean']
    if not (candidate['identified'] and baseline['identified']):
        return {'status':'unidentified'}
    comparisons = {}
    for field in ('role_brier','open_fraction_squared_error'):
        delta = Fraction(candidate[field]['fraction'])-Fraction(baseline[field]['fraction'])
        comparisons[field] = {'candidate_minus_baseline':rational(delta),'strict_improvement':delta<0}
    count = sum(row['strict_improvement'] for row in comparisons.values())
    return {'status':('kill_neither_error_improves','mixed_one_error_improves','survives_both_errors_improve')[count],
            'compared':comparisons}


def model_set(rows,inputs):
    fits = {name:run_folds(rows,name) for name in inputs}
    return {'cases':[row['cell'] for row in rows],'fits':fits,
            'hidden_count_vs_baseline':judge(fits,'hidden_count'),'protected_count_vs_baseline':judge(fits,'protected_count')}


def paid_sensitivity(frames,payments):
    rows,dispositions = [],{}
    for cell,outcomes in payments.items():
        counts = Counter(r['disposition'] for r in outcomes)
        base = frames[cell]
        features = defaultdict(Counter)
        counts_by_bin = defaultdict(Counter)
        for r in outcomes:
            result = r['disposition']
            for model in ('hidden_count','protected_count'):
                key = bucket(r[model])
                counts_by_bin[model][key,result] += 1
                if result!=UNKNOWN:
                    features[model][key,result==PAID] += 1
            if result!=UNKNOWN:
                features['direct_cross_measured_contact'][str(r['protected_count']=='infinite'),result==PAID] += 1
        dispositions[cell] = {'counts':dict(counts),'case_count':len(outcomes),'identified_comparison':[counts[PAID],counts[REFUSED]],
                              'sharp_range_on_all_case_availability':[rational(Fraction(counts[PAID],len(outcomes))),
                                  rational(Fraction(counts[PAID]+counts[UNKNOWN],len(outcomes)))],
                              'feature_counts_by_disposition':{name:[[a,b,n] for (a,b),n in sorted(v.items())] for name,v in counts_by_bin.items()}}
        rows.append({'cell':cell,'history':base['history'],'names':base['names'],'features':features,
                     'roles':counts[PAID]+counts[REFUSED],'positive':counts[PAID]})
    total = Counter(r['disposition'] for case in payments.values() for r in case)
    require((total[PAID],total[REFUSED],total[UNKNOWN])==(214,521,146),'changed exact earlier paid dispositions')
    fitted = model_set(rows,('hidden_count','protected_count','direct_cross_measured_contact','nearest_size','history_mean'))
    return {'known_comparisons':735,'bounded_outcome_omitted_from_fit':146,'histories_with_no_usable_case':[1],
            'selectively_conditioned_on_original_full':True,'by_frame_dispositions':dispositions,'comparison':fitted,
            'case_rows':payments,'cohort_paid_availability_range':[rational(Fraction(214,881)),rational(Fraction(360,881))]}


def final_rows(frames):
    output = {}
    for cell,row in frames.items():
        view = {k:v for k,v in row.items() if k!='features'}
        view['model_bins'] = {feature:rounded_hist(row['features'][feature]) for feature in ('hidden_count','protected_count')}
        view['all_model_margins'] = {feature:[[k,y,n] for (k,y),n in sorted(counts.items())] for feature,counts in row['features'].items()}
        output[cell] = view
    return output


def main(seal):
    design,archive = inputs(seal)
    frames,payments,references = read(archive,design)
    d3 = [row for cell,row in frames.items() if cell.startswith('d3')]
    methods = ('hidden_count','protected_count','fixed_shared_hidden_overlap','direct_cross_measured_contact','nearest_size','history_mean')
    fits = {cohort:model_set(rows,methods) for cohort,rows in (
        ('all_seven',d3),('native_only',[r for r in d3 if r['target']!='thinned']),('thinned_only',[r for r in d3 if r['target']=='thinned']))}
    for cohort in fits.values():
        baseline = cohort['fits']['history_mean']
        for model in cohort['fits'].values():
            if model.get('constant_single_class'):
                require(model['role_brier']==baseline['role_brier'] and model['open_fraction_squared_error']==baseline['open_fraction_squared_error'],
                        'a constant class cannot differ from the training-history mean')
    payload = {'design_seal':design.seal,'archive_seal':archive.seal,'frames':references,'source_sha256':archive.reads,
               'new_physical_growth_proposals':0,'original_word_fits':fits,'paid_secondary':paid_sensitivity(frames,payments),
               'observations':final_rows(frames),'calibration':{'independently_checked_five_name_cases':all_five(),
                   'small_fixtures':explicit_fixtures(),**canonical_copies(ROOT,archive.seal)},
               'rules':{'training':'equal lower histories and distinct frames, physical spellings within frame',
                        'empty_training_bin':'training history mean', 'comparison_arithmetic':'exact fractions',
                        'literal_only':'undefined when all measured names are deleted and no terminals are attached',
                        'depth_four_is_exhaustive_failure_only':True,'transport_aliases_have_zero_extra_weight':[36,36],
                        'no_signed_frames_have_undefined_rates':True},
               'code_sha256':{name:sha256((HERE/name).read_bytes()).hexdigest() for name in ('fit_archives.py','calibrate.py','splitting.py','score_archive.py')}}
    path = OUT/'summary.json.gz'
    print(json.dumps({'path':str(path.relative_to(ROOT)),'sha256':publish(path,payload),'all_seven_hidden':fits['all_seven']['hidden_count_vs_baseline'],
                      'all_seven_protected':fits['all_seven']['protected_count_vs_baseline']},sort_keys=True),flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--seal',required=True)
    main(parser.parse_args().seal)
