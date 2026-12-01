"""seeded_controls.py: positive controls for screen_seeded.py.  The 36-knot and 24-knot two-layer stages of
TWO-STACK-20261130-001 (built; their own grouping is an exact hit) must give binding sets (the 24-knot one only with --four: its 28,606
triples make the pair scan too slow); the five-knot stage G5 and
two copies of it sharing one block (the outside-take referee's built pair) must give none.  ONE-BLOCK-20261201-001."""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
FOUR = '--four' in sys.argv            # read before screen_seeded, whose import truncates the argument list
import reader as RD, screen_seeded as SS
UP = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]
def component(u, v, w):
    U, V, W = [[3 * b + j for j in range(3)] for b in (u, v, w)]
    return [(U[0], V[0], W[0]), (U[1], V[1], W[1]), (U[2], V[2], W[2]), (U[0], V[0], W[1]), (U[1], V[1], W[2]), (U[2], V[2], W[0])]
def four_cover(u, v, w, use):
    P, Q, R = [[3 * b + j for j in ((0, 1) if use[b] == 0 else (1, 2))] for b in (u, v, w)]
    for b in (u, v, w): use[b] += 1
    return [(P[0], Q[0], R[0]), (P[0], Q[1], R[1]), (P[1], Q[0], R[1]), (P[1], Q[1], R[0])]
use = [0] * 9
G5 = ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6))
G5b = tuple(tuple({0: 0, 1: 1, 2: 2}.get(x, x + 9) for x in k) for k in G5)   # a copy sharing block (0, 1, 2)
stages = {'six': tuple(k for up in UP for k in component(*up)), 'four': tuple(k for up in UP for k in four_cover(*up, use)),
          'G5': G5, 'two G5 sharing a block': G5 + G5b}
res = {}
for name, st in stages.items():
    if name == 'four' and not FOUR: continue      # 28,606 triples: the pair scan alone is too slow here
    t0 = time.time(); r = RD.read_stage(tuple(tuple(sorted(k)) for k in st), 0)
    T = list(dict.fromkeys(tuple(sorted((frozenset(b) for b in h['blocks']), key=sorted)) for h in r['hits']))
    s = SS.seeded(T, budget=3_000_000); s['triples'] = len(T); s['seconds'] = round(time.time() - t0, 1)
    res[name] = s; print(name, s, flush=True)
(Path(__file__).parent / 'out/seeded_controls.json').write_text(json.dumps(res, indent=1))
