"""check44.py: an independent check of a grown strict two-layer stage (strict7.py's output), written apart from the
search code.  STRICT-FORM-20261202-001.
A fresh state encoding (raw distinctions, block majorities, group majorities): the top's words; T7's seven crossings
bound (no state with a crossing's three majorities equal); T7's crossings alone bind the top (free middle readings);
every law needed at the top (the stage without it allows an equal top word); the order: every birth after the founder
shares a pair with an earlier law; the registered gate (KNOTS-ALONE read_law_sat) on every prefix.
Usage: check44.py FILE   (writes out/check44.json)"""
import sys, json, itertools
from pathlib import Path
from pysat.solvers import Minisat22
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'research/PAIR-TOWER-20261202-001'))
import order2

T7 = [(0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)]
BLOCKS = [[9 * (B // 3) + 3 * (B % 3) + i for i in range(3)] for B in range(9)]


def solver(laws):
    cl = []; mid = [100 + B for B in range(9)]; top = [200 + g for g in range(3)]
    def maj(a, b, c, o):
        for x, y in itertools.combinations((a, b, c), 2):
            cl.append([-x, -y, o]); cl.append([x, y, -o])
    for B in range(9):
        maj(*[x + 1 for x in BLOCKS[B]], mid[B])
    for g in range(3):
        maj(*mid[3 * g:3 * g + 3], top[g])
    for (x, y, z) in laws:
        cl.append([x + 1, y + 1, z + 1]); cl.append([-(x + 1), -(y + 1), -(z + 1)])
    return Minisat22(bootstrap_with=cl), mid, top


if __name__ == '__main__':
    d = json.load(open(HERE / sys.argv[1]))
    sys.path.insert(0, str(HERE))
    import strict2                                     # only to decode the stage's pool indices into laws
    laws = [strict2.POOL[i] for i in d['stage']]
    order = [strict2.POOL[i] for i in d['birth order']]
    s, mid, top = solver(laws)
    out = {'file': sys.argv[1], 'laws': len(laws), 'distinct': len(set(laws)), 'held': len({x for l in laws for x in l})}
    out['top words'] = [''.join(map(str, w)) for w in itertools.product((0, 1), repeat=3)
                        if s.solve(assumptions=[t if b else -t for t, b in zip(top, w)])]
    out['crossings bound'] = sum(not s.solve(assumptions=[-mid[a], -mid[b], -mid[c]]) and
                                 not s.solve(assumptions=[mid[a], mid[b], mid[c]]) for a, b, c in T7)
    need = 0
    for i in range(len(laws)):
        s2, _, t2 = solver(laws[:i] + laws[i + 1:])
        need += s2.solve(assumptions=[-t for t in t2]) or s2.solve(assumptions=list(t2))
    out['needed at the top'] = need
    cl = []
    for g in range(3):
        for x, y in itertools.combinations((1 + 3 * g, 2 + 3 * g, 3 + 3 * g), 2):
            cl.append([-x, -y, 20 + g]); cl.append([x, y, -(20 + g)])
    for (a, b, c) in T7:
        cl.append([a + 1, b + 1, c + 1]); cl.append([-(a + 1), -(b + 1), -(c + 1)])
    st = Minisat22(bootstrap_with=cl)
    out['T7 crossings alone bind the top'] = not st.solve(assumptions=[-20, -21, -22]) and not st.solve(assumptions=[20, 21, 22])
    pairs = [set(itertools.combinations(l, 2)) for l in order]
    have = set(pairs[0]); illegal = 0
    for p in pairs[1:]:
        illegal += not (p & have); have |= p
    out['order is the stage'] = sorted(order) == sorted(laws)
    out['births without a shared pair'] = illegal
    out['prefixes failing the registered gate'] = [k for k in range(1, len(order) + 1) if not order2.registered(order[:k])]
    print(json.dumps(out))
    json.dump(out, open(HERE / 'out/check44.json', 'w'), indent=1)
