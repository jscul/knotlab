import sys
sys.path.insert(0, '..'); sys.path.insert(0, '.')
from gridclose import close, starts
dirs = {'H': (1, 0), 'D': (1, 1), 'V': (0, 1), 'R': (1, -1), 'P': (1, 1), 'Q': (-1, 1)}
meets = (('G1', 'V', 'D', 'R'), ('G2', 'R', 'H', 'V'), ('G3', 'H', 'R', 'P'), ('G4', 'V', 'P', 'Q'), ('G5', 'V', 'Q', 'P'))
for W in (64, 128, 256, 512):
    F = close(dirs, meets, [('H', 0, 0), ('D', 0, 0), ('V', 1, 0)], W)
    s = starts(F, dirs)
    tot = sum(len(v) for v in s.values())
    print(W, {T: len(v) for T, v in s.items()}, 'total', tot, 'total/W %.2f' % (tot / W))
    if W == 512:
        for a in (2, 4, 8, 16, 32, 64):
            js = sorted(j for (i, j) in s['Q'] if i == a)
            # eventual period: smallest p with js periodic mod p over the upper half
            hi = [j for j in js if j > W // 4]
            per = None
            for p in range(1, 400):
                S = set(js)
                if all(((j + p) in S) == True for j in hi if j + p < W) and hi: per = p; break
            print('Q starts on i =', a, ':', len(js), 'first', js[:10], 'eventual period', per)
