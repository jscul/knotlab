"""Exact, full-state, complement-symmetric ternary coverage on an unchanged physical stage."""
from ctypes import CDLL,c_int,c_uint64,POINTER
from functools import lru_cache
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter
import subprocess

from pysat.solvers import Glucose4, Minisat22

HERE=Path(__file__).resolve().parent
WORK=None
TRACE=[]


@lru_cache(None)
def native():
    global WORK
    WORK=TemporaryDirectory(prefix='paid-ternary-cover-')
    lib=Path(WORK.name)/'cover.so'
    subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared','-Wall','-Wextra','-Werror',str(HERE/'ternary_cover.cpp'),'-o',str(lib)],check=True)
    f=CDLL(str(lib)).uncovered
    f.argtypes=[c_int,c_int,POINTER(c_uint64),c_int,POINTER(c_int),c_uint64,c_int,POINTER(c_int)]
    f.restype=c_int
    return f


def pattern(full,a,b,c):
    first=(full>>a)&1
    return (((full>>b)&1)^first)*2+(((full>>c)&1)^first)


def exact_gate(stage,inherited_states=()):
    start=perf_counter()
    names=tuple(sorted({v for t in stage for v in t})); n=len(names)
    idx={v:k for k,v in enumerate(names)}; bits=(1<<(max(names)+1))-1
    ks=[tuple(sorted(idx[v] for v in t)) for t in stage]
    encoded=[c for t in stage for c in ([v+1 for v in t],[-v-1 for v in t])]
    masks=[sum(1<<v for v in t) for t in stage]
    def valid(full):
        return all((full&m) not in (0,m) for m in masks)
    rng=Random(0x6cd60b2)
    models=list(dict.fromkeys(f&bits for f in inherited_states if valid(f)))
    rng_models=0;targeted=0;rounds=0
    def witness(sat):
        return sum(1<<(u-1) for u in sat.get_model() if u>0)&bits
    def finish(passes,extra):
        row=dict(passes=passes,method='complete_bit_parallel_ternary_witness_cover',active_names=n,
                 sampled_models=rng_models,additional_models=targeted,distinct_models=len(models),rounds=rounds,
                 seconds=round(perf_counter()-start,6),**extra)
        if passes:
            row['full_states_hex']=[hex(m) for m in models]
        TRACE.append(row)
        return row,tuple(models)
    with Glucose4(bootstrap_with=encoded) as sat:
        for _ in range(max(32,192-len(models))):
            phi=rng.getrandbits(max(names)+1)
            sat.set_phases([v+1 if phi>>v&1 else -v-1 for v in names])
            subset=rng.sample(names,min(n,12))
            if sat.solve(assumptions=[v+1 if phi>>v&1 else -v-1 for v in subset]):
                models.append(witness(sat));rng_models+=1
        if not models:
            if not sat.solve():
                return finish(False,dict(failure='whole_stage_unsatisfiable'))
            models.append(witness(sat))
        while True:
            rounds+=1
            models=list(dict.fromkeys(models)); count=len(models);blocks=(count+63)//64
            packed=(c_uint64*(n*blocks))()
            for i,v in enumerate(names):
                for k in range(blocks):
                    column=sum(((m>>v)&1)<<j for j,m in enumerate(models[64*k:64*k+64]))
                    packed[i*blocks+k]=column
            flat=(c_int*(3*len(ks)))(*(v for t in ks for v in t))
            cap=12000
            out=(c_int*(4*cap))()
            matched=native()(n,blocks,packed,len(ks),flat,(1<<(1+(count-1)%64))-1,cap,out)
            if not matched:
                assert all(valid(m) for m in models)
                return finish(True,dict(total_ternary_projections=n*(n-1)*(n-2)//6))
            fresh=[]
            for i in range(abs(matched)):
                ai,bi,ci,w=out[4*i:4*i+4];a,b,c=names[ai],names[bi],names[ci]
                if any(pattern(m,a,b,c)==w for m in fresh):continue
                if not sat.solve(assumptions=[-a-1,b+1 if w&2 else -b-1,c+1 if w&1 else -c-1]):
                    signed=[-a-1,b+1 if w&2 else -b-1,c+1 if w&1 else -c-1]
                    with Minisat22(bootstrap_with=encoded) as other:
                        assert not other.solve(assumptions=signed)
                    return finish(False,dict(failure='whole_stage_missing_word',triple=(a,b,c),word=f'{w:03b}'))
                m=witness(sat);assert pattern(m,a,b,c)==w
                models.append(m);fresh.append(m);targeted+=1
            assert fresh
