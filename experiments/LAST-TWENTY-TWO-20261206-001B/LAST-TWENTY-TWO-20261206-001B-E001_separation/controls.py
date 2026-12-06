"""Audit the paid-screen cohort and one repeated exact paid trace."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from job import HERE, OUT, ROOT, publish, study_inputs
from archive import ART_D, B_E, OLD, RES_D, RES_OLD, old_draws
from collision import Source, part_from_proof, require
from incidence import FLAGS, Lower, Part, compare, coverage, mask, names
import calibrate


def decode_parts(proof, source):
    sides = []
    for i,parent in zip(proof['physical_variant_indices'],proof['parents'],strict=True):
        classed = {'parents':[parent],'signed_original_pins':parent['original_pins'],'physical_variant_indices':[i]}
        sides.append(Part.archived(part_from_proof(classed,source)))
    return tuple(sides)


def geometry(lower, left, right, physical):
    fixed,flags,a,b = compare(lower,left,right)
    return {'shared_index':fixed,'shared_physical_name':physical[fixed],'flags':dict(zip(FLAGS,flags,strict=True)),
            'retained_physical_names':[[physical[u] for u in names(p.retained)] for p in (left,right)],
            'required_knot_indices':[tuple(names(p.cuts)) for p in (left,right)],
            'required_components':[a.causes,b.causes],'retained_measured_components':[a.measured,b.measured],
            'coverage':(coverage(left,a,b,fixed),coverage(right,b,a,fixed))}


def controlled(archive):
    path = ART_D/'paid_native'/'rollup.json.gz'
    rollup = archive.read(path)
    audit = archive.read(RES_D/'referee/all_paid_word_tables.json')
    require(rollup['unique_case_count']==len(rollup['by_file'])==881 and rollup['unreplayed']==0 and
            audit['count']==len(audit['cases'])==len(rollup['wins'])==214 and
            audit['ledger_sha256']==archive.reads[str(path)], 'the earlier paid comparison is incomplete or changed')
    disposition = {entry['case_id']:entry for entry in rollup['by_file'].values()}
    audited = {entry['case']:entry for entry in audit['cases']}
    paid_ids = {entry['case_id'] for entry in rollup['wins']}
    require(paid_ids==set(audited),'independent paid witness census has different case identities')

    rows, tally, identity_by_rank = [],Counter(),{}
    for history,target in ((0,'51'),(0,'thinned'),(2,'thinned')):
        source, archive_roles,role_path = old_draws(archive,history,target)
        roster = archive_roles['roster_id']
        lower = Lower(source.base,source.n)
        for proof in archive_roles['native_paid_candidates']:
            case = proof['case_id']
            state = disposition[case]
            require((state['roster'],state['rank'],state['family'])==(roster,proof['rank'],proof['family']),
                    ('archived paid groups disagree',case))
            sides = decode_parts(proof,source)
            reading = geometry(lower,*sides,source.physical)
            require(reading['shared_index']==proof['shared_public'][0],'changed shared original on the paid screen')
            independent = None
            label = state['disposition']
            if label=='existence_witness':
                replay = audited[case]
                receipt_name = Path(state['receipt'])
                archive.blob(receipt_name)
                require(replay['roster']==roster and archive.reads[str(receipt_name)]==state['receipt_sha256'] and
                        (replay['before'],replay['after'])==(state['witness']['before_count'],state['witness']['after_count']),
                        ('the signed paid witness no longer matches independent tables',case))
                independent = {**replay,'paid_receipt_path':str(receipt_name),'paid_receipt_sha256':state['receipt_sha256'],
                               'tape_sha256':state['witness']['written_knot_tape_sha256']}
                identity_by_rank[roster,proof['rank']] = case
            key = history,target,label,reading['flags']['required_knots_separated'],reading['flags']['retained_measurements_separated']
            tally[key] += 1
            rows.append({'case':case,'role_archive':str(role_path),'physical_variant_ids':proof['physical_variant_indices'],
                         'paid_status':label,'recorded_original_joint_full':True,'current_geometry':reading,
                         'earlier_paid_refusal_or_result':state['outcome'],'independent_paid_record':independent})
    require(len(rows)==881 and {row['case'] for row in rows}==set(disposition),'missing controlled original case')
    require(len({(row['independent_paid_record']['roster'],row['independent_paid_record']['tape_sha256'])
                 for row in rows if row['independent_paid_record']})==214,'unexpected duplicate paid upper chronologies')

    entered = [*archive.read(RES_OLD/'native_tops.json'),archive.read(RES_OLD/'native_fourteen.json')]
    aliases = []
    for item in entered:
        key = item['history'],item['role_draw']
        require(key in identity_by_rank,'an earlier separately reported native endpoint is not in the 214-case archive')
        aliases.append({'published_original_names':item['lower_size'],'history':item['history'],'role_rank':item['role_draw'],
                        'already_in_paid_cohort':identity_by_rank[key],'reported_before':item['before'],'reported_after':item['after']})
    negative_archive = Path('artifacts')/(OLD+'C')/(OLD+'C-E001_paid_top')/'summary.json'
    summary = archive.read(negative_archive)
    return {'old_paid_counts':rollup['counts_by_disposition'],'paid_stage_flag_counts':[[*key,n] for key,n in sorted(tally.items())],
            'rows':rows,'separately_reported_native_endpoint_aliases':aliases,
            'earlier_selected_paid_attempts_archive_ref':str(negative_archive),
            'earlier_selected_paid_attempts_archive_rollup':{k:v for k,v in summary.items() if isinstance(v,(str,int,bool))}}


def trace(archive):
    p = ART_D/'sample_distance_stream-0-51-full-48006-113019.json.gz'
    enrolled = archive.read(p)
    p = Path('artifacts')/(OLD+'B')/B_E/'growth-0.json'
    data = archive.read(p)
    origin = enrolled['base_source']
    require(archive.reads[str(p)]==origin['sha256'], 'fixed selection has the wrong physical growth archive')
    chronological = data['all_retained_raw_knots'][:152]
    physical_51 = origin['physical_name_for_original_index']
    require([[physical_51[u] for u in row] for row in enrolled['base']]==chronological,'the 51-name original map changed')
    proof, = enrolled['passing_candidates']
    compact_sides = decode_parts(proof,Source(enrolled['base'],physical_51))
    independent = archive.read(RES_D/'trace_referee.json')
    by_age = {entry['age']:entry for entry in independent['audited_ages']}
    require(independent['earliest']['last_necessary_original_knot_birth']==140 and len(by_age)==13,
            'registered paid trace bounds changed')

    result = []
    for age in range(139,153):
        physical = sorted({u for row in chronological[:age] for u in row})
        recoding = {u:i for i,u in enumerate(physical)}
        stage = [[recoding[u] for u in row] for row in chronological[:age]]
        lower = Lower(stage,len(physical))
        missing = []

        def translate(values):
            return mask(recoding[physical_51[u]] for u in names(values))

        sides = []
        for side in compact_sides:
            kept = [i for i in names(side.cuts) if i<age]
            missing.extend(tuple(chronological[i]) for i in names(side.cuts) if i>=age)
            sides.append(Part(side.identity,translate(side.retained),translate(side.earlier),translate(side.hidden),mask(kept),translate(side.footprint)))
        result_row = geometry(lower,*sides,physical)
        present_only = result_row['flags']['required_knots_separated']
        receipt = None
        if age>=140:
            sub = ART_D/'trace_51'/f'age-{age}.json.gz'
            archived = archive.read(sub)
            compact_digest = sha256(json.dumps(stage,separators=(',',':')).encode()).hexdigest()
            require(not missing and archived['passes'] and archived['archive_passes'] and
                    (archived['physical_names'],archived['compact_sha256'])==(physical,compact_digest) and
                    by_age[age]['original_roster_sha256']==compact_digest,'traced physical paid prefix did not match its two readbacks')
            receipt = {'path':str(sub),'sha256':archive.reads[str(sub)]}
        else:
            require(missing==[(10,40,63)],'the predecessor is missing a different required knot')
            for key in ('required_knots_separated','retained_covered_by_own_causes','earlier_covered_by_own_causes','retained_in_other_causes'):
                result_row['flags'][key] = None
            result_row['coverage_authority'] = 'present required knots only'
        result.append({'lower_birth':age,'number_of_originals':len(physical),'missing_required_original_knots':missing,
                       'present_knots_only_separated':present_only,'geometry':result_row,'paid_this_tape':age>=140,
                       'paid_witness_receipt':receipt,'alias_of_paid_51_endpoint':proof['case_id'] if age==152 else None})
    return {'fixed_upper_case':proof['case_id'],'reference_sha256':archive.reads[str(RES_D/'trace_referee.json')],
            'repeated_one_history_not_fitted':True,'stages':result}


def main():
    began = perf_counter()
    design,archive = study_inputs()
    sources = controlled(archive)
    traced = trace(archive)
    calibration = calibrate.small()+calibrate.supplied(archive)+[calibrate.native(archive)]
    data = {'design_seal':design.seal,'archive_seal':archive.seal,'certified_paid_comparison':sources,'fixed_repeated_trace':traced,
            'literal_fixed_value_calibrations':calibration,'elapsed_s':perf_counter()-began,'new_physical_proposals':0,
            'source_sha256':archive.reads,'code_sha256':{n:sha256((HERE/n).read_bytes()).hexdigest() for n in ('controls.py','incidence.py','calibrate.py')}}
    saved = publish(OUT/'controls.json.gz',data)
    print(json.dumps(saved|{'controlled_originals':len(sources['rows']),'traced_prefixes':len(traced['stages']),
                           'elapsed_s':data['elapsed_s'],'paid_flags':sources['paid_stage_flag_counts']},sort_keys=True),flush=True)


if __name__=='__main__':
    main()
