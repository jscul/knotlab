import sys
sys.path.insert(0, '..'); sys.path.insert(0, '.')
from balance_find import *
dirs = {'H': (1, 0), 'D': (1, 1), 'V': (0, 1), 'R': (1, -1), 'P': (1, 1), 'Q': (-1, 1)}
meets = (('G1', 'V', 'D', 'R'), ('G2', 'R', 'H', 'V'), ('G3', 'R', 'H', 'P'), ('G4', 'V', 'P', 'Q'), ('G5', 'V', 'Q', 'P'))
ms, dbl = find_balanced(dirs, meets)
print('balanced:', ms, dbl)
if ms:
    for W in (32, 64, 128):
        M = Medium(W, dirs=dirs, double=dbl, meets=ms)
        F = M.closure([('H', 0, 0), ('D', 0, 0), ('V', 1, 0)])
        s = starts(M, F, dirs)
        print(W, {T: len(v) for T, v in s.items()}, 'total', sum(len(v) for v in s.values()))
        if W == 64: print('P starts', s['P'][:30]); print('Q starts', s['Q'][:30])
