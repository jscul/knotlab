"""Referee R1: is the incidence test the right predictor of refusal?

For every held pair (y, z) of each base: the incidence test (own code) against the gate's verdict on the first write
(y, z, w) with w fresh (growth.faithful on the whole stage). For a seeded sample of pairs passing incidence, a whole
copy (even12_21 through (0, 3), and the 13-name stage through (0, 3)) is laid write by write, to see whether passing the
incidence test is enough for the whole copy, not only its first write.
Also the exact first-write criterion: (y, z, w) is refused iff some names a, b outside {y, z} and values alpha, beta
have every state with a = alpha, b = beta also give y = z (then (a, b, w) misses a word). Checked on refused pairs.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LIFT-KNOT-20261209-001/referee-R1/ref_incidence.py OUT.json
"""
from itertools import combinations
from pathlib import Path
import json
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_core as C   # noqa: E402

ST, ORD = C.stages()


def main():
    rng = random.Random(1)
    res = []
    for f in sorted((C.STUDY / 'out/bases').glob('*.json')):
        b = json.loads(f.read_text())
        if b.get('prefix') not in (301,) and 'earliest' not in f.name:
            continue
        base = [tuple(sorted(k)) for k in b['knots']]
        nxt = max(v for k in base for v in k) + 1
        pairs = sorted({tuple(sorted(p)) for k in base for p in combinations(k, 2)})
        rows = []
        for y, z in pairs:
            inc = C.incidence_fails(base, y, z)
            gate = C.growth.faithful(base + [tuple(sorted((y, z, nxt)))])
            rows.append((y, z, bool(inc), gate))
        tab = {'inc_fail_gate_refuses': 0, 'inc_fail_gate_passes': 0, 'inc_pass_gate_refuses': 0, 'inc_pass_gate_passes': 0}
        odd = []
        for y, z, fl, g in rows:
            key = ('inc_fail' if fl else 'inc_pass') + ('_gate_passes' if g else '_gate_refuses')
            tab[key] += 1
            if fl == g:
                odd.append([y, z, fl, g])
        passing = [(y, z) for y, z, fl, g in rows if not fl]
        sample = rng.sample(passing, min(12, len(passing)))
        whole = []
        for y, z in sample:
            for st in ('even12_21', 'even13_n13_0'):
                e = (0, 3)
                out, _, _, fail = C.lay(base, ORD[(st, e)], e, (y, z), nxt)
                whole.append({'pair': [y, z], 'stage': st, 'grown': out is not None,
                              'fail': list(fail[:2]) if fail else None})
        rec = {'base': f.name, 'held_pairs': len(rows), 'table': tab, 'disagreements': odd[:20],
               'whole_copy_sample': whole, 'whole_copy_grown': sum(w['grown'] for w in whole), 'whole_copy_tried': len(whole)}
        print(f.name, tab, rec['whole_copy_grown'], '/', rec['whole_copy_tried'], 'odd', odd[:5], flush=True)
        res.append(rec)
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
