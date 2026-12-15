"""Hand construction of a later birth that needs k contributions (THREE-INPUTS-20261214-001).

The mechanism read off the referee's two-contribution witness (SELF-ORGANIZE-20261214-001): the probe pair sits in the
closure J1 of one join's six. While some other block of its part still allows both parities, J1 keeps both parities
and the pair can meet. Once every other block has narrowed or left, J1 is cut to the part's parity and divides,
separating the pair. Each contribution allows both parities in way A and narrows in way B (two births inside, two names
paid out). So, if nothing else in the part allows both parities, the probe is legal unless every contribution took way
B: an "or" of k contributions.

Construction for k contributions (seed births (1,2), (3,4), ..., one per contribution; the seed's other names are
spares): grow each contribution as in search.py; join the contributions' outward names (u5, u6) in a cycle, giving k
join sixes J1..Jk; pay the spare seed names in pairs and narrow each spare six and each join six other than J1 by four
births inside it; then three births inside J1, and the probe pays J1's last name with the first name of the six issued
by J1's second inside birth.
"""
import json, os, sys
from itertools import product
from search import setup, essential, monotone_dirs


def narrow4(six, pay):
    """Four births inside a six, paying all six of its names: (s0,s1), (s2,s3), (s4, first of the first), (s5, first
    of the second). The pattern the referee used on its second join's six."""
    a = pay(six[0], six[1]); b = pay(six[2], six[3])
    pay(six[4], a[0]); pay(six[5], b[0])


def build(k, spare_mode="narrow", joins=None, probe_join=0):
    W, M, nn, interior, outward = setup(k)
    state = {"nn": nn, "tape": []}

    def pay(x, y):
        V = tuple(range(state["nn"], state["nn"] + 6)); state["nn"] += 6
        for i in range(len(W)):
            W[i].pay(M[i](x), M[i](y), V)
        state["tape"].append((x, y))
        return V

    sixes = [tuple(range(9 + 6 * j, 15 + 6 * j)) for j in range(k)]
    # joins in a cycle: u5 of j with u6 of j+1 (for k = 2: (u5_1, u5_2) and (u6_1, u6_2) as the referee did)
    if joins is None and k == 2:
        joins = [(sixes[0][4], sixes[1][4]), (sixes[0][5], sixes[1][5])]
    elif joins is None:
        joins = [(sixes[j][4], sixes[(j + 1) % k][5]) for j in range(k)]
    J = [pay(x, y) for x, y in joins]
    spares = list(range(2 * k + 1, 9))
    for a in range(0, len(spares) - 1, 2):
        S = pay(spares[a], spares[a + 1])
        if spare_mode == "narrow":
            narrow4(S, pay)
    for j in range(len(J)):
        if j != probe_join:
            narrow4(J[j], pay)
    J1 = J[probe_join]
    A = pay(J1[0], J1[1]); B = pay(J1[2], J1[3]); pay(J1[4], A[0])
    probe = (J1[5], B[0])
    bits = []
    for i in range(len(W)):
        x, y = M[i](probe[0]), M[i](probe[1])
        bits.append(int(W[i].where.get(x) is not None and W[i].where.get(x) == W[i].where.get(y)))
    sizes = [sorted(len(p.names) for p in w.parts.values()) for w in W]
    return {"k": k, "spare_mode": spare_mode, "joins": joins, "probe_join": probe_join, "tape": state["tape"], "probe": probe, "pattern": bits,
            "essential": sorted(essential(bits, k)), "directions": monotone_dirs(bits, k), "live": len(W[0].where),
            "part_sizes_first_last": [sizes[0], sizes[-1]]}


if __name__ == "__main__":
    k = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else "narrow"
    r = build(k, mode)
    print(json.dumps({x: r[x] for x in r if x != "tape"}))
    json.dump(r, open(f"../results/construct_{os.environ.get('ENGINE', 'law3')}_k{k}_{mode}.json", "w"))
