"""Expand and check actual global payer names from the two short certified preparations."""
import argparse
from collections import Counter, deque
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
prep=json.loads((HERE/'parts.json').read_text())
splits={x['seed']:x['path'] for x in prep['preparatory']}


def history(templates, last=False):
    """One birth order shared until there are enough separate sixes."""
    assert len(templates)>=2
    live=set(range(1,9))
    payments=[]
    parts=[]
    def apply(initial,local):
        seq=list(initial)
        for i,j in local:
            a,b=seq[i-1],seq[j-1]
            assert a!=b and a in live and b in live
            payments.append([a,b])
            live.difference_update((a,b))
            fresh=list(range(9+6*(len(payments)-1),9+6*len(payments)))
            assert not live.intersection(fresh)
            live.update(fresh)
            seq.extend(fresh)
        return [x for x in seq if x in live]

    def split(initial):
        s=len(initial)
        # The two newly released sixes are precisely the last two issues.
        result=apply(initial,splits[s])
        assert len(result)==s+28
        parts.append(result[:-12])
        return result[-12:-6],result[-6:]
    available=deque(split(list(range(1,9))))
    while len(available)<len(templates):
        available.extend(split(available.pop() if last else available.popleft()))
    cut=len(payments)
    seconds={'low':(3,7),'middle':(3,4),'high':(7,8)}
    for group,choice in zip(available,templates,strict=True):
        parts.append(apply(group,[(1,2),seconds[choice]]))
    assert Counter(x for part in parts for x in part)==Counter(live)
    assert Counter(map(len,parts))==Counter({24:1,22:len(templates)-2,14:len(templates)})
    assert len(live)==8+4*len(payments)
    return payments,cut,parts


def run(last, pilot):
    n=3 if pilot else 139
    a,cut,p=history(['middle']*n,last)
    b,k,q=history(['low']*(1 if pilot else 27)+['high']*(2 if pilot else 112),last)
    assert cut==k and a[:cut]==b[:cut] and p[:-n]==q[:-n]
    assert a!=b and len(a)==len(b)
    assert len(a)==7+7*(n-2)+2*n
    def digest(x):
        return sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
    return dict(preparation=cut,meetings=len(a),living=sum(map(len,p)),common_remainder=sum(map(len,p[:-n])),
                parts=len(p),left_sha256=digest(a),right_sha256=digest(b))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("assertions required")
    cli=argparse.ArgumentParser()
    cli.add_argument('--pilot',action='store_true')
    cli.add_argument('--print-payments',choices=['middle','mixture'])
    args=cli.parse_args()
    if args.print_payments:
        v=['middle']*139 if args.print_payments=='middle' else ['low']*27+['high']*112
        print(json.dumps(history(v)[0],separators=(',',':')))
    else:
        print(json.dumps([run(last,args.pilot) for last in (False,True)],indent=2))
