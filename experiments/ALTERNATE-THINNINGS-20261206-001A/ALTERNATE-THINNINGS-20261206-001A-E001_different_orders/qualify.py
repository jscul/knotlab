"""Prove which frozen panels are possible on their sixteen required rows alone."""

from argparse import ArgumentParser
from collections import Counter
from gzip import compress, decompress
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from time import perf_counter
import json

from pysat.solvers import Glucose3

from frames import ROOT, compact, map_pins, prior_frame, require
from project import Projection, clauses, independent_missing, pin_literals, proof_record
from source_checks import Reads
from thinner import historical_calibration, input_upper


CODE = Path(__file__).resolve().parent
TICKET = CODE.parent.name
ART = ROOT/'artifacts'/TICKET/CODE.name


def file_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def activation(seal):
    contract = CODE/'contract.json'
    frozen = check_output(['git','show',seal+':'+str(contract.relative_to(ROOT))],cwd=ROOT)
    require(frozen==contract.read_bytes(),'The local contract is not the activated revision')
    rules = json.loads(frozen)
    require(rules['ticket']==TICKET and rules['status']=='Frozen','The contract is not active')
    for name,value in rules['input_sha256'].items():
        require(file_sha(ROOT/name)==value,'Frozen input changed: '+name)
    price = ROOT/'research'/TICKET/'timing_bound.md'
    require(price.read_bytes()==check_output(['git','show',seal+':'+str(price.relative_to(ROOT))],cwd=ROOT),'The numeric pricing rule changed')
    return {'design_commit':seal,'contract_sha256':sha256(frozen).hexdigest(),'timing_bound_sha256':file_sha(price)}


def write_once(path, data):
    raw = compact(data)+b'\n'
    blob = compress(raw,mtime=0) if path.suffix=='.gz' else raw
    scratch = path.with_name('.'+path.name+'.partial')
    with scratch.open('xb') as f:
        f.write(blob)
    try:
        path.hardlink_to(scratch)
    finally:
        scratch.unlink()
    return sha256(blob).hexdigest()


def load(path):
    packed = path.read_bytes()
    return json.loads(decompress(packed) if path.suffix=='.gz' else packed)


def three_row_control():
    raw = ((0,3,6),(1,4,7),(0,4,8))
    axes = (1,3,6,7,8)
    testing = Projection(raw)
    outcome = testing.diagnose((1,2,3),axes)
    require(outcome.get('cause')=='implied_original_subword' and len(outcome['support_positions'])==3,
            'The exact reader missed the longer three-row exclusion')
    tests=[]
    for omit in (1,2,3):
        retained = tuple(i for i in (1,2,3) if i!=omit)
        decision = testing.diagnose(retained,axes)
        require(decision['status']=='full_original_projection','A three-row omission did not give a full reading')
        with Reads(raw,retained) as reader:
            restored = reader.witness(outcome['forbidden_original_pins'])
            require(restored is not None,'A control did not reopen the same excluded word')
        tests.append({'omitted_row':omit,'same_missing_word_reopens_hex':restored,'full_proof':decision})
    return {'roster':raw,'physical_axes':axes,'intact':outcome,'rows_omitted':tests}


def earlier_missing(frame,case):
    prior = case.old_lower_certificate
    positions = tuple(frame.thinned_index_to_raw_position[i] for i in prior['lower_indices'])
    pins = map_pins(prior['forbidden_pins'],frame.original_index_to_physical)
    return proof_record(positions,pins,'sealed_predecessor_original_word')


def projected_residual(frame):
    start = perf_counter()
    checker = Projection(frame.raw)
    control = three_row_control()
    memo, prior_proofs = {},{}
    results, counts, control_queries = [],Counter(),0
    with Glucose3(bootstrap_with=clauses(frame.raw)) as raw, Glucose3(bootstrap_with=clauses(frame.thinned)) as old:
        for case in frame.residual:
            prior = earlier_missing(frame,case)
            literals = pin_literals(prior['forbidden_original_pins'])
            prior_key = (prior['support_positions'],literals)
            if prior_key not in prior_proofs:
                for test in (old,raw):
                    require(not test.solve(assumptions=literals) and not test.solve(assumptions=[-a for a in literals]),
                            'The named original word survives a freezing control')
                    control_queries+=2
                prior_proofs[prior_key]=independent_missing(frame.raw,prior)
            prior=prior_proofs[prior_key]
            key=(case.physical_axes,case.required_raw_positions)
            if key not in memo:
                verdict=checker.diagnose(case.required_raw_positions,case.physical_axes)
                if verdict['status']=='full_original_projection':
                    example=tuple((v,i&1) for i,v in enumerate(case.physical_axes))
                    with Reads(frame.raw,case.required_raw_positions) as reader:
                        witness=reader.witness(example)
                    require(witness is not None,'The protected original reading has no literal exemplar')
                    verdict|={'alternating_word_pins':example,'literal_control_state_hex':witness}
                memo[key]=verdict
            answer=memo[key]
            results.append({'residual_rank':case.structural_rank,'pair_compare_rank':case.pair_rank,'block':case.block,
                            'physical_spellings':case.identity,'physical_axes':case.physical_axes,
                            'required_earlier_thinned_indices':case.required_old_positions,'required_raw_positions':case.required_raw_positions,
                            'initial_original_loss':prior,'protected_sixteen_result':answer})
            counts[answer['status']]+=1
    return {'archive_sources':frame.archive_source,'earlier_order_sha256':frame.predecessor['ordered_digest'],'raw_292_sha256':frame.raw_hash,
            'earlier_thinned_index_to_raw_position':frame.thinned_index_to_raw_position,'original_index_to_physical':frame.original_index_to_physical,
            'counts':dict(counts),'unique_original_axis_and_cut_sets':len(memo),'actual_165_and_292_signed_control_queries':control_queries,
            'three_row_control':control,'per_case':results,'elapsed_seconds':perf_counter()-start}


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--calibration',action='store_true')
    p.add_argument('--release')
    p.add_argument('--output-directory',type=Path,default=ART)
    args=p.parse_args()
    frame=prior_frame()
    if args.calibration:
        print(json.dumps({'native_historical_control':historical_calibration(frame,input_upper(frame)),
                          'three_row_control':three_row_control()},indent=2))
        return
    if not args.release:
        p.error('The explicit activated revision is required')
    release=activation(args.release)
    directory=args.output_directory
    directory.mkdir(parents=True,exist_ok=True)
    calibration={'native_historical_control':historical_calibration(frame,input_upper(frame)),
                 'three_row_control':three_row_control(),'dedicated_order_ceiling':1414,'conservative_seconds_per_order':1.5,
                 'dedicated_order_forecast_seconds':2121,'run_wall_cap_seconds':3000}
    calibration_sha=write_once(directory/'calibration.json',calibration)
    results=projected_residual(frame) | {'release':release,'calibration_sha256':calibration_sha}
    result_sha=write_once(directory/'sixteen_only.json.gz',results)
    print(json.dumps({'phase':'protected_sixteen_exact','counts':results['counts'],'receipt_sha256':result_sha,
                      'elapsed_seconds':results['elapsed_seconds']}),flush=True)


if __name__=='__main__':
    main()
