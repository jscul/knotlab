"""Second pass, P1 (ticket F, entry B543): an exhaustive literal check of the
three facts the merger-chance bound of the whole thresholds rests on, with
no use of the derivation through Lemma 3. Independent code.

A piece has k opening names 1..k. Its private tables G0, G1 are grown from
"inputs of even sum missing" and "inputs of odd sum missing" through the
same payments; its good words are G = G0 | G1. Every sequence of payments
among living names that leaves G nonempty is walked (literal twins of both
tables refined by birth group; identical tables with identical grouping of
names into pieces), and at every state where the k opening names form one
piece the following are checked literally:
  (a) G1 nonempty  =>  G0 nonempty;
  (b) G0 and G1 nonempty  =>  some name x with z, z+e_x both good;
  (c) x changeable and z, z+e_x+e_y both good for some z  =>  y changeable.
Usage: foundation_facts.py <out.json> k:q:depth ...
"""
import sys, json, hashlib, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *


def flip_any(G, N, mask):
    idx = np.arange(1 << N, dtype=np.int64)
    return bool(np.any(G & G[idx ^ mask]))


def check(G0, G1, N):
    G = G0 | G1
    res = {}
    res['a'] = (not G1.any()) or bool(G0.any())
    idx = np.arange(1 << N, dtype=np.int64)
    ch = [bool(np.any(G & G[idx ^ (1 << i)])) for i in range(N)]
    res['b'] = (not (G0.any() and G1.any())) or any(ch)
    ok = True
    for x in range(N):
        if not ch[x]:
            continue
        for y in range(N):
            if y == x or ch[y]:
                continue
            if np.any(G & G[idx ^ (1 << x) ^ (1 << y)]):
                ok = False
    res['c'] = ok
    res['changeable'] = sum(ch)
    return res


def run(k, q, depth):
    pc = popcount_table(k).astype(np.int64)
    s0 = State(list(range(1, k + 1)), pc % 2 == 0, [], k + 1)
    s1 = State(list(range(1, k + 1)), pc % 2 == 1, [], k + 1)
    comp0 = {n: n for n in range(1, k + 1)}
    stats = dict(states=0, connected=0, both_signs=0, fail_a=0, fail_b=0, fail_c=0)
    fails = []
    seen = set()

    def visit(a0, a1, comp, birth, r, seq):
        key = hashlib.sha1(a0.T.tobytes() + a1.T.tobytes()).hexdigest() + \
            str(sorted(sorted(a0.names.index(n) for n in a0.names if comp[n] == c) for c in set(comp[n] for n in a0.names)))
        if key in seen:
            return
        seen.add(key)
        stats['states'] += 1
        roots = {comp[n] for n in a0.names}
        inputs_root = {comp_root(comp, i, seq) for i in range(1, k + 1)}
        if len(inputs_root) == 1:
            stats['connected'] += 1
            res = check(a0.T, a1.T, a0.N)
            if a0.T.any() and a1.T.any():
                stats['both_signs'] += 1
            for f in 'abc':
                if not res[f]:
                    stats['fail_' + f] += 1
                    fails.append(dict(fact=f, seq=seq))
        if r == depth:
            return
        lp = sorted(set(legal_pairs(a0)) | set(legal_pairs(a1)))
        tw0 = twin_classes(a0)
        tw1 = twin_classes(a1)
        reps = {}
        for i, j in lp:
            ci = (tw0[i], tw1[i], birth.get(a0.names[i], 0))
            cj = (tw0[j], tw1[j], birth.get(a0.names[j], 0))
            reps.setdefault((min(ci, cj), max(ci, cj), ci == cj), (i, j))
        for i, j in reps.values():
            a, b = a0.names[i], a0.names[j]
            n0, n1 = pay(a0, a, b, q), pay(a1, a, b, q)
            if not (n0.T.any() or n1.T.any()):
                continue
            c2 = dict(comp)
            ra, rb = comp[a], comp[b]
            root = min(ra, rb)
            for nm in list(c2):
                if c2[nm] in (ra, rb):
                    c2[nm] = root
            issue = n0.history[-1][1]
            for nm in issue:
                c2[nm] = root
            b2 = dict(birth)
            for nm in issue:
                b2[nm] = r + 1
            visit(n0, n1, c2, b2, r + 1, seq + [[a, b]])

    def comp_root(comp, i, seq):
        # opening name i: its piece is the root of the last name descended from it
        return comp[i] if i in comp else None

    t = time.time()
    visit(s0, s1, comp0, {}, 0, [])
    stats['seconds'] = round(time.time() - t, 1)
    return dict(k=k, q=q, depth=depth, stats=stats, failures=fails[:20])


if __name__ == '__main__':
    res = []
    for spec in sys.argv[2:]:
        k, q, d = map(int, spec.split(':'))
        r = run(k, q, d)
        print(r, flush=True)
        res.append(r)
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
