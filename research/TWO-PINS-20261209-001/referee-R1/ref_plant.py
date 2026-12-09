"""Referee R1, Part 1b: recompute plants of the built two-kind stage on stored stages at 300 births.

The four built stages are rebuilt with the referee's laying; an attachable order of each whole built stage through the
study's recorded entry pair is found by the referee's own search; the order is laid onto the study's recorded held pair of
the stored stage (entry names onto the pair, every other name fresh), each write judged by the archived gate on the whole
stage; the seven names are read by SAT (Glucose4) with their six-name parts.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/TWO-PINS-20261209-001/referee-R1/ref_plant.py OUT.json
"""
from itertools import combinations
from pathlib import Path
import gzip
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ref_lib as R      # noqa: E402
import ref_build as B    # noqa: E402

ROOT = B.ROOT
H = {'A_s0': 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s0_b3000.json.gz',
     'A_s2': 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s2_b3000.json.gz',
     'W_s1': 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s1_b1600.json.gz',
     'W_s3': 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s3_b1600.json.gz'}


def base(name):
    h = json.loads(gzip.decompress((ROOT / H[name]).read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted'][:300]]


def main():
    t0 = time.time()
    F, G = B.stages()
    study = json.loads((ROOT / 'research/TWO-PINS-20261209-001/out/plant.json').read_text())
    built = {}
    for r in study:
        key = (r['built'][0], r['built'][1], tuple(r['built'][2]), tuple(r['entry']))
        if key in built:
            continue
        fn, gn, onto, entry = key
        stage, why, m = B.lay(F[fn][1], R.find_order(G[gn][1], 0, 1, R.faithful_brute), onto)
        assert stage is not None, why
        q = [v for v in onto if v in (2, 3, 4)][0]
        S7 = [0, 1] + [v for v in (2, 3, 4) if v != q] + [m[2], m[3], m[4]]
        o = R.find_order(stage, entry[0], entry[1], R.faithful_brute)
        ok = R.attachable(o, entry[0], entry[1], R.faithful_brute) if o else None
        built[key] = (stage, S7, o)
        print('built', key, len(stage), 'order on entry', bool(o), ok, flush=True)
    rng = random.Random(3)
    picks = []
    for hn in H:
        rows = [r for r in study if r['history'] == hn]
        picks += rng.sample(rows, 3)
    out = []
    bases = {hn: base(hn) for hn in H}
    for r in picks:
        key = (r['built'][0], r['built'][1], tuple(r['built'][2]), tuple(r['entry']))
        stage0, S7, order = built[key]
        kn = bases[r['history']]
        p, q = r['onto']
        held = {frozenset(x) for k in kn for x in combinations(k, 2)}
        mm = {r['entry'][0]: p, r['entry'][1]: q}
        nxt = max(v for k in kn for v in k) + 1
        st = list(kn); bad = None
        for j, k in enumerate(order):
            for v in k:
                if v not in mm:
                    mm[v] = nxt; nxt += 1
            st.append(tuple(sorted(mm[v] for v in k)))
            if not B.growth.faithful(sorted(st)):
                bad = j; break
        rec = {'history': r['history'], 'built': r['built'], 'onto': [p, q], 'pair_held': frozenset((p, q)) in held,
               'incidence': R.incidence(kn, p, q), 'refused_at': bad, 'study_allowed': r.get('allowed')}
        if bad is None:
            T = [mm[v] for v in S7]
            rd = R.Reader(st)
            n, free, parts = rd.implied(T)
            rd.close()
            rec.update(seven=T, allowed=n, parts_free=free)
        out.append(rec)
        print(rec, flush=True)
    Path(sys.argv[1]).write_text(json.dumps({'plants': out, 'seconds': round(time.time() - t0, 1)}, indent=1) + '\n')
    print('done', round(time.time() - t0, 1))


if __name__ == '__main__':
    main()
