"""Post-registration size control. One Boolean bit per actual word of 22 living names."""
from itertools import combinations,combinations_with_replacement
from math import comb
from fractions import Fraction
import sys,json
def masks(n):
    h=1<<(1<<n)
    yield h-1
    for i in range(n):
        width=1<<i
        if i<3:
            b=[170,204,240][i]
            yield int.from_bytes(bytes([b])*(1<<(n-3)),'little')
        else:
            yield int.from_bytes((bytes(width//8)+bytes([255])*(width//8))*(1<<(n-i-1)),'little')
def run(full):
    n=22
    allw,*one=masks(n)
    zero=[allw^v for v in one]
    groups=[list(range(a,b)) for a,b in zip([0,3,6,10,16],[3,6,10,16,22])]
    def par(g):
        v=0
        for i in g:v^=one[i]
        return v
    def mixed(g):
        a=b=0
        for i in g:a|=one[i];b|=zero[i]
        return a&b
    def flip(H,i):
        return (H&one[i])>>(1<<i)|(H&zero[i])<<(1<<i)
    r,x,u,y,z=map(mixed,groups)
    sign=par(range(n))
    out={}
    for cross in ([True,False] if full else [True]):
        base=y&z&((x&u) if cross else ((x|allw^par(groups[3]))&(u|allw^par(groups[4]))))
        H=base&r&(allw^sign)
        both=H|(base&sign)
        sect=[H.bit_count(),(base&sign).bit_count()]
        for a,b in combinations(range(5),2):
            i,j=groups[a][0],groups[b][0]
            for W in (H,both):
                diff=flip(flip(W,i),j)^W
                assert diff&(one[i]^one[j]),(cross,a,b)
                assert W&flip(flip(W,i),j)
        pat={}
        for a,b in combinations_with_replacement(range(5),2):
            i,j=groups[a][0],groups[b][int(a==b)]
            J=H&flip(flip(H,i),j)
            assert J
            # Removing the payers leaves each survivor group symmetric.
            G=[[k for k in g if k not in (i,j)] for g in groups]+[[i]*6]
            # Inside fresh six any pair pays. Between a survivor and fresh,
            # changing one old payer suffices by both-orientation symmetry.
            adj=[{l} for l in range(6)]
            for l,m in combinations(range(6),2):
                if J&flip(flip(J,G[l][0]),G[m][0]):
                    adj[l].add(m);adj[m].add(l)
            assert all(adj[l]==adj[m] for l in range(6) for m in adj[l])
            sizes=sorted(sum(len(G[k]) for k in adj[l]) for l in range(6) if min(adj[l])==l)
            pat[str(sizes)]=pat.get(str(sizes),0)+(comb(len(groups[a]),2) if a==b else len(groups[a])*len(groups[b]))
        assert sum(pat.values())==231
        out[str(cross)]={'counts':sect,'splits':pat}
    return out
if __name__=='__main__':print(json.dumps(run('--pilot' not in sys.argv),indent=2))
