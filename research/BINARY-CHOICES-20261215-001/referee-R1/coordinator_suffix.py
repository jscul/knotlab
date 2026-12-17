"""Coordinator's cross-check of the six-name count under a changed sixth payer, run on the
study's own projection code (not the referee's).  For every offered fifth pair, pay it, then
the suffix with the sixth payer 65 replaced by x, and classify as the referee does:
spent6 first, then literal payments, spent7 when a seventh payer is gone.

    prlimit --as=8589934592 python3 -B coordinator_suffix.py > out/coordinator_suffix.json
"""
import sys, json, time
from collections import Counter
from pathlib import Path
E = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, E)
import pooling
from pooling import law, start, reset, suffix
assert pooling.__file__.startswith(E), pooling.__file__
assert suffix == [(59, 65), (60, 61), (93, 94), (95, 96), (97, 99), (98, 105)], suffix


def outcome(branch, p, suf, sixth):
    reset()
    h = start(branch)[0]
    h, r = law.step(h, p, 81)
    assert h, p
    if set(p) & sixth:
        return 'spent6'
    for k, pair in enumerate(suf, 6):
        live = set(law.labels(h))
        if not set(pair) <= live:
            assert k == 7 and set(p) & {60, 61}, (p, k, pair)
            return 'spent7'
        h, r = law.step(h, pair, 51 + 6 * k)
        if not h:
            return 'refused%d' % k
    return 'yes'


def main():
    t0 = time.time()
    res = {}
    for branch in ('clear', 'copy'):
        reset()
        h = start(branch)[0]
        adj, d, n, offers = law.menu(h)
        legal = sorted((a, b) for a in adj for b in adj if a < b and adj[a] >> b & 1)
        assert len(legal) == offers
        for lab, x in (('65 (registered)', 65), ('65->66 (B)', 66), ('65->70 (C)', 70), ('65->76 (D)', 76), ('65->3 (outside)', 3)):
            suf = [(59, x)] + suffix[1:]
            six = {58, 59, 60, 61, 62, x}
            counts = Counter()
            outside = Counter()
            viol = 0
            for p in legal:
                o = outcome(branch, p, suf, {59, x})
                counts[o] += 1
                if max(p) < 57:
                    outside[o] += 1
                pred = (not set(p) & six) or set(p) == {58, 62}
                viol += (o == 'yes') != pred
            res[f'{branch} {lab}'] = dict(offers=len(legal), counts=dict(counts), rule_violations=viol,
                                          both_outside=dict(outside))
    res['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(res, indent=1, sort_keys=True))


main()
