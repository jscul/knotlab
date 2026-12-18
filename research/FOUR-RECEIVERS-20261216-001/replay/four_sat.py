"""Backward check of the final tables by the definition of the relation.

The allowed words on the living names are those that extend to all forgotten
names so that every rule (the seed and each payment's rule on its 2 + 6
names: every odd word and both constant words allowed) holds.  A word is
missing exactly when no extension exists.  This check builds that system of
rules for each history and asks a satisfiability solver about chosen words;
it does not use the forward tables except to choose sample words.

Checks:
 (a) for each history and each of the 16 sign lists on U,P,Q,R: words with
     all four issues mixed with those signs, at sampled missing exteriors,
     are missing exactly for the sign lists the forward computation lists;
     words with one receiver issue constant are allowed;
 (b) table identity on all 328 names: sampled words x (missing ones and
     one- and two-letter changes of them) get the same answer in history 1
     and, renamed by the reorder map, in history 2; and under naming by
     birth rank after exchanging P and Q.
Seeds of the random generator are fixed.
"""
import json
import random
import sys
import time
import z3
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_histories as fh  # noqa: E402
import four_law as L  # noqa: E402
from four_reorder import ORDER, fresh_of  # noqa: E402


def rule(vs):
    x = vs[0]
    for v in vs[1:]:
        x = z3.Xor(x, v)
    return z3.Or(x, z3.And([z3.Not(v) for v in vs]), z3.And(vs))


class Net:
    def __init__(self, pairs):
        self.v = {n: z3.Bool("n%d" % n) for n in range(1, 8 + 6 * len(pairs) + 1)}
        self.s = z3.Solver()
        self.s.add(rule([self.v[n] for n in range(1, 9)]))
        for k, (a, b) in enumerate(pairs, start=1):
            fr = fresh_of(k)
            self.s.add(rule([self.v[a], self.v[b]] + [self.v[n] for n in fr]))

    def missing(self, word):
        """word: dict living name -> 0/1.  True iff no extension exists."""
        assum = [self.v[n] if b else z3.Not(self.v[n]) for n, b in word.items()]
        r = self.s.check(assum)
        assert r in (z3.sat, z3.unsat)
        return r == z3.unsat


def random_word_in_class(rng, n, c):
    while True:
        w = [rng.randint(0, 1) for _ in range(n)]
        if L.word_class(w) == c:
            return w


def sample_missing(st, rng, skip_part=None):
    word = {}
    for i, p in enumerate(st.parts):
        if i == skip_part:
            continue
        import numpy as np
        cells = np.argwhere(p.T)
        cell = cells[rng.randrange(len(cells))]
        for k, g in enumerate(p.gids):
            mem = st.groups[g]
            c = p.cls[k][int(cell[k])]
            for nm, b in zip(mem, random_word_in_class(rng, len(mem), c)):
                word[nm] = b
    return word


def main():
    t0 = time.time()
    rng = random.Random(16122026)
    st1, rec1, _ = fh.build(1)
    st2, rec2, _ = fh.build(2)
    pairs1 = [tuple(r["pair"]) for r in rec1 if r["legal"]]
    pairs2 = [tuple(r["pair"]) for r in rec2 if r["legal"]]
    nets = {1: Net(pairs1), 2: Net(pairs2)}
    sts = {1: st1, 2: st2}
    out = {"a": {}, "b": {}}
    for h in (1, 2):
        st, net = sts[h], nets[h]
        ip = st.part_index_of_group(77)
        gids, rows = st.part_relation(ip)
        assert gids == [77, 78, 79, 80]
        listed = sorted(tuple(1 if c == L.MODD else 0 for c in r) for r in rows)
        found = []
        agree = True
        for sl in [(u, p, q, r) for u in (0, 1) for p in (0, 1) for q in (0, 1) for r in (0, 1)]:
            answers = []
            for rep in range(6):
                word = sample_missing(st, rng, skip_part=ip)
                for g, s in zip(gids, sl):
                    mem = st.groups[g]
                    for nm, b in zip(mem, random_word_in_class(rng, 6, L.MODD if s else L.MEVEN)):
                        word[nm] = b
                answers.append(net.missing(word))
            if len(set(answers)) != 1:
                agree = False
            if answers[0]:
                found.append(sl)
        # constant issue -> allowed
        const_ok = True
        for rep in range(8):
            word = sample_missing(st, rng, skip_part=ip)
            for g in gids:
                mem = st.groups[g]
                for nm, b in zip(mem, random_word_in_class(rng, 6, L.MEVEN)):
                    word[nm] = b
            g = gids[rep % 4]
            for nm in st.groups[g]:
                word[nm] = rep % 2
            if net.missing(word):
                const_ok = False
        out["a"]["history%d" % h] = dict(forward_sign_lists=listed, solver_sign_lists=found,
                                         equal=(listed == found), consistent_over_samples=agree,
                                         constant_issue_always_allowed=const_ok)
        print(h, out["a"]["history%d" % h], flush=True)
    # (b) table identity by the solver
    nmap = {n: n for n in range(1, 9)}
    for k, j in enumerate(ORDER, start=1):
        for a, b in zip(fresh_of(j), fresh_of(k)):
            nmap[a] = b
    swapn = {x: x for x in range(1, 489)}
    for a, b in zip(fresh_of(78), fresh_of(79)):
        swapn[a], swapn[b] = b, a
    living1 = st1.living()
    counts = dict(samples=0, lineage_agree=0, rank_PQ_agree=0, rank_plain_agree=0, missing_in_h1=0)
    for t in range(120):
        w = sample_missing(st1, rng)
        kind = t % 3
        if kind == 1:
            x = rng.choice(living1)
            w[x] ^= 1
        elif kind == 2:
            i = rng.randrange(len(st1.parts))
            nm = st1.part_names(i)
            if len(nm) >= 2:
                x, y = rng.sample(nm, 2)
                w[x] ^= 1
                w[y] ^= 1
        a1 = nets[1].missing(w)
        a2 = nets[2].missing({nmap[n]: b for n, b in w.items()})
        a3 = nets[2].missing({swapn[n]: b for n, b in w.items()})
        a4 = nets[2].missing(dict(w))
        counts["samples"] += 1
        counts["missing_in_h1"] += a1
        counts["lineage_agree"] += (a1 == a2)
        counts["rank_PQ_agree"] += (a1 == a3)
        counts["rank_plain_agree"] += (a1 == a4)
    out["b"] = counts
    out["seconds"] = time.time() - t0
    print(json.dumps(out["b"]), out["seconds"])
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_sat.json", "w"), indent=1)


if __name__ == "__main__":
    main()
