"""lost.py: which tower laws a held whole crossing makes spare, and why.  HOLD-STRICT-20261203-001.

The stage is the referee's (HELD-READING's referee R1, `referee-R1/crossing_check.py`, `disjoint_parts`): P6^3 with the
layer-2 crossing (0, 3, 6) held whole (three outputs, each held by a private part reading only its own group's nine
distinctions, anchor knots (A[p], B[p], o_C) the gate requires, and the knot on the three outputs).  Read here with this
study's own gate and readings (`among.py`): the gate; each tower law needed at the top or not, grouped by the crossing
of layer 2 it lies beneath (its first letter) and by its second letter; whether the crossing knot binds the crossing
readings with every tower law removed; and the same with the anchors removed, and with the knot removed.
Usage: lost.py OUT.json [all]   ('all' reads the 508-birth version)"""
import sys, json, itertools
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TOWER-AMONG-20261203-001'))
sys.path.insert(0, str(ROOT / 'research/HELD-READING-20261203-001/referee-R1'))
import among as am
from crossing_check import disjoint_parts

H = 3


def read(all_inputs):
    base, outside, outputs, private = disjoint_parts(H, all_inputs)
    laws, n = am.stage(H)
    assert sorted(map(tuple, base)) == sorted(laws)
    base = [tuple(t) for t in base]; outside = [tuple(sorted(t)) for t in outside]
    S = base + outside
    out = {'outside knots': len(outside), 'gate': am.faithful(S)}
    R = am.Readings(n, S); idx = list(range(len(S))); ti = list(range(len(base)))
    need = set(R.needed(idx, ti))
    out['tower laws needed at the top'] = len(need)
    by = Counter(); by2 = Counter()
    for i in ti:
        if i not in need:
            by[i // 36] += 1; by2[(i // 36, (i // 6) % 6)] += 1
    out['spare laws by the crossing of layer 2 they lie beneath (first letter)'] = dict(sorted(by.items()))
    out['spare laws by first and second letter'] = {str(k): v for k, v in sorted(by2.items())}
    L2 = R.layers[2]
    cross = [L2[0], L2[3], L2[6]]                     # the crossing (0, 3, 6) of layer 2
    knot = tuple(sorted(outputs))
    ki = S.index(knot)
    anchors = [i for i in range(len(base), len(S)) if outputs[2] in S[i] and any(x < n for x in S[i]) and S[i] != knot
               and sum(x < n for x in S[i]) == 2]
    outs_only = [i for i in range(len(base), len(S))]
    out['crossing bound, everything'] = R.bound(idx, cross)
    out['crossing bound, every tower law removed'] = R.bound(outs_only, cross)
    out['crossing bound, tower only'] = R.bound(ti, cross)
    out['crossing bound, every tower law and the knot removed'] = R.bound([i for i in outs_only if i != ki], cross)
    out['anchor knots (A[p], B[p], o_C)'] = len(anchors)
    # which crossings of layer 2 does each spare group belong to: the other crossings sharing a block with (0, 3, 6)
    return out


if __name__ == '__main__':
    res = {'184 births': read(False)}
    if len(sys.argv) > 2 and sys.argv[2] == 'all':
        res['508 births'] = read(True)
    json.dump(res, open(HERE / sys.argv[1], 'w'), indent=1)
    print(json.dumps(res, indent=1))
