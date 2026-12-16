"""Claims 2 and 3, finite part: exact D_n = P_from(prefix of length <= n refused by rival).
usage: claim23.py q m bFrom bRival nmax [nofold]"""
import sys
import time
import joint

q, m, bH, bJ, nmax = map(int, sys.argv[1:6])
if len(sys.argv) > 6 and sys.argv[6] == 'nofold':
    joint.FOLD = False
fac, K = joint.start_symmetric(m, bH, bJ, q)
R = joint.Rec(q)
t0 = time.time()
for n in range(1, nmax + 1):
    d = R.D(fac, K, n)
    print(f'q={q} m={m} from={"even" if bH == 0 else "odd"} n={n} D={d} ~{float(d):.6f} '
          f'1-D={float(1 - d):.6f} states={len(R.memo)} t={time.time() - t0:.1f}s', flush=True)
print('stats', joint.STATS)
