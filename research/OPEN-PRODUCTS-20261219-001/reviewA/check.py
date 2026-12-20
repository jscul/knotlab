"""Independent finite check of every symmetric original block question at two sixes."""

from functools import cache
from itertools import product
from time import perf_counter
import argparse
import json


@cache
def block(a,b):
    # A product must exclude all four whole-group constants. For each class
    # store its actual local sign pairs and which local constants are possible.
    signs=[0,0]
    constants=[0,0]
    for x,y in product(range(1<<a),range(1<<b)):
        p,q=x.bit_count()%2,y.bit_count()%2
        s=p^q
        signs[s]|=1<<(2*p+q)
        constants[s]|=(x==0)+2*(x==(1<<a)-1)+4*(y==0)+8*(y==(1<<b)-1)
    return tuple(zip(signs,constants))


@cache
def append_masks(s,t):
    return sum(1<<u for u in {i^j for i in range(4) if s&(1<<i)
                               for j in range(4) if t&(1<<j)})


@cache
def extend(options,a,b,must_even):
    choices=block(a,b)[:1] if must_even else block(a,b)
    return frozenset((append_masks(s,t),flags&local) for s,flags in options for t,local in choices)


def profiles(n):
    # Permutation within either six changes no section. Its orbits of block
    # questions are multisets of (number of A, number of B, freely chosen/even).
    types=[]
    for a,b in product(range(n+1),repeat=2):
        if a+b:
            types.append((a,b,False))
            if not (a+b)%2:
                types.append((a,b,True))
    def walk(p,a,b,opts):
        if a==b==0:
            yield opts
            return
        for i in range(p,len(types)):
            i1,i2,forced=types[i]
            if a>=i1 and b>=i2:
                yield from walk(i,a-i1,b-i2,extend(opts,i1,i2,forced))
    yield from walk(0,n,n,frozenset([(1,15)]))


def read_masks(opts):
    return {s for s,flags in opts if not flags}


def admits(masks,section):
    return any(m&section==m for m in masks)


def run(width):
    counts={'questions':0,'rich':0,'odd_sum':0,'odd_odd_singleton':0,'prepared':0}
    for opts in profiles(width):
        masks=read_masks(opts)
        rich,opposite,separate=(admits(masks,s) for s in (9,6,8))
        const00=admits(masks,1)
        assert not opposite or rich
        assert not const00 or (opposite and separate)
        assert not separate or rich
        counts['questions']+=1
        counts['rich']+=rich
        counts['odd_sum']+=opposite
        counts['odd_odd_singleton']+=separate
        counts['prepared']+=opposite or separate

    sections=[]
    for c,d in product((0,1),repeat=2):
        sections.append(sum(1<<(2*a+b) for a,b in product((0,1),repeat=2)
                            if not (a^b^c^d) and (a,b,c,d) not in [(1,1,0,0),(0,0,1,1)]))
    assert sections==[1,6,6,8]
    result={'width':width,'compiled_question_counts':counts,'prepared_sections':sections}
    if width>=4:
        # Two tested equal pairs, and a free whole parity class on each of
        # the two even-sized remainders. At width six each remainder has four.
        opts=frozenset([(1,15)])
        for a,b,must_even in [(1,1,True),(1,1,True),(width-2,0,False),(0,width-2,False)]:
            opts=extend(opts,a,b,must_even)
        ms=read_masks(opts)
        assert ms=={9}
        result['separating_question_mask']=list(ms)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,choices=(2,4,6),required=True)
    args=parser.parse_args()
    start=perf_counter()
    out=run(args.width)
    out['seconds']=round(perf_counter()-start,5)
    print(json.dumps(out,indent=2))
