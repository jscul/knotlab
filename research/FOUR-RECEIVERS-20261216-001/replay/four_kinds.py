"""Sign tables of four intact issues making up one whole part: attempt to
build the kind with two holders (exactly one issue odd), and confirm the
other kinds, with the independent engine.

Candidate for two holders: from the original eight, the opening
(1,2),(3,9),(4,10),(5,11),(6,12) leaves 7,8 as a separate pair; paying it
issues a separate mixed even six E.  Double E on e5,e6 -> Y; double Y on
y5,y6 -> Z; read Z with the five-payment test (its residue separates);
then the receivers U1=(e1,e2), U2=(e3,e4), U3=(y1,y2), U4=(y3,y4).
Variants: Z read by the four-payment reader instead; Z left untested.
"""
import json
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_law as L  # noqa: E402


def pay(st, a, b):
    ok, f = st.pay(a, b)
    if not ok:
        raise RuntimeError("refused %s" % ((a, b),))
    return f


def five(st, X):
    x = sorted(X)
    Y = pay(st, x[0], x[1]); Z = pay(st, x[2], x[3]); Q = pay(st, Y[0], Y[1])
    pay(st, x[4], Y[2]); pay(st, Z[0], Q[0])


def four(st, X):
    x = sorted(X)
    A = pay(st, x[0], x[1]); B = pay(st, x[2], x[3])
    pay(st, x[4], A[0]); pay(st, x[5], B[0])


def signs(st, births):
    i = st.part_index_of_group(births[0])
    gids, rows = st.part_relation(i)
    idx = [gids.index(b) for b in births]
    sl = sorted(set(tuple(1 if r[k] == L.MODD else 0 for k in idx) for r in rows
                    if all(r[k] in (L.MEVEN, L.MODD) for k in idx)))
    others = [(g, len(st.groups[g])) for g in gids if g not in births]
    return sl, others


def candidate(zmode):
    st = L.State()
    I1 = pay(st, 1, 2)
    for k in range(4):
        pay(st, 3 + k, I1[k])
    E = pay(st, 7, 8)
    Y = pay(st, E[4], E[5])
    Z = pay(st, Y[4], Y[5])
    if zmode == "five":
        five(st, Z)
    elif zmode == "four":
        four(st, Z)
    births = []
    for a, b in ((E[0], E[1]), (E[2], E[3]), (Y[0], Y[1]), (Y[2], Y[3])):
        pay(st, a, b)
        births.append(st.npay)
    sl, others = signs(st, births)
    return dict(sign_lists=sl, other_groups_in_part=others,
                part_size=len(st.part_names(st.part_index_of_group(births[0]))))


def main():
    out = {}
    for zmode in ("five", "four", "none"):
        try:
            out["two_holders_Z_%s" % zmode] = candidate(zmode)
        except RuntimeError as e:
            out["two_holders_Z_%s" % zmode] = dict(refused=str(e))
        print(zmode, out["two_holders_Z_%s" % zmode], flush=True)
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_kinds.json", "w"), indent=1)


if __name__ == "__main__":
    main()
