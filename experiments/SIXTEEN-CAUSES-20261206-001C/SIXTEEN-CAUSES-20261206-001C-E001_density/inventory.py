"""Bind observed archived lower prefixes and their existing screen authority."""

from fractions import Fraction
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
import re
from subprocess import check_output

from scipy.special import betaincinv

from predict import Frame

OLD = 'GROWN-LOWER-SUPPLY-20261206-001'
RESEARCH_ROOT = Path('research') / OLD
RESEARCH_D = Path('research') / (OLD+'D')
ART_B = Path('artifacts') / (OLD+'B') / (OLD+'B-E001_size_and_supply')
ART_D = Path('artifacts') / (OLD+'D') / (OLD+'D-E001_older_words')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


class Archive:
    def __init__(self, root, old_seal):
        self.root = root
        self.seal = check_output(['git', 'rev-parse', f'{old_seal}^{{commit}}'], cwd=root).decode().strip()
        self.sha = {}

    def read(self, path):
        blob = self.blob(path)
        path = Path(path)
        return json.loads(decompress(blob) if path.suffix == '.gz' else blob)

    def blob(self, path):
        blob = check_output(['git', 'show', f'{self.seal}:{path}'], cwd=self.root)
        self.sha[str(path)] = sha256(blob).hexdigest()
        return blob

    def hash(self, path):
        key = str(path)
        if key not in self.sha:
            self.blob(path)
        return self.sha[key]


def numbers(roster):
    names = sorted({v for row in roster for v in row})
    numbering = {name: i for i, name in enumerate(names)}
    compact = [tuple(numbering[u] for u in row) for row in roster]
    distinct = len({tuple(sorted(row)) for row in roster})
    return names, len(roster), distinct, digest(roster), digest(compact)


def coordinate(stream, age, regime='native'):
    return f'{stream}/{regime}/{age}'


def row_for(stream, seed, age, status, regime, roster):
    names, rows, distinct, physical_sha, compact_sha = numbers(roster)
    n = len(names)
    return {'id': coordinate(stream, age, regime), 'stream': stream, 'seed': seed, 'growth_outcome': status,
            'retained_birth': age, 'regime': regime, 'appearing_names': n, 'retained_roster_rows': rows,
            'different_physical_knots': distinct, 'duplicate_physical_rows': rows-distinct,
            'distinct_per_name': str(Fraction(distinct,n)), 'retained_rows_per_name': str(Fraction(rows,n)),
            'physical_sha256': physical_sha, 'compact_sha256': compact_sha, 'originals': names,
            'screen_attempts': [], 'paid_witnesses': [], 'blocked_fraction_observation': None}


def snapshot_rows(snapshot):
    names = snapshot['physical_name_for_original_index']
    return tuple(tuple(names[v] for v in law) for law in snapshot['roster'])


