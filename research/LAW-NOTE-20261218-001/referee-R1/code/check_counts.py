import numpy as np, sys
sys.path.insert(0, '.')
from tensor_law import run
W0 = {0,1,3,5,7,8}
SEVEN = [((1,2),(3,4),(9,15)), ((1,2),(9,10),(3,15)), ((4,2),(10,11),(1,16)),
         ((1,2),(3,9),(4,15)), ((1,2),(3,9),(10,15)), ((3,6),(2,12),(18,4)), ((1,2),(3,9),(4,10))]
def issue(x): return 0 if x <= 8 else (x-9)//6+1
for pairs in SEVEN:
    s = run(W0, pairs, count=True)
    t = s.t.astype(np.int64); names = s.names
    Z = int(t.sum())
    # links between knots
    links = {}
    for k,(x,y) in enumerate(pairs,1):
        for z in (x,y):
            key = frozenset((issue(z), k)); links[key] = links.get(key,0)+1
    rep = {}
    for n in sorted(names): rep.setdefault(issue(n), n)
    C = {}
    for u in range(4):
        for v in range(u+1,4):
            a, b = names.index(rep[u]), names.index(rep[v])
            sgn = np.ones([2]*len(names), dtype=np.int64)
            idx = [slice(None)]*len(names)
            # (-1)^(x_a + x_b)
            ta = np.moveaxis(t, (a,b), (0,1))
            c = int(ta[0,0].sum() + ta[1,1].sum() - ta[0,1].sum() - ta[1,0].sum())
            C[(u,v)] = (c, links.get(frozenset((u,v)),0))
    # words once (allowed words counted once): agreements - disagreements over allowed words
    al = (t > 0)
    W1 = {}
    for u in range(4):
        for v in range(u+1,4):
            a, b = names.index(rep[u]), names.index(rep[v])
            ta = np.moveaxis(al, (a,b), (0,1)).astype(np.int64)
            W1[(u,v)] = int(ta[0,0].sum()+ta[1,1].sum()-ta[0,1].sum()-ta[1,0].sum())
    linked = sorted([c for c,l in C.values() if l], reverse=True); unl = sorted([c for c,l in C.values() if not l])
    print(pairs, 'Z', Z, 'linked', linked, 'unlinked', unl, 'doubled', [c for c,l in C.values() if l==2])
    print('   words-once', W1)
