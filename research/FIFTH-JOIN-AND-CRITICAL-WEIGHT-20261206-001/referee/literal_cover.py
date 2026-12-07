"""Whole-stage cover by intersecting missing target-name sets over validated complete assignments."""
import ctypes
from functools import lru_cache
from itertools import chain
from pathlib import Path
from random import Random
from subprocess import run
from tempfile import TemporaryDirectory

from wide_paid import Cadical195, admitted, cnf, laws, literals, valid

LIB=None
WORK=None

def native():
    global LIB,WORK
    if LIB is not None:return LIB
    WORK=TemporaryDirectory(prefix='referee-physical-covers-')
    so=Path(WORK.name)/'cover.so'
    cpp=Path(__file__).with_name('retained_cover.cpp')
    run(['c++','-std=c++17','-O3','-shared','-fPIC','-Wall','-Wextra','-Werror',str(cpp),'-o',str(so)],check=True)
    lib=ctypes.CDLL(str(so))
    lib.gaps.argtypes=[ctypes.c_int]*3+[ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_uint64),ctypes.c_int,ctypes.POINTER(ctypes.c_int)]
    lib.gaps.restype=ctypes.c_int
    LIB=lib;return lib


def cover(stage):
    n=1+max(v for row in stage for v in row)
    assert {v for row in stage for v in row}==set(range(n))
    rows=tuple(tuple(sorted(r))for r in stage)
    row_masks=[sum(1<<v for v in r)for r in rows]
    arr=(ctypes.c_int*(3*len(rows)))(*chain.from_iterable(rows))
    blocks=(n+63)//64; rng=Random(17738901)
    models=[];seen=set();extra=0;rounds=0
    def add(sat):
        word=sum(1<<(v-1)for v in sat.get_model()if 0<v<=n)
        assert all(word&k not in (0,k)for k in row_masks)
        if word not in seen:models.append(word);seen.add(word)
    with Cadical195(bootstrap_with=cnf(rows))as sat:
        for _ in range(192):
            values=rng.getrandbits(n)
            sat.set_phases([i+1 if values>>i&1 else -i-1 for i in range(n)])
            chosen=rng.sample(range(n),min(9,n))
            if sat.solve(assumptions=[i+1 if values>>i&1 else -i-1 for i in chosen]):add(sat)
        assert models
        while True:
            rounds+=1
            buf=b''.join(v.to_bytes(8*blocks,'little')for v in models)
            q=(ctypes.c_uint64*(blocks*len(models))).from_buffer_copy(buf)
            out=(ctypes.c_int*8192)()
            found=native().gaps(n,len(models),len(rows),arr,q,2048,out)
            if not found:break
            previous=len(models)
            for i in range(found):
                a,b,c,w=out[4*i:4*i+4]; expected=((w>>1)&1,w&1)
                if any((((m>>a)^(m>>b))&1,((m>>a)^(m>>c))&1)==expected for m in models[previous:]):continue
                assert sat.solve(assumptions=literals((a,b,c),(0,*expected))),(a,b,c,w)
                add(sat)
            assert len(models)>previous
            extra+=len(models)-previous
    return {'terminal_size':n,'physical_full_models':len(models),'direct_incident_or_open_triples':n*(n-1)*(n-2)//6,
            'complement_normalized_triple_words':4*(n*(n-1)*(n-2)//6)-len(rows),'supplemental_SAT_models':extra,'full_cover_rounds':rounds}


def native_prefixes(base,tape,raw,stages):
    stage=base;old=0
    for move,law in zip(tape,laws(tape),strict=True):
        if not move[2]:
            with Cadical195(bootstrap_with=cnf(stage)) as board:
                assert admitted(board,law,'000') and admitted(board,law,'111')
            old+=1
        stage+=(law,)
    assert stage==stages['intact']
    # Every proper ternary word of an already written knot and every word of a never-written
    # triple restricts from its full terminal roster witness. Both constant words of a future
    # old write restrict from its prewrite witnesses. An omission recovers its two constants
    # from the full models in the two signed return tests; other words remain by monotonicity.
    return cover(stage)|{'all_terminal_words_for_actual_roster':True,'intact_prefixes':len(tape)+1,
                         'old_physical_writes_with_both_prewrite_constants':old,'omissions_verified':len(stages)-1}
