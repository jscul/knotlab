"""Direct truth sets and quantification over all old pair completions."""
from itertools import product,combinations
from pathlib import Path
from collections import Counter
from math import comb
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ISSUE-SIZE-20261216-001'))
from control import check


def seed(n,k):
    return {z for z in range(1<<n) if k<=z.bit_count()<=n-k and (z.bit_count()-k)%2==0}


def move(H,n,p,q):
    # Compress away the two paid positions. Restore all completions satisfying
    # the new rule on those positions for one fixed old and new exterior.
    keep=[i for i in range(n) if i not in p]
    C=Counter()
    for word in H:
        old=sum(((word>>i)&1)<<j for j,i in enumerate(keep))
        ab=sum(((word>>i)&1)<<j for j,i in enumerate(p))
        C[old]|=1<<ab
    need=[sum(1<<a for a in range(4) if
           ((u.bit_count()+a.bit_count())%2 or u.bit_count()+a.bit_count() in (0,q+2)))
          for u in range(1<<q)]
    return {z|(u<<(n-2)) for z,mask in C.items()
              for u,bits in enumerate(need) if mask&bits==bits}


def inspect(H,n,h):
    minimum={v for v in H if v.bit_count()==h}
    assert H and minimum and min(v.bit_count() for v in H)==h
    assert H=={((1<<n)-1)^v for v in H}
    assert all((v.bit_count()-h)%2==0 for v in H)
    offers=0
    for i,j in combinations(range(n),2):
        t=(1<<i)|(1<<j)
        all_words=any(v^t in H for v in H)
        assert all_words==any(v^t in minimum for v in minimum)
        offers+=all_words
    return dict(size=n,h=h,minimum=len(minimum),offers=offers,pairs=comb(n,2),total=len(H))


def partitions(bits):
    if not bits:
        yield ()
        return
    low=bits&(-bits)
    for p in partitions(bits-low):
        yield p+(low,)
        for i,x in enumerate(p):
            yield p[:i]+(low|x,)+p[i+1:]


def certificate(H,n,h):
    # Enumerate each whole product of parity classes, including odd blocks.
    # Count all lock choices on even blocks, with no other testing assumptions.
    use=set()
    totals=Counter()
    for P in partitions((1<<n)-1):
        totals['partitions']+=1
        size=1<<(n-len(P))
        nums=Counter(sum(((x&a).bit_count()%2)<<i for i,a in enumerate(P)) for x in H)
        valid=[x for x,c in nums.items() if c==size]
        even=sum(1<<i for i,a in enumerate(P) if a.bit_count()%2==0)
        lock=even
        while True:
            totals['lock_tables']+=1
            D={x for x in valid if not x&lock}
            if D:
                d=len(P)-lock.bit_count()
                totals['live']+=1
                assert d>=h and min(x.bit_count() for x in D)==h
                if d==h:
                    totals['unique']+=1
                    assert D=={((1<<len(P))-1)^lock}
                else:
                    assert all(any((x^y).bit_count()==2 for y in D) for x in D)
            if not lock:break
            lock=(lock-1)&even
        if len(P)==h and even==(1<<h)-1:
            # Candidate partition. Test all one-per-class words directly,
            # without consulting membership of any larger word.
            groups=[[1<<j for j in range(n) if a>>j&1] for a in P]
            if all(sum(x) in H for x in product(*groups)):
                totals['cover']+=1
                use.update(z for z in range(1<<n) if all((a&z).bit_count()%2 for a in P))
    assert use==H
    return dict(totals)


def run(pilot):
    out={}
    for n,k in ([(6,3)] if pilot else [(n,k) for n in (4,6,8) for k in range(1,n//2+1)]):
        H=seed(n,k)
        v=check(n,{format(z,'0'+str(n)+'b') for z in H})
        assert v['is_knot']
        base=dict(canonical=v,before=inspect(H,n,k),test=certificate(H,n,k))
        out[str((n,k))]=base
        base['changes']={}
        for q,r in [(4,6),(6,4)]:
            mid=move(H,n,(0,1),q)
            l=n+q-2
            a=inspect(mid,l,k+1)
            if l<=8:a['test']=certificate(mid,l,k+1)
            further=[]
            for ij in [(0,1),(0,n-2),(n-2,n-1)]:
                K=move(mid,l,ij,r)
                if K:
                    further.append(inspect(K,n+6,k+2))
                else:
                    further.append('refusal')
            base['changes'][str(q)]=dict(first=a,second=further)
    return out


if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),sort_keys=True,indent=1))
