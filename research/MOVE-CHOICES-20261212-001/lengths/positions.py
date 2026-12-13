"""Independent position and ambiguity tests for the two-length prescription."""
from math import isqrt
from collections import Counter
import json
import sys


def run(limit):
    total = protected = 8 + 4*(8+363)
    scheduled = {}
    marker_turns = Counter()
    cuts = {}
    interiors = 0
    comparisons = 0
    for n in range(1, limit + 1):
        extra = int(n >= 4 and n % 2 == 0)
        comparisons += 1 + extra
        s = 12 * (1 + isqrt(n-1)) + 12
        w = 14 + 4*s
        old_width = total
        # Count inputs in each portion of a raw comparison vs the marked version.
        normal = 4 + 8 + 2 + 4 + 8 + 2 + 4 + 1
        core = normal * (1 + extra) + 13 + 2*(n > 1) + 2*(s + 2) - 1
        active_width = 87 + 6*(2*n - comparisons) + 3*(comparisons % 2)
        retiring = protected + 4*core + extra - active_width
        work = (retiring + int(n > 1)) // 2
        assert 2*work == retiring + (n > 1)
        inherited, old_records = scheduled.pop(n, (0, []))
        work += 3*inherited
        total += 4*(core + work)
        protected = active_width
        # The number of elements in every dated group is 6, less one for
        # every moving odd five or delivered terminal. No expansion of words.
        scheduled[2*n+2] = work, old_records + [(n, w)]
        all_groups = sum(g for g,_ in scheduled.values())
        assert total == active_width + 6*all_groups - (comparisons-1)
        assert total == 8 + 4*((total-8)//4)
        used = 0
        for i,base in sorted(scheduled[2*n+2][1]):
            h = marker_turns[i]
            assert n+2 == (i+2) * 2**h
            assert base > 102 and base % 3 and base**2 <= 120**2 * i
            a, c = base*3**h//2, (base+4)*3**h//2
            used += a+c
            for t in range(1, a+c):
                u, v = min(t,a),max(0,t-c)
                assert u > v and (u==a or not v)
            interiors += a+c-1
            marker_turns[i] += 1
        assert used <= work
        assert max(base*3**marker_turns[i] for _,entries in scheduled.values()
                   for i,base in entries) < 1458*3**(marker_turns[1]-1)
        if n in (1,2,4,10,16,22,64,128,limit):
            cuts[n] = dict(before_report=old_width+4*(core-1), after_cleanup=total,
                           cumulative_births=(total-8)//4, block_births=used)
    return dict(limit=limit, blocks=sum(marker_turns.values()), strict_interiors=interiors, cuts=cuts)


if __name__ == '__main__':
    print(json.dumps(run(4 if '--pilot' in sys.argv else 128), indent=2))
