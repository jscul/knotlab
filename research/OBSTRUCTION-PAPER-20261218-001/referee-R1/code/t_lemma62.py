"""Lemma 6.2 on random systems that are not histories: under O (when the odd system is consistent) and under E (always),
flipping Z keeps the exact table iff the syndromes of Z sum to zero, syndromes from an explicit basis of the checks."""
import random
from itertools import combinations

from eng import System, count_rule, rank2

O, E = frozenset({1, 3, 5, 7}), frozenset({0, 2, 4, 6, 8})
rng = random.Random(62)


def checks_basis(K, cols):
    """Basis of {lam : lam . col = 0 for every col} over GF(2), by brute force on K <= 6 knots."""
    sols = [l for l in range(1, 1 << K) if all(bin(l & c).count('1') % 2 == 0 for c in cols)]
    basis = []
    for l in sols:
        if rank2(basis + [l]) > len(basis):
            basis.append(l)
    return basis


done = incons = tested = 0
while done < 400:
    K = rng.randint(1, 5)
    knots = [[] for _ in range(K)]
    nxt = 0
    for _ in range(rng.randint(0, 10)):
        hs = rng.sample(range(K), rng.randint(1, K))
        if all(len(knots[v]) < 8 for v in hs):
            for v in hs:
                knots[v].append(nxt)
            nxt += 1
    for v in range(K):
        while len(knots[v]) < 8:
            knots[v].append(nxt)
            nxt += 1
    names = list(range(nxt))
    spent = set(rng.sample(names, rng.randint(0, min(10, nxt))))
    rule = rng.choice([O, E])
    st = System(knots, [count_rule(8, rule)] * K, spent)
    if st.L > 18 or st.L < 1:
        continue
    hm = {n: sum(1 << v for v in range(K) if n in knots[v]) for n in names}
    cols = [hm[n] for n in st.spent]
    B = checks_basis(K, cols)
    s = {n: tuple(bin(l & hm[n]).count('1') % 2 for l in B) for n in st.avail}
    allowed_any = bool(st.allowed().any())
    if rule == O and not allowed_any:
        incons += 1
        done += 1
        continue
    av = st.avail
    for size in (1, 2, 3):
        for Z in rng.sample(list(combinations(av, size)), min(12, len(list(combinations(av, size))))):
            tot = tuple(sum(s[z][i] for z in Z) % 2 for i in range(len(B)))
            pred = not any(tot)
            assert st.flip_keeps(list(Z)) == pred, (rule, knots, spent, Z)
            tested += 1
    done += 1
print(f"Lemma 6.2 on 400 random systems (not histories; 1-5 knots, names held by up to five, any spent set; O or E): "
      f"{tested} flips agree with the syndrome rule; {incons} inconsistent odd systems skipped (table = every word).")
