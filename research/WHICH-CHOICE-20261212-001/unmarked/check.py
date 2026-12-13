"""Physical incidence trees. Decode a permuted table without a history."""
import itertools,json,random,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'TWO-COUNTS-20261212-001/tree'))
from trees import SEED, birth, measure, legal
from partition import val
OPENING=[(1,2),(3,9),(4,10),(5,11),(6,12),(7,8),(13,14)]


class Tape:
    def __init__(self):
        self.t=SEED
        live=dict.fromkeys(range(1,9),0)
        for r,(i,j) in enumerate(OPENING):
            g=self.pay(live.pop(i),live.pop(j))
            live.update(dict.fromkeys(range(9+6*r,15+6*r),g))
        self.v=live[39]
        assert self.t[0][self.v]==6

    def pay(self,i,j):
        group=len(self.t[0])
        self.t=birth(self.t,i,j)
        return group

    def double(self,i,n=1):
        for _ in range(n):
            g=self.pay(i,i)
        return g

    def enter(self,side,choose=None):
        q=self.v if choose is None else choose
        passive=[i for i,k in enumerate(self.t[0]) if k and i!=q]
        h=self.double(q)
        k=self.double(h)
        l=self.pay(h,k)
        m=self.pay(k,l)
        n=self.pay(k,l)
        d=self.pay(k,q if side=='X' else m)
        self.v=self.double(q)
        self.w=self.double(h)
        self.double(k)
        self.pay(q,m if side=='X' else q)
        self.pay(h,m)
        for g,count in [(l,2),(m,2),(n,3),(d,3)]:
            self.double(g,count)
        for g in passive:
            self.double(g,3)
        assert all(x in (0,6) for x in self.t[0])


def read(count):
    if count==Counter((1,1,4)):
        return ""
    ages={}
    for m in count:
        x,j=m,0
        while x%3==0:
            x//=3
            j+=1
        if x==1:
            ages[j]=count[m]
    age=max(ages)
    assert ages[age]==1 and len(ages)==age+1
    result=''.join('X' if ages[j]>1 else 'Y' for j in range(age-1,-1,-1))
    return result


def check(tape,expected):
    data,_=measure(tape.t)
    # Scramble the named roster. Multiplicity is used solely to avoid repeating
    # a physical ratio calculation for interchangeable positions.
    names=[(i,k) for i,s in enumerate(tape.t[0]) for k in range(s)]
    random.Random(4380+len(expected)).shuffle(names)
    sizes=Counter()
    collected=[]
    left=list(names)
    while left:
        anchor=left[0][0]
        part,others=[],[]
        for item in left:
            (part if legal(val(data,item[0],anchor)) else others).append(item)
        left=others
        size,rem=divmod(len(part),6)
        assert not rem
        sizes[size]+=1
        groups=Counter()
        unseen=part
        while unseen:
            here=unseen[0][0]
            same,different=[],[]
            for item in unseen:
                a,b=val(data,item[0],here)[1]
                (same if 2*a>b else different).append(item)
            assert len(same)==6 and all(i==here for i,k in same)
            unseen=different
            groups[here]+=1
        collected.append((size,list(groups)))
    recovered=read(sizes)
    candidates=[g for m,gs in collected if ((m>1 and m%3) if "Y" in recovered else m==1) for g in gs]
    assert recovered==expected and tape.v in candidates
    return dict(groups=len(names)//6,parts=sorted(sizes.elements(),reverse=True),
                choices_for_restart=len(candidates),recovered=recovered),candidates


def sample(bound):
    rows={}
    for n in range(1,bound+1):
        for seq in itertools.product('XY',repeat=n):
            t=Tape()
            for c in seq:
                t.enter(c)
            answer=''.join(seq)
            result,_=check(t,answer)
            rows[answer]=result
    return rows


if __name__=='__main__':
    print(json.dumps(sample(int(sys.argv[1])),indent=2))
