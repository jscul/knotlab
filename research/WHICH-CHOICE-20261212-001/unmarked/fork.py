"""Read back the past immediately before the next competition."""
from pathlib import Path
from collections import Counter
import sys,json,random,itertools
from check import Tape,check,measure,val,legal,read
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'combination'))
from replay import make_plan,write,opening,OPENING,ROOT,fresh,missing_diagram,pin,POLICY


def next_bit(prefix):
    n=len(prefix)+1
    if n==1:
        return 'X'
    old=prefix[n//2-1]
    return old if n%2==0 else {'X':'Y','Y':'X'}[old]


def by_length(total,active):
    n=0
    target=56
    while total>target:
        n+=1
        target=3*target+32
    assert total==target
    assert active%6==2
    m=(active-20)//6
    past=[]
    while m>1:
        assert m%3 and m>=14
        past.append('X' if m%3==1 else 'Y')
        m=(m-10-(m%3==2))//3
    assert m==1 and len(past)<=n
    return 'X'*(n-len(past))+''.join(reversed(past))


def split(roster,test):
    todo=list(roster)
    result=[]
    while todo:
        key=todo[0]
        same,other=[],[]
        for name in todo:
            (same if key==name or test(key,name) else other).append(name)
        result.append(tuple(same))
        todo=other
    return result


def prepared(prefix,reroute):
    t=Tape()
    for letter in prefix:
        t.enter(letter)
    _,candidates=check(t,prefix)
    q=next((i for i in candidates if i!=t.v),t.v) if reroute else t.v
    assert (q!=t.v)==reroute
    h=t.double(q)
    k=t.double(h)
    l=t.pay(h,k)
    m=t.pay(k,l)
    n=t.pay(k,l)
    data,_=measure(t.t)
    names=[(i,j) for i,size in enumerate(t.t[0]) for j in range(size)]
    random.Random(4380+len(names)).shuffle(names)
    parts=split(names,lambda a,b:legal(val(data,a[0],b[0])))
    active,=[p for p in parts if len(p)%6]
    sizes=Counter((len(p)-(20 if p==active else 0))//6 for p in parts)
    decoded=read(sizes)
    assert by_length(len(names),len(active))==decoded==prefix
    groups=split(active,lambda a,b:val(data,a[0],b[0])[0][0]==0)
    assert all(len(set(i for i,j in gp))==1 for gp in groups)
    assert {g[0][0]:len(g) for g in groups if len(g)!=6}=={q:4,h:3,k:3,l:4}
    assert all(legal(val(data,k,g)) for g in (m,q,n))
    return dict(total=len(names),exceptional=len(active),exchanges=dict(Counter(map(len,groups))),
                decoded=decoded,choice=next_bit(decoded),changed_source=reroute)


def conditional(isolated):
    # Independent direct conjoin-and-forget checks on the two local starts.
    s,_=opening(OPENING if isolated else OPENING[:1])
    p=make_plan(ROOT if isolated else fresh(9),0)
    for b in p.prep:
        s,_=write(s,b)
    d,whole=missing_diagram(s)
    active=[i for i in s.live if i==p.q[2] or POLICY.joint(d,whole,[(p.q[2],i)])]
    def exchange(i,j):
        return pin(d,whole,{i:1,j:0})==pin(d,whole,{i:0,j:1})
    groups=split(sorted(active),exchange)
    r,=[g for g in groups if len(g)==3 and pin(d,whole,dict.fromkeys(g,0))]
    k,=[g for g in groups if len(g)==3 and g!=r]
    sliced=pin(d,whole,dict.fromkeys(r,0))
    rest=[g for g in groups if g not in (k,r)]
    linked=[g for g in rest if POLICY.joint(d,sliced,[(k[0],g[0])])]
    x,=[g for g in rest if len(g)==4 and g not in linked]
    y=[g for g in linked if len(g)==6]
    h0,k0,l0,m0,n0=[b.output for b in p.prep]
    assert r==h0[3:] and k==k0[3:] and x==p.q[2:]
    assert set(linked)=={l0[2:],m0,n0} and set(y)=={m0,n0}
    for alt in y:
        a,b=(k[0],x[0]),(k[1],alt[0])
        assert POLICY.joint(d,whole,[a]) and POLICY.joint(d,whole,[b])
        assert not POLICY.joint(d,whole,[a,b])
    return dict(active=len(active),r=r,k=k,x=x,y=y,positive=linked)


def run(pilot):
    out={'local':[conditional(True),conditional(False)]}
    rows=[]
    for length in range(1 if pilot else 3):
        for seq in itertools.product('XY',repeat=length):
            for change in (False,True):
                rows.append(prepared(''.join(seq),change))
    out['prefixes']=rows
    # Count-only large cases, without constructing those large histories.
    tests={}
    for seq in ('YXYXXX','YXXYXX'):
        m=1
        for c in seq:
            m=(1 if c=='X' else 14) if m==1 else 3*m+10+(c=='Y')
        total=72*3**len(seq)-16
        bits=by_length(total,6*m+20)
        assert bits==seq
        tests[seq]=[total,6*m+20,next_bit(bits)]
    assert [x[-1] for x in tests.values()]==list('XY')
    out['size_arithmetic_only']=tests
    return out


if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),indent=2))
