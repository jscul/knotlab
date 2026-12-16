"""One whole missing class on k pooled names. Exhaust every hidden group size pattern."""
from itertools import combinations_with_replacement
import sys,json

def supports(profile):
    # For each exterior use its one count within each group. Across the
    # possible free fillings track chosen parity, group total parity,
    # whether all sixes so far are odd and whether all are mixed.
    states={frozenset([(0,0,True,True)])}
    for k in profile:
        following=set()
        for s in states:
            for fixed in range(7-k):
                following.add(frozenset((c^(x%2),h^((x+fixed)%2),a and (x+fixed)%2==1,
                                          m and 0<x+fixed<6) for c,h,a,m in s for x in range(k+1)))
        states=following
    yes=[False,False]
    for s in states:
        for c in (0,1):
            for odd in (0,1):
                yes[odd]|=all(m and h==(len(profile)+odd)%2 and (odd or not a)
                              for i,h,a,m in s if c==i)
    return list(map(bool,yes))

def check(r):
    row={}
    for v in combinations_with_replacement(range(7),r):
        size=sum(v)
        if size<2:continue
        x=row.setdefault(size,[0,0,0])
        x[0]+=1
        for i,y in enumerate(supports(v),1):x[i]+=y
    assert all(bool(e)==(k<=4*(r-1)) and bool(o)==(k<=4*r) for k,(_,e,o) in row.items())
    return row

print(json.dumps({r:check(r) for r in range(2,3 if '--pilot' in sys.argv else 6)},indent=1))
