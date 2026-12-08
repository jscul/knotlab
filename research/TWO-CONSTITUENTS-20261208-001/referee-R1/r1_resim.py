"""Referee R1, item 1: an independent re-simulation of the A461 draw with an exact whole-stage gate.

Does not import the authors' modules. Re-implements, from A461's statement and the archived draw's
behaviour (uniform held pair; present third uniform over all names with chance 9/10, else the next fresh
name; repeats spend the draw), the closed arm's refusal (an offer whose three names are all originals is
refused and spends the draw), and the whole-stage gate as an exact test: the stage with the offer must
allow, on every triple of names, all four agreement classes except the all-equal class on a held knot
(the archived gate's test, read from its C++ word scan; its verdict is exact).  Compares the accepted sequence with a stored tape.

Usage (repository root):
  prlimit --as=8589934592 -- .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/referee-R1/r1_resim.py \
      --arm closed --seed 1 --births 270 OUT.json
"""
from argparse import ArgumentParser
from bisect import bisect_left, insort
from pathlib import Path
import json
import random
import time

import numpy as np
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
V = 94
B_OLD = 0.9
SELBASE = 2_000   # selector variables sit above every name (names stay below 2,000 here)


class Stage:
    def __init__(self, base):
        self.knots, self.have, self.fans, self.pairs = [], set(), {}, []
        self.n = 0
        for t in base:
            self.add(t)

    def add(self, t):
        self.knots.append(t)
        self.have.add(t)
        a, b, c = t
        for p, z in (((a, b), c), ((a, c), b), ((b, c), a)):
            if p not in self.fans:
                self.fans[p] = set()
                insort(self.pairs, p)
            self.fans[p].add(z)
        self.n = max(self.n, c + 1)

    def undo(self, old_n):
        t = self.knots.pop()
        self.have.remove(t)
        a, b, c = t
        for p, z in (((a, b), c), ((a, c), b), ((b, c), a)):
            self.fans[p].remove(z)
            if not self.fans[p]:
                del self.fans[p]
                self.pairs.pop(bisect_left(self.pairs, p))
        self.n = old_n


def draw(stage, rng, closed):
    members = list(rng.choice(stage.pairs))
    if rng.random() < B_OLD:
        members.append(rng.randrange(stage.n))
    else:
        members.append(stage.n)
    t = tuple(sorted(members))
    if len(set(t)) < 3 or t in stage.have:
        return None, 'repeat'
    if closed and max(t) < V:
        return None, 'all_original'
    return t, 'offer'


