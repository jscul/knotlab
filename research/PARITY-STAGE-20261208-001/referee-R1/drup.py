"""Referee R1: a small forward DRUP checker, so that the UNSAT answers of my encoding carry a checked certificate.

Glucose (pysat 'g4', with_proof=True) writes a DRUP proof: added lemmas, each implied by reverse unit propagation (RUP),
and deletions. Deletions are ignored: keeping every clause can only make each RUP check easier to pass and every kept
clause is implied by the formula, so a proof accepted this way still shows the formula UNSAT. The proof is accepted
when the empty clause is derived by RUP (or top-level propagation of the formula and lemmas conflicts).
Usage from the repository root:
  .venv/bin/python -B research/PARITY-STAGE-20261208-001/referee-R1/drup.py N CLASS[,CLASS] [lex]
Appends one JSON line per class to referee-R1/out/drup.jsonl.
"""
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


class Checker:
    def __init__(self, nvars):
        self.val = [0] * (2 * nvars + 2)       # val[lit index]: 1 true, -1 false, 0 unassigned
        self.watch = {}
        self.clauses = []
        self.trail = []
        self.conflict = False                  # top-level conflict reached

    @staticmethod
    def ix(l):
        return 2 * l if l > 0 else -2 * l + 1

    def value(self, l):
        return self.val[self.ix(l)]

    def assign(self, l):
        self.val[self.ix(l)] = 1
        self.val[self.ix(-l)] = -1
        self.trail.append(l)

    def propagate(self, start):
        """Propagate from trail[start:]; return False on conflict."""
        i = start
        while i < len(self.trail):
            l = self.trail[i]; i += 1
            ws = self.watch.get(-l)
            if not ws:
                continue
            keep = []
            j = 0
            conflict = False
            while j < len(ws):
                ci = ws[j]; j += 1
                c = self.clauses[ci]
                if c[0] == -l:
                    c[0], c[1] = c[1], c[0]
                # c[1] == -l is false now
                if self.value(c[0]) == 1:
                    keep.append(ci); continue
                moved = False
                for k in range(2, len(c)):
                    if self.value(c[k]) != -1:
                        c[1], c[k] = c[k], c[1]
                        self.watch.setdefault(c[1], []).append(ci)
                        moved = True
                        break
                if moved:
                    continue
                keep.append(ci)
                v0 = self.value(c[0])
                if v0 == -1:
                    conflict = True
                    keep.extend(ws[j:])
                    break
                if v0 == 0:
                    self.assign(c[0])
            self.watch[-l] = keep
            if conflict:
                return False
        return True

    def add(self, c):
        """Add a clause (already checked or original) to the database at top level."""
        c = list(dict.fromkeys(c))
        if any(-l in c for l in c):
            return
        if self.conflict:
            return
        if len(c) == 0:
            self.conflict = True; return
        if len(c) == 1:
            v = self.value(c[0])
            if v == -1:
                self.conflict = True
            elif v == 0:
                s = len(self.trail)
                self.assign(c[0])
                if not self.propagate(s):
                    self.conflict = True
            return
        # order: put non-false literals first so the watches are sound at top level
        c.sort(key=lambda l: -self.value(l) if self.value(l) != 1 else -2)
        ci = len(self.clauses)
        self.clauses.append(c)
        self.watch.setdefault(c[0], []).append(ci)
        self.watch.setdefault(c[1], []).append(ci)
        if self.value(c[0]) == -1:
            self.conflict = True
        elif self.value(c[1]) == -1 and self.value(c[0]) == 0:
            s = len(self.trail)
            self.assign(c[0])
            if not self.propagate(s):
                self.conflict = True

    def rup(self, c):
        """Is clause c implied by reverse unit propagation at top level?"""
        if self.conflict:
            return True
        if any(self.value(l) == 1 for l in c):
            return True
        s = len(self.trail)
        ok = False
        for l in c:
            if self.value(l) == 0:
                self.assign(-l)
        ok = not self.propagate(s)
        for l in self.trail[s:]:
            self.val[self.ix(l)] = 0
            self.val[self.ix(-l)] = 0
        del self.trail[s:]
        return ok


def check(cnf, nvars, proof):
    ch = Checker(nvars)
    for c in cnf:
        ch.add(c)
    lemmas = 0
    for line in proof:
        line = line.strip()
        if not line or line.startswith('d'):
            continue
        lits = [int(x) for x in line.split()]
        assert lits[-1] == 0
        c = lits[:-1]
        if not ch.rup(c):
            return False, lemmas, 'lemma %d not RUP' % lemmas
        lemmas += 1
        ch.add(c)
        if ch.conflict:
            return True, lemmas, 'top-level conflict'
    return ch.conflict, lemmas, 'end of proof'


if __name__ == '__main__':
    import ref
    from pysat.solvers import Solver
    n = int(sys.argv[1]); classes = sys.argv[2].split(','); lex = 'lex' in sys.argv[3:]
    for cls in classes:
        e = ref.Enc(n, ref.CLASSES[cls], lex=lex)
        t0 = time.time()
        with Solver(name='g4', bootstrap_with=e.clauses, with_proof=True) as s:
            sat = s.solve()
            proof = s.get_proof() if not sat else []
        t1 = time.time()
        ok, lemmas, why = check(e.clauses, e.top, proof) if not sat else (False, 0, 'sat')
        rec = {'n': n, 'class': cls, 'lex': lex, 'solver': 'glucose4', 'sat': sat, 'proof_lines': len(proof),
               'lemmas_checked': lemmas, 'proof_accepted': ok, 'why': why,
               'solve_seconds': round(t1 - t0, 2), 'check_seconds': round(time.time() - t1, 2)}
        print(json.dumps(rec), flush=True)
        with open(HERE / 'out' / 'drup.jsonl', 'a') as f:
            f.write(json.dumps(rec) + '\n')
