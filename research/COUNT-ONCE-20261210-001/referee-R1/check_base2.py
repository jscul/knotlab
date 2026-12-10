"""Every base stage of R_01 (pairs of the other names knotted with 0 or 1, both used) is faithful: check each split."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import rgate
for n in (8, 10, 12, 18):
    m = (n - 2) // 2
    others = list(range(2, n))
    ok = []
    for k0 in range(1, m):
        K = [tuple(sorted((0 if i < k0 else 1, others[2 * i], others[2 * i + 1]))) for i in range(m)]
        ok.append(rgate.faithful(K, n))
    print(n, ok)
