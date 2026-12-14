"""Summarize tasks 3 and 4 over the frozen seeds."""
import glob, json, sys
from collections import Counter

for weighting in ("name", "pair"):
    files = sorted(glob.glob(f"../results/task3_{weighting}_*_1500.json"))
    if not files:
        continue
    T = Counter()
    how = Counter()
    empt = []
    depth = {"literal": [], "kept": [], "switched": []}
    trans_full = []
    lit = sw = 0
    nlit = nsw = 0
    for f in files:
        d = json.load(open(f))
        B = d["births"]
        for k in depth:
            depth[k].append(d["depth_" + k])
        for r in d["rows"]:
            T["losses"] += 1
            if r["undetermined_from"] is not None:
                T["undetermined"] += 1
            if 0 <= r["lit_end"] < B:
                lit += len(r["lit"]); nlit += 1
            if r["sw_end"] is not None and 0 <= abs(r["sw_end"]) < B:
                sw += len(r["sw"]); nsw += 1
            if r["fam"] >= 240 and r["undetermined_from"] is None:
                T["full"] += 1
                for H in ("60", "120", "240"):
                    a = r["at"][H]
                    T["K" + H] += a["K"] > 0
                    T["kdir" + H] += a["kdir"] > 0
                if r["emptied"] is not None:
                    how[r["how"]] += 1
                    empt.append(r["emptied"])
                else:
                    how["kept through 240"] += 1
                trans_full.append(sum(1 for g in r["transfers"]))
                T["kdir0_pos"] += r["kdir0"] > 0
    full = T["full"]
    print(weighting, "histories", len(files), "losses", T["losses"], "undetermined", T["undetermined"],
          "full follow-up", full)
    for H in ("60", "120", "240"):
        print(f"  at {H}: whole kept {T['K'+H]/full:.3f}  directly kept {T['kdir'+H]/full:.3f}")
    print("  how the direct set empties (full follow-up):", dict(how))
    print("  emptied at family births (quartiles):", sorted(empt)[len(empt)//4] if empt else None,
          sorted(empt)[len(empt)//2] if empt else None, sorted(empt)[3*len(empt)//4] if empt else None)
    print(f"  transfers within 240 per loss: {sum(trans_full)/max(1,full):.3f}; share with any: "
          f"{sum(1 for t in trans_full if t)/max(1,full):.3f}")
    print(f"  literal mean direct successors {lit/max(1,nlit):.3f} ({nlit}); switched {sw/max(1,nsw):.3f} ({nsw})")
    print("  deepest chains per history: literal", depth["literal"], "kept", depth["kept"], "switched", depth["switched"])

# transfers inside the literal window (h's six untouched) versus after its first use; and whether
# a transfer's own division is directly kept at 60 family births
for weighting in ("name",):
    pre = post = 0; kept_child = child_known = 0; n = 0
    for f in sorted(glob.glob(f"../results/task3_{weighting}_*_1500.json")):
        d = json.load(open(f)); B = d["births"]
        by = {r["hi"]: r for r in d["rows"]}
        for r in d["rows"]:
            if r["fam"] < 240 or r["undetermined_from"] is not None:
                continue
            n += 1
            end = r["lit_end"] if r["lit_end"] is not None and r["lit_end"] >= 0 else B
            for g in r["transfers"]:
                g = int(g)
                if g < end:
                    pre += 1
                else:
                    post += 1
                c = by.get(g)
                if c and c["fam"] >= 60 and c["undetermined_from"] is None:
                    child_known += 1
                    kept_child += c["at"]["60"]["kdir"] > 0
    print(f"{weighting}: transfers per loss inside the literal window {pre/max(1,n):.3f}, after it {post/max(1,n):.3f}; "
          f"transfers whose own division is directly kept at 60: {kept_child}/{child_known}")

# keeping after every separated side has acted, and by kind of release
for weighting in ("name", "pair"):
    cat = Counter(); keep = Counter()
    for f in sorted(glob.glob(f"../results/task3_{weighting}_*_1500.json")):
        d = json.load(open(f))
        for r in d["rows"]:
            if r["fam"] < 240 or r["undetermined_from"] is not None:
                continue
            kind = "pair release" if r["kdir0"] == 2 * (r["size"] - 4) else "other"
            for H in ("60", "240"):
                a = r["at"][H]
                if a.get("all_sides_acted") is None:
                    continue
                key = (kind, H, "all sides acted" if a["all_sides_acted"] else "a side idle")
                cat[key] += 1
                keep[key] += a["kdir"] > 0
    for key in sorted(cat):
        print(weighting, key, f"{keep[key]}/{cat[key]} directly kept")
