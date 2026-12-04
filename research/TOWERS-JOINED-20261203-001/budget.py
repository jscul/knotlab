"""budget.py: sampled outside knots with a budget that can contain the 19-birth holding.  TOWERS-JOINED-20261203-001.

TOWER-AMONG's samples kept at most 16 outside knots, too few for the 19 births that hold a P6^2's C top through its own
pairs (a point from Codex's reading of the records, relayed by the coordinator).  Here: beside P6^2, K = 40 outside
births sampled one at a time under W_one(b) or W_pair(b), b = 0.3, 0.6, each kept only through the gate
(`among.sample_neighbours`), seeds 20261204000 + s.  Read on each sampled stage, exactly: for every new distinction o and
every block reading of layers 1 and 2 (12 readings: nine of layer 1, the three tops), whether o equals the reading or its
opposite in every state (a held reading of either sign); and how many of the 19 recipe knots the stage holds.
Usage: budget.py SAMPLES OUT.jsonl [WEIGHTING:B]"""
import sys, json, random, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TOWER-AMONG-20261203-001'))
sys.path.insert(0, str(ROOT / 'research/HELD-READING-20261203-001/referee-R1'))
import among as am
import proof_check as pc

K = 40


def main(n, outname):
    laws, nd = am.stage(2)
    base, batches, output = pc.build('P6', 'old rows')
    recipe = {tuple(sorted(x - 1 for x in k)) for b in batches for k in b}       # o is distinction 27
    with open(HERE / outname, 'w') as f:
        cells = (('one', 0.3), ('one', 0.6), ('pair', 0.3), ('pair', 0.6))
        if len(sys.argv) > 3:
            cells = [c for c in cells if '%s:%s' % c == sys.argv[3]]
        for w, b in cells:
            for s in range(n):
                t0 = time.time()
                seed = 20261204000 + s
                rng = random.Random(seed)
                nbs, info = am.sample_neighbours(list(laws), K, b, w, rng, nxt=nd, max_tries=60 * K)
                S = list(laws) + nbs
                R = am.Readings(nd, S); idx = list(range(len(S)))
                reads = R.layers[1] + R.layers[2]
                new = sorted({x for t in nbs for x in t if x >= nd})
                held = []
                for o in new:
                    for j, r in enumerate(reads):
                        eq = not (R.sat(idx, [r, -(o + 1)]) or R.sat(idx, [-r, o + 1]))
                        op = not (R.sat(idx, [r, o + 1]) or R.sat(idx, [-r, -(o + 1)]))
                        if eq or op:
                            held.append([o, j, 'equal' if eq else 'opposite'])
                # recipe knots present, up to renaming the output as any new distinction
                best = 0
                for o in new:
                    ren = {tuple(sorted(o if x == 27 else x for x in k)) for k in recipe}
                    best = max(best, len(ren & set(nbs)))
                d = {'weighting': w, 'b': b, 'seed': seed, 'kept': len(nbs), 'refused': info['proposals refused by the gate'],
                     'held readings (distinction, reading 0-8 layer 1 / 9-11 tops, sign)': held,
                     'most recipe knots held for one output': best, 'seconds': round(time.time() - t0, 2)}
                f.write(json.dumps(d) + '\n'); f.flush()


if __name__ == '__main__':
    main(int(sys.argv[1]), sys.argv[2])
