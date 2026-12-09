"""Part 1b: the built two-kind stage planted on grown stages of both laws.

Four built stages (two kinds in a row, from `build.py`'s choices) are each laid, in an attachable order of the whole built
stage, onto held pairs of stored-history stages at 300 births: law A seeds 0 and 2 and walk-law seeds 1 and 3. For each,
five held pairs passing the incidence test are drawn with seed 1. Every write goes through the archived gate on the whole
stage. Recorded: admitted write by write, and the seven names' allowed words and six-name parts on the planted stage.
Run from the repository root:
  .venv/bin/python -B research/TWO-PINS-20261209-001/plant.py OUT.json
"""
from itertools import combinations
from pathlib import Path
import gzip
import json
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import build as B   # noqa: E402

H = {'A_s0': 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s0_b3000.json.gz', 'A_s2': 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s2_b3000.json.gz',
     'W_s1': 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s1_b1600.json.gz', 'W_s3': 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s3_b1600.json.gz'}
CHOICES = [('eq_same_10#6', 'eq_same_10#6', (0, 4)), ('eq_same_10#6', 'eq_opp_11#162', (0, 4)),
           ('eq_opp_11#2262', 'eq_same_10#6', (0, 2)), ('neq_11#7131', 'eq_opp_11#162', (0, 4))]


def base(name):
    h = json.loads(gzip.decompress((ROOT / H[name]).read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']][:300]


def main():
    F, G = B.stages()
    out = []
    for fn, gn, onto in CHOICES:
        built, why, m = B.lay(F[fn][1], G[gn][1], onto)
        assert built is not None, why
        xy = [v for v in (2, 3, 4) if v != onto[1]]
        S7 = [0, 1] + xy + [m[2], m[3], m[4]]
        pairs = sorted({tuple(sorted(p)) for k in built for p in combinations(k, 2)})
        order, entry = None, None
        for y, z in pairs:
            o = B.capped(120, B.attach.orders, built, y, z, 1)
            if o and o != 'cut':
                order, entry = o[0], (y, z); break
        for hn in H:
            kn = base(hn)
            held = sorted({tuple(sorted(p)) for k in kn for p in combinations(k, 2)})
            ok_pairs = [p for p in held if B.attach.incidence_ok(kn, p[0], p[1])]
            for p, q in random.Random(1).sample(ok_pairs, 5):
                mm = {entry[0]: p, entry[1]: q}
                nxt = max(v for k in kn for v in k) + 1
                stage = list(kn); bad = None
                for j, k in enumerate(order):
                    for v in k:
                        if v not in mm:
                            mm[v] = nxt; nxt += 1
                    stage.append(tuple(sorted(mm[v] for v in k)))
                    if not B.growth.faithful(sorted(stage)):
                        bad = j; break
                rec = {'built': [fn, gn, list(onto)], 'entry': list(entry), 'history': hn, 'onto': [p, q], 'refused_at': bad}
                if bad is None:
                    T = [mm[v] for v in S7]
                    w = B.allowed(stage, T)
                    rec.update(allowed=len(w), pattern=B.pattern(w),
                               six_parts=[len(B.allowed(stage, [v for v in T if v != u])) for u in T])
                out.append(rec)
                print(rec['built'][:2], hn, rec['onto'], rec['refused_at'], rec.get('allowed'), rec.get('pattern'), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
