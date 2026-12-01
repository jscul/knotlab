"""Count structural reading opportunities and verify a nonlocal roster where possible."""
import argparse
from collections import Counter
from ctypes import CDLL, c_char_p, c_int, c_ubyte, POINTER
from itertools import combinations
from math import comb
from pathlib import Path
from random import Random
import resource
from subprocess import run
from tempfile import TemporaryDirectory
from time import perf_counter
import json
from pysat.solvers import Solver
from growth_replay import FORMS, iter_stages, load_sample
from strict_recount import HERE, C6, G5, archive_status, bits, encode, read_supports


def build_counter(folder):
    libpath = Path(folder) / 'strict_rosters.so'
    run(['c++','-std=c++17','-O3','-fPIC','-shared',str(HERE/'strict_rosters.cpp'),'-o',str(libpath)],check=True)
    lib = CDLL(str(libpath))
    fn = lib.packing_count
    fn.argtypes = (c_int,POINTER(c_ubyte))
    fn.restype = c_char_p
    return fn


def count_rosters(fn, n, compatible):
    matrix = (c_ubyte * len(compatible)).from_buffer(compatible)
    return int(fn(n,matrix))


def compatibility(laws,n):
    good = bytearray([1]) * (n*n)
    for i in range(n):
        good[n*i+i]=0
    for law in laws:
        members = tuple(b.bit_length()-1 for b in bits(law))
        for x,y in combinations(members,2):
            good[n*x+y]=good[n*y+x]=0
    return good


def table_count(good,n):
    family = [sum(1<<i for i in t) for t in combinations(range(n),3)
              if all(good[n*x+y] for x,y in combinations(t,2))]
    return sum((a|b|c).bit_count()==9 for a,b,c in combinations(family,3))


def controls(fn):
    comparisons=[]
    rng=Random(31718)
    for n in (9,11,14,29,70):
        good=compatibility([],n)
        result=count_rosters(fn,n,good)
        assert result==comb(n,9)*280
        comparisons.append({'case':'all pairs compatible','distinctions':n,'count':result})
    for i in range(40):
        n=9+i%4
        good=compatibility([],n)
        threshold=(1+i%8)/10
        for x,y in combinations(range(n),2):
            if rng.random()<threshold:
                good[n*x+y]=good[n*y+x]=0
        result=count_rosters(fn,n,good)
        assert result==table_count(good,n)
        comparisons.append({'case':'independent random pair deletions','trial':i,'distinctions':n,'count':result})
    for label,stage in [('five-law control',G5),('six-law control',C6)]:
        laws,names=encode(stage)
        n=len(names)
        good=compatibility(laws,n)
        result=count_rosters(fn,n,good)
        assert result==table_count(good,n)
        witness,_,_=nonlocal_roster(laws,n)
        assert witness
        comparisons.append({'case':label,'distinctions':n,'count':result,
                            'one_nonlocal_roster': [list(b.bit_length()-1 for b in bits(m)) for m in witness]})
    return comparisons


def nonlocal_roster(laws,n):
    # Solve once for two allowed states. Turn equality on at exactly the
    # inspected law, and demand opposite majorities on the block under test.
    as_ids=lambda m: tuple(b.bit_length() for b in bits(m))
    supports=list(map(as_ids,laws))
    clauses=[[s*x for x in k] for k in supports for s in (1,-1)]
    clauses += [[x+n if x>0 else x-n for x in cl] for cl in clauses]
    selectors = [2*n+i+1 for i in range(len(laws))]
    for e,k in zip(selectors,supports):
        for x in k:
            clauses.extend(([-e,-x,x+n],[-e,x,-x-n]))
    known = {}
    checks = 0
    masks = read_supports(laws,n)
    full = (1 << n)-1
    def blocks(available):
        for a in bits(available):
            rest=available & -(a<<1) & ~masks[a]
            for b in bits(rest):
                last=rest & -(b<<1) & ~masks[b]
                for c in bits(last):
                    yield a|b|c
    with Solver(bootstrap_with=clauses) as solver:
        def nonlocal_block(block):
            nonlocal checks
            if block not in known:
                gate=2*n+len(laws)+len(known)+1
                for x,y in combinations(as_ids(block),2):
                    solver.add_clause([-gate,-x,-y])
                    solver.add_clause([-gate,x+n,y+n])
                ok=True
                for e in selectors:
                    checks+=1
                    if not solver.solve(assumptions=[gate,e]):
                        ok=False
                        break
                known[block]=ok
            return known[block]
        for a in blocks(full):
            if nonlocal_block(a):
                for b in blocks(full^a):
                    if nonlocal_block(b):
                        for c in blocks(full^a^b):
                            if nonlocal_block(c):
                                return (a,b,c),len(known),checks
    return None,len(known),checks


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--limit',type=int,default=1000)
    p.add_argument('--output',type=Path)
    p.add_argument('--controls',action='store_true')
    args=p.parse_args()
    start=perf_counter()
    with TemporaryDirectory(prefix='strict_roster_build_',dir=HERE) as folder:
        count=build_counter(folder)
        if args.controls:
            out={'controls':controls(count)}
        else:
            final=archive_status(HERE.parent/'out')
            sample=list(load_sample().items())[:args.limit]
            cache={}
            forms={}
            zeros=[]
            for form in FORMS:
                cats={}
                all_starts=set()
                nonlocal_starts=set()
                for index,source in sample:
                    for r,stage in iter_stages(source,form):
                        if r==0:
                            continue
                        all_starts.add(index)
                        k=tuple(sorted(tuple(sorted(law)) for law in stage))
                        if k not in cache:
                            laws,names=encode(stage)
                            n=len(names)
                            total=count_rosters(count,n,compatibility(laws,n))
                            witness,examined,checks=nonlocal_roster(laws,n) if total else (None,0,0)
                            cache[k]=(total,bool(witness),examined,checks)
                        total,nonlocal_ok,examined,checks=cache[k]
                        key=final.get((form,index,r),'cutoff')
                        row=cats.setdefault(key,Counter())
                        row['funded_stages']+=1
                        row['stages_with_a_structural_roster']+=bool(total)
                        row['unordered_structural_rosters']+=total
                        row['stages_with_a_fully_nonlocal_roster']+=nonlocal_ok
                        row['largest_number_of_blocks_tested_in_nonlocality_search']=max(
                            row['largest_number_of_blocks_tested_in_nonlocality_search'],examined)
                        row['largest_number_of_locality_queries_at_one_stage']=max(
                            row['largest_number_of_locality_queries_at_one_stage'],checks)
                        if nonlocal_ok:
                            nonlocal_starts.add(index)
                        elif total:
                            zeros.append({'form':form,'census_entry':index,'grown_round':r,'structural_rosters':total})
                forms[form]={'by_author_final_disposition':cats,'funded_starts':len(all_starts),
                             'starts_with_a_fully_nonlocal_roster':len(nonlocal_starts)}
            out={'forms':forms,'starts_per_form':len(sample),'stages_with_structural_candidates_but_no_fully_nonlocal_roster':zeros,
                 'distinct_named_stage_keys':len(cache)}
    out['seconds_including_compilation']=round(perf_counter()-start,4)
    out['peak_resident_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    data=json.dumps(out,indent=2,sort_keys=True)+'\n'
    if args.output:
        args.output.write_text(data)
    else:
        print(data,end='')


if __name__=='__main__':
    main()
