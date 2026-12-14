"""Output-size signatures of a write on a reduced missing-word description."""
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path
import sys

REDUCED = Path(__file__).resolve().parents[2] / 'TWO-COUNTS-20261212-001' / 'reduced'
sys.path.insert(0, str(REDUCED))
from shapes import C, all_shapes, layout
from test import masks, missing


@cache
def mask_pair(n):
    full, high = masks(n)
    return high, tuple(full ^ h for h in high)


def restrict(word, index, bit, width):
    _, low = mask_pair(width)
    result = (word >> (bit * (1 << index))) & low[index]
    for j in range(index, width - 1):
        result = (result | (result >> (1 << j))) & low[j+1]
    return result


def project(word, drop, width):
    for i in sorted(drop, reverse=True):
        word = restrict(word, i, 0, width) | restrict(word, i, 1, width)
        width -= 1
    return word


def fingerprint(word, width):
    high, low = mask_pair(width)
    probes=[]
    for i in range(width):
        step=1<<i
        moved=((word & low[i])<<step) | ((word & high[i])>>step)
        probes.append((word&moved).bit_count())
    return word.bit_count(), tuple(sorted(probes))


@cache
def signatures(n, protected, lookup=False, describe_output=False):
    full,high = masks(n)
    low = tuple(full ^ x for x in high)
    def toggle(word,i):
        s=1<<i
        return ((word & low[i])<<s) | ((word & high[i])>>s)
    def pair(word,i,j):
        return toggle(toggle(word,i),j)

    laws = set()
    total = 0
    for shape in all_shapes(n):
        sizes,kinds,graph = layout(shape)
        possible = [i for i,r in enumerate(sizes) if r==6 and kinds[i]==C and len(graph[i])==1] if protected else [None]
        if not possible:
            continue
        table = missing(shape,range(n))
        starts=[]
        offset=0
        for c in sizes:
            starts.append(offset)
            offset+=c
        for w in possible:
            counts=Counter()
            inputs=[i for i,r in enumerate(sizes) if (protected != 1 or i!=w) and r]
            for i,j in combinations_with_replacement(inputs,2):
                if i==j and sizes[i]<2:
                    continue
                a=starts[i]
                b=starts[j]+int(i==j)
                retained = table & pair(table,a,b)
                assert retained
                groups=[(6,a,None)]
                for site,size in enumerate(sizes):
                    used=(i==site)+(j==site)
                    if size>used:
                        groups.append((size-used,starts[site]+used,site))
                parts=[]
                fresh_old=[]
                for size,rep,index in groups:
                    for block in parts:
                        if retained & pair(retained,rep,block[0]):
                            if describe_output and block is parts[0]:
                                fresh_old.extend(range(rep,rep+size))
                            block[1] += size
                            block[2] += size if index is not None and (protected != 1 or index!=w) else 0
                            block[3] |= protected == 1 and index is not None and index==w
                            break
                    else:
                        parts.append([rep,size,size if index is not None and (protected != 1 or index!=w) else 0,
                                      protected == 1 and index is not None and index==w])
                receipt=parts[0]
                assert all(x[1]%2==0 for x in parts)
                wpart=next((p for p in parts if p[3]),None)
                mark=wpart[1] if protected == 1 else 0
                together=wpart is receipt
                new=receipt[1] if not together else 0
                extra=tuple(sorted(p[1] for p in parts if p is not receipt and p is not wpart))
                loss=int(sum(p[2]>0 for p in parts)>=2)
                depleted=tuple(sorted(r-(i==site)-(j==site) for site,r in enumerate(sizes)
                                      if kinds[site]==C and not(protected==1 and site==w)))
                key=loss,mark,new,extra,depleted
                if describe_output:
                    keys=set(range(n))-set(fresh_old)
                    key=key+(fingerprint(project(retained,keys,n),len(fresh_old)),)
                counts[key] += comb(sizes[i],2) if i==j else sizes[i]*sizes[j]
            assert sum(counts.values())==comb(n-(6 if protected == 1 else 0),2)
            signature=tuple(sorted(counts.items()))
            if lookup:
                assert w is not None
                words=project(table,range(starts[w],starts[w]+6),n)
                signature=fingerprint(words,n-6),signature
            laws.add(signature)
            total+=1
    assert total
    return tuple(sorted(laws))


if __name__=='__main__':
    for a in sys.argv[1:]:
        n=int(a)
        out=signatures(abs(n),n<0)
        print(a, len(out), flush=True)
