"""Independent conjoin-and-forget check of the two tapes in marked.json."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"tree"))
from control import direct, physical, trial


def step(s, p, n):
    t,info = s.attempt(trial(tuple(p),n))
    assert t and all(info["whole_K1_K2_K3"])
    return t


def check(sample):
    n = len(sample['writes'])
    s = physical([tuple(row[1:]) for row in sample['writes']])
    for a,b,d,u,h in sample.get('measured',[]):
        _,vals,ok = direct(s,a,b)
        x,y,e = [F(*v) for v in vals]
        assert ok and (x,y,y-x+2*e)==(F(d),F(u),F(h))
    for first,second,old,new in sample.get('refusals',[]):
        _,before,ok = direct(s,*second)
        assert ok and F(*before[0])==F(old)
        t = step(s,first,n)
        _,after,ok = direct(t,*second)
        assert not ok and F(*after[0])==F(new)
        assert not t.attempt(trial(tuple(second),n+1))[0]
    for test in sample['after']:
        t = step(s,test['inputs'],n)
        a,b = test['old'],test['fresh']
        _,values,ok = direct(t,a,b)
        assert list(map(lambda v:str(F(*v)),values[:2])) == [test['exchange'],test['unequal']]
        assert ok==test['allowed'] and bool(t.attempt(trial((a,b),n+1))[0])==ok
    print(n,len(s.live),'checked',flush=True)


if __name__=='__main__':
    cases=json.loads((HERE/'marked.json').read_text())
    check(cases['disjoint'])
    if '--pilot' not in sys.argv:
        check(cases['tie'])