def build_growth(archive):
    cells, first, thinned, streams = {}, {}, {}, {}
    for stream in range(3):
        source = ART_B / f'growth-{stream}.json'
        tape = archive.read(source)
        committed = tuple(map(tuple, tape['all_retained_raw_knots']))
        size = len(committed)
        require(size == tape['retained_count'] and tape['stream'] == stream and size > 0, 'failed literal retained trajectory')
        native = []
        for age, _ in enumerate(committed, 1):
            row = row_for(stream, tape['seed'], age, tape['outcome'], 'native', committed[:age])
            cells[row['id']] = row
            n = row['appearing_names']
            row['first_attainment_of_exact_size'] = (stream, n) not in first
            first.setdefault((stream,n), row['id'])
            native.append(row)
        for start, end, unit in tape['successfully_retained_units']:
            for row in native[start:end]:
                row['retained_unit'] = unit
                row['unit_first_row_1based'] = start+1
                row['unit_last_row_1based'] = end
        require(all('retained_unit' in row for row in native), 'a retained row lacks its successful unit')
        for snap in tape['snapshots']:
            roster = snapshot_rows(snap)
            age = snap['birth_count']
            if snap['state'] == 'retained chronological prefix':
                take = native[age-1]
                require(roster == committed[:age], 'checkpoint does not preserve chronological prefix')
            else:
                require(tape['outcome'] == 'complete' and snap['target_sizes'] == ['thinned'], 'changed thinning regime')
                rows_left = iter(enumerate(committed, 1))
                original_slots = [next((j for j, before in rows_left if before == law), None) for law in roster]
                require(None not in original_slots, 'thin is not an ordered subset of the archive')
                take = row_for(stream, tape['seed'], size, tape['outcome'], 'thinned', roster)
                cells[take['id']] = take
                thinned[stream] = take['id']
                take['native_parent'] = native[-1]['id']
                take['retained_parent_rows_1based'] = original_slots
                take['removed_rows'] = size-age
                take['removed_originals'] = sorted(set(native[-1]['originals'])-set(take['originals']))
                native[-1]['thinned_child'] = take['id']
            take['registered_targets'] = snap['target_sizes']
            require(take['physical_sha256'] == snap['physical_roster_sha256'] and take['compact_sha256'] == snap['roster_sha256']
                    and take['appearing_names'] == snap['original_n'] and take['retained_roster_rows'] == age, 'sealed checkpoint changed')
        streams[stream] = {'seed': tape['seed'], 'growth_binding': {'path': str(source), 'sha256': archive.hash(source)},
                           'status': tape['outcome'], 'last_native': native[-1]['id'], 'thinned': thinned.get(stream),
                           'raw_proposals_total': tape['total_proposals'], 'registered_thresholds_unreached': tape['unreached_thresholds'],
                           'all_actual_prefixes': len(native), 'first_attained_widths': sorted(n for h,n in first if h==stream)}
    return cells, first, thinned, streams


def key_for(stream, n, cells, first, thinned):
    if n >= 80:
        return thinned[stream]
    if n == 36:
        at = cells[first[stream,39]]
        prior = coordinate(stream, at['retained_birth']-1)
        require(cells[prior]['appearing_names'] == n and len(set(at['originals'])-set(cells[prior]['originals']))==3,
                'the predecessor is not exactly one isolated three-name knot earlier')
        return prior
    return first[stream,n]


def parsed_coverage_label(label):
    pattern = re.fullmatch(r'(?:native-)?stream-(\d+)-(?:first-)?(\d+|thinned)(?:-before-isolated)?', label)
    require(pattern is not None, ('unknown old coverage label', label))
    return int(pattern[1]), pattern[2]


def screen_metadata(file, cell, archive):
    path = file['record']
    receipt = archive.read(path)
    require(receipt.get('n', cell['appearing_names']) == cell['appearing_names']
            and receipt.get('base_sha256', cell['compact_sha256']) == cell['compact_sha256'], ('screen original roster changed', path))
    stage = receipt.get('source_receipt') or receipt.get('base_source')
    if stage:
        require(stage.get('seed', cell['seed']) == cell['seed']
                and stage.get('physical_roster_sha256', cell['physical_sha256']) == cell['physical_sha256'],
                ('screen original provenance changed', path))
    retain = ('caps', 'counts', 'limit', 'limits', 'public_pair_frame', 'signed_limit', 'saving_limit', 'stopping_pass_limit',
              'fully_classified_signed_menu', 'timing_seconds', 'elapsed_seconds', 'cpu_seconds', 'stop', 'scope', 'terminal')
    return {**file, 'sha256': archive.hash(path), 'registered_metadata': {k:receipt[k] for k in retain if k in receipt}}