class Gate:
    """Exact whole-stage gate: on every triple of names the stage allows all four agreement classes,
    except the all-equal class on a held knot.  A bank of models only saves SAT calls; every class
    the bank does not show is asked of the SAT solver, and one UNSAT answer rejects the offer."""

    def __init__(self, knots, n):
        self.s = Solver(name='cd15')
        for a, b, c in knots:
            self.s.add_clause([a + 1, b + 1, c + 1]); self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.sel = SELBASE
        self.bank = np.zeros((0, n), dtype=np.uint8)
        self.sat_calls = 0

    def model(self, assumptions, n):
        self.sat_calls += 1
        if not self.s.solve(assumptions=assumptions):
            return None
        m = self.s.get_model()
        return np.array([1 if m[i] > 0 else 0 for i in range(n)], dtype=np.uint8)

    def top_up(self, n, k):
        r = random.Random(k * 7919 + n)
        rows = []
        for _ in range(k):
            pins = [(v + 1) if r.random() < 0.5 else -(v + 1) for v in r.sample(range(n), 4)]
            m = self.model(pins, n)
            if m is not None:
                rows += [m, 1 - m]
        if rows:
            self.bank = np.concatenate([self.bank, np.array(rows, dtype=np.uint8)], axis=0)

    @staticmethod
    def packed(rows):
        pad = (-len(rows)) % 64
        if pad:
            rows = np.concatenate([rows, np.repeat(rows[:1], pad, axis=0)])   # padding repeats a real model
        return np.ascontiguousarray(np.packbits(rows.T, axis=1, bitorder='little')).view(np.uint64)

    @staticmethod
    def uncovered(rows, n, held):
        """(a, b, c, cls) for every triple a<b<c and agreement class the rows do not show.
        cls: 0 all equal, 1 a=b!=c, 2 a=c!=b, 3 a!=b=c."""
        P = Gate.packed(rows)
        out = []
        for a in range(n - 2):
            X = P[a][None, :] ^ P[a + 1:]
            nX = ~X
            m = X.shape[0]
            iu = np.triu_indices(m, 1)
            for cls, (u, v) in enumerate(((nX, nX), (nX, X), (X, nX), (X, X))):
                have = (u[:, None, :] & v[None, :, :]).any(-1)[iu]
                for idx in np.flatnonzero(~have):
                    b, c = a + 1 + int(iu[0][idx]), a + 1 + int(iu[1][idx])
                    if cls == 0 and (a, b, c) in held:
                        continue
                    out.append((a, b, c, cls))
        return out

    def faithful(self, held, t, n):
        self.sel += 1
        g = self.sel
        a, b, c = t
        self.s.add_clause([a + 1, b + 1, c + 1, -g]); self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
        bank = self.bank
        if bank.shape[1] < n:   # a fresh name c: extend each banked model on its birth pair (a, b)
            z = np.where(bank[:, a] == bank[:, b], 1 - bank[:, a],
                         np.random.default_rng(len(bank)).integers(0, 2, len(bank))).astype(np.uint8)
            bank = np.concatenate([bank, z[:, None]], axis=1)
        rows = bank[(bank[:, a] != bank[:, b]) | (bank[:, a] != bank[:, c])]
        missing = self.uncovered(rows, n, held) if len(rows) else None
        if missing is None:
            m = self.model([g], n)
            if m is None:
                self.s.add_clause([-g])
                return False
            rows = np.array([m, 1 - m], dtype=np.uint8)
            missing = self.uncovered(rows, n, held)
        verdict, extra = True, []
        M = np.array(missing, dtype=np.int64).reshape(-1, 4)
        while len(M):
            x, y, z, cls = (int(v) for v in M[0])
            lb, lc = cls >> 1, cls & 1
            m = self.model([g, -(x + 1), (y + 1) if lb else -(y + 1), (z + 1) if lc else -(z + 1)], n)
            if m is None:
                verdict = False
                break
            extra.append(m)
            shown = ((m[M[:, 0]] ^ m[M[:, 1]]) == (M[:, 3] >> 1)) & ((m[M[:, 0]] ^ m[M[:, 2]]) == (M[:, 3] & 1))
            assert shown[0]
            M = M[~shown]
        if verdict:
            self.s.add_clause([g])
            bank = np.concatenate([rows, np.array(extra, dtype=np.uint8)], axis=0) if extra else rows
            if len(bank) > 1024:
                bank = np.concatenate([np.array(extra, dtype=np.uint8), rows[np.random.default_rng(len(held)).choice(len(rows), max(0, 1024 - len(extra)), replace=False)]]) if len(extra) < 1024 else np.array(extra[-1024:], dtype=np.uint8)
            self.bank = bank
            if len(bank) < 128:
                self.top_up(n, 64)
        else:
            self.s.add_clause([-g])
        return verdict


def main():
    p = ArgumentParser()
    p.add_argument('--arm', choices=('open', 'closed'), required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--births', type=int, required=True)
    p.add_argument('out')
    a = p.parse_args()
    tape = json.loads((STUDY / f'tapes/{a.arm}_s{a.seed}.json').read_text())
    src = json.loads((STUDY.parents[1] / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/depth3.json').read_text())
    base = [tuple(sorted(k)) for k in src['lower']]
    assert base == [tuple(k) for k in tape['base']], 'tape base differs from the built lower'
    stage = Stage(base)
    assert stage.n == V
    gate = Gate(stage.knots, stage.n)
    # seed the bank
    gate.top_up(stage.n, 150)
    rng = random.Random(a.seed)
    counts = {'raw_offers': 0, 'repeat': 0, 'all_original': 0, 'rejected': 0, 'accepted': 0}
    accepted = []
    t0 = time.time()
    while len(accepted) < a.births:
        counts['raw_offers'] += 1
        t, why = draw(stage, rng, a.arm == 'closed')
        if t is None:
            counts[why] += 1
            continue
        old_n = stage.n
        stage.add(t)
        if gate.faithful(stage.have, t, stage.n):
            accepted.append((list(t), 'fresh' if t[-1] >= old_n else 'old'))
            counts['accepted'] += 1
        else:
            stage.undo(old_n)
            counts['rejected'] += 1
    stored = [[list(k), kind] for k, kind in tape['accepted'][:a.births]]
    mine = [[k, kind] for k, kind in accepted]
    first_diff = next((i + 1 for i, (x, y) in enumerate(zip(mine, stored)) if x != y), None)
    on_orig = sum(max(k) < V for k, _ in mine)
    out = {'arm': a.arm, 'seed': a.seed, 'births': a.births, 'counts': counts, 'sat_calls': gate.sat_calls,
           'identical_to_stored_prefix': mine == stored, 'first_difference_at_birth': first_diff,
           'accepted_wholly_on_originals': on_orig, 'seconds': round(time.time() - t0, 1)}
    Path(a.out).write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
