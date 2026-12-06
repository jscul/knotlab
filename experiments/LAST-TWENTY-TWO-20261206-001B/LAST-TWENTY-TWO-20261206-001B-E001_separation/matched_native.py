"""Illustrate the same bare incidence result on two different known word tables."""

from hashlib import sha256
import json

from job import HERE, OUT, publish, study_inputs
from archive import old_draws
from collision import require
from controls import decode_parts, geometry
from incidence import Lower, Part, conditional_projection, mask, names
from summary import blob


def main():
    design,archive = study_inputs()
    source,old,history = old_draws(archive,0,'51')
    paid, = [row for row in old['native_paid_candidates'] if row['case_id']=='stream-0-51-eight-05550731']
    lower = Lower(source.base,source.n)
    real = decode_parts(paid,source)
    fixed = paid['shared_public'][0]
    widths = sorted(side.retained.bit_count() for side in real)
    control,control_ref = blob(OUT/'d3-0-51.json.gz')
    tested = 0
    for row in control['results']['records']:
        if (row['shared_original_index']!=fixed or sorted(map(len,row['retained_indices']))!=widths or row['grade']=='full'):
            continue
        tested += 1
        trial = tuple(Part(i,mask(e),mask(e),0,mask(d),mask(e))
                      for i,e,d in zip(row['identity'],row['retained_indices'],row['required_knot_indices'],strict=True))
        tables = conditional_projection(lower,*trial)
        if all(t['left_words']*t['right_words']==t['total_joint_words'] and not t['factorizes'] for t in tables):
            break
    else:
        raise ValueError('no prior blocked reading with both individually open fixed-value tables')
    prior_table = conditional_projection(lower,*real)
    all_same_key = 'required_knots_separated','retained_measurements_separated'
    paid_graph = geometry(lower,*real,source.physical)
    require(all(not paid_graph['flags'][key] and not row['flags'][control['results']['flag_order'].index(key)] for key in all_same_key),
            'the selected pair does not share the connected-component diagnosis')
    require(all(x['factorizes'] and x['joint_words']==x['total_joint_words'] for x in prior_table),'paid source does not have a full original word set')
    result = {'calibration_scope':'known paid archive spelling and first known blocked spelling of same shared original and side widths whose two local tables are full',
              'same_fixed_shared_physical_original':source.physical[fixed],'private_side_sizes':[size-1 for size in widths],
              'tested_blocked_examples':tested,'already_paid':{'case':paid['case_id'],'conditional_tables':prior_table,
                  'physical_axes':[[source.physical[u] for u in names(p.retained&~(1<<fixed))] for p in real]},
              'blocked':{'archive_ref':row['archive_ref'],'conditional_tables':tables,
                  'physical_axes':[[source.physical[u] for u in seq if u!=fixed] for seq in row['retained_indices']]},
              'measured_components_separated':False,'required_components_separated':False,
              'design_seal':design.seal,'source_seal':archive.seal,'source_ref':str(history),
              'source_sha256':archive.reads[str(history)],'component_receipt':control_ref,
              'code_sha256':sha256((HERE/'matched_native.py').read_bytes()).hexdigest(), 'new_physical_proposals':0}
    print(json.dumps(publish(OUT/'matched_native.json.gz',result),sort_keys=True))


if __name__=='__main__':
    main()
