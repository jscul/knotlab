"""One cross sign left free on the V-derived pair, in two ways: 'skip' omits
the five-payment test of the first cross issue of that pair; 'replace'
spends that issue with five payments that read no sign (three doubles of
its pairs, a cross of the first two new issues, a double of the third), as
the authors describe.  For each history and way: payments before
collection, population at collection, size of the receivers' part, sign
lists of U,P,Q,R, and the reading U then (the V-derived receiver) with the
price of its last trial, every competitor included."""
import json
import sys
from fractions import Fraction
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_law as L  # noqa: E402
from four_variants import pay, five  # noqa: E402
from four_readers import read  # noqa: E402


def build(history, mode):
    st = L.State()
    I1 = pay(st, 1, 2)
    W = pay(st, 3, I1[0]); V = pay(st, 4, I1[1]); S = pay(st, 5, I1[2]); T = pay(st, 6, I1[3])
    five(st, W)
    src = {"V1": (V[0], V[1]), "V2": (V[2], V[3])}
    for i in range(4):
        src["ST%d" % (i + 1)] = (S[i], T[i])
    order = ["V1", "V2", "ST1", "ST2", "ST3", "ST4"] if history == 1 else ["ST1", "ST2", "V1", "V2", "ST3", "ST4"]
    iss = [pay(st, *src[x]) for x in order]
    vblock = 0 if history == 1 else 1
    surv = []
    for blk in range(3):
        I, J = iss[2 * blk], iss[2 * blk + 1]
        ks = [pay(st, I[j], J[j]) for j in range(3)]
        for j, z in enumerate(ks):
            if blk == vblock and j == 0:
                if mode == "skip":
                    continue
                p1 = pay(st, z[0], z[1]); p2 = pay(st, z[2], z[3]); pay(st, p1[0], p2[0])
                p3 = pay(st, z[4], z[5]); pay(st, p3[0], p3[1])
                continue
            five(st, z)
        pay(st, I[3], I[4]); pay(st, J[3], J[4])
        surv.append((I[5], J[5]))
    before = st.npay
    bl = []
    for (x, y) in [(V[4], V[5])] + surv:
        pay(st, x, y)
        bl.append(st.npay)
    return st, bl, before


def main():
    out = {}
    for h in (1, 2):
        for mode in ("skip", "replace"):
            st, bl, before = build(h, mode)
            i = st.part_index_of_group(bl[0])
            gids, rows = st.part_relation(i)
            idx = [gids.index(b) for b in bl]
            sl = sorted(set("".join("1" if r[k] == L.MODD else "0" for k in idx) for r in rows
                            if all(r[k] in (L.MEVEN, L.MODD) for k in idx)))
            partner = bl[1] if h == 1 else bl[2]
            s2 = st.copy()
            rr = read(s2, bl[0], "U") + read(s2, partner, "partner")
            out["history%d_%s" % (h, mode)] = dict(
                payments_before_collection=before, population_before_collection=len(st.living()) - 16,
                population_at_collection=len(st.living()),
                receiver_part_size=len(st.part_names(i)), sign_lists=sl, n_lists=len(sl),
                reading=[(r["legal"], r["price"]) for r in rr], last_trial=rr[-1]["pair"],
                last_trial_price=rr[-1]["price"])
            print(h, mode, json.dumps(out["history%d_%s" % (h, mode)]), flush=True)
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_free.json", "w"), indent=1)


if __name__ == "__main__":
    main()
