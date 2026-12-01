"""Six-round comparisons on the same census draws, using the independent referee reader."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
import gzip
import json
import random
import resource
import time

from first_layer import read_stage
from law_replay import CENSUS, FORMS, HERE, SEED, Setting, decode, step, write_json


def tally(data,n):
    return (len(data['hits']),
            sum(any(j>=n for j in h['needed']) for h in data['hits']),
            sum(h['alone'] and any(j>=n for j in h['needed']) for h in data['hits']),
            data['sign_pairs'])


def verify_small_controls():
    """Compare the shared panel reader to the direct truth tables for all small interventions."""
    saved=json.loads((HERE/'law_controls.json').read_text())
    compared=0
    for case in saved['cases'].values():
        start=case['start_knots']
        for variant, row in case['forms'].items():
            if variant=='change_one_extra_at_fixed_birth':
                continue
            grown=start+[b['inputs']+b['fresh'] for b in row['births']]
            hits,birth,_,_=tally(read_stage(grown,len(start)),len(start))
            assert (hits,birth)==(row['strict_triples'],row['with_birth_needed'])
            compared+=1
    return compared


def original_reads(panel):
    selected = set(panel)
    results = {}
    with gzip.open(HERE/'first_layer_stages.jsonl.gz','rt') as f:
        for line in f:
            row=json.loads(line)
            if row['start'] in selected:
                key=row['form'],row['start'],row['round']
                assert key not in results
                results[key]=tally(row,row['n_start'])
    return results


def arms(form):
    choice,floor=FORMS[form]
    standard=Setting(choice,floor)
    variants=dict(
        meeting=standard, parent_offshoots=replace(standard,take='Q'),
        outside_offshoots_only=replace(standard,take='MET-OFFSHOOT'),
        parent_where_meeting_eligible=replace(standard,take='HELD-IF-MET'),
        waiting=replace(standard,treatment='CANCEL-WAIT'),
        stall=replace(standard,treatment='STALL'), hold=replace(standard,release='HOLD'))
    if form=='MC':
        variants['transpose_two_shared_names']=standard
    return variants


def histories(row,setting,transpose):
    stage=decode(row)
    if transpose:
        table={0:1,1:0}
        stage=[[table.get(d,d) for d in k] for k in stage]
    n=len(stage)
    metadata,barred=[None]*n,set()
    for t in range(1,7):
        rec=step(stage,metadata,barred,setting)
        yield t,stage,n,rec
        if rec['stopped'] or not rec['births']:
            return


def compare(count):
    raw=json.loads(CENSUS.read_text())
    panel=sorted(random.Random(SEED).sample(range(len(raw)),1000))[:count]
    original=original_reads(panel)
    controls=verify_small_controls()
    by_form=defaultdict(lambda:defaultdict(Counter))
    events=defaultdict(lambda:defaultdict(dict))
    alone_first=defaultdict(lambda:defaultdict(dict))
    skipped=[]
    t0=time.monotonic()
    n_comp=n_reused=0
    for sequence,i in enumerate(panel,1):
        cache={}
        for form in FORMS:
            for variant,setting in arms(form).items():
                stats=by_form[form][variant]
                stats['starts']+=1
                flags=set()
                for t,stage,n,r in histories(raw[i],setting,variant=='transpose_two_shared_names'):
                    stats['stage_reads_or_omissions']+=1
                    if t==1 and r['births']:
                        stats['funded']+=1
                    names=r['distinctions']
                    stats['maximum_distinctions']=max(stats['maximum_distinctions'],names)
                    if names>63:
                        stats['over_reader_limit']+=1
                        skipped.append((form,variant,i,t,names))
                        continue
                    key=tuple(tuple(sorted(k)) for k in stage)
                    if variant=='meeting':
                        values=original[form,i,t]
                        if key in cache:
                            assert cache[key]==values
                    elif key in cache:
                        values=cache[key]
                        n_reused+=1
                    else:
                        values=tally(read_stage(key,n),n)
                        n_comp+=1
                    cache[key]=values
                    hits,birth,alone,sign=values
                    stats['stages_read']+=1
                    stats['strict_triples']+=hits
                    stats['with_birth_needed_triples']+=birth
                    stats['with_birth_and_needed_laws_sufficient_triples']+=alone
                    stats['stages_with_sign']+=bool(sign)
                    if hits:
                        flags.add('strict')
                    if birth:
                        flags.add('birth')
                    if alone:
                        flags.add('alone')
                        alone_first[form][variant].setdefault(i,t)
                for flag in flags:
                    stats['starts_with_'+flag]+=1
                events[form][variant][i]=flags
        if count>100 and sequence%250==0:
            print('completed starts', sequence,'elapsed',round(time.monotonic()-t0,1),flush=True)
    for form,comps in events.items():
        for variant,rows in comps.items():
            counts=by_form[form][variant]
            for i,flags in rows.items():
                base='alone' in comps['meeting'][i]
                actual='alone' in flags
                counts['paired_neither' if not base and not actual else
                       'paired_both' if base and actual else
                       'paired_meeting_only' if base else 'paired_variant_only']+=1
    first_examples={f:{v:sorted(((i,t) for i,t in starts.items()),key=lambda row:(row[1],row[0]))[:10]
                       for v,starts in comps.items()} for f,comps in alone_first.items()}
    return dict(starts_per_form=count, seed=SEED, maximum_round=6, direct_truth_table_control_checks=controls,
                forms=by_form,examples_with_sufficient_needed_laws_and_a_birth=first_examples,
                original_rounds=len(original),additional_distinct_reads_within_start=n_comp,
                variant_rounds_using_an_already_read_stage=n_reused,not_read=skipped,
                elapsed_seconds=round(time.monotonic()-t0,3),peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--starts',type=int,default=1000)
    args=parser.parse_args()
    result=compare(args.starts)
    write_json(HERE/('law_matched.json' if args.starts==1000 else 'law_matched_pilot.json'),result)
    print({k:v for k,v in result.items() if k not in ['forms','examples_with_sufficient_needed_laws_and_a_birth']})
    print({f:{v:q['starts_with_alone'] for v,q in vs.items()} for f,vs in result['forms'].items()})
