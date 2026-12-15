"""Independent of the incidence-tree census. Use the literal allowed-word joins."""
from collections import Counter
from fractions import Fraction
import sys
import json
from pathlib import Path
from functools import cache

base = Path(__file__).resolve().parents[1]/'PAIR-FORECAST-20261215-001'
sys.path.insert(0, str(base))
from words import replay, swap


@cache
def read(history):
    data, counts, legal, losses = replay(history)
    levels = {v: i for i, v in enumerate(sorted(set(losses.values())))}
    order = {p: levels[v] for p, v in losses.items()}
    mult = Counter(value for (a,b), value in order.items() if a < b)
    joint = Counter((counts[p], order[p]) for p in order if p[0] < p[1])
    return counts, order, [mult[i] for i in range(len(levels))], joint, data['D']


def examine(item,line):
    a,b = [read(tuple(map(tuple,h))) for h in item['tapes']]
    f = {int(x):y for x,y in item['correspondence'].items()}
    assert len(f)==len(set(f.values()))==44
    assert all(a[0][x,y]==b[0][f[x],f[y]] for x,y in a[0])
    assert a[-1]==item['odds'][0][0] and b[-1]==item['odds'][1][0]
    return dict(line=line, sizes_match=item['equal_sizes'], levels=[a[2],b[2]],
                same_mult=a[2]==b[2],same_joint=a[3]==b[3],
                D=[a[-1],b[-1]])


def earlier(tape,i,j):
    c,o,m,_,_=read(tuple(tape))
    f=swap(i,j)
    pos=lambda x,y: (f.get(x,x),f.get(y,y))
    assert all(c[x,y]==c[pos(x,y)] for x,y in c)
    x,y=next((x,y) for x,y in c if o[x,y]!=o[pos(x,y)])
    return dict(meetings=len(tape),multiplicities=m,pair=(x,y),image=pos(x,y),
                original_rank=o[x,y],image_rank=o[pos(x,y)])


if __name__=='__main__':
    cases=[(i,item) for i,item in enumerate(map(json.loads,
          (base/'census'/'collisions-nine.jsonl').read_text().splitlines()),1) if item.get('collision')]
    cases.sort(key=lambda t:not t[1]['equal_sizes'])
    tests=[examine(item,i) for i,item in cases]
    assert len(tests)==30 and sum(int(t['sizes_match']) for t in tests)==10
    controls=[earlier([(1,2),(3,4),(9,10)],15,21),
              earlier([(1,2),(3,4),(5,9),(6,15)],21,27),
              earlier([(1,2),(3,4),(5,6),(7,9),(15,21)],27,33)]
    print(json.dumps(dict(cases=tests,controls=controls),indent=2))
