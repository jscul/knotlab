"""Stress the four-signal bound without using the producers' closure code.

Enumerate all binary producer choices in birth order on n signals.
A signal with no such producer is an independent source in this projection.
The actual proof concerns arbitrarily many signals.
"""
from itertools import combinations, product
from time import perf_counter
import json
import sys


def check(n):
    # Bit w of the result records whether word w occurs. Signal 0 is the low bit.
    all_words = (1 << (1 << n)) - 1
    rows = list(range(1 << n))
    masks = [sum(1 << w for w in rows if w & (1 << k)) for k in range(n)]
    choices = []
    for r in range(n):
        options = [(all_words, all_words)]
        for c,f in combinations(range(r),2):
            bad1 = masks[c] & masks[f] & ~masks[r]
            bad0 = ~masks[c] & ~masks[f] & masks[r]
            options.append((all_words ^ bad1, all_words ^ bad0))
        choices.append(options)
    queries = []
    for seen in combinations(range(n),4):
        for bits in product((0,1),repeat=4):
            asked = all_words
            for i,b in zip(seen,bits):
                asked &= masks[i] if b else ~masks[i]
            queries.append(asked)
    tested = bound = 0
    for schedule in product(*choices):
        ok0 = ok1 = all_words
        for permit0,permit1 in schedule:
            ok0 &= permit0
            ok1 &= permit1
        allowed = ok0 | ok1
        assert all(allowed & requested for requested in queries),schedule
        tested += 1
        bound += allowed != all_words
    return dict(signals=n, schedules=tested, four_word_tests=tested*len(queries),
                schedules_with_some_loss_on_the_whole=bound)


if __name__=="__main__":
    start=perf_counter()
    print(json.dumps([check(n) for n in range(4,int(sys.argv[1])+1)],indent=2))
    print(round(perf_counter()-start,4),file=sys.stderr)
