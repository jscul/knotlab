"""Random deep flip-menu tapes at caps 3 to 8 (Theorem 6.3, Corollary 6.4), with F decided by reducing each holder
mask modulo the span of the spent names' holder masks (flipping Z keeps the odd table iff the masks of Z sum into that
span; the odd system is consistent on these histories, checked at every state).  Uniform over F-legal name pairs."""
import random, sys
from collections import defaultdict
from t_flip import H, check_state
from eng import in_span

def reducer(vecs):
    basis = {}
    for v in vecs:
        while v:
            h = v.bit_length() - 1
            if h in basis: v ^= basis[h]
            else: basis[h] = v; break
    def red(v):
        while v:
            h = v.bit_length() - 1
            if h in basis: v ^= basis[h]
            else:
                # reduce lower bits too, for a canonical form
                w = v; out = 0
                while w:
                    h = w.bit_length() - 1
                    if h in basis: w ^= basis[h]
                    else: out |= 1 << h; w ^= 1 << h
                return out
        return 0
    return red

births, tapes = int(sys.argv[1]), int(sys.argv[2])
for cap in range(3, 9):
    rng = random.Random(100 + cap)
    largest = 0
    for t in range(tapes):
        h = H(cap)
        for b in range(births):
            assert h.consistent_odd()
            red = reducer([h.hmask(n) for n in h.spent()])
            key = {n: red(h.hmask(n)) for n in h.avail()}
            by = defaultdict(list)
            for n, k in key.items():
                if k: by[k].append(n)
            pairs = [(g[i], g[j]) for g in by.values() for i in range(len(g)) for j in range(i + 1, len(g))]
            for x, y in pairs:
                assert h.hold[x] == h.hold[y], ('F pair with different holders', cap, t, b, x, y)
            x, y = rng.choice(pairs)
            h.birth(x, y)
            if b % 25 == 24:
                check_state(h)
        largest = max(largest, h.blocks_ok()[1] or 0)
    print(f"cap {cap}: {tapes} random tapes of {births} births (uniform over F-legal name pairs): every F pair has equal "
          f"holders at every state; (i)-(iv) checked every 25 births; largest hank {largest} knots", flush=True)
