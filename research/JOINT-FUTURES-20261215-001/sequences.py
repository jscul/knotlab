"""Classify complete-turnover sequences by two simultaneous questions pulled back to the entrance."""
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path
import sys,json
from questions import pull

control=((1,2),(3,4),(5,6),(7,13),(8,14),(9,15),(10,11))
previous=Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'/'output.json'

@cache
def at_entrance(req):
    if req is None:return 0
    # Count the two entrance possibilities literally, for each question on the original six.
    seen={}
    for w in range(1,63):
        z=w;v=[]
        for s,forced in req:
            b=(w&s).bit_count()%2
            if b and forced:break
            z &= ~s
            v.append(b)
        else:
            key=w.bit_count()%2,z,tuple(v)
            seen[key]=seen.get(key,0)+1
    size=1<<sum(m.bit_count()-1 for m,f in req)
    return sum({1<<b for (b,z,v),n in seen.items() if n==size})

def query(tape,positive):
    req=((63<<(6*len(tape)),0),) if positive else ()
    for i,(a,b) in reversed(list(enumerate(tape,1))):
        req=pull(req,1<<(a-1),1<<(b-1),63<<(6*i))
    return at_entrance(req)

def classify(tape):
    legal=query(tape,False)
    if legal!=3:return 'failed'
    return {0:'clear',2:'copy',3:'set'}[query(tape,True)]

def roles(tape):
    return tuple(tuple(sorted(((x-1)//6,(y-1)//6))) for x,y in tape)

def alternatives(tape,including_equal=False):
    # Full turnover excludes any changed partner of origin zero. It remains unspent on the other history.
    live=set(range(7,6*len(tape)+1))-{i for pair in tape for i in pair}
    for j,(a,b) in enumerate(tape[:-1]):
        for payer,old in [(a,b),(b,a)]:
            if old<=6:continue
            for spare in sorted(live):
                if spare>6*(j+1):break
                if not including_equal and (spare-1)//6==(old-1)//6:continue
                yield tape[:j]+(tuple(sorted((payer,spare))),)+tape[j+1:]

def changes(tape,including_equal=False):
    counts=Counter()
    by_roles={}
    example=None
    for t in alternatives(tape,including_equal):
        k=roles(t)
        if k not in by_roles:by_roles[k]=classify(t)
        outcome=by_roles[k]
        counts[outcome]+=1
        if outcome=='copy' and example is None:example=t
    return dict(by_literal=dict(counts),by_roles=dict(Counter(by_roles.values())),copy=example)

def schedules(n):
    # One representative of every full-turnover birth-origin sequence with its exact number of name choices.
    def rec(tape,used,weight):
        if used[0]>6 or used[0]+2*(n-len(tape))<6:return
        if n==len(tape):
            yield tape,used,weight
            return
        for i,j in combinations_with_replacement(range(len(used)),2):
            a,b=6-used[i],6-used[j]
            factor=comb(a,2) if i==j else a*b
            if not factor:continue
            t=(6*i+used[i]+1,6*j+used[j]+1+(i==j))
            new=used+[0]
            new[i]+=1
            new[j]+=1
            yield from rec(tape+(t,),new,weight*factor)
    yield from rec((),[0],1)

def previous_control():
    d=json.loads(previous.read_text())
    counts=Counter()
    for row in d['tapes']:
        k=len(row['steps'])
        used=[0]*(k+1)
        t=[]
        for u,v in row['steps']:
            x=6*u+used[u]+1;used[u]+=1
            y=6*v+used[v]+1;used[v]+=1
            t.append((x,y))
        want={'copy':'copy','forced_even':'clear','even_entrance_positive':'set','failed':'failed'}[row['kind']]
        got=classify(t)
        assert want==got
        counts[got]+=1
    return dict(counts)

def level(n):
    roles_n=Counter();names=Counter();neighbors=Counter();neighbor_names=Counter()
    example=None
    for tape,used,mult in schedules(n):
        roles_n['all']+=1;names['all']+=mult
        # At odd entrance all mixed outputs are possible if every earlier issue retains two names.
        if max(used[1:])<5:continue
        k=classify(tape)
        roles_n[k]+=1;names[k]+=mult
        if k!='clear':continue
        result=changes(tape)
        neighbors.update(result['by_roles'])
        for c,count in result['by_literal'].items():neighbor_names[c]+=mult*count
        if result['copy'] and example is None:example=dict(clear=tape,copy=result['copy'])
    return dict(origins=roles_n,names=names,alternative_origins=neighbors,alternative_names=neighbor_names,matched=example)

def run(n):
    ctrl=classify(control)
    res=dict(control=ctrl,control_alternatives=changes(control,True),previous=previous_control(),levels={})
    for k in range(3,n+1):
        r=level(k);res['levels'][k]=r
        if r['matched']:break
    return res

if __name__=='__main__':print(json.dumps(run(int(sys.argv[1])),indent=1,sort_keys=True))
