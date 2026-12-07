"""Restore the previous frame order, with a separate binding for the already paid W."""

from collections import Counter
import json
from time import perf_counter

from source import CALIBRATION, GROWTH, KNOWN_BASE, OUT, PLAN, PRIOR, RESULTS, ROOT, TARGET, file_sha, read, save
from fifth_merge import FRAME_RECEIPT, MERGED, physical_role, W_candidates
from fifth_routes import Panel, bits, candidates, materialize_fourths, outer_panels, positions
from fifth_source import OLD_W, PAID_LIMIT, SIGNED_LIMIT, admissions, grade_fifth, grade_fourth, screen_bank
from fourth_archive import DirectedCosts, PREVIOUS, PlainCohorts, Section, base_payers

NEW_BANK=OUT/'sources'/(TARGET+'-bank.json.gz')
COMBINED=OUT/'sources/w100-s00-n1280-merged-bank.json.gz'
COMBINED_TOPOLOGY=OUT/'sources/w100-s00-n1280-merged-topology.json.gz'
PAID_PLAN=OUT/'paid_plan.json'
W_PORT=ROOT/'research'/PRIOR/'paid_cost/W1280_full_replay.json.gz'
W_BANK=PREVIOUS/'sources/w100-n320-bank.json.gz'


def merge_banks():
    ledger={row['case']:row for row in map(json.loads,FRAME_RECEIPT.read_text().splitlines())}
    old_merged=read(MERGED)
    known,combined,source_modes={},[],[]
    for frame in read(PLAN)['opened_frames']:
        tag=frame['frame']
        historical=ledger[tag]
        if tag==TARGET:
            assert historical['status']=='timeout'
            path=NEW_BANK
        else:
            assert historical['status']=='ok'
            path=ROOT/historical['result']['bank']
            assert file_sha(path)==historical['result']['bank_sha256']
        doc=read(path)
        assert doc['base_sha256']==KNOWN_BASE and doc['base']==old_merged['base']
        offsets=[]
        for role in doc['roles']:
            identity=physical_role(role)
            if identity not in known:
                known[identity]=len(combined)
                combined.append(role)
            offsets.append(known[identity])
        source_modes.append({'frame':tag,'bank':str(path.relative_to(ROOT)),'bank_sha256':file_sha(path),
            'physical_roles':len(offsets),'new_alias_offsets':offsets,'prior_runner':historical['status']})
    old_aliases=[known[physical_role(role)] for role in old_merged['roles']]
    assert len(old_aliases)==len(set(old_aliases))==3836
    doc={'roster_id':old_merged['roster_id'],'base':old_merged['base'],'n':1280,'base_sha256':KNOWN_BASE,
         'source_receipt':{'same_seed':str(GROWTH.relative_to(ROOT)),'seed_sha256':file_sha(GROWTH),
             'plan_sha256':file_sha(PLAN),'source_frames':source_modes,'four_frame_merge_sha256':file_sha(MERGED),
             'four_frame_index_to_five_frame_index':old_aliases},
         'counts':{'distinct_literal_8_cause_roles':len(combined)},'roles':combined}
    save(COMBINED,doc)
    return doc,known


