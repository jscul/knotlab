"""Audit the order proof on literal single-issue tables. No use of a pullback procedure."""
import json,sys
from functools import cache
from itertools import product

@cache
def blocks(mask):
    if not mask:return ((),)
    j=mask & -mask
    ans=list(blocks(mask^j))
    for s in range(mask+1):
        if s!=j and s&j and not s&~mask:
            for rem in blocks(mask^s):ans.append((s,)+rem)
    return tuple(ans)

def audit(n,pilot):
    total=(1<<n)-1
    h=[{w for w in range(1,total) if w.bit_count()%2==p} for p in (0,1)]
    counts=dict(partitions=0,questions=0,even_supported=0,odd_supported=0,
                strictly_more_odd=0,marked_even=0,marked_odd=0)
    for k,fam in enumerate(blocks(total)):
        if pilot and k>=20:break
        counts['partitions']+=1
        union=sum(fam)
        need=1<<(union.bit_count()-len(fam))
        signs=[]
        for table in h:
            groups={}
            for w in table:
                key=(w&~union,tuple((w&b).bit_count()%2 for b in fam))
                groups[key]=groups.get(key,0)+1
            signs.append({v for (outside,v),size in groups.items() if size==need})
        for forced in product(*[(0,1) if g.bit_count()%2==0 else (0,) for g in fam]):
            fits=[{sign for sign in types if all(not a or not b for a,b in zip(sign,forced))}
                  for types in signs]
            counts['questions']+=1
            assert not fits[0] or fits[1],fam
            counts['strictly_more_odd']+=int(bool(fits[1]) and not fits[0])
            for b,t in enumerate(fits):
                if not t:continue
                counts[['even_supported','odd_supported'][b]]+=1
                for i,g in enumerate(fam):
                    if g.bit_count()%2==0 and not forced[i]:
                        assert any(c[i] for c in t),(b,fam,i)
                        counts[['marked_even','marked_odd'][b]]+=1
    return counts

if __name__=='__main__':
    pilot='--pilot' in sys.argv
    print(json.dumps({n:audit(n,pilot) for n in ([8] if pilot else [4,6,8])},indent=1))
