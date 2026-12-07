"""A fresh paid preparation after an actual substituted prefix. Original names stay fixed."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from dataclasses import replace
from functools import lru_cache
import gzip
import hashlib
import json
from pathlib import Path
import sys
from pysat.solvers import Minisat22
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import same_payer_replay as prior

def write(path, doc):
    raw=json.dumps(doc,sort_keys=True,separators=(',',':')).encode()
    path.write_bytes(gzip.compress(raw,compresslevel=4,mtime=0) if path.suffix=='.gz' else raw+b'\n')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

@lru_cache(1)
def inputs():
    starts=prior.sources()
    _, old=prior.original()
    native_children=tuple(prior.branch(q['physical_parent']) for q in old['both_paid_parents'])
    return starts,native_children,old['proposal']

def suffix_branch(n,base,leaf,fresh_start,prefix,outer_offset=0):
    """Fresh identities are distinct from the prefix's and all previous siblings'."""
    name=lambda x: x if x<n else fresh_start+x-n+outer_offset
    moves=prior.menus.translate(leaf.moves,name)
    clock=len(prefix)
    return replace(leaf,moves=prefix+moves,axes=tuple(map(name,leaf.axes)),output=name(leaf.output),
        mark=leaf.mark+clock,ancestors=tuple(t+clock for t in leaf.ancestors),
        leaf_checks=tuple((clock+a,clock+b,tuple(map(name,xs)),ws,cs) for a,b,xs,ws,cs in leaf.leaf_checks))

def renamed_top(old,n,start,prefix):
    def name(x):return x if x<n else start+x-n
    p=dict(old)
    p.update(tape=prefix+prior.menus.translate(prior.moves(old['tape']),name),
             axes=tuple(map(name,old['axes'])),outputs=tuple(map(name,old['outputs'])),third=name(old['third']),
             losses=tuple(old['losses']))
    p['parents']=tuple(b | {'output':name(b['output']),'axes':tuple(map(name,b['axes'])),
        'mark':len(prefix)+b['mark'],'ancestors':tuple(t+len(prefix) for t in b['ancestors'])} for b in old['parents'])
    return p

def pay(n,base,native,tape,axes,raw):
    if not raw['passes']:return {'passes':False,'stage':raw['stage']}
    table=raw['table']
    if not table['before_full'] or not table['newly_excluded_exactly_signed_pair'] or table['after_count']!=2**len(axes)-2:
        return {'passes':False,'stage':'measured_table'}
    actual=prior.chronology(base,tape)
    if actual:return {'passes':False,'stage':'inconsistent_physical_names','failure':actual}
    paid=prior.matched_width.paid_controls(native,n,base,tape,axes,raw['signs'],raw['interventions'])
    if not paid['passes']:
        return {'passes':False,'stage':paid['stage'],'role':paid.get('failed_role')}
    return {'passes':True,'raw':raw,'paid':paid,'axes':axes,'tape':tape}

def joined(n,base,native,leaves,root,template_start,width,prefix):
    cat=lambda tape: prefix+prior.menus.translate(tape,lambda x:x if x<template_start else width+x-template_start)
    proposal=renamed_top(root,template_start,width,prefix)
    parts=proposal['parents']
    # Physical lower and earlier upper history are retained in every case.
    local=[]
    for leaf in leaves:
        branch=suffix_branch(template_start,base,leaf,width,prefix)
        checked=pay(n,base,native,branch.moves,branch.axes,prior.faithful.search.parent_raw(n,base,branch))
        if not checked['passes']:return checked|{'phase':'individual_constituent'}
        local.append(checked)
    p2=leaves[1]; t=parts[0]['mark']
    second=suffix_branch(template_start,base,p2,width,proposal['tape'][:t],outer_offset=sum(f for _,_,f in leaves[0].moves))
    assert second.moves==proposal['tape'][:parts[1]['mark']]
    actual_second=pay(n,base,native,second.moves,second.axes,prior.faithful.search.parent_raw(n,base,second))
    if not actual_second['passes']:return actual_second|{'phase':'actual_second_constituent'}
    pos,word=proposal['axes'].index(4),proposal['losses'][0]
    raw=prior.faithful.search.top_raw(n,base,proposal,(4,int(word[pos])))
    if not raw['passes']:return {'passes':False,'stage':raw['stage'],'phase':'top'}
    masks=tuple(int(q['original'],16) for q in raw['signs'])
    serial=[]
    for order,ordinary in zip(((0,1),(1,0)),prior.serial_tapes(template_start,leaves,root,None),strict=True):
        which,body=ordinary; assert which==order
        real=cat(body); history=native.replay(real)
        if not history['passes']:return {'passes':False,'stage':'serial_payment','order':order,'refused':history['first_refusal']}
        before_join=base+prior.menus.laws(real[:-2])
        _, info=prior.menus.together(leaves,order,template_start)
        outs=tuple(width+v['output']-template_start for v in info)
        for j,sg in enumerate((proposal['sign'],1-proposal['sign'])):
            complete=masks[j]
            for stage,outputs in [(before_join,outs),*((base+prior.menus.laws(q['tape']),(q['axes'][-1],)) for q in local)]:
                clauses=[tuple(sign*(i+1) for i in row) for row in stage for sign in (1,-1)]
                with Minisat22(bootstrap_with=clauses) as model:
                    pins=tuple((i+1)*(1 if (complete>>i)&1 else -1) for i in range(n))
                    for v in outputs:
                        lit=(v+1)*(1 if sg else -1)
                        if not model.solve(assumptions=pins+(lit,)) or model.solve(assumptions=pins+(-lit,)):
                            return {'passes':False,'stage':'separate_original_polarity','v':v}
        serial.append({'order':order,'outputs':outs,'tape':real,'passes':True})
    if not all(sign['distinct_fixed_original_four_to_three']['passes'] and sign['distinct_fixed_original_four_to_three']['complete_original']!=sign['original'] for sign in raw['signs']):
        return {'passes':False,'stage':'distinct_complete_original'}
    result=pay(n,base,native,proposal['tape'],proposal['axes'],raw)
    if result['passes']:
        result.update(local=local,second=actual_second,serial=serial)
    return result

def brief(res,full):
    if not res['passes'] or full:return res
    raw=res['raw'];p=res['paid']
    return {'passes':True,'axes':res['axes'],'tape':res['tape'],'lower_cuts':[q[0] for q in raw['interventions'].values() if q[0] is not None],
        'before':raw['table']['before_count'],'after':raw['table']['after_count'],'losses':raw['table']['after_missing'],
        'literal_cuts':list(raw['interventions']),'paid_comparisons':p['decoded_comparisons'],
        'signs':[{'word':s['word'],'original':s['original'],'before':s['before'],'after_sibling':s.get('after_sibling'),
                  'cuts':{k:c.get('same_original') for k,c in s['cuts'].items()}} for s in raw['signs']],
        'serial_orders':[q['order'] for q in res.get('serial',[])],
        'individuals':[q['paid']['decoded_comparisons'] for q in res.get('local',[])],
        'actual_second':None if 'second' not in res else res['second']['paid']['decoded_comparisons']}

def run(arg):
    n,age,z,full=arg;timer=perf_counter();starts,private,other=inputs();original=starts[n]
    prefix=original.tape[:age-1]+((original.tape[age-1][0],z,False),)
    old=prior.menus.law(original.tape[age-1]);new=prior.menus.law(prefix[-1]);width=n+sum(f for _,_,f in prefix)
    assert old!=new and old not in prior.menus.laws(prefix)
    # Prioritize a different roster of lower causes and different measured width.
    if n==47:
        plans=[('separate_eight',47,(private[1],),None),('original_seven',47,(private[0],),None)]
    else:
        plans=[('exterior_thirteen',47,private,other),('seam_twelve',139,original.leaves,original.root)]
    with prior.exact_only(prior.EarlierWords()), (prior.declared_anchors(original.anchors) if n==139 else nullcontext()):
        base=original.base;native=prior.faithful.NativeReplay(base)
        initial=native.replay(prefix);assert initial['passes']
        attempts=[]
        for label,template_start,leaves,root in plans:
            if root is None:
                b=suffix_branch(template_start,base,leaves[0],width,prefix)
                res=pay(n,base,native,b.moves,b.axes,prior.faithful.search.parent_raw(n,base,b))
            else:
                res=joined(n,base,native,leaves,root,template_start,width,prefix)
            if res['passes']:
                assert old not in prior.menus.laws(res['tape'])
                assert res['tape'][age-1]==prefix[-1]
                provenance=brief(res,full);attempts.append((label,provenance));break
            attempts.append((label,res))
    return {'n':n,'age':age,'third':z,'replacement':new,'displaced':old,'attempts':attempts,'seconds':perf_counter()-timer}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--case',nargs=3,type=int);ap.add_argument('--full',action='store_true');ap.add_argument('--workers',type=int,default=2);ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();start=perf_counter()
    if args.case:
        obj=run((*args.case,args.full))
    else:
        inp=ROOT/'research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json'
        rows=json.loads(inp.read_text())['rows']
        tasks=[(q['lower_names'],q['age'],z,False) for q in rows for z in q['other_legal_old_thirds']]
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            results=list(pool.map(run,tasks,chunksize=3))
        obj={'menu_sha256':digest(inp),'cases':results,'seconds':perf_counter()-start}
    write(args.output,obj)
    if args.case: print([(k,x.get('stage','paid')) for k,x in obj['attempts']],round(obj['seconds'],3))
    else: print(len(obj['cases']),Counter((q['n'],q['attempts'][-1][1]['passes']) for q in obj['cases']),round(obj['seconds'],3))
if __name__=='__main__':main()
