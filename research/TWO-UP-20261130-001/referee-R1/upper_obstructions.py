"""Test locality of alternative upper covers on every ternary relation of the named reading pool."""
import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations
from time import perf_counter

from nonalternating import covers
from overlap import triples
from upper_readings import HERE, cells


def small_bits(bits, whole):
    # Keep 8 separated blocks of 32 actual allowed states as positive witnesses.
    scale = whole.bit_length()
    low = (1<<32)-1
    return sum(((bits >> ((scale-32)*i//7)) & low) << (32*i) for i in range(8))


def audit(n):
    _, clauses, desc, cols, whole = triples(n, False)
    ops = [op for _,op in desc]
    full = [cols[d] for d in desc]
    scope = len(full)
    sample = [small_bits(v,whole) for v in full]
    sample_all = (1<<256)-1
    relations = []
    for t in combinations(range(scope),3):
        small = cells(sample_all,[sample[i] for i in t])
        if all(small):
            continue
        support = [bool(v) for v in cells(whole,[full[i] for i in t])]
        if all(support) or not all(support[w] or support[w^k] for k in (1,2,4) for w in range(8)):
            continue
        relations.append((t,small))

    @cache
    def determining(group,operator):
        p,q=group
        val = full[p] & full[q] if operator=='both' else full[p] | full[q]
        sampled = small_bits(val,whole)
        for t,small in relations:
            if p in t and q in t:
                return t
            if any((sampled & cell) and (~sampled & cell) for cell in small):
                continue
            if not any((val & cell) and (~val & cell) for cell in cells(whole,[full[i] for i in t])):
                return t
        return None

    stats=Counter()
    assignments=Counter()
    witnesses=[]
    for groups, word in covers(clauses,ops):
        vs=[[full[i] for i in p] for p in groups]
        final=[vs[0][0]&vs[0][1],vs[1][0]|vs[1][1],vs[2][0]|vs[2][1]]
        if not all(cells(whole,final)[:7]) or not all(f & final[1] & final[2] for f in vs[0]):
            continue
        stats['seven words and both top members needed']+=1
        assert not (final[0] & final[1] & final[2])
        if any(determining(group,op) is not None for group,op in zip(groups,('both','either','either'))):
            continue
        stats['all ternary relations in the named pool pass locality']+=1
        options = sum(len(w)>1 for w in word)
        counts0=sum(w==(groups[0][0],) for w in word)
        if not options:
            assigns=tuple(w[0] for w in word)
            key=('three to one' if counts0 in (1,3) else
                 'only the second group chooses' if assigns[0]==assigns[1] else
                 'only the third group chooses' if assigns[0]==assigns[2] else 'alternating')
        else:
            key='more than one cover'
        assignments[key]+=1
        if len(witnesses)<2 or (key=='three to one' and not any(w['kind']==key for w in witnesses)):
            witnesses.append({'kind':key,'groups':[[desc[i] for i in p] for p in groups],
                              'four assignments in second/third group product order':
                               [[groups[0].index(i) for i in w] for w in word]})
    return {'upper readings':scope,'all triples checked':scope*(scope-1)*(scope-2)//6,
            'all proper, pairwise-free ternary relations':len(relations),
            'counts':stats,'survivors by cover':assignments,'examples':witnesses}


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args=ap.parse_args()
    start=perf_counter()
    first=audit(8)
    print('eight-knot pilot seconds',perf_counter()-start,flush=True)
    if not args.pilot:
        rows={8:first}
        for n in (9,10,11):
            rows[n]=audit(n)
            print(n,rows[n]['counts'],rows[n]['survivors by cover'],flush=True)
        (HERE/'upper_obstructions.json').write_text(json.dumps(rows,indent=2)+'\n')
