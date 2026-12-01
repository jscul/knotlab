"""Find two disjoint pairs of strict crossing triples, each pair sharing two blocks."""
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def two_families(triples):
    # Distinct sign-free four-triple placements are exactly two disjoint
    # two-block agreements, with the two varying blocks given different groups.
    block_mask = {tuple(b): sum(1<<i for i in b) for t in triples for b in t}
    groups = defaultdict(list)
    for idx,t in enumerate(triples):
        t=sorted(block_mask[tuple(b)] for b in t)
        for a,b in combinations(t,2):
            groups[a,b].append((next(v for v in t if v!=a and v!=b),idx))
    supports={}
    for (a,b),rows in groups.items():
        for (c,i),(d,j) in combinations(rows,2):
            if not c&d:
                supports.setdefault(a|b|c|d, (i,j))
    # A mask of eligible partners is obtained by removing all agreements that
    # contain a raw distinction of the agreement being tested.
    entries=list(supports)
    used=defaultdict(int)
    for idx,mask in enumerate(entries):
        for b in bits(mask):
            used[b] |= 1<<idx
    ones=(1<<len(entries))-1
    for mask in entries:
        candidates=ones
        for b in bits(mask): candidates &= ~used[b]
        if candidates:
            other=entries[(candidates & -candidates).bit_length()-1]
            return [[triples[i] for i in supports[m]] for m in (mask,other)]
    return None


def bits(mask):
    while mask:
        lo=mask&-mask
        yield lo
        mask^=lo


def controls():
    b=[(3*i,3*i+1,3*i+2) for i in range(8)]
    positive=[(b[0],b[1],b[2]),(b[0],b[1],b[3]),(b[4],b[5],b[6]),(b[4],b[5],b[7])]
    false_pair=positive[:-1]+[(b[0],b[5],b[7])]
    assert two_families(positive)
    assert not two_families(false_pair)

def unpack(row):
    if 'inv' not in row: return row
    basis, _, packed = row['inv']
    return dict(refs=row['refs'],triples=[[basis[a],basis[b],basis[c]] for a,b,c,*rest in packed])


def inventory(path):
    if path.is_dir():
        from recount_view import results
        for row in results(path):
            if row['share_two'] >= 2: yield unpack(row)
    else:
        import gzip
        with gzip.open(path,'rt') as stream:
            for line in stream:
                row=json.loads(line)
                if row.get('share_two',2)>=2: yield unpack(row)


def scan(inputs,limit=None):
    from collections import Counter
    from time import monotonic
    candidates=json.loads((HERE/'opportunities.json').read_text())['sign_free_four_candidates']
    refs={tuple(row[1:5]):row[0] for row in candidates}
    seen=set()
    results=Counter()
    witnesses=[]
    started=monotonic()
    for raw in inputs:
        for row in inventory(raw):
            matched=[tuple(v) for v in row['refs'] if tuple(v) in refs]
            if not matched: continue
            if len(set(matched)&seen): raise ValueError('duplicate stage')
            seen.update(matched)
            w=two_families(row['triples'])
            for k in matched: results[(k[0],bool(w))]+=1
            if w and len(witnesses)<5:
                witnesses.append(dict(refs=matched,laws=row.get('stage'),triples=w))
            if limit and len(seen)>=limit: break
        if limit and len(seen)>=limit: break
    return dict(eligible_appearances=len(refs),checked=len(seen),counts={str(k):v for k,v in results.items()},
                witnesses=witnesses,seconds=round(monotonic()-started,3))


if __name__=='__main__':
    controls()
    from argparse import ArgumentParser
    p=ArgumentParser(description=__doc__)
    p.add_argument('inputs',nargs='*',type=Path); p.add_argument('--limit',type=int); p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.inputs:
        s=scan(a.inputs,a.limit)
        if a.out: a.out.write_text(json.dumps(s,indent=1)+'\n')
        print({k:v for k,v in s.items() if k!='witnesses'})
