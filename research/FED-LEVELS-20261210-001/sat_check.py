"""A medium's sign and SAT against the closure on a window (MEET-STREAMS medium.py). The sign is sigma = j + gamma:
gamma two-colours each meeting's inputs, IN2 is the input whose gamma equals the output's, and the kinds advancing an
even count of j pass through a middle block. Usage: sat_check.py NAME W (NAME from media.py's VARIANTS)."""
import json, sys, time
sys.path.insert(0, '../MEET-STREAMS-20261210-001')
from medium import Medium, forbidden
import courseclose as cc
from media import VARIANTS

def signed(dirs, meets):
    adj = {}
    for a, b, c in meets: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    g = {}
    for s in sorted(adj):
        if s in g: continue
        g[s] = 0; st = [s]
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in g: g[v] = 1 - g[u]; st.append(v)
                elif g[v] == g[u]: raise ValueError('inputs not two-colourable')
    out = []
    for n, (a, b, c) in enumerate(meets):
        gc = g.setdefault(c, g[b])
        in2, in1 = (a, b) if g[a] == gc else (b, a)
        out.append((f'G{n + 1}', in1, in2, c))
    double = tuple(T for T, d in dirs.items() if d[1] % 2 == 0)
    return tuple(out), double

if __name__ == '__main__':
    name, W = sys.argv[1], int(sys.argv[2]); t = time.time()
    dirs, meets, seeds = VARIANTS[name]
    smeets, double = signed(dirs, meets)
    M = Medium(W, dirs=dirs, double=double, meets=smeets)
    keys = [k for k in M.blocks if isinstance(k[0], str) and len(k) == 3 and k[0] in dirs]
    S = forbidden(M, seeds, keys)
    fs = cc.close(dirs, meets, seeds, 0, W); C = set()
    for T, d in dirs.items():
        for c, (i, j) in fs[T].items():
            while 0 <= i < W and 0 <= j < W: C.add((T, i, j)); i += d[0]; j += d[1]
    print(json.dumps(dict(name=name, W=W, balanced=M.balanced(), double=double, sat_equals_closure_window=S == C,
                          forbidden=len(S), closure=len(C), only_sat=len(S - C), only_closure=len(C - S), secs=round(time.time() - t, 1))))