def original_screens(archive, cells, first, thinned):
    path = RESEARCH_ROOT / 'coverage.json'
    coverage = archive.read(path)
    for item in coverage:
        stream, target = parsed_coverage_label(item['cell'])
        n = item['n']
        key = thinned[stream] if target == 'thinned' else key_for(stream, n, cells, first, thinned)
        cell = cells[key]
        require(cell['appearing_names'] == n and cell['retained_roster_rows'] == item['lower_knots'], ('coverage width and rows changed', key))
        cell['archived_original_coverage'] = {k:v for k,v in item.items() if k not in ('original_screens', 'paid_adjudications')}
        cell['screen_attempts'].extend(screen_metadata(row, cell, archive) for row in item['original_screens'])
        cell['paid_witnesses'].extend(screen_metadata(row, cell, archive) for row in item['paid_adjudications'])
    rollup = archive.read(ART_B / 'screen_rollup.json')
    for plan in [*rollup['registered_observations'], rollup['completed_30_supplement']]:
        stream, target = parsed_coverage_label(plan['cell'])
        key = thinned[stream] if target=='thinned' else key_for(stream,int(target),cells,first,thinned)
        checked = cells[key]
        require(archive.hash(ART_B / plan['receipt']) == plan['sha256'], ('timed original running record changed', plan['receipt']))
        checked.setdefault('original_rollup', []).append(plan)
    partial = ART_B / 'grouped_stream2_51_partial.json.gz'
    stopped = archive.read(partial)
    chosen = cells[key_for(2,51,cells,first,thinned)]
    require(chosen['compact_sha256'] == stopped['base_sha256'], 'bounded signed prefix belongs to a different lower')
    chosen['screen_attempts'].append({k: stopped[k] for k in ('caps', 'entire_group_edge_denominator', 'last_completed_emitted_prefix', 'stop', 'fully_classified_signed_menu')}
                                    | {'record': str(partial), 'sha256': archive.hash(partial), 'whole_signed_frame': False})
    # Preserve first-attained sizes considered but never opened, separately from negative screens.
    series = archive.read(RESEARCH_ROOT / 'referee/interpolation/series.json')
    return {k: v for k,v in series.items() if k != 'elapsed_seconds'}


def exact_binomial(successes,n,alpha):
    lo = 0 if successes == 0 else float(betaincinv(successes, n-successes+1, alpha/2))
    hi = 1 if successes == n else float(betaincinv(successes+1, n-successes, 1-alpha/2))
    return lo,hi


def score_observations(archive, cells, first, thinned):
    curve_path = RESEARCH_D / 'size_and_steps.json'
    curve = archive.read(curve_path)
    summary = archive.read(ART_D / 'sample_distance_summary.json')
    choose = list(summary['samples'])
    sampled = {q['roster_id']: q for q in choose}
    require(len(sampled)==len(choose)==5, 'five distinct fixed-lower sampling populations are required')
    frames, aliases = [], {}
    for evidence in curve:
        stream, n = evidence['stream'], evidence['size']
        key = key_for(stream,n,cells,first,thinned)
        cell = cells[key]
        require(cell['seed']==evidence['seed'] and cell['appearing_names']==n, 'the observed result does not join to its named trajectory')
        authority = evidence['authority']
        is_alias = n == 36
        main = key_for(stream,39,cells,first,thinned) if is_alias else key
        source_name = f'stream-{stream}-{("thinned" if n >= 80 else 39 if is_alias else n)}'
        s, b = evidence['signed'], evidence['blocked']
        ratio = Fraction(b,s) if s else None
        sample = sampled.get(source_name)
        if sample:
            p = ART_D / sample['receipt']
            sample_record = archive.read(p) if not is_alias else None
            results = sample['estimates']['all']
            require(sample['native_lower_seed']==cell['seed'] and archive.hash(p)==sample['receipt_sha256']
                    and results['signed']==s and results['original_missing']==b, ('sample resolution changed', key))
            if sample_record is not None:
                require(sample_record['base_sha256']==cell['compact_sha256']
                        and sample_record['base_source']['physical_roster_sha256']==cell['physical_sha256']
                        and sample_record['raw_nominal_draws']==sample['nominal_draws'], ('sample cell changed actual roster', key))
            rectangle = exact_binomial(b,s,0.05/len(sampled)) if s else None
        else:
            rectangle = (float(ratio),float(ratio)) if ratio is not None else None
        cell['blocked_fraction_observation'] = {**evidence, 'cohort': main, 'sampling_proposals': None if sample is None else sample['nominal_draws'],
                                              'shared_95_rectangle': rectangle, 'estimate': None if ratio is None else str(ratio),
                                              'source': str(curve_path), 'sample_receipt': None if sample is None else sample['receipt']}
        if ratio is None:
            continue
        here = Frame(key, stream, cell['regime'], cell['retained_birth'], n, cell['different_physical_knots'], cell['retained_roster_rows'],
                     ratio, rectangle, main)
        if is_alias:
            aliases[main] = here
        else:
            frames.append(here)
    require(len(frames)==7 and len(aliases)==2, 'the preregistered support frame changed')
    return tuple(frames), aliases


