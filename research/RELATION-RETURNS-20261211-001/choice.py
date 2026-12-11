"""Does the observed binding, even with X_T, distinguish the next H payer?"""
from pathlib import Path
import json
import sys

from whole import Trace, compare, exclusions, physical, read_knots, selected


def check(core,m):
    tr = Trace(cyclic=core==5).line(m+1)
    name=tr.name
    h=lambda t:name(('H',t,0))
    seq=sorted(tr.raw,key=max)
    shown=[tr.a,h(1)]
    hidden=[h(1),name(('A',1,5)),name(('V',1,5)),name(('V',2,14)),h(3),name(('R1',3,7))]
    out=[]
    previous={}
    for e in range(m+1):
        t=2**e
        s,j,xkey=selected(t)
        x=name(xkey)
        if e:
            raw=seq[:x-2]
            assert max(raw[-1])==x and h(t)<x
            reading=read_knots(raw,seed_count=core)
            assert len(reading.assignments)==1
            for show in ([True,False] if t>=4 else [True]):
                obs=(shown if show else hidden)+[h(t)]
                other=obs[0]
                lost=exclusions(obs,show)
                assert all((row[0]>0)==(row[-1]>0) for row in lost)
                # Verify exact two free extensions per previously admitted word.
                compare(physical(raw),obs+[x],[(*row,last) for row in lost for last in (x,-x)],True)
                assert frozenset((h(t),x)) in reading.pairs
                assert frozenset((other,x)) not in reading.pairs
                distinguished=None
                if show in previous:
                    # No sign is preferred, and no numerical name ordering is used.
                    added=set(obs)-previous[show]
                    groups=[{abs(z) for z in lost[0] if sign*z>0} & added for sign in (-1,1)]
                    found=[next(iter(group)) for group in groups if len(group)==1]
                    assert found==[h(t)]
                    distinguished=found[0]
                previous[show]=set(obs)
                out.append(dict(identified_by_preceding_membership=distinguished,core=core,T=t,prior=obs,shown=show,knots=len(raw),
                                allowed=2*(2**len(obs)-2),assignments=len(reading.assignments),
                                offered=[h(t),x],refused=[other,x]))
        guards=[x]+[name(('R'+str(s),t+i,(j//t)*(t-i))) for i in (1,2) if i<t]
        shown+=guards
        if t>=4:
            hidden+=guards
    return out


if __name__=='__main__':
    m=int(sys.argv[1]) if len(sys.argv)>1 else 4
    print(json.dumps([r for c in (5,6) for r in check(c,m)],indent=2))
