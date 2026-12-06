"""Exact older-A target cofactors in a sealed physical catalogue and five sampled frames."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from time import process_time
import gc
import gzip
import json
import os
import resource
import sys

os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
from pysat.solvers import Minisat22

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TICKET='GROWN-LOWER-SUPPLY-20261206-001D'
FAMILY=TICKET+'-E001_older_words'
CODE=ROOT/'experiments'/TICKET/FAMILY
ARCH=ROOT/'artifacts'/TICKET/FAMILY
sys.path.insert(0,str(CODE))
from group_distance_validate import (FirstJoin, KINDS, NAME, ParentFeasibility, Section, clauses, first_source_rows,
                                     holds_pair, lower_roster, pair_donors, parents_digest, parents_on, public_window,
                                     variants_on)

DRAWS=8_000_000
DTYPE=np.dtype([('i','<u4'),('j','<u4'),('obstruction','<u4'),('shared','u1'),('sign','u1'),('step','u1'),
                ('avoid','u1'),('ordered_steps','u1',(16,))])
assert DTYPE.itemsize==32


def load_gz(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw)),sha256(raw).hexdigest()


def hexsum(path):
    with path.open('rb') as src:
        return sha256(src.read()).hexdigest()


def bit_masks(pins):
    zero=one=0
    for n,b in pins:
        if b: one|=1<<n
        else: zero|=1<<n
    assert zero&one==0
    return zero,one


def indices(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask^=bit


class OriginalBoard:
    def __init__(self,base):
        self.engine=Minisat22(bootstrap_with=clauses(base))
        self.always=self.symmetry_checked()

    def symmetry_checked(self):
        engine=self.engine
        @lru_cache(maxsize=262144)
        def both(zero,one):
            units=[-(v+1) for v in indices(zero)] + [v+1 for v in indices(one)]
            # Contradictory cross-pins are legal input to a comparison and give UNSAT.
            direct=engine.solve(assumptions=units)
            reverse=engine.solve(assumptions=[-v for v in units])
            assert direct==reverse
            return direct
        return both

    def grade(self,z,o,drop_a,drop_b):
        assert self.always(z,o)
        if self.always(z|drop_a|drop_b,o): return 'escapes_all'
        if not self.always(z|drop_a,o) or not self.always(z|drop_b,o): return 'one_or_more_individually_forced'
        assert drop_a and drop_b and drop_a!=drop_b
        return 'only_jointly_impossible'

    def close(self):
        self.always.cache_clear()
        self.engine.delete()


def build(base,exact):
    with Section(base) as board:
        donors=pair_donors(base)
        width=len(set().union(*map(set,base)))
        window=public_window(tuple(donors),width)['pairs'] if exact else tuple(donors)
        sources,first=first_source_rows(board,donors,window,FirstJoin,holds_pair)
        parents,counts=parents_on(ParentFeasibility(board),sources)
    return parents,first,counts


def variant_rows(parents,count,selected=None):
    """Chunk the sealed variant generator, retaining its parent and per-parent drop order exactly."""
    vec=np.zeros((count,3),dtype='uint64') if selected is None else {}
    pos=0
    for offset in range(0,len(parents),1024):
        chunk=parents[offset:offset+1024]
        for v in variants_on(chunk):
            if selected is None or pos in selected:
                p=chunk[v.parent]
                if v.family=='A':
                    assert v.replaced is not None and dict(p.pins)[v.replaced]==1 and v.held_output==0
                    drop=1<<v.replaced
                else:
                    assert v.family=='C' and v.replaced is None and v.held_output==0
                    drop=0
                z,o=bit_masks(v.pins)
                if selected is None:
                    vec[pos]=(z,o,drop)
                else:
                    hidden=tuple(h for leaf in p.leaves for _,h in leaf.feeds)
                    vec[pos]=(z,o,drop,v.family,hidden)
            pos+=1
    assert pos==count and (selected is None or set(vec)==selected)
    return vec


def accumulate(buffer,vec,signatures):
    records=np.frombuffer(buffer,dtype=DTYPE)
    assert np.all(records['i']<records['j']) and np.all(records['step']==records['avoid'])
    assert np.all((records['obstruction']>0)&(records['step']<=2))
    a,b=vec[records['i']],vec[records['j']]
    keys=np.column_stack((a[:,0]|b[:,0],a[:,1]|b[:,1],np.minimum(a[:,2],b[:,2]),np.maximum(a[:,2],b[:,2]),records['step']))
    unique,weights=np.unique(keys,axis=0,return_counts=True)
    for sig,weight in zip(unique.tolist(),weights.tolist(),strict=True):
        signatures[tuple(sig)]+=weight
    return len(records)


def records(counts):
    out=[]
    for family in KINDS:
        for step in (0,1,2):
            values={s:counts[family,step,s] for s in ('escapes_all','one_or_more_individually_forced','only_jointly_impossible')}
            out.append({'family':family,'minimum':step,'n':sum(values.values()),'F_lost_after_older_A':values['one_or_more_individually_forced']+values['only_jointly_impossible'],**values})
    return out


def print_rows(done):
    total={k:sum(r[k] for r in done) for k in ('n','F_lost_after_older_A','escapes_all')}
    return total


def tally(signatures,base):
    board=OriginalBoard(base)
    counts=Counter()
    for (z,o,da,db,step),weight in signatures.items():
        family=('A' if da else 'C')+('A' if db else 'C')
        live=board.grade(z,o,da,db)
        counts[''.join(sorted(family)),step,live]+=weight
    queries=board.always.cache_info().misses
    board.close()
    return counts,queries


def exact39():
    start=process_time()
    report,summary_hash=load_gz(ARCH/(NAME+'.json.gz'))
    path=ARCH/(NAME+'_spellings.bin.gz')
    expected,=[ev for ev in report['payloads'] if Path(ev['path']).name==path.name]
    assert hexsum(path)==expected['sha256'] and path.stat().st_size==expected['bytes']
    base=lower_roster(report['base']); sec=process_time()
    parents,_,_=build(base,True)
    assert parents_digest(parents)==report['parents_sha256'] and len(parents)==report['parent_rows']
    vec=variant_rows(parents,report['physical_variants_in_canonical_order'])
    del parents; gc.collect()
    prepared=process_time()-sec
    nominal=report['counts']['signed_spellings']
    signatures=Counter()
    with gzip.open(path,'rb') as stream:
        price_start=process_time(); first=stream.read(DTYPE.itemsize*32768)
        done=accumulate(first,vec,signatures)
        pilot_counts,pilot_queries=tally(signatures,base)
        pilot_seconds=process_time()-price_start
        estimate=pilot_seconds*nominal/done
        assert estimate<900, f'Projected post-index signed tally {estimate:.2f} CPU seconds'
        print('Complete frame pilot',done,'records;',round(pilot_seconds,3),'CPU s;',round(estimate,1),'CPU s estimated for full tally',flush=True)
        for buffer in iter(lambda:stream.read(DTYPE.itemsize*65536),b''):
            done+=accumulate(buffer,vec,signatures)
    assert done==nominal
    counts,checks=tally(signatures,base)
    rows=records(counts)
    archived={(family,int(step)):n for family,step,avoid,banned,n in report['family_minimum_avoid_banned_and_count'] if banned}
    assert all(row['n']==archived.get((row['family'],row['minimum']),0) for row in rows)
    result={'canonical_parent_hash':report['parents_sha256'],'full_original_base_sha':report['base_sha256'],
            'spelling_gz_sha':expected['sha256'],'source_report_sha':summary_hash,'rows':rows,**print_rows(rows),
            'physical_original_target_blocked_on_unaltered_roster':0,'any_original_word_blocked_on_unaltered_roster':nominal,
            'distinct_physical_cofactor_and_step_keys':len(signatures),'signed_input_or_cofactor_queries_each_with_two_polarities':checks,
            'archive_rows_verified':done,'historical_36_factorization':report['predecessor'],
            'calibration_price':{'prepared_parents_cpu_s':round(prepared,3),'rows':len(first)//DTYPE.itemsize,
                                 'both_signs_cache_queries':pilot_queries,'cpu_s':round(pilot_seconds,4),'linear_cpu_estimate_after_preparation_s':round(estimate,3)},
            'cpu_s':round(process_time()-start,3)}
    print('Complete signed catalogue classified',result['n'],flush=True)
    return result


def grade34():
    data,fingerprint=load_gz(HERE/'complete_34.json.gz')
    source=data['source'];labels=source['physical_name_for_original_index']
    original=[tuple(labels[v] for v in row) for row in source['roster']]
    board=OriginalBoard(original); count=Counter()
    for a,b,panel,geo,_,_ in data['physical_matches']:
        ps=[data['parents_on_matches'][str(i)] for i in (a,b)]
        assert all(x['kind']=='A' for x in ps) and not data['original_panels'][str(panel)]['full']
        z,o=bit_masks(dict(ps[0]['pins']+ps[1]['pins']).items())
        drops=[1<<x['replaced_raw'] for x in ps]; grade=board.grade(z,o,*drops)
        assert not board.always(z|drops[0],o) and not board.always(z|drops[1],o)
        count['AA',data['geometries'][str(geo)]['whole']['minimum'],grade]+=1
    board.close(); rows=records(count)
    assert sum(r['F_lost_after_older_A'] for r in rows)==12
    return {'complete_34_sha':fingerprint,'rows':[r for r in rows if r['n']],**print_rows(rows),'both_individual_A_old_signs_forced':12,
            'physical_original_target_blocked_on_unaltered_roster':0,'any_original_word_blocked_on_unaltered_roster':12}


def sampled(history):
    start=process_time();path=ARCH/f'sample_distance_stream-{history}-at-{DRAWS}.json.gz'
    data,checksum=load_gz(path);base=lower_roster(data['base']);seen=data['signed_draws']
    assert data['raw_nominal_draws']==DRAWS
    ids={v for row in seen for v in row['variant_indices']}
    parents,first,parent_counts=build(base,False)
    assert parent_counts==data['parent_counts'] and first==data['source_counts']
    selected=variant_rows(parents,data['physical_variants'],ids)
    del parents; gc.collect(); board=OriginalBoard(base); counts=Counter(); axes_context=Counter()
    for row in seen:
        left,right=(selected[v] for v in row['variant_indices'])
        assert sorted((left[3],right[3]))==list(row['family']) and [list(left[4]),list(right[4])]==row['hidden_roles']
        z,o=left[0]|right[0],left[1]|right[1]
        grade=board.grade(z,o,left[2],right[2])
        assert (grade=='escapes_all')==row['A_old_context_both_signs_live']
        n=row['steps']; fam=row['family']; counts[fam,n,grade]+=1
        status=data['original_projections'][row['projection_index']]['status']
        axes_context[status,grade=='escapes_all']+=1
    board.close(); assert all(step in (0,1,2) for name,step,status in counts)
    rows=records(counts);total=print_rows(rows)
    assert total['n']==len(seen) and total['escapes_all']==data['whole_sample_counts'].get('A_old_context_both_signs_live',0)
    result={'sample_sha':checksum,'fixed_nominal_draws':DRAWS,'rows':[r for r in rows if r['n']],**total,
            'physical_original_target_blocked_on_unaltered_roster':0,'any_original_word_blocked_on_unaltered_roster':data['whole_sample_counts']['missing'],
            'draw_cross_counts':[{'original_panel':s,'F_escapes_all_older_A':live,'draws':n} for (s,live),n in sorted(axes_context.items())],
            'distinct_pairs':len({tuple(r['variant_indices']) for r in seen}),'different_used_variants':len(ids),
            'field_rechecked_in_both_signs_for_every_draw':True,'cpu_s':round(process_time()-start,3)}
    print('Sample field checked',history,len(seen),'draws',result['cpu_s'],'CPU s',flush=True)
    return result



def direct_examples():
    """Cross-check the mask reduction by installing the actual forbidden original words."""
    source,_=load_gz(ARCH/(NAME+'.json.gz'))
    basic=clauses(source['base'])
    board=OriginalBoard(source['base']); examples={}
    for case in source['examples']:
        ids=tuple(case['variant_ids'])
        if ids in examples: continue
        fixed=case['signed_original_pins']; z,o=bit_masks(fixed); old=[]; codes=[]
        for p in case['parents']:
            if p['family']=='C':
                codes.append(0); continue
            symbols=[n+1 if b else -n-1 for n,b in p['old_original_pins']]
            old.extend([symbols,[-v for v in symbols]])
            codes.append(1<<p['replaced_original'])
        grade=board.grade(z,o,*codes)
        with Minisat22(bootstrap_with=basic+old) as actual:
            offered=[n+1 if b else -n-1 for n,b in fixed]
            for sign in (1,-1):
                assert actual.solve(assumptions=[sign*v for v in offered])==(grade=='escapes_all')
        examples[ids]=grade
    board.close()
    return [[*ids,status] for ids,status in sorted(examples.items())]


def run():
    start=process_time(); whole=exact39(); small=grade34(); samples={}
    for h in ('0-39','0-51','2-51','2-thinned','0-thinned'):
        samples[h]=sampled(h)
    return {'scope':'Fixed old catalogue and five previously registered eight-million-draw rosters. No new draws or upper writes.',
            'test':'At the nominated original word F, simultaneously require each A parent’s dropped old measured sign to reverse. Test the global complement independently.',
            'complete_2_39':whole,'complete_1_34':small,'five_sampled_frames':samples,'cpu_s':round(process_time()-start,3)}


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
    resource.setrlimit(resource.RLIMIT_CPU,(1190,1200))
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    if '--verify-examples' in sys.argv:
        print(json.dumps(direct_examples(),separators=(',',':')))
        sys.exit(0)
    report=run()
    (HERE/'target_context_39.json').write_text(json.dumps(report,indent=2)+'\n')
