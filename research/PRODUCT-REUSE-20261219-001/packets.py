"""Sign tests after a second internal payment, before imposing the surrounding total."""
import sys,json
from itertools import combinations

def mix(w,n):return 0<w<2**n-1
def p(w):return w.bit_count()&1
def census(s):
    H={x<<s|r for x in range(1,63) for r in range(1<<s) if mix(r,s) or not p(x)}
    out={}
    for name,i,j in [('rr',0,1),('rx',0,s),('xx',s,s+1)]:
        # Payers erased. Keep all orientations exactly.
        pos=[a for a in range(s+6) if a not in (i,j)]
        W=set()
        for w in H:
            if w>>i&1 or w^(1<<i)^(1<<j) not in H:continue
            top=sum((w>>k&1)<<(m+6) for m,k in enumerate(pos))
            W.update(top|f for f in range(1,63) if p(f)!=((w>>j)&1))
        n=s+10
        assert W and all((w^((1<<n)-1)) in W for w in W)
        vals=[{p(w) for w in W if not w>>k&1 and w^(1<<k) in W} for k in range(n)]
        out[name]=[len(W),sorted({p(w) for w in W}),sum(bool(a) for a in vals),sum(len(a)==2 for a in vals)]
    return out
if __name__=='__main__':print(json.dumps({s:census(s) for s in ([2] if '--pilot' in sys.argv else [2,3,4])}))
