"""Every-distance check on the two-way endless chain of a template (blocks of b names; knots inside a block and between
consecutive blocks; every block state extends both ways, checked first).

Windows of W consecutive blocks are the transfer states. R_0 = windows at blocks 0..W-1 in which the seed t (a triple
inside blocks 0..W-1) is not one-colour; R_{k+1} = the windows one block on reachable from R_k. Since every state of a
finite chain extends both ways, R_k is exactly the set of restrictions to blocks k..k+W-1 of endless-chain states with t
not one-colour. The sequence R_k is eventually periodic; it is followed until a set repeats.

For a pattern u given inside the first window (a triple of names in blocks 0..W-1) and its shift u_k by k blocks:
  u_k is implied once t is added  iff  no window of R_k has u_k one-colour, for the shifted u.
  t's addition loses no mixed word at distance k  iff  for every triple inside the window and every mixed word, some
  window of R_k shows it (and the medium alone, the full window set, shows all eight words on non-knots).
Output: for each k up to the repeat, which shifted triples of the window are implied, and whether the addition is
order-only at that distance; then the period, so the pattern holds at every distance."""
import json, sys
from itertools import product, combinations

def run(tm, t, W=3):
    b = tm['b']; inner = [tuple(x) for x in tm['in']]; cross = [tuple(x) for x in tm['x']]
    def okk(a, knots): return all(not (a[x] == a[y] == a[z]) for x, y, z in knots)
    blocks = [a for a in product((0, 1), repeat=b) if okk(a, inner)]
    def win_ok(ws):
        for i in range(len(ws) - 1):
            if not okk(ws[i] + ws[i + 1], cross): return False
        return True
    wins = [ws for ws in product(blocks, repeat=W) if win_ok(ws)]
    flat = lambda ws: sum(ws, ())
    succ = {}
    for ws in wins:
        succ[ws] = [ws[1:] + (c,) for c in blocks if okk(ws[-1] + c, cross)]
    n = b * W
    trip = list(combinations(range(n), 3))
    win_knots = set()
    for i in range(W):
        for k in inner: win_knots.add(tuple(sorted(i * b + v for v in k)))
        if i + 1 < W:
            for k in cross: win_knots.add(tuple(sorted(i * b + v for v in k)))
    def words(S, u): return {(f[u[0]], f[u[1]], f[u[2]]) for f in map(flat, S)}
    # the medium: every non-knot triple of the window shows all eight words, every knot six
    allw = set(wins)
    medium_ok = all((len(words(allw, u)) == 6 and (0, 0, 0) not in words(allw, u)) if u in win_knots else len(words(allw, u)) == 8 for u in trip)
    R = {ws for ws in wins if len({flat(ws)[v] for v in t}) > 1}
    seen = {}; hist = []; k = 0
    while True:
        key = frozenset(R)
        if key in seen: break
        seen[key] = k
        implied = [u for u in trip if u not in win_knots and all(len({flat(ws)[v] for v in u}) > 1 for ws in R)]
        mixed_ok = all(all(any((flat(ws)[u[0]], flat(ws)[u[1]], flat(ws)[u[2]]) == w for ws in R)
                           for w in product((0, 1), repeat=3) if len(set(w)) > 1) for u in trip)
        hist.append({'k': k, 'windows': len(R), 'implied_in_window': implied, 'order_only_here': mixed_ok})
        R = {s for ws in R for s in succ[ws]}; k += 1
    return {'medium_ok_window': medium_ok, 'windows_total': len(wins), 'repeat_at': k, 'period_start': seen[frozenset(R)], 'steps': hist}

if __name__ == '__main__':
    tm = json.loads(sys.argv[1]); t = tuple(json.loads(sys.argv[2])); W = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    r = run(tm, t, W)
    print(json.dumps({k: v for k, v in r.items() if k != 'steps'}))
    for s in r['steps'][:12]: print(json.dumps(s))
