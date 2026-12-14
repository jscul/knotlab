"""Pay actual splits of the ordinary ten until the cutoff, retaining its two old suppliers."""

from argparse import ArgumentParser
from fractions import Fraction as F
from functools import cache
from math import comb

from one import op, prepare
from pooled import depletion, envelope, new_sites, upward
from signatures import project, restrict


def word_on_ten():
    return sum(1 << value for value in range(1024)
               if 0 < value % 16 < 15 and 0 < value // 16 < 63 and value.bit_count()%2)


@cache
def after(actual, groups, exhausted, k, steps, shadow=None):
    if not k or shadow == 0:
        return F(0)
    width = sum(map(len, groups))
    names = set(range(width))
    cap = exhausted + sum(depletion(len(g),k) for g in groups) + width*new_sites(k)
    if steps == 0:
        return cap
    cumulative = F(0)
    for a,b,ways in op.pair_types(groups):
        retained = actual & op.flip_pair(actual,a,b,width)
        parts = op.blocks(retained,groups,a,b,width)
        loss = int(sum(bool(old) for _,_,old in parts) >= 2)
        possible = None
        if shadow is not None:
            possible = shadow & op.flip_pair(shadow,a,b,width)
            loss = int(op.has_restored_watch(parts, (possible,), width))
        keep = names - {a,b}
        groups_out = op.compact_groups(groups,keep) + (tuple(range(width-2,width+4)),)
        gone = exhausted + len(groups) + 1 - len(groups_out)
        rank = gone + sum(depletion(len(g),k) for g in groups_out)
        rank += (width+4)*new_sites(k) - (len(parts)-1-loss)
        by_part = loss
        proxy = b-int(b>a)
        baseline = restrict(retained,a,0,width)
        alternate = restrict(possible,a,0,width) if possible is not None else None
        for i,(_,count,old) in enumerate(parts):
            if alternate is not None:
                present = {v-int(v>a) for v in old}
                if i == 0:
                    present.add(proxy)
                drop = set(range(width-1))-present
                if not project(alternate,drop,width-1) & ~project(baseline,drop,width-1):
                    continue
            by_part += envelope(count,k,5,i==0)
        bill = min(rank,by_part)
        if len(parts)==1 and steps>1:
            def expand(table):
                return op.expand_component(table,set(range(width-1)),proxy,width-1,True)
            updated = expand(baseline)
            next_shadow = expand(alternate) if alternate is not None else None
            bill = min(bill,after(updated,groups_out,gone,k,steps-1,next_shadow))
        cumulative += ways*bill
    on_expiry = 8*k*after(actual,groups,exhausted,k-1,steps,shadow)
    return min(cap,(on_expiry+width*cumulative/comb(width,2))/(8*k+width))


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--depth",type=int,default=3)
    parser.add_argument("--k",type=int,default=4)
    parser.add_argument("--shadow",action="store_true")
    args=parser.parse_args()
    prepare(8)
    shadow = None
    if args.shadow:
        shadow = sum(1 << w for w in range(1024) if 0 < w//16 < 63 and w.bit_count()%2 == 0)
    for k in range(1,args.k+1):
        price=after(word_on_ten(),(tuple(range(4)),tuple(range(4,10))),0,k,args.depth,shadow)
        print(k,upward(price,6),flush=True)
        if args.depth == 4 and k <= 2:
            caps = (601589,1070454) if args.shadow else (615507,1094538)
            assert price < F(caps[k-1],10**6)
