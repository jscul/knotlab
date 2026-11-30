"""Direct truth-table replay and ordered-input controls for the repeated reading."""
from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import json
from time import perf_counter


def words(n):
    return tuple(product((0,1),repeat=n))


def nae(triple):
    return len(set(triple)) == 2


def select(values, ids):
    return tuple(values[i] for i in ids)


def read(values, group, negated):
    return int(sum(v ^ int(i==negated) for i,v in enumerate(select(values,group))) >= 2)


def image(rows, groups, negations):
    return [tuple(read(row, group, neg) for group,neg in zip(groups,negations)) for row in rows]


def word_counts(rows):
    counts=Counter(''.join(map(str,row)) for row in rows)
    return {''.join(map(str,w)):counts[''.join(map(str,w))] for w in words(3)}


def verify(pilot):
    src=((0,1,2),(2,3,4),(4,5,6))
    lower=((0,2,4),(0,4,3),(1,5,0),(0,5,2),(4,6,1))
    laws=((0,1,2),(2,3,4))
    top=((0,2,3),(0,3,4),(1,3,2))
    raw=words(7)
    def allowed(row, groups, omit=-1):
        return all(nae(select(row,g)) for i,g in enumerate(groups) if i != omit)
    physical=[r for r in raw if allowed(r,src)]
    abstract=[r for r in words(5) if allowed(r,laws)]
    mid_neg=(2,)*5
    top_neg=(2,)*3
    mid=image(physical,lower,mid_neg)
    assert set(mid)==set(abstract)
    best=word_counts(image(mid,top,top_neg))
    assert list(best.values())==[0,10,3,14,14,3,10,0]
    raw_deletions=[]
    mid_deletions=[]
    for i in range(3):
        changed=image([r for r in raw if allowed(r,src,i)],lower,mid_neg)
        raw_deletions.append(word_counts(image(changed,top,top_neg)))
    for i in range(2):
        changed=[r for r in words(5) if allowed(r,laws,i)]
        mid_deletions.append(word_counts(image(changed,top,top_neg)))
    proper=0
    all_orders = [(2,)*5] if pilot else product(range(3),repeat=5)
    lower_total=0
    for order in all_orders:
        lower_total+=1
        if set(image(physical,lower,order))==set(abstract):
            proper+=1
    top_images=Counter()
    for order in product(range(3),repeat=3):
        counts=word_counts(image(mid,top,order))
        missing=','.join(k for k,v in counts.items() if not v) or 'none'
        top_images[missing]+=1
    return {'source states':len(physical),'physical and abstract middle images identical':len(set(mid)),
            'top counts on physical source':best,'source single-law omissions':raw_deletions,
            'abstract middle single-law omissions':mid_deletions,'middle role assignments tested':lower_total,
            'middle role assignments producing the exact 18-word image':proper,
            'all 27 top role assignments by missing words for the chosen middle readings':top_images}


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args=ap.parse_args()
    start=perf_counter()
    verify(True)
    print('one middle-role assignment plus its 27 upper controls in seconds',perf_counter()-start)
    if not args.pilot:
        result=verify(False)
        (Path(__file__).parent/'certificate.json').write_text(json.dumps(result,indent=2)+'\n')
