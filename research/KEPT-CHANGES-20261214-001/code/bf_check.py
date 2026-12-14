import random, sys
from engine import run_random, links_from, World
from law3 import meets
seed=int(sys.argv[1]); n=int(sys.argv[2])
tape=run_random(n, random.Random(seed))
losses=[i for i,t in enumerate(tape) if t['lost']]
bad=0; checked=0; links=0
for hi in losses:
    fast=links_from(tape, hi)
    Uh=set(tape[hi]['U'])
    w=World(); blocked=False
    for gi,g in enumerate(tape):
        if gi==hi: continue
        if gi>hi and (g['x'] in Uh or g['y'] in Uh): break
        if gi>hi and g['lost']:
            pairs=[(a,b) for i,A in enumerate(g['groups']) for B in g['groups'][i+1:] for a in A for b in B if a not in Uh and b not in Uh]
            def ok(a,b):
                pa,pb=w.where[a],w.where[b]
                return pa==pb and meets(w.parts[pa],a,b)
            before={p for p in pairs if ok(*p)}
            assert len(before)==len(pairs), 'omission lost a meeting before g'
            w.pay(g['x'],g['y'],g['U'])
            after=sum(1 for p in pairs if ok(*p))
            checked+=1
            if after!=fast.get(gi,0): bad+=1; print('mismatch',hi,gi,after,fast.get(gi,0))
            if after: links+=1
        else:
            w.pay(g['x'],g['y'],g['U'])
print('seed',seed,'loss pairs checked',checked,'links',links,'mismatches',bad)
