"""Two physical replays. Record actual letters and retain the survivor correspondence."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'tree'))
from trees import SEED, measure, birth, legal
from partition import val


class Tape:
    def __init__(self):
        self.state = SEED
        self.sites = {'S': 0}
        self.remaining = [list(range(1, 9))]
        self.steps = []

    def make(self, tag, first, second):
        a, b = self.sites[first], self.sites[second]
        marks = self.remaining[a].pop(0), self.remaining[b].pop(0)
        data, mass = measure(self.state)
        assert legal(val(data,a,b)), (tag,marks)
        self.state = birth(self.state,a,b)
        n = len(self.remaining)
        self.sites[tag] = n
        self.remaining.append(list(range(6*n+3,6*n+9)))
        self.steps.append([tag,*marks])

    def name(self, tag, slot):
        i = self.sites[tag]
        k = 6*i+2+slot if i else slot
        assert k in self.remaining[i]
        return k

    def index(self, k):
        return next(i for i, slots in enumerate(self.remaining) if k in slots)

    def marked(self, marks):
        data, mass = measure(self.state)
        h, rows = {}, []
        for a,b in combinations(marks,2):
            i,j = self.index(a), self.index(b)
            assert i != j
            d,u,e = (F(*v) for v in val(data,i,j))
            h[a,b] = h[b,a] = u-d+2*e
            rows.append([a,b,str(d),str(u),str(h[a,b])])
        return h,rows

    def spend(self,x,y,z):
        i,j,k = map(self.index,(x,y,z))
        data,_ = measure(self.state)
        assert legal(val(data,i,j))
        after = birth(self.state,i,j)
        new,_ = measure(after)
        d,u,_ = val(new,k,len(after[0])-1)
        return dict(inputs=[x,y],old=z,fresh=6*len(self.remaining)+3,
                    exchange=str(F(*d)),unequal=str(F(*u)),allowed=legal((d,u)))


def separate():
    t = Tape()
    for tag,a,b in [('V','S','S'),('A','S','S'),('B','S','S'),('C','S','S'),('N','B','C'),
                    ('D','V','V'),('E','V','V'),('F','V','V'),('R','E','F')]:
        t.make(tag,a,b)
    tests = []
    for p,q in [((15,22),(39,46)),((39,46),(15,22))]:
        i,j,k,l = map(t.index,p+q)
        pre,_ = measure(t.state)
        assert legal(val(pre,i,j)) and legal(val(pre,k,l))
        after,_ = measure(birth(t.state,i,j))
        assert not legal(val(after,k,l))
        tests.append([p,q,str(F(*val(pre,k,l)[0])),str(F(*val(after,k,l)[0]))])
    fresh = [t.spend(15,22,name) for name in (16,39)]
    assert [v["allowed"] for v in fresh] == [True,False]
    return dict(writes=t.steps,refusals=tests,after=fresh)


def tie():
    t = Tape()
    for tag,a,b in [('A','S','S'),('v','S','A'),('B','v','v'),('U','v','v'),('W','v','U'),
                    ('X','v','U'),('D','W','W'),('E','W','W'),('F','D','D'),('G','W','D'),
                    ('H','E','F'),('I','U','U'),('J','U','U')]:
        t.make(tag,a,b)

    def equip(z,m):
        t.make(z+'.K',z,z)
        t.make(z+'.L',z,z+'.K')
        t.make(z+'.M',z,z+'.L')
        if m > 2:
            t.make(z+'.N',z,z)
            equip(z+'.N',m-1)
    for z,m in [('B',2),('I',2),('J',3),('X',7)]:
        equip(z,m)
    assert len(t.steps)==49
    i,j,k,l = marks = [t.name(tag,r) for tag,r in [('S',4),('B',5),('I',5),('X.K',2)]]
    h, rows = t.marked(marks)
    assert all(r[3]=='1/2' for r in rows)
    products = [h[i,j]*h[k,l],h[i,k]*h[j,l],h[i,l]*h[j,k]]
    assert products[0]>0 and len(set(products))==1
    tests = [t.spend(i,k,j), t.spend(i,k,l)]
    assert [s['allowed'] for s in tests]==[False,True]
    return dict(writes=t.steps,marks=marks,measured=rows,products=list(map(str,products)),after=tests)


if __name__=='__main__':
    print(json.dumps(dict(disjoint=separate(),tie=None if '--pilot' in sys.argv else tie()),indent=2))
