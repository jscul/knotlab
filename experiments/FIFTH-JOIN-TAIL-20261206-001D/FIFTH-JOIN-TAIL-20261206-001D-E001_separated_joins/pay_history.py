"""Read the sealed chronological lower and its exact chosen upper writes."""
from argparse import ArgumentParser
from dataclasses import dataclass
from resource import RUSAGE_SELF,getrusage
from time import perf_counter
from pathlib import Path
import sys
from itertools import product
from pysat.solvers import Minisat22

from verify_upper import (ROOT, original, read, frozen, object_sha, file_sha, menus, faithful, paid_search,
                          mapped_source, paid_base, paid_join, declared_anchors, EarlierWords, exact_only)
from physical import dump

sys.path.insert(0,str(ROOT/'research/ROUGH-WEAVE-20261206-001A'))
from accretion import Growth
TICKET='FIFTH-JOIN-TAIL-20261206-001D'
C=TICKET[:-1]+'C'
PUB=ROOT/'artifacts'/C/(C+'-E001_native_modules')
OUT=ROOT/'artifacts'/TICKET/(TICKET+'-E001_separated_joins')
HASH={3:'04a430ba0fef10279a18dc044d1e791f6b57cfd5dd793860973ad415cb6d3ce3',
      5:'32d29b33704bdb025ef15df0c41030ac9e09dc2ecc6345a4ad8145d2aae22c53'}
ANCHORS=((35,44),(36,37))


@dataclass
class Node:
    indices:tuple
    mapping:dict
    status:object


def renumber(explicit,indices,n):
    mapping={v:v for v in range(n)}
    for age in indices:
        payer,third,fresh=explicit[age]
        assert all(x in mapping for x in payer)
        if fresh:
            assert third not in mapping
            mapping[third]=len(mapping)
        else:assert third in mapping
    return mapping,menus.translate(tuple(explicit[i] for i in indices),mapping.__getitem__)


def in_parent(child,parent_mapping,indices):
    inverse={value:key for key,value in child.mapping.items()}
    b=child.status.branch
    def name(v):return parent_mapping[inverse[v]]
    def age(t):return indices.index(child.indices[t-1])+1
    return {'mark':age(b.mark),'output':name(b.output),'axes':tuple(map(name,b.axes)),
            'ancestors':tuple(map(age,b.ancestors)),'cuts':b.cuts,'losses':b.losses},tuple(sorted(map(name,child.status.retained_pair)))


def physical_induction(n,base,explicit,elements,node,x):
    children=tuple(elements[v] for v in node['children'])
    indices=tuple(sorted((*children[0].indices,*children[1].indices,*node['upper_indices'])))
    assert indices[-2:]==tuple(node['upper_indices']) and len(set(indices))==len(indices)
    mapping,tape=renumber(explicit,indices,n)
    info=[in_parent(k,mapping,indices) for k in children]
    parents=tuple(v[0] for v in info)
    left, right=tuple(p['output'] for p in parents)
    third=mapping[node['output']]
    assert tuple(mapping[v] for v in node['child_outputs'])==(left,right)
    assert tape[-2:]==((info[0][1],third,True),(tuple(sorted((left,third))),right,False))
    assert min(info[0][1])>=n and x not in info[0][1] and info[0][1]!=info[1][1]
    assert tuple(sorted((left,right))) not in faithful.held_pairs(base+menus.laws(tape[:-2]))
    axes=tuple(mapping[v] for v in node['axes'])
    loss=node['hole_x0']
    assert loss[axes.index(x)]=='0' and len(loss)==len(axes)
    prop={'tape':tape,'parents':parents,'axes':axes,'third':third,'outputs':(left,right),
          'sign':int(loss[-1]),'losses':(loss,loss.translate(menus.FLIP)),'mode':'fresh_output',
          'serial_order':'sealed_lower_leaf_then_joint_chronology'}
    return indices,mapping,{'proposal':prop,'physical_left_pair':info[0][1]},children


