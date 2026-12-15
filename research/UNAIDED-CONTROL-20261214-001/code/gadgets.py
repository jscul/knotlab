"""A base with g level-one gadgets (DEEPER-RULES-20261214-001).

Each gadget is a six X with two contributions issued inside it, X's (s0, s1) and (s2, s3), and X's s4, s5 kept. Each
contribution is grown way A or B as in THREE-INPUTS. The gadget's two contributions are joined twice, (u5, u5') and
(u6, u6'), and both join sixes are narrowed by four births inside them (THREE-INPUTS' narrow4). This is the advisor's
"four as two pairs" tape generalized: there, the pair (s4 of X, a free name) is legal exactly when either of X's two
contributions is wide.

Sources of the sixes X: g = 2 uses the sixes of (1, 2) and (3, 4) with the six of (5, 6) untouched and 7, 8 kept
(exactly the THREE-INPUTS tape). g = 3 or 4 uses the sixes of (1, 2), (3, 4) and sixes issued inside the six of (5, 6),
keeping its last two names and the seed's 7, 8.
"""
import json, os, sys
import depth
from construct import narrow4


def base_for(g):
    alt = os.environ.get("SOURCES")
    if alt:
        prelude = [tuple(p) for p in json.loads(alt)["prelude"]]; X = json.loads(alt)["X"]
    elif g == 2:
        prelude = [(1, 2), (3, 4), (5, 6)]
        X = [0, 1]
    else:
        prelude = [(1, 2), (3, 4), (5, 6), (21, 22), (23, 24)]
        X = [0, 1, 3, 4][:g]
    if alt:
        pass
    contrib_pairs = []
    n = 9 + 6 * len(prelude)
    for xi in X:
        s = tuple(range(9 + 6 * xi, 15 + 6 * xi))
        prelude.append((s[0], s[1])); a = len(prelude) - 1
        prelude.append((s[2], s[3])); b = len(prelude) - 1
        contrib_pairs.append((a, b))
    contrib = [i for p in contrib_pairs for i in p]
    return prelude, contrib, X


def build_base(g):
    prelude, contrib, X = base_for(g)
    k = len(contrib)
    W, M, nn = depth.build(prelude, contrib, [])
    tape = []

    def pay(x, y):
        nonlocal nn
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(len(W)):
            W[i].pay(M[i](x), M[i](y), V)
        tape.append((x, y))
        return V

    sixes = [tuple(range(9 + 6 * i, 15 + 6 * i)) for i in contrib]
    order = os.environ.get("ORDER", "all-joins-first")
    joins = []
    for j in range(0, k, 2):
        J1 = pay(sixes[j][4], sixes[j + 1][4]); J2 = pay(sixes[j][5], sixes[j + 1][5])
        if order == "per-gadget":
            narrow4(J1, pay); narrow4(J2, pay)
        else:
            joins += [J1, J2]
    for J in joins:
        narrow4(J, pay)
    spares = [(9 + 6 * xi + 4, 9 + 6 * xi + 5) for xi in X]
    return {"prelude": prelude, "contrib": contrib, "tape": tape, "probe": None, "spares": spares}, W, M, nn


if __name__ == "__main__":
    g = int(sys.argv[1])
    base, W, M, nn = build_base(g)
    depth.SKIP.update(depth.closure_names(base))
    from collections import defaultdict
    rules = defaultdict(list)
    for r in depth.survey(W, M, len(base["contrib"])):
        rules[(r["monotone"], tuple(r["clauses"]))].append(tuple(r["pair"]))
    print("histories", len(W), "live", len(W[0].where), "spares", base["spares"])
    for key, pairs in sorted(rules.items(), key=lambda t: -len(t[1])):
        print(key, len(pairs), pairs[:6])
    json.dump(base, open(f"../results/gadgets_base_{g}.json", "w"))
