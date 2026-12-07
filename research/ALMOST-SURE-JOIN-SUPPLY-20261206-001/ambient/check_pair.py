"""Check the two-name fact independently on every pair of four-name ternary rosters."""
from itertools import combinations,product
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
A=(0,1,2,3);B=(0,1,4,5)

def states(names,rows):
    return [dict(zip(names,bits)) for bits in product((0,1),repeat=len(names))
            if all(len({bits[names.index(v)] for v in row})>1 for row in rows)]

def concrete(names,rows,models):
    for triple in combinations(names,3):
        patterns={tuple(m[v] for v in triple) for m in models}
        if len(patterns)!=(6 if triple in rows else 8):return False
    return True

def sides(names):
    all_rows=tuple(combinations(names,3));out=[]
    for subset in product((0,1),repeat=len(all_rows)):
        rows=frozenset(t for t,include in zip(all_rows,subset) if include)
        models=states(names,rows)
        if concrete(names,rows,models):
            x,u,*rest=names
            clean=not (tuple(sorted([x]+rest)) in rows and tuple(sorted([u]+rest)) in rows)
            coheld=any(x in row and u in row for row in rows)
            out.append((rows,models,clean,coheld))
    return out

def main():
    left,right=sides(A),sides(B);good=bad=direct=equality=0
    for f,fm,fc,fh in left:
        for g,gm,gc,gh in right:
            union=f|g;all_states=states(tuple(range(6)),union)
            result=concrete(tuple(range(6)),union,all_states)
            assert result==((fc or not gh) and (gc or not fh))
            if fc and gc:good+=1
            if not result:bad+=1
            if fh and gh:direct+=1
            for rho in fm:
                expected={tuple(s[v] for v in B) for s in gm if all(s[i]==rho[i] for i in (0,1))}
                actual={tuple(s[v] for v in B) for s in all_states if all(s[i]==rho[i] for i in A)}
                assert actual==expected;equality+=1
    f={(0,2,3),(1,2,3)};g={(0,1,4)}
    actual=states(tuple(range(5)),f|g)
    ww=set(product((0,1),repeat=3))-{tuple(s[v] for v in (2,3,4)) for s in actual}
    assert ww=={(0,0,1),(1,1,0)}
    bridge=tuple((i,i+1,i+2) for i in range(4));covered=0
    for a,b,x,u in product((0,1),repeat=4):
        w=(a,b,1-b,1-x,x,u)
        assert all(len({w[t] for t in row})>1 for row in bridge);covered+=1
    doc={'variables':'Two explicit four-name rosters sharing 0 and 1; 256 pairs, before filtering for side faithfulness.',
         'eligible_pairs':len(left)*len(right),'both_incidence_conditions_hold':good,'both_interfaces_coheld':direct,
         'unfaithful_unions_all_predicted_by_literal_common_pair':bad,'complete_exterior_state_fibres_compared':equality,
         'minimal_false_union':{'rows':sorted(f|g),'unwritten_triple':[2,3,4],'missing_words':['001','110']},
         'four_write_independent_full_endpoint_assignments':covered}
    (HERE/'pair_checks.json').write_text(json.dumps(doc,indent=2)+'\n');print(doc)

if __name__=='__main__':main()
