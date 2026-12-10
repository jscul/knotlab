from removal_endless import PairEngine
from chainlib import Chain
stream = Chain(4, [], [(0,2,5),(0,5,6),(1,5,7),(2,4,7),(3,6,7)])
eng = PairEngine(stream); F = eng.forward_inf([])
seed = ((0,0),(0,2),(0,3))
ex = lambda pos: [seed] if pos == 0 else []
for u in [((k,2),(k+1,0),(k+2,1)) for k in range(4)] + [((1,0),(1,2),(1,3)), ((0,2),(1,0),(2,2)), ((2,1),(3,0),(4,1))]:
    mono = any(eng.feasible(dict(zip(u,(v,v,v))), ex, -1, 8, F) for v in (0,1))
    print(u, 'implied by chain+seed' if not mono else 'not implied')
