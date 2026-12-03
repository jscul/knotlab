"""through.py: hold the C reading through the tower's own pairs, so the holding needs the tower's laws.
HOLD-STRICT-20261203-001.

At P6^3, crossing (0, 3, 6) of layer 2 (A block 0, B block 3, C block 6: the first nine distinctions of each group).
parts.py shows the whole cost of the referee's held crossing comes from holding the C reading by a part that reads C
alone: the gate then requires the knots (A[p], B[p], o_C) for the 18 pairs whose allowed C words meet block 6 (first
letter 0 or 2), and with o_C equal to the reading in every state those knots bind both crossings meeting block 6 from
outside (two majorities of majorities of one block of words always share a word), so their 72 laws are spare.

Here the C reading is held through the tower instead, as the referee's 19-birth height-2 construction does: the pairs of
the referee's chain construction are the tower's own pairs (A[p], B[p]), and each pair's four inputs in block 6 are its
allowed C words there, so the knots tying a pair to its inputs are the tower's laws themselves. Outside knots: the 18
knots (A[p], B[p], o_C) and two chains of knots (o_C, A[i], A[j]) and (o_C, B[i], B[j]), alternating, each with an odd
number of steps through index 0, which force some listed pair to agree; that pair's four inputs then equal o_C, which is
the block's reading. Variants (scaffolds): the chains over the nine pairs of first letter 0 only (the referee's lists),
or over all 18. The A and B readings are held by the referee's private parts (reading their own group only; they cost
no law, parts.py), and the knot on the three outputs is laid.
Read: the gate (and why it refuses), the tower laws needed at the top and the spare ones by crossing, whether the C
output equals the reading in every state, whether the crossing is bound by the outside knots alone.
Usage: through.py OUT.json"""
import sys, json
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TOWER-AMONG-20261203-001'))
sys.path.insert(0, str(ROOT / 'research/HELD-READING-20261203-001/referee-R1'))
import among as am
from crossing_check import disjoint_parts

H = 3; W = 27
base, outside, outputs, private = disjoint_parts(H, False)
laws, n = am.stage(H)
base = [tuple(t) for t in base]
oA, oB, oC = outputs
pairs0 = [(w, W + w) for w in range(0, 9)]              # pairs with first letter 0: A[p] = w, B[p] = 27 + w
pairs2 = [(w, W + w) for w in range(18, 27)]            # first letter 2
anchors = [tuple(sorted((a, b, oC))) for a, b in pairs0 + pairs2]


def chains(pairs, lists):
    out = []
    for grp, labels in enumerate(lists):
        for step, (i, j) in enumerate(zip(labels, labels[1:])):
            side = (grp + step) % 2
            out.append(tuple(sorted((pairs[i][side], pairs[j][side], oC))))
    return out


def read(name, chain_knots, with_ab=True, with_knot=True):
    K = list(anchors) + chain_knots
    if with_ab:
        K += [tuple(sorted(t)) for t in private[0] + private[1]]
    if with_knot:
        K.append(tuple(sorted(outputs)))
    K = list(dict.fromkeys(K))
    S = base + K
    d = {'variant': name, 'outside knots': len(K), 'gate': am.faithful(S)}
    if not d['gate']:
        d['why'] = am.why_refused(S)
    R = am.Readings(n, S); idx = list(range(len(S))); ti = list(range(len(base)))
    L2 = R.layers[2]
    d['C output equals the reading in every state'] = not (R.sat(idx, [L2[6], -(oC + 1)]) or R.sat(idx, [-L2[6], oC + 1]))
    if with_ab:
        d['A, B outputs equal their readings'] = [not (R.sat(idx, [L2[g], -(o + 1)]) or R.sat(idx, [-L2[g], o + 1]))
                                                  for g, o in ((0, oA), (3, oB))]
    d['states left'] = R.sat(idx)
    need = set(R.needed(idx, ti))
    d['tower laws needed'] = len(need)
    d['spare by crossing (first letter)'] = dict(Counter(i // 36 for i in ti if i not in need))
    oi = list(range(len(base), len(S)))
    d['crossing (0,3,6) bound by outside knots alone'] = R.bound(oi, [L2[0], L2[3], L2[6]])
    d['crossing (2,5,6) bound by outside knots alone'] = R.bound(oi, [L2[2], L2[5], L2[6]])
    print(d, flush=True)
    return d


if __name__ == '__main__':
    res = []
    lists9 = [(0, 1, 4, 5, 6, 0), (0, 2, 3, 7, 8, 0)]
    res.append(read('C through the 9 pairs of first letter 0, A and B private, knot', chains(pairs0, lists9)))
    res.append(read('C through the 9 pairs of first letter 0 only (no A, B, knot)', chains(pairs0, lists9), False, False))
    p18 = pairs0 + pairs2
    lists18 = [tuple(range(0, 17)) + (0,), (0, 17, 9, 0)]
    res.append(read('C through all 18 pairs, A and B private, knot', chains(p18, lists18)))
    res.append(read('C through all 18 pairs only', chains(p18, lists18), False, False))
    json.dump(res, open(HERE / sys.argv[1], 'w'), indent=1)
