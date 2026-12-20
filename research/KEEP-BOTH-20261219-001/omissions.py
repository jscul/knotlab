"""Restore each old pair in one matched unit. X, Y, D are still whole."""
from collections import Counter
from itertools import product
from json import dumps
from sys import argv

bits=(0,1)
fours=list(product(bits,repeat=4))


def mixed(group):
    return min(group)!=max(group)


def supports(l,m,x,y,d,within):
    # A fresh mixed issue with sign x restores two letters summing to 1+x.
    incoming=set()
    for i,j in product(bits, repeat=2):
        if within:
            left=(i,i^1^x)+l
            right=(j^1^y,j)+m
        else:
            left=(i,j^1^y)+l
            right=(i^1^x,j)+m
        if not mixed(left) or not mixed(right):
            return None
        for a,b,c in product(bits, repeat=3):
            u=(a,a^1^(sum(left)%2),b,b^1^(sum(right)%2),c,c^1^d)
            if not mixed(u):
                return None
            incoming.add(sum(u)%2)
    assert len(incoming)==1
    return incoming.pop()


def run(within,words):
    # Each key fixes all three supported issue signs as well as the entrance.
    cnt=Counter()
    for l,m in product(words,fours):
        for x,y,d in product(bits,repeat=3):
            h=supports(l,m,x,y,d,within)
            if h is not None:
                key=f'{x}{y}{d}/{sum(l)%2}{sum(m)%2}/{h}'
                cnt[key]+=1
                if x*y*d:
                    assert mixed(l) and mixed(m)
                    assert sum(l)%2+sum(m)%2 in ([0,1] if within else [1])
                    assert h==(sum(l)+sum(m))%2
    return cnt


if __name__=='__main__':
    pilot='pilot' in argv
    output={}
    for within in bits:
        count=run(within,fours[:2] if pilot else fours)
        entry={'counts_of_remainder_words':dict(sorted(count.items()))}
        if not pilot:
            main={k[4:]:v for k,v in count.items() if k.startswith('111/')}
            assert main==({'01/1':48,'10/1':48}|({'00/0':36} if within else {}))
            entry['entrances']={which:sorted({key[-1] for key in count
                       if all(p=='?' or p==q for p,q in zip(which,key))})
                       for which in ('111','11?','1?1','?11')}
            assert entry['entrances']['11?']==['0','1']
        output[['across','within'][within]]=entry
    print(dumps(output,indent=2))
