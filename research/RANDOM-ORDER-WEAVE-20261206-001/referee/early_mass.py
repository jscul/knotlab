"""Carry absorbing terminal mass through fifteen knots with literal physical transitions."""

from collections import Counter
from fractions import Fraction
import json

from physical_menu import Physical, Table, canonical


def compute():
    table=Table()
    currents={((0,1,2),):(Fraction(1),Fraction(1))}
    stopped=[Fraction(0),Fraction(0)]
    rows=[]
    for n in range(1,16):
        nexts={};lost=[Fraction(0),Fraction(0)]
        for state,(pay,word) in currents.items():
            actual,_=Physical(state).offers(table)
            if not actual:
                lost[0]+=pay;lost[1]+=word
                continue
            physical=Counter(t for _,_,t in actual)
            for target,mult in physical.items():
                c=canonical((*state,target))
                w=nexts.setdefault(c,[Fraction(0),Fraction(0)])
                w[0]+=pay*mult/len(actual);w[1]+=word/len(physical)
        for i in range(2):
            stopped[i]+=lost[i]
            assert stopped[i]+sum(v[i] for v in nexts.values())==1
        rows.append({'written':n,'reached_classes':len(currents),'new_stop_paid':str(lost[0]),'new_stop_written':str(lost[1]),
                     'cumulative_stop_paid':str(stopped[0]),'cumulative_stop_written':str(stopped[1])})
        currents=nexts
    return rows


if __name__=='__main__':
    print(json.dumps(compute(),indent=2))
