"""Check the count explanation separately against the full receipts."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import combinations
from collections import Counter
import json,sys

d=json.loads(Path(__file__).with_name('pooling.json').read_text())
marked={58,59,60,61,62,65}
free={58,62}

def tally(k):
    v=d[k]
    counts=Counter()
    for row in v['records']:
        i,j=row['pair']
        s={i,j}
        answer='spent6' if s&{59,65} else 'spent7' if s&{60,61} else (
             'yes' if not s&marked or s==free else 'refused11')
        assert answer==row['outcome']
        counts[answer]+=row['slots']
    menu={p for g in v['parts'] for p in combinations(g,2)}
    assert len(menu)==sum(counts.values())==v['offers']
    winners={p for p in menu if not set(p)&marked or set(p)==free}
    assert len(winners)==counts['yes']
    m,=[len(t) for t in v['parts'] if marked<=set(t)]
    assert len(menu)-len(winners)==6*m-22
    cost=1-Q(2*(6*m-22),56*(m-1))
    assert cost==Q(v['weights']['all yes'])
    return menu,winners,cost

def swap(s):
    return {tuple(sorted(17 if i==27 else i for i in pair)) for pair in s}

if __name__=='__main__':
    a,b,c=tally('clear')
    if '--pilot' in sys.argv:print(c);sys.exit()
    x,y,z=tally('copy')
    assert swap(a)<x and swap(b)==y&swap(a)
    gap=c-z
    assert gap==Q(91,165)-Q(11,21)==Q(32,1155)
    print(json.dumps(dict(common=len(a),shared_winners=len(b),extra=len(x)-len(a),
              extra_winners=len(y)-len(b),gap=str(gap),copy_conditioned_common=str(Q(len(b),len(a))),
              copy_repriced_common=str(c)),sort_keys=True))
