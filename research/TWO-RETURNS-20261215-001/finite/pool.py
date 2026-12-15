"""Independent category-by-category rate account for the tilted T bound."""

from argparse import ArgumentParser
from collections import defaultdict
from functools import cache
from itertools import combinations_with_replacement

SCALE = 10**10
STOP_SUCCESS = "success"
STOP_FAILURE = "failure"


def rounded_even(size):
    return size + size % 2


@cache
def resident_menu(j, ll, c, groups, check_interior):
    """Possible rate tables at one observed rank, without the deleted kill clock."""
    total = 16 + 4*j
    b = 5 + 4*ll
    attached_mark_count = max(-c,0)
    tracked = sum(groups) + max(c,0)
    menus = []

    def transition(a, z):
        if a == "L":
            if z != "L":
                return STOP_FAILURE
            return STOP_SUCCESS if ll == 2 else (ll+1,c,groups)
        indices = [role for role in (a,z) if isinstance(role,int)]
        changes = list(groups)
        following_c = c + (a == "U") + (z == "U")
        if a == z:
            if a == "C":
                following_c = 2-c
            elif indices:
                changes.pop(indices[0])
        elif indices or "C" in (a,z):
            for index in reversed(indices):
                old = changes.pop(index)
                if old > 3:
                    changes.append(old-1)
            if "C" in (a,z):
                following_c = c-1 if c>3 else -2
            changes.append(6)
        return ll,following_c,tuple(sorted(changes,reverse=True)[:2])

    for u in range(attached_mark_count+1):
        d = attached_mark_count-u
        h_min = max(2,rounded_even(tracked + u))
        h_max = total-(b+1)-rounded_even(d)
        if h_min > h_max:
            continue
        candidates = range(h_min,h_max+1,2) if check_interior else {h_min,h_max}
        for h in candidates:
            # A pair touching x is fatal, and is absent from the surviving menu.
            resident = [("L",b), *((i,size) for i,size in enumerate(groups))]
            resident.extend([("C",max(c,0)),("U",u),("other",h-tracked-u)])
            rates = defaultdict(int)
            for (a,na),(z,nz) in combinations_with_replacement(resident,2):
                numerator = na*(na-1) if a == z else 2*na*nz
                if numerator:
                    dest = transition(a,z)
                    if dest != STOP_FAILURE:
                        rates[dest] += numerator
            # The detached parts have total event rate total-b-h-1. Singleton
            # marked-use rate is 2d-2e when their shared-pair rate is e.
            n_detached = total-b-h-1
            one = (ll,c+1,groups)
            two = (ll,c+2,groups)
            unchanged = (ll,c,groups)
            pair_rate_candidates = (0,d) if d>=2 else (0,)
            for e in pair_rate_candidates:
                weighted = rates.copy()
                for dest,rate in ((unchanged,n_detached-2*d+e),(one,2*d-2*e),(two,e)):
                    if rate:
                        weighted[dest] += rate*(b+h)
                # Work with a linear upper bound on the detached contribution.
                # Its unchanged coefficient may be negative at loose endpoints.
                menus.append(((3*total-10)*(b+h), tuple(weighted.items())))
    return menus


def bound(last_rank, *, higher_tail=False, interiors=False):
    @cache
    def value(j,ll,c,groups):
        if j == last_rank:
            return SCALE if higher_tail or c==0 else 0
        scores = []
        for denominator,menu in resident_menu(j,ll,c,groups,interiors):
            dot = sum(rate*(SCALE if child==STOP_SUCCESS else value(j+1,*child))
                      for child,rate in menu if rate)
            scores.append(-((-3*dot)//denominator))
        return min(SCALE, max(0,*scores))
    answer = value(0,0,6,(4,))
    value.cache_clear()
    return answer


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("last_rank",type=int,nargs="?",default=64)
    parser.add_argument("--all-interiors",action="store_true")
    args = parser.parse_args()
    n = args.last_rank
    scores = [bound(j,interiors=args.all_interiors) for j in range(n)]
    tail = bound(n,higher_tail=True,interiors=args.all_interiors)
    print("scale",SCALE,"ranks",n,"early",max(scores),"at",scores.index(max(scores)),"tail",tail)
    print(scores)


if __name__ == "__main__":
    main()
