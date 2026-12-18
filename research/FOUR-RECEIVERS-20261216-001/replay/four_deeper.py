"""One more conversion generation in the A,B and C,D lineages (unregistered
check of the sentence "no fixed number of generations decides the role").

From the two issues of a pair (I, J): cross (i1,j1), (i2,j2), read both new
issues with the five-payment test, double (i4,i5) and (j4,j5); this leaves
two survivor pairs (i3,j3) and (i6,j6).  Pay each pair (two new issues I',
J'), then convert (I', J') as registered (three crosses, three tests, two
doubles), leaving one survivor pair.  Done for both the A,B pair and the
C,D pair; E,F converted as registered.  Receivers U=(v5,v6), P from the A,B
lineage, Q from the C,D lineage, R from E,F.  History 1 pays V's doubles at
A,B; history 2 pays them at C,D (the S,T crosses 1,2 at A,B), names by birth
rank.  Reports: sign lists, the generation at which the rank-named ancestry
of P (and Q) first differs between the histories, and the issue never odd
with U."""
import json
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_law as L  # noqa: E402
from four_variants import pay, five, summarize  # noqa: E402


def convert(st, I, J):
    ks = [pay(st, I[j], J[j]) for j in range(3)]
    for z in ks:
        five(st, z)
    pay(st, I[3], I[4]); pay(st, J[3], J[4])
    return (I[5], J[5])


def deepen(st, I, J):
    ks = [pay(st, I[j], J[j]) for j in range(2)]
    for z in ks:
        five(st, z)
    pay(st, I[3], I[4]); pay(st, J[3], J[4])
    I2 = pay(st, I[2], J[2])
    J2 = pay(st, I[5], J[5])
    return convert(st, I2, J2)


def build(history):
    st = L.State()
    pairs = []

    def P(a, b):
        f = pay(st, a, b)
        pairs.append((a, b))
        return f
    I1 = pay(st, 1, 2)
    W = pay(st, 3, I1[0]); V = pay(st, 4, I1[1]); S = pay(st, 5, I1[2]); T = pay(st, 6, I1[3])
    five(st, W)
    src = {"V1": (V[0], V[1]), "V2": (V[2], V[3])}
    for i in range(4):
        src["ST%d" % (i + 1)] = (S[i], T[i])
    order = ["V1", "V2", "ST1", "ST2", "ST3", "ST4"] if history == 1 else ["ST1", "ST2", "V1", "V2", "ST3", "ST4"]
    iss = [pay(st, *src[x]) for x in order]
    sAB = deepen(st, iss[0], iss[1])
    sCD = deepen(st, iss[2], iss[3])
    sEF = convert(st, iss[4], iss[5])
    bl = []
    for (x, y) in ((V[4], V[5]), sAB, sCD, sEF):
        pay(st, x, y)
        bl.append(st.npay)
    return st, bl


def ancestry(st, b, depth=6):
    """Births by generation, from the recorded payers of each birth."""
    gens, layer = [], [b]
    for _ in range(depth):
        gens.append(sorted(layer))
        nxt = []
        for x in layer:
            if x == 0:
                continue
            a, c, ga, gb = st.birth_payers[x]
            nxt += [ga, gb]
        if not nxt:
            break
        layer = nxt
    return gens


def main():
    out = {}
    sts = {}
    for h in (1, 2):
        st, bl = build(h)
        sts[h] = (st, bl)
        r = summarize(st, ["U", "P", "Q", "R"], bl, [], {})
        r["ancestry"] = {n: ancestry(st, b) for n, b in zip("UPQR", bl)}
        out["history%d" % h] = r
        print(h, r["payments"], [(p["receivers"], p["size"], ["".join(map(str, s)) for s in p["sign_lists"]]) for p in r["receiver_parts"]],
              r.get("never_odd_with_U"), flush=True)
    first = {}
    for n in "UPQR":
        g1, g2 = out["history1"]["ancestry"][n], out["history2"]["ancestry"][n]
        first[n] = next((k for k, (a, b) in enumerate(zip(g1, g2)) if a != b), None)
    out["first_generation_where_rank_ancestry_differs"] = first
    print(first)
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_deeper.json", "w"), indent=1)


if __name__ == "__main__":
    main()
