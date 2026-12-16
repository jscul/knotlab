"""Decay of P_H(prefix of length n possible under J) by verdict, from the saved arrays."""
import numpy as np, sys
for q, ns in ((4, (2, 3, 4, 5, 6)), (6, (2, 3, 4, 5))):
    d = np.load(f'out/claim4_q{q}_dir.npy')
    Ds = {n: np.load(f'out/claim4_q{q}_n{n}_D.npy') for n in ns}
    last = Ds[ns[-1]]
    mid = (~d) & (last > 1e-15)
    print(f'q={q}: negative-verdict pairs still undecided at depth {ns[-1]}: {mid.sum()} of {(~d).sum()}')
    for n in ns:
        D = Ds[n]
        print(f'   n={n}: negative pairs mean {D[~d].mean():.4f}, median of undecided {np.median(D[mid]):.4f}, max {D[~d].max():.4f};'
              f' positive pairs mean {D[d].mean():.4f}, min {D[d].min():.4f}')
    if len(ns) >= 2:
        a, b = Ds[ns[-2]][mid], Ds[ns[-1]][mid]
        r = b / a
        print(f'   ratio D_{ns[-1]}/D_{ns[-2]} on undecided negative pairs: median {np.median(r):.3f}, max {r.max():.4f}')
        pa, pb = Ds[ns[-2]][d], Ds[ns[-1]][d]
        print(f'   ratio on positive pairs: median {np.median(pb/pa):.3f}, min {np.min(pb/pa):.4f}')
