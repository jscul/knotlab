"""Referee R2, point 3: my own W1 and W2 swap chains from a law-A 150-name stage, read with my own kind reader.

W1: remove a uniform knot, add a uniform triple of the 150 names; keep when the triple is new, every name keeps a knot,
    the stage stays pair-joined and passes the archived gate (growth.ModelBank.check). Symmetric proposal.
W2: two uniform distinct knots exchange one uniform name each; keep when both new triples are new and distinct, the
    stage stays pair-joined and passes the gate. Every name's knot count is kept by construction (checked).
Read at the given numbers of kept swaps: kinds (r2lib.kinds_exact), redundant knots, largest self-implying set,
knots on names 0 to 9, on the ten names with most knots, names in one knot; and the gate re-run from scratch on the
read stage.
Run from the repository root:  .venv/bin/python -B .../referee-R2/p3_chains.py OUT.json NAME W1|W2 READ1,READ2 SEED
"""
from collections import Counter
from pathlib import Path
import json
import random
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2lib as R  # noqa: E402
growth = R.growth

N = 150


def summary(K):
    deg = Counter(v for k in K for v in k)
    d = sorted(deg.values(), reverse=True)
    red = R.redundant(K)
    core = list(K)
    while core:
        r2 = set(R.redundant(core))
        if len(r2) == len(core):
            break
        core = [k for k in core if k in r2]
    return {'knots': len(K), 'names': len(deg), 'first10_knots': sum(deg[v] for v in range(10)),
            'top10_knots': sum(d[:10]), 'max_knots': d[0], 'names_in_one_knot': sum(1 for x in d if x == 1),
            'redundant': len(red), 'self_implying_core': len(core), 'pair_joined': R.pair_joined(K),
            'held_pairs': len({p for k in K for p in R.pairs3(k)})}


class Chain:
    def __init__(self, K, seed):
        self.K = [tuple(sorted(k)) for k in K]
        self.have = set(self.K)
        self.deg = Counter(v for k in self.K for v in k)
        self.pc = Counter(p for k in self.K for p in R.pairs3(k))
        self.rng = random.Random(seed)
        self.bank = growth.ModelBank(seed)
        ok, st = self.bank.check(self.K, N, Counter())
        assert ok
        self.bank.states, self.bank.prefix = st, len(self.K)
        self.tally = Counter()

    def gate(self, Kp, fixed):
        self.bank.prefix = fixed
        ok, st = self.bank.check(Kp, N, Counter())
        if ok:
            self.bank.states, self.bank.prefix = st, len(Kp)
        else:
            self.bank.prefix = len(self.K)
        return ok

    def accept(self, Kp, out, inn):
        self.K = Kp
        for k in out:
            self.have.discard(k)
            for p in R.pairs3(k):
                self.pc[p] -= 1
            for v in k:
                self.deg[v] -= 1
        for k in inn:
            self.have.add(k)
            for p in R.pairs3(k):
                self.pc[p] += 1
            for v in k:
                self.deg[v] += 1
        self.tally['kept'] += 1

    def step_w1(self):
        rng = self.rng
        i = rng.randrange(len(self.K))
        k = self.K[i]
        t = tuple(sorted(rng.sample(range(N), 3)))
        if t in self.have:
            self.tally['repeat'] += 1
            return
        if any(self.deg[v] == 1 and v not in t for v in k):
            self.tally['bare'] += 1
            return
        kp = set(R.pairs3(k))
        if not any(self.pc[p] - (p in kp) > 0 for p in R.pairs3(t)):
            self.tally['unheld'] += 1
            return
        Kp = self.K[:i] + self.K[i + 1:] + [t]
        if not R.pair_joined(Kp):
            self.tally['split'] += 1
            return
        if not self.gate(Kp, len(Kp) - 1):
            self.tally['gate'] += 1
            return
        self.accept(Kp, [k], [t])

    def step_w2(self):
        rng = self.rng
        i, j = rng.sample(range(len(self.K)), 2)
        ki, kj = self.K[i], self.K[j]
        x, y = ki[rng.randrange(3)], kj[rng.randrange(3)]
        if x == y or y in ki or x in kj:
            self.tally['clash'] += 1
            return
        ni = tuple(sorted(y if v == x else v for v in ki))
        nj = tuple(sorted(x if v == y else v for v in kj))
        if ni in self.have or nj in self.have or ni == nj:
            self.tally['repeat'] += 1
            return
        Kp = [k for a, k in enumerate(self.K) if a not in (i, j)] + [ni, nj]
        if not R.pair_joined(Kp):
            self.tally['split'] += 1
            return
        if not self.gate(Kp, len(Kp) - 2):
            self.tally['gate'] += 1
            return
        self.accept(Kp, [ki, kj], [ni, nj])


def main():
    outp, name, w, reads, seed = sys.argv[1], sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(',')], \
        int(sys.argv[5])
    K0 = R.prefix_names(R.load(name), N)
    deg0 = Counter(v for k in K0 for v in k)
    ch = Chain(K0, seed)
    step = ch.step_w1 if w == 'W1' else ch.step_w2
    out = {'name': name, 'weighting': w, 'seed': seed, 'W0': summary(K0), 'reads': {}}
    k0, n0 = R.kinds_exact(K0, seed=1)
    out['W0']['kinds'] = len(k0)
    t0 = time.time()
    steps = 0
    for target in reads:
        while ch.tally['kept'] < target:
            step()
            steps += 1
        K = list(ch.K)
        s = summary(K)
        ks, ng = R.kinds_exact(K, seed=2)
        regate = growth.ModelBank(99).check(K, N, Counter())[0]
        degs_same = Counter(v for k in K for v in k) == deg0
        s.update({'kinds': len(ks), 'kind_sets': [list(x) for x in ks], 'graded': ng, 'gate_from_scratch': regate,
                  'degrees_equal_W0': degs_same, 'steps': steps, 'seconds': round(time.time() - t0, 1),
                  'start_knots_left': len(set(K) & set(map(tuple, K0)))})
        out['reads'][str(target)] = s
        out['tally'] = dict(ch.tally)
        Path(outp).write_text(json.dumps(out) + '\n')
        print(w, target, s['kinds'], s['first10_knots'], s['top10_knots'], s['redundant'], regate, degs_same,
              s['seconds'], flush=True)


if __name__ == '__main__':
    main()
