"""Find all signed two-carrier expressions equal to a catalogued upper reading."""
import argparse
import json
from collections import Counter
from itertools import combinations, product
from time import perf_counter

from upper_readings import HERE, STUDY, chain_states, essential, pair_columns, pairs_of, truth


def examine(n):
    patterns=json.loads((STUDY/'out/twoup.json').read_text())[str(n)]['patterns listed']
    pairs=sorted({p for row in patterns for p in pairs_of(row)})
    states=chain_states(n)
    universe=(1<<len(states))-1
    names=set(range(2*n+1))
    possible={c for width in (2,3) for c in combinations(sorted(names),width)}
    val=truth(states,possible)
    cols=pair_columns(val,pairs)
    tied=[]
    trials=Counter()
    for (pair,op), expected in cols.items():
        assert essential(states, (pair,op),(1<<(2*n+1))-1)
        required=set(pair[0]+pair[1])
        # A determining expression has to see every single-flip witness in required.
        # Two distinct carriers have at most six places, even with overlap allowed.
        potential=[required | set(extra) for count in range(7-len(required))
                   for extra in combinations(sorted(names-required),count)]
        for union in potential:
            subset=[c for size in (2,3) for c in combinations(sorted(union),size)]
            for a,b in combinations(subset,2):
                if set(a+b) != union:
                    continue
                for positive_a,positive_b in product((False,True),repeat=2):
                    x=val[a] if positive_a else universe ^ val[a]
                    y=val[b] if positive_b else universe ^ val[b]
                    for newop,v in [('both',x&y),('either',x|y)]:
                        trials['signed expressions covering the essential support']+=1
                        if expected!=v:
                            continue
                        if {a,b}==set(pair) and op==newop and positive_a and positive_b:
                            trials['matches to original expression']+=1
                        else:
                            tied.append({'original':[pair,op], 'equivalent':[[a,positive_a],[b,positive_b],newop],
                                         'disjoint pair':not bool(set(a)&set(b))})
    return {'upper functions':len(cols), 'counts':trials,'alternative expressions':tied}


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args=ap.parse_args()
    t=perf_counter()
    first=examine(8)
    print('pilot seconds',perf_counter()-t,flush=True)
    if not args.pilot:
        rows={8:first}
        for n in (9,10,11):
            rows[n]=examine(n)
            print(n,len(rows[n]['alternative expressions']),flush=True)
        (HERE/'semantic_pairs.json').write_text(json.dumps(rows,indent=2)+'\n')
