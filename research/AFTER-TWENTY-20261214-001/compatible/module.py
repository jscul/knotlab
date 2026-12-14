"""Check the four-port substitution using the actual two-completion update."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from literal import C


class Tape:
    def __init__(self,parity):
        d=C.DIAGRAM()
        six=range(6)
        self.state=C.Reading(frozenset(six),d,d.both(d.weight(six,range(1,6)),d.parity(six,parity)))
        self.next=6

    def pay(self,a,b):
        birth=C.R.step("module",(a,b),self.next)
        self.next+=6
        self.state=self.state.advance(birth)
        assert self.state is not None
        return birth.output

    def retain(self,names):
        names=frozenset(names)
        keep=self.state.projected(names)
        other=self.state.projected(self.state.names-names)
        assert keep.count*other.count==self.state.count
        self.state=keep

    def odd_six(self,Q):
        before=self.state
        keep=before.names-set(Q)
        odd=before.diagram.both(before.missing,before.diagram.parity(Q,1))
        expected=C.Reading(before.names,before.diagram,odd).projected(keep)
        P=self.pay(Q[0],Q[1])
        S=self.pay(Q[2],Q[3])
        T=self.pay(P[0],P[1])
        self.pay(Q[4],P[2])
        self.pay(S[0],T[0])
        self.retain(keep)
        assert expected.diagram.copy_to(expected.missing,self.state.diagram)==self.state.missing

    def four(self,slots,keep_two):
        A=self.pay(slots[0],slots[1])
        B=self.pay(slots[2],A[0])
        D=self.pay(slots[3],A[1])
        V=self.pay(A[2],A[3])
        self.odd_six(V)
        self.retain(self.state.names-set(A[4:]))
        N=[self.pay(B[i],D[i]) for i in range(3)]
        for source in (B,D):
            output=self.pay(source[3],source[4])
            self.retain(self.state.names-set(output))
        groups=[]
        for i,receipt in enumerate(N):
            if i<2 and keep_two:
                more,_=self.four(receipt[2:],False)
                groups.append((receipt[:2],more))
            else:
                self.odd_six(receipt)
        return (B[5],D[5]),groups


def verify(q,extra):
    tape=Tape(q)
    Y,groups=tape.four(range(2,6),extra)
    actual=tape.state
    d=actual.diagram
    guard=lambda left,right:d.either(d.parity(left,1),d.parity(right,1))
    ports=tuple(Y)+tuple(n for pair in groups for half in pair for n in half)
    target=d.all([d.parity(actual.names,q),guard((0,1),ports)]+[guard(l,r) for l,r in groups])
    assert actual.missing==target
    print("entrance",q,"two extra groups",extra,"births",tape.next//6-1,"available",len(actual.names),
          "missing words",actual.count)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pilot",action="store_true")
    pilot=ap.parse_args().pilot
    for q,extra in ([(0,False)] if pilot else [(q,k) for k in (False,True) for q in (0,1)]):
        verify(q,extra)
