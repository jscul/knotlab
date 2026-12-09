"""Referee R1: the newborn lemma, tested exactly at fresh births.

Lemma. A fresh birth writes the knot (p, q, n), n new. Every allowed old state extends (n = not p when p = q; n either
value when p != q), so the allowed states projected on old names do not change at all. Hence under any pin of old names:
(i) no forced exclusive-or among old names appears; (ii) n is in a forced exclusive-or only if the pin forces p = q, and then
n = not p, so n is tied to p and q (same class) and adds nothing else.
Test: for sampled fresh births m and pins (a, b, rel) of old names, the exact affine hull under the pin at m - 1 and at m
(refrel.hull, certified by SAT): projection of U_m on old names equals U_{m-1}; and n's column is p's column when p ^ q = 0 is
forced at m - 1, else n's column is independent of the old columns (n in no forced exclusive-or).
Also, for pins holding the newborn at its birth: (p, n, =) reads on old names as (p, q, !=); (p, n, !=) as no pin.
Usage: reflemma.py LAW SEEDS NBIRTHS OUT.json
"""
from pathlib import Path
import json
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refrel as RR  # noqa: E402

STUDY = RR.ROOT / 'research/RELATION-ROUTES-20261209-001'


def proj_rank(rows, mask):
    B = RR.XBasis()
    return sum(B.add(r & mask) for r in rows)


def span_equal(rows1, rows2):
    B = RR.XBasis()
    r1 = sum(B.add(r) for r in rows1)
    r2 = proj = 0
    B2 = RR.XBasis()
    r2 = sum(B2.add(r) for r in rows2)
    rboth = r1 + sum(B.add(r) for r in rows2)
    return r1 == r2 == rboth


def main():
    law, seeds, nb, outp = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], int(sys.argv[3]), sys.argv[4]
    out = []
    rng = random.Random(77)
    for sd in seeds:
        h, start, acc = RR.regrow(law, sd)
        theirs = json.loads((STUDY / f'out/rr_{law}_{sd}.json').read_text())[0]
        pins = sorted({tuple(x['relation'][:3]) for x in theirs['relations_end']})
        seen = {v for k in start for v in k}
        births = []
        for i, k in enumerate(acc, 1):
            nv = [v for v in k if v not in seen]
            if nv:
                n = nv[0]; seen.add(n)
                p, q = [v for v in k if v != n]
                births.append((i, n, p, q))
        targets = {}
        if len(sys.argv) > 5:
            for item in sys.argv[5].split(';'):
                bi, a_, b_, r_ = (int(x) for x in item.split(','))
                targets.setdefault(bi, []).append((a_, b_, r_))
        sample = [x for x in births if x[0] in targets] if targets else rng.sample(births, min(nb, len(births)))
        for i, n, p, q in sorted(sample):
            old_names = n          # names run 0..n-1 before the birth
            mask = (1 << old_names) - 1
            stA = RR.Stage(start + acc[:i - 1]); stB = RR.Stage(start + acc[:i])
            assert stA.n == n and stB.n == n + 1
            ok_pins = [pp for pp in pins if pp[0] < n and pp[1] < n]
            for pin in (targets[i] if targets else rng.sample(ok_pins, min(3, len(ok_pins)))):
                hA = RR.hull(stA, *pin, random.Random(1)); hB = RR.hull(stB, *pin, random.Random(2))
                if hA is None or hB is None:
                    out.append({'seed': sd, 'birth': i, 'pin': pin, 'allowed_before': hA is not None, 'allowed_after': hB is not None,
                                'ok': (hA is None) == (hB is None)})
                    continue
                baseA, UA, _ = hA; baseB, UB, _ = hB
                rowsA = list(UA.rows.values()); rowsB = list(UB.rows.values())
                same_old = span_equal(rowsA, [r & mask for r in rowsB])
                # p ^ q forced equal under the pin before the birth?
                pq_forced = all(((r >> p) & 1) == ((r >> q) & 1) for r in rowsA)
                pq_equal = pq_forced and (((baseA >> p) ^ (baseA >> q)) & 1) == 0
                # n's column: equal to p's column (tie) or independent of all old columns
                rb = proj_rank(rowsB, mask)
                full = proj_rank(rowsB, (1 << (n + 1)) - 1)
                n_free = full == rb + 1
                n_tied_p = all(((r >> n) & 1) == ((r >> p) & 1) for r in rowsB) and (((baseB >> n) ^ (baseB >> p)) & 1) == 1
                ok = same_old and ((pq_equal and n_tied_p and not n_free) or (not pq_equal and n_free))
                out.append({'seed': sd, 'birth': i, 'newborn': n, 'parents': [p, q], 'pin': pin, 'same_old_hull': same_old,
                            'pin_forces_p_eq_q': pq_equal, 'n_tied_to_p': n_tied_p, 'n_in_no_forced_xor': n_free, 'ok': ok})
            stA.close(); stB.close()
        print(sd, sum(r['ok'] for r in out if r['seed'] == sd), 'of', sum(1 for r in out if r['seed'] == sd),
              'p=q forced cases', sum(r.get('pin_forces_p_eq_q', False) for r in out if r['seed'] == sd), flush=True)
        Path(outp).write_text(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
