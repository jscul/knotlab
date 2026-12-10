from wlib import *
for n in (5, 7, 8, 10):
    K = sorted({tuple(sorted((i, (i + 1) % n, (i + 2) % n))) for i in range(n)})
    f = faithful(K, n); tp = three_part(K, n)
    WK, N = W(K, n)
    wf = faithful(WK, N) if N <= 20 else None
    print(n, 'knots', len(K), 'faithful', f, 'three_part', tp, 'W faithful', wf, 'C(x) all', all(can_free(K, n, x) for x in range(n)))
