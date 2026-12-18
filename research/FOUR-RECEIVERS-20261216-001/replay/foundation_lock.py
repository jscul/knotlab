"""How many private payments after a double of a pair are needed before the
pair's piece loses sign one (a lock)? Ticket F (entry B543), independent
code. The piece starts from the two-name tables {01,10} (sign one) and
{00,11} (sign zero); after the double (1,2) every sequence of further
payments among the piece's names that is legal on at least one of the two
tables is walked (literal twins of both tables, identical byte tables).
Reports the least total length at which sign one is empty.
Usage: foundation_lock.py <out.json> q:max_total ...
"""
import sys, json, hashlib
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_private import twin_pair


def run(q, max_total):
    s1 = State([1, 2], np.array([False, True, True, False]), [], 3)
    s0 = State([1, 2], np.array([True, False, False, True]), [], 3)
    s1, s0 = pay(s1, 1, 2, q), pay(s0, 1, 2, q)
    first = None
    seen = set()
    counts = {}
    example = None
    frontier = [(s1, s0, [[1, 2]])]
    for total in range(1, max_total + 1):
        nxt = []
        for a1, a0, seq in frontier:
            counts[total] = counts.get(total, 0) + 1
            if not a1.T.any() and a0.T.any():
                if first is None:
                    first, example = total, seq
            if total == max_total:
                continue
            lp = sorted(set(legal_pairs(a1)) | set(legal_pairs(a0)))
            tw = twin_pair(a1, a0)
            reps = {}
            for i, j in lp:
                reps.setdefault((min(tw[i], tw[j]), max(tw[i], tw[j]), tw[i] == tw[j]), (i, j))
            for i, j in reps.values():
                a, b = a1.names[i], a1.names[j]
                n1, n0 = pay(a1, a, b, q), pay(a0, a, b, q)
                if not (n1.T.any() or n0.T.any()):
                    continue
                key = hashlib.sha1(n1.T.tobytes() + n0.T.tobytes()).hexdigest()
                if key in seen:
                    continue
                seen.add(key)
                nxt.append((n1, n0, seq + [[a, b]]))
        frontier = nxt
        if first is not None and total >= first:
            break
    return dict(q=q, max_total=max_total, states_per_length=counts, least_lock_length=first, example=example)


if __name__ == '__main__':
    res = []
    for spec in sys.argv[2:]:
        q, t = map(int, spec.split(':'))
        r = run(q, t)
        print(r, flush=True)
        res.append(r)
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
