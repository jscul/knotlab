"""Project the canonical allowed completions, and count each offer on both rival histories."""
from fractions import Fraction as Q
from math import comb,prod
from pathlib import Path
import json,sys,os,subprocess

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import law

def check(n,missing):
    names=list('abcdefghij'[:n])
    cnf='; '.join(' '.join(('~' if b=='1' else '')+x for x,b in zip(names,w)) for w in sorted(missing))
    call=[sys.executable,'-B','-m','knotlab','check','--cnf',cnf,'--loops',*names[:-1],'--contact',names[-1],'--json']
    p=subprocess.run(call,env={**os.environ,'PYTHONPATH':'tools'},capture_output=True,text=True)
    d=json.loads(p.stdout)
    assert set(d['allowed'])=={format(k,'0'+str(n)+'b') for k in range(1<<n)}-missing
    return {k:d[k] for k in ['variables','binding','invisible_in_parts','coexistence','is_knot']}


def follow(q,b):
    h=law.place(tuple(int(j%2==b) for j in range(5)),4)
    steps=[]
    for j,(x,y) in enumerate([(1,2),(5,6),(7,5+q),(3,4),(5+3*q,6+3*q),(7+3*q,5+4*q)]):
        g,d,n,t=law.menu(h)
        assert x in g and y in g and n==4+j*(q-2)
        legal=bool(g[x]>>y&1)
        p=(Q(1,d[x])+Q(1,d[y]))/n if legal else Q(0)
        def origin(i):
            return 0 if i<=4 else (i-5)//q+1
        a,c=({i for i in d if origin(i)==origin(v)} for v in [x,y])
        assert all(bool(g[i]>>k&1)==legal and d[i]==d[x] and d[k]==d[y]
                   for i in a for k in c if i!=k)
        mult=comb(len(a),2) if a==c else len(a)*len(c)
        steps.append(dict(pair=(x,y),sources=[origin(x),origin(y)],offers=t,
                          eligible=n,degrees=[d[x],d[y]],named=str(p),
                          marked=str(p*(mult if x>4 else 1)),pooled=str(p*mult)))
        z=law.cofactors(h,x,y)
        rows=[]
        for w in range(q+1):
            choices=[v for ab,v in z.items() if (sum(ab)+w)%2 or sum(ab)+w in (0,q+2)]
            v=choices[0]
            for u in choices[1:]:
                v=law.intersect(u,v)
            rows.append(v)
        assert rows[0]==rows[-1]==0
        h=law.place(tuple(rows),4+(j+1)*q)
        assert bool(h)==legal
        if not h:
            break
    result=dict(steps=steps)
    for count in (5,6):
        result[str(count)]={s:str(prod(Q(z[s]) for z in steps[:count]))
                            for s in ('named','marked','pooled')}
    return result


def run(pilot):
    cases=[(4,{0,2,4}),(4,{1,3})]+[(n,set(range(2,n,2))) for n in [6,8,10]]
    controls={}
    for n,weights in cases[-1:] if pilot else cases:
        H={format(i,'0'+str(n)+'b') for i in range(1<<n) if i.bit_count() in weights}
        v=check(n,H)
        assert v['is_knot']
        controls[str(n)+'-'+''.join(map(str,sorted(weights)))]=v
    return dict(checks=controls,records={str(q):[follow(q,b) for b in range(2)] for q in ([8] if pilot else [4,6,8])})


if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),sort_keys=True,indent=1))