def verify_anchor_neighborhood(base,tape,sep,x,cause_indices,all_axes):
    original_rows=tuple(base[i] for i in cause_indices)
    forbidden=set(v for row in original_rows for v in row)|set(all_axes)|{x}
    forbidden.update(v for s in sep for v in (s['separator'],s['entry'],s['exit']))
    forbidden.update(v for move in tape for v in (*move[0],move[1]))
    result=[]
    for pair in ANCHORS:
        a,b=pair
        neighborhoods=tuple(tuple(row for row in base if v in row) for v in pair)
        partners=[{tuple(i for i in row if i!=v) for row in group} for v,group in zip(pair,neighborhoods)]
        support={v for group in neighborhoods for row in group for v in row}
        assert not support&forbidden and not partners[0]&partners[1] and pair in faithful.held_pairs(base)
        result.append({'pair':pair,'incident_rows':neighborhoods,'support':sorted(support)})
    assert set(result[0]['support']).isdisjoint(result[1]['support'])
    return result


def pinned_separators(x,separators,base,tape,matched):
    """Exact four-original projections with the separator itself pinned."""
    readouts=[]
    expected={''.join(map(str,b)) for b in product((0,1),repeat=4)
              if len(set(b[:3]))>1 and len(set((b[0],b[2],b[3])))>1}
    stages={'initial_lower': base,'actual_before_final':base+menus.laws(tape[:-1])}
    stages.update((label,row['stage']) for label,row in matched['literal'].items())
    for label,stage in stages.items():
        enc=[tuple(s*(v+1) for v in row) for row in stage for s in (1,-1)]
        with Minisat22(bootstrap_with=enc) as solver:
            roles=[]
            for cut in separators:
                names=(x,cut['exit'],cut['separator'],cut['entry'])
                observed=[]
                for word in product((0,1),repeat=4):
                    if solver.solve(assumptions=[(v+1)*(2*b-1) for v,b in zip(names,word,strict=True)]):
                        observed.append(''.join(map(str,word)))
                assert set(observed)<=expected
                roles.append({'originals':names,'allowed_patterns':observed,'additional_missing':sorted(expected-set(observed))})
            readouts.append({'intervention':label,'physical_stage_sha256':object_sha(stage),'separators':roles})
    return {'axes_order':['x','exit','separator','entry'],'bridge_alone_allows':sorted(expected),'stages':readouts}


