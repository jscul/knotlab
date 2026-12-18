"""Ancestry of the four receiving payments on both histories.

For each receiving payment: its two payers, their births, the payers of
those births and their births, back to the seed (birth 0).  Births are
named by birth rank.  Also: the first place the two histories differ under
naming by birth rank, and the same lists with names matched by lineage.
"""
import json
import sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_histories as fh  # noqa: E402

LABEL = {}


def birth_of(name):
    return 0 if name <= 8 else (name - 9) // 6 + 1


def tree(pairs, b, depth=0, maxdepth=12):
    """Nested ancestry of birth b: (b, [(payer, subtree), (payer, subtree)])."""
    if b == 0 or depth > maxdepth:
        return {"birth": b}
    a, c = pairs[b - 1]
    return {"birth": b, "payers": [[a, tree(pairs, birth_of(a), depth + 1)],
                                   [c, tree(pairs, birth_of(c), depth + 1)]]}


def flat(t, prefix="", out=None):
    out = [] if out is None else out
    if "payers" in t:
        (a, ta), (c, tc) = t["payers"]
        out.append((prefix or "receipt", t["birth"], (a, ta["birth"]), (c, tc["birth"])))
        flat(ta, prefix + ".1", out)
        flat(tc, prefix + ".2", out)
    return out


def generations(t):
    """Births by generation (list of sorted lists)."""
    gens, layer = [], [t]
    while layer:
        nxt = []
        gens.append(sorted(x["birth"] for x in layer))
        for x in layer:
            if "payers" in x:
                nxt += [x["payers"][0][1], x["payers"][1][1]]
        layer = nxt
    return gens


def main():
    out = {}
    trees = {}
    for h in (1, 2):
        st, rec, info = fh.build(h)
        pairs = [tuple(r["pair"]) for r in rec if r["legal"]]
        trees[h] = {}
        for nm, b in (("U", 77), ("P", 78), ("Q", 79), ("R", 80)):
            t = tree(pairs, b)
            trees[h][nm] = t
        out["history%d" % h] = {nm: dict(
            payers=[(p[0], p[1]["birth"]) for p in trees[h][nm]["payers"]],
            payer_birth_payers=[(trees[h][nm]["payers"][k][1]["birth"],
                                 [(pp[0], pp[1]["birth"]) for pp in trees[h][nm]["payers"][k][1].get("payers", [])])
                                for k in (0, 1)],
            generations=generations(trees[h][nm]),
            payers_born_together=[x[2][1] == x[3][1] for x in flat(trees[h][nm])][:3])
            for nm in ("U", "P", "Q", "R")}
    # first difference by rank naming
    diffs = {}
    for nm in ("U", "P", "Q", "R"):
        g1 = out["history1"][nm]["generations"]
        g2 = out["history2"][nm]["generations"]
        first = None
        for k, (a, b) in enumerate(zip(g1, g2)):
            if a != b:
                first = dict(generation=k, history1=a, history2=b)
                break
        diffs[nm] = first
    out["first_difference_by_rank"] = diffs
    # matched by lineage: P on h1 <-> Q on h2 (generations mapped by the reorder map)
    from four_reorder import ORDER
    bmap = {0: 0}
    for k, j in enumerate(ORDER, start=1):
        bmap[j] = k
    lin = {}
    for n1, n2 in (("U", "U"), ("P", "Q"), ("Q", "P"), ("R", "R")):
        g1 = [sorted(bmap[b] for b in layer) for layer in out["history1"][n1]["generations"]]
        g2 = out["history2"][n2]["generations"]
        lin["%s(h1)~%s(h2)" % (n1, n2)] = (g1 == g2)
    out["equal_under_lineage_map"] = lin
    print(json.dumps({k: out[k] for k in ("first_difference_by_rank", "equal_under_lineage_map")}, indent=1))
    for h in (1, 2):
        for nm in ("U", "P", "Q", "R"):
            o = out["history%d" % h][nm]
            print(h, nm, "payers", o["payers"], "their births' payers", o["payer_birth_payers"])
            print("     generations", o["generations"][:5])
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_ancestry.json", "w"), indent=1)


if __name__ == "__main__":
    main()
