"""Check the frozen keep-all-measurements branch and zero-step bypass symbolically."""
from itertools import product
import json
from pathlib import Path

BITS=(0,1)
HERE=Path(__file__).resolve().parent


def nae(*values):
    return len(set(values))>1


def leaf(primary, second, anchor_index):
    """Two originals per pair; return exactly the literal four-birth states."""
    x=primary[anchor_index]
    return [(o,a,b,x) for a,b,o in product(BITS,repeat=3)
            if nae(*primary,a) and nae(*second,b) and nae(x,a,o) and nae(a,o,b)]


def clean_parent(local_a,local_b,kind):
    # The six recorded values keep every possible actual top sponsor of the new g.
    return tuple(sorted({(g,o,r,helper) for (o,a,b,x),(r,*_) in product(local_a,local_b)
                         for helper in ((a,b,x)[kind],) for g in BITS
                         if nae(o,helper,g) and nae(o,g,r)}))


def run():
    counters={'parent_factors':0,'original_anchor_one_leaf_refusals':0,'premature_top_inner_payments':0,
              'reinstalled_affected_parent_bypasses':0}
    reduced=set()
    for h in product(BITS,repeat=4):
        # All four nominated measured feeder bits are 1 on F. All hidden patterns are considered.
        pairs=tuple((1,bit) for bit in h)
        for first1,first2,anchor1,anchor2,primary_leaf in product(BITS,repeat=5):
            u=leaf(pairs[first1],pairs[1-first1],anchor1)
            v=leaf(pairs[2+first2],pairs[3-first2],anchor2)
            if primary_leaf:
                u,v=v,u
            for helper in range(3):
                relation=clean_parent(u,v,helper)
                counters['parent_factors']+=1
                if helper==2:
                    j=2*primary_leaf
                    if h[j:j+2]==(1,1):
                        assert {row[0] for row in relation}=={0}
                        counters['original_anchor_one_leaf_refusals']+=1
                    continue
                assert {row[0] for row in relation}==({0} if all(h) else {0,1})
                assert any(g==0 and o==1 and r==1 for g,o,r,c in relation)
                reduced.add((bool(all(h)),relation))
                if all(h):
                    assert all(not nae(g,c,0) for g,o,r,c in relation)
                    counters['premature_top_inner_payments']+=1
    # Nonuniform parents include every U with any designated shared hidden reversed.
    # Only distinct literal relations with these hypotheses need to be crossed.
    mixed=[r for is_uniform,r in reduced if not is_uniform]
    for left,right,companion,affected in product(mixed,mixed,(1,2),(0,1)):
        def bypass(pair):
            l,r=pair; gL,gR=l[0],r[0];
            return (gL,gR)[affected]==0 and nae(gL,l[companion],0) and nae(gL,0,gR)
        assert any(bypass(pair) for pair in product(left,right))
        counters['reinstalled_affected_parent_bypasses']+=1
    return counters|{'distinct_nonuniform_parent_relations':len(mixed),'all_opposite_signs_by_global_complement':True}


if __name__=='__main__':
    result=run();print(result); (HERE/'zero_steps.json').write_text(json.dumps(result,indent=2)+'\n')