def execute(k):
    source=PUB/f'depth{k}.json'
    assert file_sha(source)==HASH[k]
    out=OUT/f'depth{k}'
    assert not (out/'result.json').exists(),'Preserve released evidence'
    if k==5:assert read(OUT/'depth3/result.json')['status']=='paid'
    doc=read(source)
    base,explicit=frozen(doc['lower']),frozen(doc['upper'])
    n,x=doc['lower_names'],doc['shared_original']
    assert x==4 and n in (94,376) and len(explicit)=={3:22,5:94}[k] and doc['index_basis']==0
    assert Growth.replay(base).knots==list(base) and object_sha(base)==doc['lower_sha256']
    assert object_sha(explicit)==doc['upper_sha256']
    source_base,prior=original()
    child=prior['both_paid_parents'][0]['physical_parent']
    building={};summary=[];start=perf_counter(); observer=EarlierWords()
    anchors=verify_anchor_neighborhood(base,explicit,doc['separators'],x,doc['cause_indices'],doc['axes'])
    with exact_only(observer) as gate,declared_anchors(ANCHORS):
        for node in doc['tree']:
            i=node['node'];time0=perf_counter();early=len(observer.rows);initial=len(gate.TRACE)
            if 'module' in node:
                mod=doc['modules'][node['module']]
                indices=tuple(node['upper_indices']);mapping,tape=renumber(explicit,indices,n)
                branch=mapped_source(source_base,child,mod['original_map'],base,n)
                assert branch.moves==tape and branch.cuts==tuple(mod['cause_indices']) and branch.output==mapping[node['output']]
                assert branch.axes==tuple(map(mapping.__getitem__,node['axes'])) and branch.losses[0]==node['hole_x0']
                result,receipt=paid_base(n,base,branch);level=2
            else:
                indices,mapping,spec,sides=physical_induction(n,base,explicit,building,node,x)
                result,receipt=paid_join(n,base,tuple(s.status for s in sides),x,spec,observer)
                level=(len(node['cause_indices'])).bit_length()-1
            node_file=out/f'node{i:02d}.json.gz'
            if result:
                assert result.branch.cuts and set(result.branch.cuts)==set(node['cause_indices'])
                assert result.retained_pair==tuple(sorted((mapping[node['companion']],mapping[node['output']])))
                assert result.branch.mark==len(indices)
                if i==doc['tree'][-1]['node']:
                    pins=pinned_separators(x,doc['separators'],base,explicit,receipt['winner']['paid'])
                    dump(out/'pinned_separators.json',pins)
            dump(node_file,{'level':level,'node':node,'source_upper_indices':indices,'global_to_local_grown':{g:v for g,v in mapping.items() if g>=n},
                            'paid':bool(result),'receipt':receipt})
            content=receipt.get('winner',receipt)
            entry={'node':i,'level':level,'stage':receipt['stage'],'cause_count':len(node['cause_indices']),
                   'width':len(node['axes']),'literal_upper_writes':len(indices),'source_indices':indices,
                   'anchored_paths_checked':content.get('paid',{}).get('decoded_comparisons',0),
                   'signed_returns':sum(len(s['cuts']) for s in content.get('raw',{}).get('signs',[])),
                   'distinct_additional_prebirths':len(observer.rows)-early,'additional_complete_covers':len(gate.TRACE)-initial,
                   'seconds':perf_counter()-time0,'path':str(node_file.relative_to(ROOT)),'sha256':file_sha(node_file)}
            summary.append(entry)
            print('depth',k,'node',i,entry['stage'],'controls',entry['anchored_paths_checked'],'seconds',round(entry['seconds'],2),flush=True)
            if result is None:break
            building[i]=Node(indices,mapping,result)
        dump(out/'native_prefixes.json.gz',{'distinct_intact_cut_matched_old_births':list(observer.rows.values()),'exact_ternary_covers':gate.TRACE})
    full=len(building)==len(doc['tree'])
    if full:
        root=building[doc['tree'][-1]['node']]
        assert root.indices==tuple(range(len(explicit))) and root.status.branch.moves==explicit
        assert len(root.status.branch.cuts)==2**k and root.status.branch.losses==tuple(doc['lost_words'])
        assert summary[-1]['anchored_paths_checked']=={3:82,5:274}[k]
    result={'status':'paid' if full else 'registered_native_refusal','levels':k,'source_file':str(source.relative_to(ROOT)),
            'file_sha256':HASH[k],'lower_sha256':doc['lower_sha256'],'upper_sha256':doc['upper_sha256'],'lower_names':n,
            'lower_knots':len(base),'upper_writes':len(explicit),'shared_original':x,'separators':doc['separators'],
            'receipt_anchors':anchors,'nodes':summary,'width':len(doc['axes']),'axes':doc['axes'],'lost_words':doc['lost_words'],
            'complete_ternary_covers':len(gate.TRACE),'distinct_old_prebirth_checks':len(observer.rows),
            'prefix_witnesses_sha256':file_sha(out/'native_prefixes.json.gz'),'seconds':perf_counter()-start,'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}
    dump(out/'result.json',result)
    return result


if __name__=='__main__':
    parser=ArgumentParser();parser.add_argument('--depth',type=int,choices=(3,5),required=True)
    args=parser.parse_args();res=execute(args.depth);print(res['status'],res['seconds'])
