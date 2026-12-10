import numpy as np
from chainlib import Chain
from removal_endless import PairEngine
line = Chain(3, [], [(1,4,5),(2,3,5),(0,3,4)])
M = line.M.astype(np.int64)
for L in range(1, 11):
    v = np.ones(line.nb, dtype=np.int64)
    for _ in range(L-1): v = v @ M
    print('L', L, 'states', int(v.sum()), '3^L-1', 3**L - 1)
# forcing: block i+1 uniform v => block i uniform not v
B = line.blocks
for c, bc in enumerate(B):
    if len(set(bc)) == 1:
        preds = [B[a] for a in range(line.nb) if line.M[a, c]]
        print('block i+1 =', bc, 'possible block i:', preds)
# nesting on the stream: does chain + copy k imply copy k+1?
stream = Chain(4, [], [(0,2,5),(0,5,6),(1,5,7),(2,4,7),(3,6,7)])
eng = PairEngine(stream); F = eng.forward_inf([])
for k in range(3):
    ck = ((k,2),(k+1,0),(k+2,1)); ck1 = ((k+1,2),(k+2,0),(k+3,1))
    ex = lambda pos, ck=ck: [ck] if pos == ck[0][0] else []
    mono = any(eng.feasible(dict(zip(ck1,(v,v,v))), ex, -1, 9, F) for v in (0,1))
    print('stream: chain + copy', k, 'implies copy', k+1, ':', not mono)
