"""Independent literal check of the unequal five/six start without spares."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'combination'))
from replay import opening,step,write,attempt,missing_diagram


def test(s,trials):
    result=[]
    for i in (0,1):
        t,_=attempt(s,trials[i])
        u=None if t is None else attempt(t,trials[1-i])[0]
        result.append((t is not None,u is not None))
    return result


def check(loops):
    initial=((1,2),(3,9),(4,15),(5,21))
    s,_=opening(initial)
    prev=[step("X",(6,10),33),step("Y",(7,27),600)]
    assert test(s,prev)==[(True,False)]*2
    out={}
    for side in range(2):
        t,_=write(s,prev[side])
        d,miss=missing_diagram(t)
        count=d.count(miss,t.live)
        assert count==[14*62**2*30**2,30**4*62][side]
        before=s
        records=[]
        pairs=[(11,28),(29,16),(12,13),(30,31)]
        last=side
        for i in range(loops):
            outputs=[]
            for j,pair in enumerate(pairs):
                a=step("common",pair,39+24*i+6*j)
                t,_=write(t,a)
                before,_=write(before,a)
                outputs.append(a.output)
            f,g,w,v=outputs
            actual=[step("X",(w[0],f[0]),1000+12*i),step("Y",(v[0],g[0]),1006+12*i)]
            yes=test(t,actual)
            withheld=test(before,actual)
            assert yes[last]==(False,False) and yes[1-last]==(True,False)
            assert withheld==[(True,True)]*2
            records.append(dict(common=pairs,tests=[a.pair for a in actual],
                                actual=yes,postponed=withheld))
            last=1-last
            before=t
            t,_=write(t,actual[last])
            pairs=[(f[1],g[1]),(f[2],g[2]),f[4:],g[4:]]
        out["XY"[side]]=dict(count=count,first=prev[side].pair,rounds=records)
    return dict(prefix=initial,branches=out)

if __name__=='__main__':
    print(json.dumps(check(int(sys.argv[1])),indent=2))
