"""Use the measured reader on physical histories. Hidden state stays on the scoring side."""
import json
from itertools import combinations
from fractions import Fraction as F
from pathlib import Path
import sys
from verify import Reader, records, HERE, P,Q,C,T,on_tree,expand,val
from marked import Tape
from trees import measure,birth,legal
from check import components


def tied(small):
    t = Tape()
    for z,x,y in [('U','S','S'),('W','S','U'),('v','S','U'),
                  ('D','W','W'),('E','W','W'),('F','D','D'),('G','W','D'),('H','E','F'),
                  ('a','S','S'),('b','S','S'),('c','U','U'),('d','U','U'),('e','v','v')]:
        t.make(z,x,y)
    def equip(z,m):
        for tag,s in (('K',z),('L',z+'.K'),('M',z+'.L')):
            t.make(z+'.'+tag,z,s)
        if m>2:
            t.make(z+'.N',z,z)
            equip(z+'.N',m-1)
    for z,m in zip('abcde', [2]*5 if small else [7,8,8,9,4]):
        equip(z,m)
    p = next(i for i in t.remaining[t.sites['a.K']])
    q = next(i for i in t.remaining[t.sites['e.K']])
    return t,(p,q)


def from_list(steps):
    t = Tape()
    for n,(x,y) in enumerate(steps):
        i,j = t.index(x),t.index(y)
        assert legal(val(measure(t.state)[0],i,j))
        t.remaining[i].remove(x)
        t.remaining[j].remove(y)
        t.state = birth(t.state,i,j)
        t.remaining.append(list(range(6*n+9,6*n+15)))
        t.steps.append([str(n),x,y])
    return t


def encode(tree):
    typ,arms = tree
    names = [x for x in arms if type(x)==int]
    r = len(names)
    children = []
    for child in arms:
        if type(child)!=int:
            t,n = encode(child)
            children.append(t)
            names.extend(n)
    return (len(names),typ,r,tuple(children)),names


def test(t,paid):
    data,_ = measure(t.state)
    original = sorted(x for group in t.remaining for x in group)
    by_name = {x:i for i,group in enumerate(t.remaining) for x in group}
    names, = [c for c in components(original,lambda i,j:legal(val(data,by_name[i],by_name[j])))
              if set(paid)<=set(c)]
    n = len(names)
    assert n>2
    table = {(i,j):tuple(F(*v) for v in val(data,by_name[names[i]],by_name[names[j]])[:2])
             for i,j in combinations(range(n),2)}
    answer = None
    for reverse in (False,True):
        reader = Reader(n,table,reverse)
        tree = reader.recover()
        labels = records(tree,n)
        if answer is not None:
            assert answer == labels
        answer = labels
    # Compute named pair entries again from recovered sites.
    shape,order = encode(tree)
    sizes,types,graph = expand(shape)
    calc,_ = on_tree(sizes,types,graph)
    idx = dict(zip(order,[r for r,v in enumerate(sizes) for _ in range(v)],strict=True))
    for (i,j),row in table.items():
        assert row == tuple(F(*v) for v in val(calc,idx[i],idx[j])[:2])
    # Compare each prediction with the actual physical update.
    i,j = map(names.index,paid)
    after = birth(t.state,by_name[paid[0]],by_name[paid[1]])
    post,_ = measure(after)
    banned = []
    for k,arms in labels:
        if k==Q or k==C and len(arms)==4:
            banned.append({v:t for t,arm in enumerate(arms) for v in arm})
    allowed = set()
    for name in original:
        if name in paid:
            continue
        prediction = name in names and all(len({d[i],d[j],d[names.index(name)]})<3 for d in banned)
        assert prediction == legal(val(post,by_name[name],len(after[0])-1))
        if prediction:
            allowed.add(name)
    return dict(births=len(t.steps),available=len(original),acting=n,pairs=len(table),paid=paid,
                allowed=len(allowed),refused=len(original)-2-len(allowed),counts=dict(reader.stats))


if __name__=='__main__':
    previous = HERE.parents[1]/'TWO-COUNTS-20261212-001'/'reduced'
    tape10 = json.loads((HERE.parent/'fair/replay.json').read_text())['actual_births'][:10]
    tape49 = json.loads((previous/'marked.json').read_text())['tie']['writes']
    print(json.dumps(test(from_list([r['inputs'] for r in tape10]),(6,42))),flush=True)
    print(json.dumps(test(*tied(True))),flush=True)
    if '--pilot' not in sys.argv:
        print(json.dumps(test(from_list([r[1:] for r in tape49]),(4,79))),flush=True)
        large = test(*tied(False))
        assert large['counts']['CP'] == 1
        print(json.dumps(large),flush=True)
