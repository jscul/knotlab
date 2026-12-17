import sys
sys.path.insert(0, '.')
from fflib import state, law

def histories(depth):
    """One representative per sequence of issuer-rule choices (two smallest living names of each chosen group)."""
    out = []
    def rec(pairs, h):
        out.append(list(pairs))
        if len(pairs) == depth:
            return
        groups = {}
        for x in sorted(law.labels(h)):
            groups.setdefault(law.issue(x), []).append(x)
        keys = sorted(groups)
        for a in range(len(keys)):
            for b in range(a, len(keys)):
                ga, gb = groups[keys[a]], groups[keys[b]]
                if a == b:
                    if len(ga) < 2: continue
                    x, y = ga[0], ga[1]
                else:
                    x, y = ga[0], gb[0]
                nxt = law.pay(h, x, y, 9 + 6 * len(pairs))
                if nxt:
                    rec(pairs + [(x, y)], nxt)
                else:
                    out.append(list(pairs + [(x, y)]) + ['refused'])
    rec([], law.seed())
    return out

DRAWS = [[(6, 4), (5, 12), (2, 7)], [(1, 3), (8, 7), (11, 5)], [(3, 6), (2, 12), (18, 4)], [(4, 2), (10, 11), (1, 16)],
         [(7, 6), (8, 11), (3, 1)], [(2, 8), (1, 13), (19, 17)], [(5, 8), (2, 10), (19, 18)], [(3, 5), (4, 12), (18, 19)]]

if __name__ == '__main__':
    hs = histories(3)
    print(len(hs), sum(1 for h in hs if h and h[-1] == 'refused'))
    for h in hs: print(h)
