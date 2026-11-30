"""Find not-all-equal relations on signed majorities in a short chain."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import resource
from time import perf_counter

from alternative_majority import determined, source, truth_masks, word_counts


def majority(x, y, z):
    return (x & y) | (x & z) | (y & z)


class Stage:
    def __init__(self, knots):
        width = 2 * knots + 1
        all_rows = range(1 << width)
        self.free = (1 << len(all_rows)) - 1
        self.raw = truth_masks(all_rows, [(i,) for i in range(width)], 1)
        self.laws = source(knots)
        self.law_masks = []
        for u, v, w in self.laws:
            a, b, c = (self.raw[i] for i in (u, v, w))
            self.law_masks.append((a ^ b) | (b ^ c))
        self.universe = self.filter_laws(range(knots))
        self.deleted = [self.filter_laws(j for j in range(knots) if j != i)
                        for i in range(knots)]
        rows = [row for row in all_rows if (self.universe >> row) & 1]
        self.columns = []
        self.supports = []
        self.signs = []
        usable = []
        for triple in combinations(range(width), 3):
            for sign in range(4):
                a, b, c = (self.raw[i] for i in triple)
                col = majority(a, b ^ (self.free if sign & 1 else 0),
                               c ^ (self.free if sign & 2 else 0))
                self.supports.append(triple)
                self.signs.append([0, sign & 1, sign >> 1])
                self.columns.append(col)
                if any(determined(col, [self.raw[m] for m in law], self.universe)
                       for law in self.laws):
                    continue
                if not all(any((neighbor := row ^ (1 << coord)) > row
                               and (self.universe >> neighbor) & 1
                               and ((col >> row) ^ (col >> neighbor)) & 1
                               for row in rows) for coord in triple):
                    continue
                usable.append(len(self.columns) - 1)
        self.usable = usable

    def filter_laws(self, ids):
        mask = self.free
        for i in ids:
            mask &= self.law_masks[i]
        return mask

    def describe(self, i):
        return {'carrier': self.supports[i], 'negated': self.signs[i]}

    def first_relations(self):
        """Canonical columns keep the first literal positive. A relation supplies output signs."""
        certs = []
        counts = Counter()
        samples = {}
        for ai, a in enumerate(self.usable):
            p = self.columns[a]
            na = self.universe & ~p
            for bi in range(ai + 1, len(self.usable)):
                b = self.usable[bi]
                q = self.columns[b]
                zero = na & ~q
                one = na & q
                if not zero or not one:
                    continue
                for ci in range(bi + 1, len(self.usable)):
                    c = self.usable[ci]
                    r = self.columns[c]
                    at_zero = (zero & ~r, zero & r, one & ~r, one & r)
                    failures = [h for h, v in enumerate(at_zero) if not v]
                    if len(failures) != 1:
                        continue
                    counts['six words with a complementary missing pair'] += 1
                    h = failures[0]
                    q_oriented = q ^ (self.free if h & 2 else 0)
                    r_oriented = r ^ (self.free if h & 1 else 0)
                    mono = (p & q_oriented & r_oriented) | (self.free & ~(p | q_oriented | r_oriented))
                    if not mono:
                        counts['six-word relation valid with all laws erased'] += 1
                        continue
                    needed = tuple(i for i, allowed in enumerate(self.deleted) if mono & allowed)
                    if len(needed) < 2:
                        counts['source-dependent with fewer than two individually needed laws'] += 1
                        continue
                    counts['at least two individually needed source laws'] += 1
                    ids = (a, b, c)
                    width = len(set().union(*(self.supports[i] for i in ids)))
                    counts['qualifying with ' + str(width) + ' different raw distinctions'] += 1
                    certs.append((ids, (0, h >> 1, h & 1), needed))
                    if len(samples) < 3:
                        samples[str(len(samples))] = {
                            'majorities': [self.describe(i) for i in ids],
                            'output negations making not-all-equal': [0, h >> 1, h & 1],
                            'needed source knots': needed,
                            'words after output negations':
                                word_counts((p, q_oriented, r_oriented), self.universe),
                        }
        return certs, counts, samples


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--knots', type=int, choices=(2, 3, 4), required=True)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    start = perf_counter()
    stage = Stage(args.knots)
    certs, counts, samples = stage.first_relations()
    result = {'source knots': stage.laws, 'states': stage.universe.bit_count(),
              'signed readings up to output complement': len(stage.columns),
              'unread at any source knot and all three members individually essential on the stage':
                  len(stage.usable),
              'distinct lower readings in relations needing at least two laws':
                  len({i for ids, _, _ in certs for i in ids}),
              'counts': counts, 'examples': samples,
              'seconds': round(perf_counter() - start, 4),
              'maximum resident KiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    serialized = json.dumps(result, indent=2) + '\n'
    if args.out:
        args.out.write_text(serialized)
    else:
        print(serialized, end='')


if __name__ == '__main__':
    main()
