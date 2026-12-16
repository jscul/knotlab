"""Compare all named backward histories at fixed size four against disjoint generation."""
import json,sys
from itertools import permutations
from functools import cache
from collections import Counter
from direct import starts,demands,questions,back

@cache
def names(r):
    def mapped(mask,p):
        return sum(1<<p[i] for i in range(4) if mask>>i&1)
    return {tuple(sorted(((mapped(m,p),b) for m,b in r),key=lambda pair:pair[0]&-pair[0]))
            for p in permutations(range(4))}

def run(pilot):
    profiles=Counter(demands(tuple(15^(h>>(4*y)&15) for y in range(4))) for h in starts())
    rows=[]
    for profile,n in sorted(profiles.items())[:3 if pilot else None]:
        # Whole recipes. Generate every sequence by prepending a pair and closing under one matching.
        reached={()}
        rounds=[1]
        while True:
            add=set()
            for t in reached:
                prior=back(t,profile)
                if prior is not None:add.update(names(prior))
            if add<=reached:break
            reached.update(add)
            rounds.append(len(reached))
        # Single block productions. Generate by size and sign alone.
        types=set()
        def kind(a):return a[0].bit_count(),a[1]
        while True:
            possible={t for t in questions(15) if all(kind(a) in types for a in t)}
            add=set()
            for t in possible:
                if any(m<4 for m,b in t):continue
                r=back(t,profile)
                if r is None:continue
                assert len(r)==1
                add.add(kind(r[0]))
            if add<=types:break
            types.update(add)
        assert possible==reached
        rows.append(dict(demands=profile,rules=n,count=len(reached),rounds=rounds,types=sorted(types)))
    return dict(profiles=rows,counts=sorted(Counter(r['count'] for r in rows).items()))

if __name__=='__main__':print(json.dumps(run('--pilot' in sys.argv),indent=1,sort_keys=True))
