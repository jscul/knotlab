"""Certify complete take trees for starts on which the sampled logs cover every branch."""
import argparse
from collections import Counter,defaultdict
from fractions import Fraction
import json
from pathlib import Path
from time import monotonic
from record_audit import OUT, HERE, events, archive


def covered(records):
    # A common prefix fixes the structure and next list of eligible takes.
    # Every missing child at a recorded prefix has a finite completion.
    children={}
    leaves={}
    for r in records:
        prefix=()
        for k,x,*_ in r['takes']:
            if prefix in leaves: raise ValueError('inconsistent continuation')
            size,chosen=children.setdefault(prefix,(k,set()))
            if k!=size: raise ValueError('inconsistent candidate count')
            chosen.add(x)
            prefix+=x,
        value=tuple(sorted(set().union(*(events(row) for row in r['rounds'] if 'triples' in row))))
        if prefix in children or leaves.setdefault(prefix,value)!=value: raise ValueError('inconsistent terminal history')
    missing=sum(k-len(xs) for k,xs in children.values())
    mass=sum(Fraction(1,prod_k(r['takes'])) for r in unique(records))
    assert (mass==1)==(missing==0)
    return dict(observed_leaves=len(leaves), missing_children=missing, complete=not missing,
                masses=mass, with_read=sum(any('triples' in s for s in r['rounds']) for r in unique(records)), positive_leaves=Counter(e for evs in leaves.values() for e in evs))


def unique(records):
    keys=set()
    for r in records:
        key=tuple(t[1] for t in r['takes'])
        if key not in keys:
            yield r
            keys.add(key)


def prod_k(takes):
    total=1
    for k,*_ in takes: total*=k
    return total


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--starts',type=int); ap.add_argument('--out',type=Path)
    a=ap.parse_args(); data=defaultdict(lambda:defaultdict(list)); t=monotonic()
    for m in ('W1','ROUTES'):
        for f in sorted((OUT/'run').glob(m+'_*.gz')):
            for r in archive(f)[0]: data[m][r['start']].append(r)
    result={}
    for name,modes in [('uniform_draws',['W1']),('route_draws',['ROUTES']),('pooled_draws',['W1','ROUTES'])]:
        starts=sorted(data['W1'])[:a.starts]
        degrees=Counter(); hits=Counter(); exact={}; total=0; measured=0; incomplete=0
        for start in starts:
            r=covered([r for m in modes for r in data[m][start]])
            if r['complete']:
                total+=r['observed_leaves']; measured+=r['with_read']; degrees[r['observed_leaves']]+=1; hits.update(r['positive_leaves'])
                exact[start]=dict(full_histories=r['observed_leaves'],positive_leaves=r['positive_leaves'])
            else: incomplete+=1
        result[name]=dict(starts_tested=len(starts),complete_starts=len(exact),incomplete_starts=incomplete,
            size_of_complete_trees=degrees,histories_on_complete_starts=total,
            histories_with_a_scheduled_read=measured,event_histories_on_complete_starts=hits,individual_complete_starts=exact)
    if a.out: a.out.write_text(json.dumps(result,indent=1)+'\n')
    print({k:{f:n for f,n in v.items() if f!='individual_complete_starts'} for k,v in result.items()},round(monotonic()-t,2))

if __name__=='__main__':
    main()
