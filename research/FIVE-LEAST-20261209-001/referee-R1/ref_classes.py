"""Referee check of the three signed classes (brief item 2), exhaustively over every flip-closed word set on five names.

(A) Kind: there is an ordered pair (a, b) of the five positions and a sign r (a = b or a != b) such that, on the words
    with that sign, x ^ y ^ z (the other three) is a function of the values of (a, b); and every four-name part has all 16
    words. Is the family of such word sets exactly the images of eq_same, eq_opp, neq under the 120 renamings?
(B) For each class: among flip-closed subsets W of its 24 words, every four-name part free <=> W is all 24.
(C) Each class's 24-word set: which (pair, sign) make it a 'candidate' in the reader's sense (x ^ y ^ z ^ a constant on
    the words with the sign), to see whether a set can be met first through a pair other than its own.
"""
from itertools import combinations, permutations
import json
import sys

from ref_common import WORDS5, TEMPLATE, classify


def flip(w):
    return tuple(1 - v for v in w)


orbits = []
seen = set()
for w in WORDS5:
    if w not in seen:
        orbits.append((w, flip(w))); seen |= {w, flip(w)}
assert len(orbits) == 16


def parts_free(W):
    for drop in range(5):
        proj = {tuple(v for i, v in enumerate(w) if i != drop) for w in W}
        if len(proj) != 16:
            return False
    return True


def forced(W):
    out = []
    for a, b in permutations(range(5), 2):
        rest = [i for i in range(5) if i not in (a, b)]
        for r in (0, 1):
            vals = {}
            okk = True
            for w in W:
                if (w[a] ^ w[b]) != r:
                    continue
                p = w[rest[0]] ^ w[rest[1]] ^ w[rest[2]]
                if vals.setdefault((w[a], w[b]), p) != p:
                    okk = False; break
            if okk and vals:
                out.append((a, b, r))
    return out


images = {}
for c, t in TEMPLATE.items():
    for perm in permutations(range(5)):
        # perm[i] = position of template slot i
        img = frozenset(tuple(w[perm.index(j)] for j in range(5)) for w in t)
        images.setdefault(img, set()).add(c)

kind = []
for mask in range(1, 1 << 16):
    W = frozenset(w for i, o in enumerate(orbits) if mask >> i & 1 for w in o)
    if parts_free(W) and forced(W):
        kind.append(W)

res = {}
res['kind_sets'] = len(kind)
res['class_images'] = len(images)
res['images_by_class'] = {c: sum(1 for v in images.values() if c in v) for c in TEMPLATE}
res['image_in_two_classes'] = sum(1 for v in images.values() if len(v) > 1)
res['kind_equals_images'] = set(kind) == set(images)
res['kind_sizes'] = sorted({len(W) for W in kind})
# (B)
B = {}
for c, t in TEMPLATE.items():
    tor = sorted({tuple(sorted((w, flip(w)))) for w in t})
    good = 0; free_count = 0
    for mask in range(1, 1 << len(tor)):
        W = frozenset(w for i, o in enumerate(tor) if mask >> i & 1 for w in o)
        if parts_free(W):
            free_count += 1
            good += (W == t)
    B[c] = {'flip_orbits': len(tor), 'subsets_with_all_four_parts_free': free_count, 'of_which_all_24': good}
res['B_exactly_24_iff_parts_free'] = B
# (C)
C = {}
for c, t in TEMPLATE.items():
    hits = []
    for a, b in combinations(range(5), 2):
        rest = [i for i in range(5) if i not in (a, b)]
        for r in (0, 1):
            R = [w for w in t if (w[a] ^ w[b]) == r]
            if len({w[rest[0]] ^ w[rest[1]] ^ w[rest[2]] ^ w[a] for w in R}) == 1:
                hits.append([a, b, r])
    C[c] = hits
res['C_candidate_pairs'] = C
res['classify_self'] = {c: classify(t, [0, 1, 2, 3, 4]) for c, t in TEMPLATE.items()}
print(json.dumps(res, indent=1, default=list))
json.dump(res, open(sys.argv[1], 'w'), indent=1, default=list)
