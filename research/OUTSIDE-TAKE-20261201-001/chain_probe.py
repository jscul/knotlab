"""chain_probe.py: the advisor's bare chain under the newest choice, laws (f_{t-1}, f_{t-3}, f_t), t = 3 .. L+2, read
once for each length L with a time limit.  OUTSIDE-TAKE-20261201-001 (a control)."""
import sys, time, json
sys.argv = sys.argv[:1]
import outside_take as OT
out = {}
for L in range(4, 21):
    st = tuple((t - 1, t - 3, t) for t in range(3, 3 + L))
    t0 = time.time(); r = OT.read(st, 0, secs=60); dt = round(time.time() - t0, 1)
    out[L] = {k: r.get(k) for k in ('not read', 'strict bound triples', 'carriers', 'carriers bound alone, a birth in N',
                                     'full carriers', 'two-layer screen')} | {'seconds': dt}
    print(L, out[L], flush=True)
json.dump(out, open('out/chain_probe.json', 'w'), indent=1, default=list)
