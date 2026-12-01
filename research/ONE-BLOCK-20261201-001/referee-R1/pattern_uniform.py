"""Direct finite-state check of the displayed majority readings at arbitrary length."""
import argparse
from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path
from time import perf_counter


def uv(t):
    return 3+2*t, 4+2*t


def x(t, side):
    return uv(t)[side ^ (t % 2)]


def majority(bits):
    return int(sum(bits) >= 2)


def nae(*bits):
    return len(set(bits)) > 1


def bit(pair, side):
    return (pair >> side) & 1


PAIRS = range(4)
# The last two pairs use a four-bit state. Each transition appends one pair.
NEXT = tuple(
    tuple(4*q + r for r in PAIRS
          if nae(bit(p, 1), bit(q, 0), bit(r, 0))
          and nae(bit(p, 0), bit(q, 1), bit(r, 1)))
    for p, q in product(PAIRS, repeat=2)
)
FIRST = tuple(
    (a,b,c,p,q) for a,b,c,p,q in product(range(2), range(2), range(2), PAIRS, PAIRS)
    if nae(a,b,c) and nae(b,bit(p,0),bit(p,1)) and nae(a,bit(p,0),bit(q,0))
    and nae(a,bit(p,1),bit(q,1))
)


def powers():
    current = tuple(frozenset([i]) for i in range(16))
    seen = {current:0}
    for t in range(1,100):
        following = tuple(frozenset(out for item in row for out in NEXT[item])
                          for row in current)
        if following in seen:
            return seen[following], t
        seen[following] = t
        current = following
    raise AssertionError("transition powers did not repeat")


@cache
def masks(width):
    return tuple(sum(1 << value for value in range(1 << width) if value & (1 << i))
                 for i in range(width))


@cache
def projection(names):
    """Bit w is set if the raw values coded by w extend through the last marked level."""
    width = len(names)
    full = (1 << (1 << width)) - 1
    single = masks(width)
    slots = {name:i for i,name in enumerate(names)}
    last = max([1] + [(name-3)//2 for name in names if name>=3])
    def fixed(name, value):
        if name not in slots:
            return full
        ones = single[slots[name]]
        return ones if value else full ^ ones
    vals = [0]*16
    for a,b,c,p,q in FIRST:
        raw = (a,b,c,bit(p,0),bit(p,1),bit(q,0),bit(q,1))
        mask = full
        for name,value in enumerate(raw):
            mask &= fixed(name,value)
        vals[4*p+q] |= mask
    for t in range(2,last+1):
        la,lb = uv(t)
        filt = [fixed(la,bit(r,0)) & fixed(lb,bit(r,1)) for r in PAIRS]
        following = [0]*16
        for state, possible in enumerate(vals):
            for new in NEXT[state]:
                following[new] |= possible
        vals = [v & filt[k % 4] for k,v in enumerate(following)]
    admitted = 0
    for v in vals:
        admitted |= v
    return admitted


def majority_words(blocks):
    names = tuple(sorted(set().union(*map(set,blocks))))
    where = {name:i for i,name in enumerate(names)}
    admitted = projection(names)
    result = 0
    while admitted:
        low = admitted & -admitted
        raw = low.bit_length()-1
        word = sum(majority([(raw>>where[n])&1 for n in b]) << j for j,b in enumerate(blocks))
        result |= 1 << word
        admitted -= low
    return result


def raw_laws(end):
    laws = [(0,1,2),(1,*uv(0)),(0,uv(0)[0],uv(1)[0]),(0,uv(0)[1],uv(1)[1])]
    for t in range(2,end+1):
        laws.extend((uv(t)[s],uv(t-1)[s],uv(t-2)[1-s]) for s in (0,1))
    return laws


def reading_families(end):
    left = set()
    right = set()
    for side in (0,1):
        shared = (*uv(3), x(6,side))
        for i in range(6,end+1):
            left.add(((2,*uv(1)),(*uv(2),x(i,1-side)),shared))
        for j,k in product(range(7,end+1),range(8,end+1)):
            right.add((shared,(*uv(4),x(j,side)),(*uv(5),x(k,1-side))))
    return left,right


def ambiguous(b, law):
    names = tuple(sorted(set(b) | set(law)))
    where = {name:i for i,name in enumerate(names)}
    admitted = projection(names)
    local = [0]*8
    while admitted:
        low = admitted & -admitted
        raw = low.bit_length()-1
        m = majority([(raw>>where[n])&1 for n in b])
        lvalue = sum(((raw>>where[n])&1) << j for j,n in enumerate(law))
        local[lvalue] |= 1 << m
        if local[lvalue] == 3:
            return True
        admitted -= low
    return False


def check_literal():
    end=2
    names=tuple(range(3+2*(end+1)))
    laws=raw_laws(end)
    expected=0
    for val in range(1<<len(names)):
        if all(nae(*((val>>name)&1 for name in law)) for law in laws):
            expected |= 1<<val
    assert projection(names)==expected
    return dict(raw_distinctions=len(names), states=(1<<len(names)), admitted=expected.bit_count())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    tic=perf_counter()
    end=8 if args.pilot else 26
    exponent=powers()
    assert exponent==(6,8) and all(NEXT)
    left,right=reading_families(end)
    multiple=Counter(majority_words(row) for row in left | right)
    assert set(multiple)=={126}
    blocks={b for r in left | right for b in r}
    rules=raw_laws(end)
    ambiguity=sum(ambiguous(b,law) for b in blocks for law in rules)
    assert ambiguity==len(blocks)*len(rules)
    # Swap the member at level seven in the second block of the first kind.
    positive=((2,*uv(1)),(*uv(2),x(7,1)),(*uv(3),x(6,0)))
    flipped=(positive[0],(*uv(2),x(7,0)),positive[2])
    positive_result=majority_words(positive)
    alternate=majority_words(flipped)
    assert positive_result==126 and alternate==255
    result=dict(last_representative_level=end, unrestricted_relation_powers_equal=exponent,
                unrestricted_transition_row_lengths=list(map(len,NEXT)),
                first_law_states=len(FIRST), left_triples=len(left), right_triples=len(right),
                majority_word_masks=dict(multiple), distinct_blocks=len(blocks), laws=len(rules),
                law_block_tests=ambiguity, incorrect_late_member_control=dict(correct_mask=positive_result,
                   changed_mask=alternate, correct_raw_blocks=positive, changed_raw_blocks=flipped),
                literal_control=check_literal(), runtime_seconds=round(perf_counter()-tic,4))
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))

if __name__=="__main__":
    main()
