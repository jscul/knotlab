"""Probe whether borrowing one tower law in the A part frees the output triple."""

from argparse import ArgumentParser
import json
from time import perf_counter

from tower import certificate_covers, groups, parts, Readings


def recount(limit):
    base, outside, outputs, _ = parts()
    old = set(base)
    outputs_sat = [x + 1 for x in outputs]
    begin = perf_counter()
    tested = 0
    freed = []
    # Choose a compact A certificate, one of its four inputs A[p], one of
    # that row's eight tower laws, and an order for the two borrowed members.
    for row, cover in enumerate(certificate_covers()):
        for p in sorted(cover):
            for a,b,c in base:
                if a != p:
                    continue
                for u,v in ((b,c),(c,b)):
                    substitution = {84 + row:u, 93 + row:v}
                    mapped = [tuple(sorted(substitution.get(x,x) for x in t)) for t in outside]
                    extra = list(dict.fromkeys(t for t in mapped if t not in old))
                    assert len(extra) == 183
                    with Readings(base + extra, groups(3)) as r:
                        full = set(range(len(base) + len(extra)))
                        block = [r.layers[0][2][j] for j in (0,3,6)]
                        assert all(r.equivalent(full,o,y) for o,y in zip(outputs_sat,block))
                        rest = full - set(range(len(base))) - {len(base)+extra.index(outputs)}
                        if not r.bound(rest,outputs_sat):
                            freed.append([row,p,u,v])
                    tested += 1
                    if tested == limit:
                        return {'tested': tested,'output triples freed after removing tower and joining knot':freed,
                                'gate of these substitutions':'not run','seconds':round(perf_counter()-begin,3)}
    raise ValueError('requested more than 576 cases')


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    print(json.dumps(recount(1 if p.parse_args().pilot else 576),indent=2))