def attach_fixed_tape(archive,cells):
    trace = archive.read(RESEARCH_D/'trace_51.json')
    review_path = RESEARCH_D/'trace_referee.json'
    referee = archive.read(review_path)
    require(trace['first_legal_retained_birth']==referee['earliest']['last_necessary_original_knot_birth']==140,
            'the selected retrospective cutoff changed')
    for light, review in zip(trace['stages'], referee['audited_ages'], strict=True):
        age = light['retained_birth']
        row = cells[coordinate(0,age)]
        require(age==review['age'] and row['seed']==trace['seed'] and row['appearing_names']==light['appearing']==review['original_names']
                and row['compact_sha256']==review['original_roster_sha256'], 'a fixed upper witness is attached to the wrong lower')
        row['paid_witnesses'].append({'kind': 'selected fixed 24-birth witness', 'record': str(review_path), 'scope': 'one known spelling',
                                      'sha256': archive.hash(review_path), 'paid_result': light['status'],
                                      'old_words_reading_pre': review['top']['table']['before'], 'old_words_reading_post': review['top']['table']['after'],
                                      'whole_payer_and_anchor_direct_SAT': review['direct_terminal_and_full_decoded_SAT']})
    prior_path = RESEARCH_D/'trace_referee.md'
    # The published proportional referee note is also available in the frozen archive.
    archive.blob(prior_path)
    cells[coordinate(0,139)]['paid_witnesses'].append({'kind':'selected fixed 24-birth comparison','record':str(prior_path),
                                                    'sha256': archive.hash(prior_path), 'old_words_reading_pre':2048,
                                                    'old_words_reading_post':2048,
                                                    'required_cause_absent':referee['earliest']['last_necessary_original_knot_birth']})


def attach_paid_and_exact(archive, cells, first, thinned):
    winners = RESEARCH_ROOT / 'native_tops.json'
    for paid in archive.read(winners):
        stream, _ = parsed_coverage_label(paid['history'])
        cell = cells[key_for(stream, paid['lower_size'], cells, first, thinned)]
        require(cell['seed']==paid['growth_seed'] and cell['retained_roster_rows']==paid['lower_retained_knots'],
                'paid witness is not on its nominated lower')
        for path, expected in paid['source_sha256'].items():
            require(archive.hash(path)==expected, ('the selected archived paid witness changed', path))
        cell['paid_witnesses'].append({'kind':'selected paid upper spelling', 'record':str(winners),'sha256':archive.hash(winners),
                                      'upper_births':len(paid['births']),'before': paid['before'], 'after': paid['after'],
                                      'nominal_role_draw':paid['role_draw'], 'source_sha256':paid['source_sha256']})
    for stream, size, path in ((1,34,RESEARCH_D/'referee/complete_34.json.gz'),(2,39,ART_D/'group_distance_2_39.json.gz')):
        cell = cells[key_for(stream, size, cells, first, thinned)]
        cell['blocked_fraction_observation']['exact_catalogue'] = {'path': str(path), 'sha256': archive.hash(path)}
    for stream in (0,2):
        age = cells[key_for(stream,36,cells,first,thinned)]
        proof = Path('proofs')/(OLD+'T')/(OLD+'T-P001_isolated_original')/'proof.md'
        age['blocked_fraction_observation']['transport_proof'] = {'path': str(proof), 'sha256': archive.hash(proof)}


def observation_status(row):
    observation = row['blocked_fraction_observation']
    if observation is not None:
        if observation['signed']==0:
            return 'exhausted_zero_signed_undefined_fraction' if observation['authority']=='complete' else 'sampled_zero_signed_undefined_fraction'
        return 'transported_alias' if observation['cohort']!=row['id'] else observation['authority']
    if row['screen_attempts']:
        return 'screened_with_no_population_fraction'
    if row['paid_witnesses']:
        return 'selected_spelling_only_no_population_fraction'
    return 'unobserved_population_fraction'
