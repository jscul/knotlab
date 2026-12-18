"""Referee R1, added check on D3 (the seed paid in three doubles (1,2), (3,4), (5,6); 20 names).

Blocks: the classes of names whose transposition keeps the table (law.swap), checked to partition the
names.  For every unordered pair of disjoint legal name pairs: the joint effects (as smallstates.py)
and the kept sets pulled back to block-parity vectors (joint.pullback), to sort each joint effect
into weak (no joint removal) or strong.  Then the example a = (7, 9), b = (8, 15) replayed by actual
payments (replay.read on the intact issue 21-26; single payments by law.pay).

    d3check.py   -> ../out/d3check.json
"""
from itertools import combinations
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import joint  # noqa: E402
import replay  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out'


def main():
    h = law.seed()
    for k, (x, y) in enumerate([(1, 2), (3, 4), (5, 6)]):
        h = law.pay(h, x, y, 9 + 6 * k)
    first = 27
    living = sorted(law.labels(h))
    # blocks by transposition symmetry
    blocks = []
    for x in living:
        for B in blocks:
            if law.swap(h, B[0], x):
                B.append(x)
                break
        else:
            blocks.append([x])
    consistent = all(law.swap(h, u, v) == any(u in B and v in B for B in blocks) for u, v in combinations(living, 2))
    bi = {x: j for j, B in enumerate(blocks) for x in B}
    nb = len(blocks)
    V = core.projection(h, blocks)
    adj = law.menu(h)[0]
    legal = [(x, y) for x, y in combinations(living, 2) if adj[x] >> y & 1]
    sixes_all = [core.six(k) for k in (1, 2, 3)]
    res = dict(blocks=blocks, blocks_are_exact_transposition_classes=consistent, vectors=len(V),
               legal_pairs=len(legal))
    cnt = dict(configs=0, joint=0, joint_strong=0, joint_weak=0, joint_one=0, joint_legal=0, removal_without_joint=0)
    kinds_by_type = {}
    for i, a in enumerate(legal):
        ha = law.pay(h, *a, first)
        for b in legal[i + 1:]:
            if set(a) & set(b):
                continue
            hb = law.pay(h, *b, first)
            hab = law.pay(ha, *b, first + 6)
            if not hab:
                continue
            cnt['configs'] += 1
            paid = set(a) | set(b)
            names = [x for x in living if x not in paid]
            six_idx = [bi[S6[0]] for S6 in sixes_all if not set(S6) & paid]
            Za, Zb = list(range(first, first + 6)), list(range(first + 6, first + 12))
            bl1 = lambda p, Z: [[x for x in B if x not in p] for B in blocks] + Z   # noqa: E731
            Pa = core.projection(ha, bl1(set(a), [Za]))
            Pb = core.projection(hb, bl1(set(b), [Za]))
            Pab = core.projection(hab, bl1(paid, [Za, Zb]))
            R = [joint.reads(H, P, six_idx, names, 3) for H, P in ((h, V), (ha, Pa), (hb, Pb), (hab, Pab))]
            j_one = any(R[0]['one'][s] == R[1]['one'][s] == R[2]['one'][s] != R[3]['one'][s] for s in six_idx)
            cm = sum(1 << y for y in names)
            j_leg = any((R[0]['adj'][x] ^ R[3]['adj'][x]) & ~(R[0]['adj'][x] ^ R[1]['adj'][x])
                        & ~(R[0]['adj'][x] ^ R[2]['adj'][x]) & cm for x in names)
            Ka = joint.pullback(Pa, bi[a[0]], bi[a[1]], nb)
            Kb = joint.pullback(Pb, bi[b[0]], bi[b[1]], nb)
            Kab = joint.pullback(joint.pullback(Pab, bi[b[0]], bi[b[1]], nb + 1), bi[a[0]], bi[a[1]], nb)
            strong = Kab != (Ka & Kb)
            if j_one or j_leg:
                cnt['joint'] += 1
                cnt['joint_one'] += j_one
                cnt['joint_legal'] += j_leg
                cnt['joint_strong' if strong else 'joint_weak'] += 1
                t = tuple(sorted([tuple(sorted((bi[a[0]], bi[a[1]]))), tuple(sorted((bi[b[0]], bi[b[1]])))]))
                kinds_by_type[str(t)] = dict(strong=strong, one=j_one, legal=j_leg)
            elif strong:
                cnt['removal_without_joint'] += 1
    res.update(cnt, joint_block_types=kinds_by_type)
    # the example, by actual payments
    a, b = (7, 9), (8, 15)
    S4 = replay.four_states(h, first, a, b)
    ex = {}
    for t, (H, f) in S4.items():
        ex[t] = dict(reader_21_26=replay.read(H, f, core.six(3))['pays'] if H else None,
                     five_21_26=replay.five(H, f, core.six(3))['pays'] if H else None)
    common = [x for x in living if x not in a + b]
    leg = {t: {(x, y) for x, y in combinations(common, 2) if H and law.pay(H, x, y, f)} for t, (H, f) in S4.items()}
    ex['single_payments_legal_after_either_refused_after_both'] = len((leg['a'] & leg['b'] & leg['S']) - leg['ab'])
    ex['examples'] = sorted((leg['a'] & leg['b'] & leg['S']) - leg['ab'])[:6]
    res['example'] = ex
    (OUT / 'd3check.json').write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != 'joint_block_types'}, indent=1))
    print(json.dumps(kinds_by_type))


if __name__ == '__main__':
    main()
