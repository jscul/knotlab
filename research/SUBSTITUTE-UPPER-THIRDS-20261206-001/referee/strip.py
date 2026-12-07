"""All private one-/two-pin interface masks on all lengths of the fresh chain."""
from itertools import combinations, product
from collections import Counter
import json
from time import perf_counter


STATES=list(product((0,1),repeat=2))
ORIGINALS=list(product((0,1),repeat=3))


def step(pairs):
    return {(b,c) for a,b in pairs for c in (0,1) if len({a,b,c})>1}


def mask(events):
    result=0
    for i,(x,a,z) in enumerate(ORIGINALS):
        states={(x,a)}
        for gap,bit in events:
            for _ in range(gap):
                states=step(states)
            wanted=z if bit=='z' else bit
            states={p for p in states if p[1]==wanted}
        if states:result|=1<<i
    return result


def ref(k,length=6,z_index=2):
    private=set(range(length))-{z_index}
    families={}
    for names in combinations(sorted(private),k):
        for signs in product((0,1),repeat=k):
            ev=sorted([*zip(names,signs),(z_index,'z')])
            events=tuple((j-(-1 if i==0 else ev[i-1][0]),b) for i,(j,b) in enumerate(ev))
            families.setdefault(mask(events),[names,signs])
    return families


def arbitrary(k,minimum_index):
    families={}
    for z_at in range(k+1):
        for gaps in product(range(1,5),repeat=k+1):
            lhs=gaps[:z_at+1]
            if 4 not in lhs and sum(lhs)-1 < minimum_index:continue
            for signs in product((0,1),repeat=k):
                events=list(zip(gaps,[*signs[:z_at],'z',*signs[z_at:]]))
                families.setdefault(mask(events),events)
    return families


def main():
    for initial in STATES:
        board={initial}
        for _ in range(4):board=step(board)
        assert board==set(STATES) and step(board)==board
    out=[]
    for minimum in [0,1,2,3,4,8]:
        row={}
        for k in range(3):
            reference=ref(k)
            target=arbitrary(k,minimum)
            cover={};missing={}
            for m,e in target.items():
                eligible=[r for r in reference if (r & m)==r]
                if eligible:
                    witness=max(eligible,key=int.bit_count)
                    cover[hex(m)]=dict(reference=hex(witness),names_and_values=reference[witness])
                else:missing[hex(m)]=e
            row[k]=dict(reference_masks=len(reference),target_masks=len(target),dominated=cover,uncovered=missing)
        out.append({'zero_based_z_index_at_least':minimum,'private_pins':row})
    print(json.dumps(out,indent=2))


if __name__=='__main__':main()
