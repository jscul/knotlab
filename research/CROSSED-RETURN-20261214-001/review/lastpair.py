"""Test fixed physical closing inputs while growth in the marked group varies."""

from fractions import Fraction
import json
from marked import Schedule, parts, payment_price, prices


def construction(order, use_matched_six):
    s = Schedule(len(order))
    opens = []
    for q in s.full:
        u, v = s.issue(q[:2]), s.issue(q[2:4])
        c = s.issue((u[0],v[0]))
        opens.append((u[1],v[1],u[1:],v[1:],c))
    finals = []
    for n,(a,b,left,right,six) in zip(order,opens):
        for j in range(n//2):
            next_six = s.issue((left[-1],right[-1]))
            left,right = six[:-1],next_six[:-1]
            pair = (six[-1],next_six[-1])
            if j+1<n//2:
                six = s.issue(pair)
        finals.append(pair)
    others = [s.issue(p) for p in finals]
    pairs = [(a, (v[0] if use_matched_six else b))
             for (a,b,*_),v in zip(opens,others)]
    outs = [s.issue(p) for p in pairs]
    t = ()
    for r in s.prefix:
        old = parts(t)
        assert len(old)==1 and {r.x,r.y}<=old[0]
        t += (r,)
    assert len(parts(t))==1
    return t,outs[-1],others[-1],pairs


def test():
    records = {}
    for use_matched in (False,True):
        rows = []
        same = None
        for i in range(4):
            order = [2+2*((j+i)%4) for j in range(4)]
            tape,new,older,pairs = construction(order,use_matched)
            if same is None:
                same = pairs
            assert pairs==same
            n = len(parts(tape)[0])
            assert n==180
            assert payment_price(tape[:-1],pairs[-1])==Fraction(1,15400)
            p = prices(tape,new,2)
            if not use_matched:
                assert p==prices(tape,older,2)
            raw = Fraction(p['1']['service'])-Fraction(p['1']['loss'])
            assert raw==Fraction(4*order[-1]+(11 if use_matched else 8),2685)
            u = 4*order[-1]+(11 if use_matched else 8)
            fours = order[-1]-(1 if use_matched else 2)
            second = Fraction(p['2']['service'])-Fraction(p['2']['loss'])
            assert second==Fraction(12,n*(n-1))*Fraction(12,(n+4)*(n+3))*(u*u+4*u-12*fours)
            rows.append({"last_length":order[-1],"first":str(raw),"two":str(second)})
        records["common_Y" if use_matched else "two_originals"] = {
            "last_payments":same,"observations":rows}
    return records


if __name__ == "__main__":
    print(json.dumps(test(),indent=2))
