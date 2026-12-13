"""Is one permutation an equality of the *full* relations at every common cut?"""
from remaining import plan, R
import sys


def equal(left, right, swap):
    if {swap.get(n,n) for n in left.live} != right.live:
        return False
    d,h = R.missing_diagram(right)
    source = left.dd
    converted = {0:0, 1:1}
    for n in source.reachable(left.allowed):
        name,lo,hi = source.nodes[n]
        var = d.node(swap.get(name,name),0,1)
        converted[n] = d.either(d.both(var,converted[hi]),
                                d.both(d.negate(var),converted[lo]))
    return converted[left.allowed] == d.negate(h)


def run(pilot):
    a,wa = plan(4)
    b,wb = plan(4,True)
    swap = {i:j for x in range(47,51) for i,j in ((x,x+12),(x+12,x))}

    def names(p):
        return tuple(swap.get(i,i) for i in p)

    assert {k:names(p) for k,p in wa.items()} == wb
    left = right = R.POLICY.seed()
    for k,(x,y) in enumerate(zip(a,b,strict=True),1):
        if k >= 13:
            assert names(x.pair) == y.pair and x.output == y.output
        left,_ = R.write(left,x)
        right,_ = R.write(right,y)
        if k >= 12:
            assert equal(left,right,swap) == (k>=13), k
        if k == 15 and pilot:
            break
    print('same matching fails at 12 and preserves the full relation from 13 through',k)


if __name__ == '__main__':
    run('--pilot' in sys.argv)
