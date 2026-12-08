"""Grow A461 upper tapes with the old-third chance as a knob (the spare-bits study).

Lowers: 47 and 139 are the stopped A454 lowers (grown by the law, stopped at a ready prefix; the running-closings
tapes used them); 94 is the built lower of two 47-name constituents (sharing original 4, separator 47).
Arms, all under the A461 draw (uniform held pair; a uniform present third with the given chance, A428's 9/10 by default, else the next fresh name):
  open    : unchanged.
  closed  : an offer whose three names are all originals is refused and spends the draw (A468).
  span    : (94 only) an offer holding an original of constituent A other than 4 (0 to 46) and an original of
            constituent B other than 4 (48 to 93) is refused and spends the draw.
The archived whole-stage gate decides every other offer. Run from the repository root:
  prlimit --as=4294967296 -- .venv/bin/python -B research/SPARE-BITS-20261208-001/gen_knob.py --lower 94 --arm open --chance 0.5 --seed 1 --births 300 OUT.json
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GROWTH = ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'
SRC94 = ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/depth3.json'
A = set(range(47)) - {4}
B = set(range(48, 94))


def lower_of(n):
    if n == 94:
        return [tuple(sorted(k)) for k in json.loads(SRC94.read_text())['lower']]
    sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
    from sim import lower
    return [tuple(k) for k in lower(n)]


def main():
    p = ArgumentParser()
    p.add_argument('--lower', type=int, choices=(47, 94, 139), required=True)
    p.add_argument('--arm', choices=('open', 'closed', 'span'), required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, required=True)
    p.add_argument('--chance', type=float, default=0.9, help='chance the third is a present name (A428: 0.9)')
    p.add_argument('out')
    a = p.parse_args()
    if a.arm == 'span' and a.lower != 94:
        raise SystemExit('span needs the two-constituent lower')
    V = a.lower
    lower = lower_of(V)
    assert {v for k in lower for v in k} == set(range(V))
    sys.path.insert(0, str(GROWTH))
    import growth
    original = growth.Held.draw
    refused = Counter()

    def refuse(t):
        if a.arm == 'closed':
            return max(t) < V
        if a.arm == 'span':
            return any(v in A for v in t) and any(v in B for v in t)
        return False

    if a.arm != 'open':
        def draw(self, weighting, b_old, rng):
            t = original(self, weighting, b_old, rng)
            if t is not None and refuse(t):
                refused['refused'] += 1
                return None
            return t
        growth.Held.draw = draw
    accepted = []
    state = {'n': V}

    def trace(batch, ok, reason):
        (t,) = batch
        if ok:
            kind = 'fresh' if max(t) >= state['n'] else 'old'
            accepted.append((t, kind))
            state['n'] = max(state['n'], max(t) + 1)
    t0 = time.time()
    born, result = growth.generate(lower, 'pair', 1, a.chance, a.seed, a.births, trace=trace)
    out = {'lower': V, 'base': lower, 'arm': a.arm, 'chance': a.chance, 'seed': a.seed, 'births': len(accepted), 'result': result,
           'refused_offers': refused['refused'], 'accepted': [[list(k), kind] for k, kind in accepted],
           'seconds': round(time.time() - t0, 1)}
    Path(a.out).write_text(json.dumps(out) + '\n')
    print(V, a.arm, a.seed, out['seconds'], result['final_names'], result['raw_offers'], refused['refused'])


if __name__ == '__main__':
    main()