def grade_merged(doc,lookup):
    start=perf_counter()
    n=doc['n']
    base=tuple(map(tuple,doc['base']))
    physical=outer_panels(doc['roles'])
    geo=DirectedCosts(base)
    raw,selected=candidates(geo,physical,limit=30000)
    new=materialize_fourths(physical,selected)
    known=read(OLD_W)
    prior=read(W_BANK)
    port=read(W_PORT)
    assert known['bindings']['bank_sha256']==file_sha(W_BANK)
    assert port['fully_requalified_W'] and port['base_sha256']==KNOWN_BASE and port['old_W_sha256']==file_sha(OLD_W)
    w=known['conditional_route_row']
    wi=tuple(w['ordered_role_ids'])
    axes=bits(v for v in known['verified']['proposal']['axes'] if v<320)
    cuts=bits(i for i,_ in known['verified']['raw']['interventions'].values() if i is not None)
    assert axes.bit_count()==20 and cuts.bit_count()==16
    anchored_ids=[lookup.get(physical_role(prior['roles'][k])) for k in wi]
    has_complete_identity=all(k is not None for k in anchored_ids)
    index_of_w=None
    for i,(p,_,_) in enumerate(new):
        if has_complete_identity and p.identity==tuple(sorted(anchored_ids)):
            assert p.measured==axes and p.lower_cuts==cuts
            index_of_w=i
            break
    named=Panel((-2,-1),axes,cuts)
    if index_of_w is None:
        index_of_w=len(new)
        ordered=(*[p for p,_,_ in new],named)
    else:
        ordered=tuple(p for p,_,_ in new)
    top,available=candidates(geo,ordered,anchor=ordered[index_of_w].identity,limit=SIGNED_LIMIT)
    payers=base_payers(base)
    given,typed,records,counts={}, {}, [], Counter()
    with Section(base) as section, PlainCohorts(section) as literal:
        for number,(group,(x,left,right)) in enumerate(available,1):
            parts=[]
            for index in (left,right):
                if index not in given:
                    if index==index_of_w:
                        item=(Panel(wi,axes,cuts),w['shared'],0 if w['stratum']=='every_cheapest_both_ways' else 1)
                        grade=grade_fourth(item,prior,{},literal,payers)
                        grade['requalified_W_on_this_lower']={'file':str(W_PORT.relative_to(ROOT)),'sha256':file_sha(W_PORT)}
                    else:
                        grade=grade_fourth(new[index],doc,typed,literal,payers)
                    given[index]=grade
                parts.append(given[index])
            grade=grade_fifth(*parts,x,literal,payers,n)
            counts['scored']+=1
            counts.update(grade['failed'])
            if not grade['failed']:
                counts['signed_and_original_payers']+=1
            records.append(grade|{'position':number,'pairing_order_group':group,'fourth_indices':[left,right]})
    certificate={'base_sha256':KNOWN_BASE,'n':n,'original_bank':{'file':str(COMBINED.relative_to(ROOT)),'sha256':file_sha(COMBINED)},
        'old_eight_roles':len(physical),'fourth_geometry':raw,'fourth_roles_outside_fixed_prefix':raw['both_directions']-len(new),
        'fourth_role_spellings':[{'role_ids':p.identity,'axes':tuple(positions(p.measured)),
            'actual_cut_indices':tuple(positions(p.lower_cuts)),'shared':x,'route_priority':g} for p,x,g in new],
        'verified_port_in_fifth_menu':{'index':index_of_w,'same_ordinary_parent':index_of_w<len(new),
            'ordinary_role_ids_if_present':anchored_ids,'file':str(W_PORT.relative_to(ROOT)),'sha256':file_sha(W_PORT)},
        'fifth_geometry':top,'fifth_routes_outside_signed_cap':top['both_directions']-len(available),
        'fourth_individual_signed_count':sum(not x['failed_pre_top_criteria'] for x in given.values()),
        'fourth_signed_reads':given,'fifth_signed_counts':counts,'fifth_signed':records,'seconds':perf_counter()-start}
    save(COMBINED_TOPOLOGY,certificate)
    separate=W_candidates(COMBINED_TOPOLOGY,doc)
    assert len(separate['both'])==sum(top.get(k,0) for k in ('known_parent_strict','known_parent_weak_only'))
    save(OUT/'sources/w100-s00-n1280-W-geometry.json',separate)
    docket=list(admissions(certificate,COMBINED_TOPOLOGY))
    return certificate,{'future_paid_cases':docket[:PAID_LIMIT],'outside_paid_cap':max(0,len(docket)-PAID_LIMIT)}


def run():
    doc,lookup=merge_banks()
    individual=OUT/'sources'/(TARGET+'-topology.json.gz')
    own=screen_bank(NEW_BANK,individual,new=True)
    combined,plan=grade_merged(doc,lookup)
    plan.update({'combined_sha256':file_sha(COMBINED_TOPOLOGY),'fresh_individual_sha256':file_sha(individual),
        'old_merged_sha256':file_sha(MERGED),'registered_original_pair_frames':len(doc['source_receipt']['source_frames']),
        'fresh_only':{'eight_roles':own['old_eight_roles'],'fourth':own['fourth_geometry'],'fifth':own['fifth_geometry']},
        'combined':{'eight_roles':combined['old_eight_roles'],'fourth':combined['fourth_geometry'],
                    'fifth':combined['fifth_geometry'],'signed':combined['fifth_signed_counts']}})
    save(PAID_PLAN,plan)
    return plan
