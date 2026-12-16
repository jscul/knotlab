"""Named prices of the matched records of choice.md under the free draw (uniform eligible
first name, then uniform legal partner), from the actual eight-name seed with q = 6.
Openings: positive = pay (1,2) and use 9-14 (local name x -> x + 8);
negative = also pay (3,9),(4,10),(5,11),(6,12),(7,8) and use 39-44 (x -> x + 38).
Records: the seven local payments of clear / copy / control, then the reader
(43,44),(45,46),(47,49),(48,55).  Each step's menu is recomputed in full."""
import json, sys, time
from fractions import Fraction as Fr
import blaw

LOCAL = dict(clear=[(1, 2), (3, 4), (5, 6), (7, 8), (9, 13), (10, 25), (11, 12)],
             copy=[(1, 2), (3, 4), (5, 6), (7, 8), (13, 19), (10, 25), (11, 12)],
             control=[(1, 2), (3, 4), (5, 6), (7, 13), (8, 14), (9, 15), (10, 11)])
READER = [(43, 44), (45, 46), (47, 49), (48, 55)]

def opening(law, which):
    names = list(range(1, 9))
    f = law.from_words(names, [w for w in range(256) if bin(w).count('1') in (2, 4, 6)])
    r = blaw.Run(law, names, f, 9)
    prior = [(1, 2)] if which == 'positive' else [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)]
    steps = []
    for p in prior:
        pr, e, deg, offers = r.price(*p)
        steps.append(dict(pair=p, named=str(pr), eligible=e, offers=offers))
        assert r.step(*p)
    return r, steps, (8 if which == 'positive' else 38)

if __name__ == '__main__':
    t0 = time.time()
    out = {}
    for which in ('positive', 'negative'):
        for role in ('clear', 'copy', 'control'):
            law = blaw.Law(6)
            r, prior, shift = opening(law, which)
            steps = []
            for a, b in LOCAL[role] + READER:
                p = (a + shift, b + shift)
                m = r.menu()
                pr, e, deg, offers = r.price(*p, menu=m)
                steps.append(dict(pair=p, named=str(pr), eligible=e, offers=offers,
                                  degrees=[deg.get(p[0], 0), deg.get(p[1], 0)]))
                if pr == 0:
                    break
                r.step(*p)
            prod = Fr(1)
            for s in steps:
                prod *= Fr(s['named'])
            out[f'{which}-{role}'] = dict(prior=prior, steps=steps, record_named_from_opening=str(prod))
            print(which, role, [s['named'] for s in steps], round(time.time() - t0, 1), file=sys.stderr, flush=True)
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1, default=str))
