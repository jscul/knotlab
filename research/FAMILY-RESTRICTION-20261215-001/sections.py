"""Small independent checks of the proof's quantifiers, with no use of the growth replay."""
import json,os,subprocess,sys
from itertools import product
from collections import Counter

def check(n,missing):
    names=list('abcdefgh'[:n])
    cnf='; '.join(' '.join(('~' if b=='1' else '')+x for x,b in zip(names,w)) for w in sorted(missing))
    call=[sys.executable,'-B','-m','knotlab','check','--cnf',cnf,'--loops',*names[:-1],'--contact',names[-1],'--json']
    p=subprocess.run(call,env={**os.environ,'PYTHONPATH':'tools'},capture_output=True,text=True)
    d=json.loads(p.stdout)
    assert set(d['allowed'])=={format(k,'0'+str(n)+'b') for k in range(1<<n)}-missing
    return {k:d[k] for k in ['variables','binding','invisible_in_parts','coexistence','is_knot']}

def setof(v):
    return {k for k in range(4) if (v>>k)&1}

def apart(s):
    return not any((i^j) in (1,2) for i in s for j in s)

def admissible(a,b):
    return (True,apart(a) and apart(b) and not a&b,
            len({k.bit_count()%2 for k in a}|{1-k.bit_count()%2 for k in b})<=1)

def census(pilot):
    rows=Counter()
    old=[(a,b,admissible(a,b),{x^y for x in a for y in b}) for a,b in product(map(setof,range(16)),repeat=2)]
    for i,j in product(range(1,3 if pilot else 16),range(1,16)):
        p,q=setof(i),setof(j)
        viable=admissible(p,q)
        local=admissible(set(range(4))-p,set(range(4))-q)[1]
        for parent in [{1},{2},{1,2}]:
            lift=any((x^y) in parent for x in p for y in q)
            failure=set()
            for a,b,ok,changes in old:
                # Derive the two visible columns by actual allowed completions.
                if not ((p<=a and q<=b) or (q<=a and p<=b)):continue
                if not changes & parent:
                    failure.update(k for k in range(3) if ok[k])
            assert failure=={k for k in range(3) if viable[k] and not lift}
            if local:assert not failure
            rows['tested']+=1
            for k in failure:rows[['arbitrary','K2','fixed_total'][k]]+=1
    return dict(rows)

def run(pilot):
    pairs=[format(x,'07b') for x in range(128)]
    odd={format(x,'08b') for x in range(256) if x.bit_count()%2==0}
    examples={'all_follow':(7,{s for s in pairs if all((s[i]!=s[i+1])==bool(int(s[6])) for i in [0,2,4])}),
              'one_follows':(7,{s for s in pairs if (s[0]!=s[1])==bool(int(s[6])) and s[2]==s[3] and s[4]==s[5]}),
              'singleton_old':(4,{'0000','1110'}),'singleton_after':(3,{'000','110'}),
              'loss':(3,{'000','011','101'}),'pure_odd':(8,odd),'original':(8,odd-{'0'*8,'1'*8}),
              'bad_local':(3,{format(x,'03b') for x in range(1,7)})}
    checks={k:check(n,v) for k,(n,v) in examples.items() if not pilot or k=='original'}
    assert all(row['is_knot']==(k!='bad_local') for k,row in checks.items())
    return dict(checks=checks,sections=census(pilot))

if __name__=='__main__':print(json.dumps(run('--pilot' in sys.argv),indent=1,sort_keys=True))
