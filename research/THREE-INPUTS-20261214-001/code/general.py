"""General construction for k contributions issued anywhere (THREE-INPUTS-20261214-001).

A prelude of common births issues the contributions: `contrib` lists the prelude births whose sixes are the
contributions. Each contribution is grown two ways by two births inside it (A: (u1,u2),(u3,u4); B: (u1,u2),(u3,v1),
names matched by swapping u4 and v1), giving 2^k matched histories. Then the joins pay the contributions' outward
names u5, u6 in a cycle, every join six but the probe's is narrowed by four births inside it, the probe's join six gets
three births inside it, and the probe pays its last name with the first name of the six issued by its second inside
birth (construct.py's mechanism). Spare names are left unpaid.
"""
import json, os, sys
from itertools import product
from search import make_world, essential, monotone_dirs
from construct import narrow4


VARIANT = os.environ.get("VARIANT", "B")  # B: (u3, v1); C: (v1, v1 + 1), matched by swapping u3, u4 with v1, v1 + 1


def run(prelude, contrib, joins=None, probe_join=0, spare_pairs=(), probe_pair=None):
    k = len(contrib)
    issued = {}
    n = 9
    for i, _ in enumerate(prelude):
        issued[i] = tuple(range(n, n + 6)); n += 6
    sixes = [issued[i] for i in contrib]
    base = n
    v1 = [base + 12 * j for j in range(k)]
    W, M = [], []
    for ways in product((0, 1), repeat=k):
        pass
    for idx in range(1 << k):
        ways = [(idx >> j) & 1 for j in range(k)]
        w = make_world(); m = 9
        for x, y in prelude:
            w.pay(x, y, tuple(range(m, m + 6))); m += 6
        sw = {}
        for j, a in enumerate(ways):
            u = sixes[j]
            w.pay(u[0], u[1], tuple(range(m, m + 6))); m += 6
            second = (u[2], u[3]) if a == 0 else ((u[2], v1[j]) if VARIANT == "B" else (v1[j], v1[j] + 1))
            w.pay(*second, tuple(range(m, m + 6))); m += 6
            if a and VARIANT == "B":
                sw[u[3]] = v1[j]; sw[v1[j]] = u[3]
            elif a:
                sw.update({u[2]: v1[j], v1[j]: u[2], u[3]: v1[j] + 1, v1[j] + 1: u[3]})
        W.append(w); M.append((lambda s: (lambda q: s.get(q, q)))(sw))
    state = {"nn": base + 12 * k, "tape": []}

    def pay(x, y):
        V = tuple(range(state["nn"], state["nn"] + 6)); state["nn"] += 6
        for i in range(len(W)):
            W[i].pay(M[i](x), M[i](y), V)
        state["tape"].append((x, y))
        return V

    if joins is None:
        joins = [(sixes[j][4], sixes[(j + 1) % k][5]) for j in range(k)] if k > 2 else \
            [(sixes[0][4], sixes[1][4]), (sixes[0][5], sixes[1][5])]
    J = [pay(x, y) for x, y in joins]
    for x, y in spare_pairs:
        pay(x, y)
    if probe_pair is not None:  # narrow every join six, then test the given pair
        for j in range(len(J)):
            narrow4(J[j], pay)
        probe = tuple(probe_pair)
    else:
        for j in range(len(J)):
            if j != probe_join:
                narrow4(J[j], pay)
        J1 = J[probe_join]
        A = pay(J1[0], J1[1]); B = pay(J1[2], J1[3]); pay(J1[4], A[0])
        probe = (J1[5], B[0])
    bits = [int(W[i].where.get(M[i](probe[0])) is not None and
                W[i].where.get(M[i](probe[0])) == W[i].where.get(M[i](probe[1]))) for i in range(len(W))]
    return {"k": k, "prelude": prelude, "contrib": contrib, "joins": joins, "probe_join": probe_join,
            "tape": state["tape"], "probe": probe, "pattern": bits, "essential": sorted(essential(bits, k)),
            "directions": monotone_dirs(bits, k), "live": len(W[0].where)}


if __name__ == "__main__":
    spec = json.loads(sys.argv[1])
    r = run([tuple(p) for p in spec["prelude"]], spec["contrib"], spec.get("joins"), spec.get("probe_join", 0),
            [tuple(p) for p in spec.get("spare_pairs", [])], spec.get("probe_pair"))
    print(json.dumps({x: r[x] for x in r if x not in ("tape", "prelude")}))
