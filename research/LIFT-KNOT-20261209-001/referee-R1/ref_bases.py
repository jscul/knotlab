"""Referee R1: check the bases (out/bases/*.json) against the stored histories with my own search.

Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LIFT-KNOT-20261209-001/referee-R1/ref_bases.py OUT.json
"""
from itertools import product
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_core as C   # noqa: E402
from pysat.solvers import Solver   # noqa: E402

KWORDS = {(a, a, a, x) for a in (0, 1) for x in (0, 1)}


class Inc:
    def __init__(self):
        self.s = Solver(name='g4'); self.knots = []; self.nb = {}

    def add(self, k):
        a, b, c = k
        self.s.add_clause([a + 1, b + 1, c + 1]); self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.knots.append(k)
        for v in k:
            self.nb.setdefault(v, set()).update(u for u in k if u != v)

    def allowed(self, S):
        return {w for w in product((0, 1), repeat=len(S))
                if self.s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)])}

    def valid(self):
        out = []
        for K in self.knots:
            for r in sorted((self.nb[K[0]] & self.nb[K[1]] & self.nb[K[2]]) - set(K)):
                al = self.allowed(list(K) + [r])
                if set(product((0, 1), repeat=4)) - al == KWORDS:
                    out.append((list(K), r))
        return out


def main():
    res = {'bases': [], 'earliest': {}, 'valid_at_301': {}}
    for f in sorted((C.STUDY / 'out/bases').glob('*.json')):
        b = json.loads(f.read_text())
        kn = C.history(b['source'])
        base = [tuple(sorted(k)) for k in b['knots']]
        K = list(b['K']); r = b['r']
        al = C.allowed(base, K + [r])
        held = C.held_pairs(base)
        rec = {'file': f.name, 'prefix': b['prefix'], 'is_history_prefix': base == kn[:b['prefix']],
               'names': len({v for k in base for v in k}), 'K_is_knot': tuple(sorted(K)) in set(base),
               'pairs_held': [frozenset((u, r)) in held for u in K],
               'K_r_missing': sorted(''.join(map(str, w)) for w in set(product((0, 1), repeat=4)) - al),
               'incidence_fail': {f'{u},{r}': C.incidence_fails(base, u, r) for u in K},
               'incidence_fail_own': {f'{a},{c}': C.incidence_fails(base, a, c) for a, c in ((K[0], K[1]), (K[0], K[2]), (K[1], K[2]))},
               'faithful': C.growth.faithful(base)}
        res['bases'].append(rec)
        print(rec, flush=True)
    for tag in C.HIST:
        kn = C.history(tag)
        inc = Inc()
        first = None
        for i, k in enumerate(kn[:340]):
            inc.add(k)
            v = inc.valid()
            if v and first is None:
                first = {'prefix': i + 1, 'found': v}
            if i + 1 == 301:
                res['valid_at_301'][tag] = {'count': len(v), 'valid': v}
            if first is not None and i + 1 >= 301:
                break
        res['earliest'][tag] = first
        print(tag, first, res['valid_at_301'].get(tag, {}).get('count'), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
