"""Independent minimum-size mass from the probability-generating polynomial on a path."""

from fractions import Fraction
from functools import cache
from math import prod
import json

from cover import initial_boards
from no_old_donor import donors,study
from witnesses import runs


@cache
def counts(n):
    if not n:
        return {0:Fraction(1)}
    distribution={}
    for i in range(n):
        left=counts(max(0,i-1)); right=counts(max(0,n-i-2))
        for a,p in left.items():
            for b,q in right.items():
                k=a+b+1
                distribution[k]=distribution.get(k,Fraction(0))+p*q/n
    assert sum(distribution.values())==1
    return distribution


if __name__=='__main__':
    source=donors();out=[]
    for first,board in initial_boards():
        lens=sorted(len(r)-1 for r in runs(board))
        distributions=[counts(n) for n in lens]
        minimum=sum(min(d) for d in distributions)
        maximum=sum(max(d) for d in distributions)
        limit=maximum if len(board.rows)==78 else minimum
        test=study(board,source,limit+1)
        assert not test['physical_embedding_witnesses']
        out.append({'initial':len(board.rows),'initial_fork_payer':first,
                    'original_run_lengths':lens,'minimum':minimum,
                    'overall_minimum_probability':str(prod(d[min(d)] for d in distributions)),
                    'maximum_possible_matching_size':maximum,'old_donor_excluded_through':limit,
                    'independent_reverse_lookup':test['counts']})
    print(json.dumps(out,indent=2))
