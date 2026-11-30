"""exact.py: the exact target of the swap chain at small sizes (SIX-CHAIN-20261130-001; README.md).

Every patch up to N knots, once up to relabelling (the even-count study's enumerator), read by truth table: faithful,
the steps of its shortcuts, its automorphisms, its closed distinctions by count, its moves (by the class each gives)
and its removable knots (by the class each leaves). From these:
- admissibility (faithful with no three-step shortcut, A3; and none at three or four steps, A34);
- the classes of admissible patches of each size that swaps connect (two patches of n knots are joined when both
  extend one patch of n - 1 knots, admissible or not), and which of them holds each start;
- the exact shares under three weightings of the starts' class: once each (the chain's target), one over the number
  of automorphisms, and the removable count over it (the chain without its acceptance step);
- gate (vi): detailed balance of the chain's kernel, P(C -> C') = P(C' -> C) in exact fractions, for every pair of
  admissible patches of each size.
    exact.py N WORKERS OUT_JSON_GZ TARGET_JSON
"""
import collections
import gzip
import json
import sys
import time
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sixchain as sc                                     # noqa: E402
eb = sc.eb


def read(args):
    T, nmax = args
    tb = eb.Table(T)
    sh = eb.shape(T)
    f = tb.faithful()
    steps = sorted({q["steps"] for q in tb.shortcuts()}) if f else None
    code, aut = sc.canon_aut(T)
    kids = collections.Counter(sc.canon_aut(T + [t])[0] for t in eb.moves(T, eb.any_ok)) if len(T) < nmax else {}
    parents = collections.Counter(sc.canon_aut([u for u in T if u != s])[0] for s in sc.removable(T)) if len(T) > 1 else {}
    return {"n": len(T), "code": code, "aut": aut, "closed": sh["counts off the selvage"], "faithful": f,
            "short steps": steps, "kids": list(kids.items()), "A": sum(kids.values()) if kids else None,
            "parents": list(parents.items()), "R": sum(parents.values())}


NMAX = 12


def weighted(rows, members, w):
    c, npatch, none = collections.Counter(), 0.0, 0.0
    for i in members:
        r = rows[i]
        x = w(r)
        npatch += x
        none += x if not r["closed"] else 0.0
        for k in r["closed"]:
            c[k] += x
    tot = sum(c.values())
    return {"share at four": round(c[4] / tot, 4), "share at five": round(c[5] / tot, 4), "share at six": round(c[6] / tot, 4),
            "closed per patch": round(tot / npatch, 4), "share of patches with no closed distinction": round(none / npatch, 4),
            "mean count of a closed distinction": round(sum(k * v for k, v in c.items()) / tot, 4)}


if __name__ == "__main__":
    NMAX, workers, out, target_out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    t0 = time.time()
    pats = eb.enumerate_patches(NMAX, eb.any_ok)
    allp = [T for n in sorted(pats) for T in pats[n]]
    print("patches", {n: len(v) for n, v in pats.items()}, round(time.time() - t0, 1), flush=True)
    with Pool(workers) as p:
        rows = p.map(read, [(T, NMAX) for T in allp], chunksize=50)
    print("read", round(time.time() - t0, 1), flush=True)
    idx = {r["code"]: i for i, r in enumerate(rows)}
    starts = {"weave": sc.canon_aut(sc.weave(*sc.WEAVE[12]))[0], "open": sc.canon_aut(sc.open_start(12))[0]}
    target, balance = {}, {}
    for name, ok in (("A3", lambda r: r["faithful"] and 3 not in r["short steps"]),
                     ("A34", lambda r: r["faithful"] and not ({3, 4} & set(r["short steps"])))):
        adm = [ok(r) for r in rows]
        parent = list(range(len(rows)))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for r in rows:
            ks = [idx[c] for c, m in r["kids"] if adm[idx[c]]]
            for j in ks[1:]:
                parent[find(j)] = find(ks[0])
        for i, r in enumerate(rows):
            r.setdefault("component", {})[name] = find(i) if adm[i] else None
        for n in range(9, NMAX + 1):
            members = [i for i, r in enumerate(rows) if r["n"] == n and adm[i]]
            comps = collections.Counter(find(i) for i in members)
            home = find(idx[starts["open"]]) if n == 12 else max(comps, key=comps.get)
            sel = [i for i in members if find(i) == home]
            t = {"admissible": len(members), "swap classes": len(comps), "sizes of the swap classes": sorted(comps.values(), reverse=True),
                 "patches in the open start's class" if n == 12 else "patches in the largest class": len(sel),
                 "once each (the chain's target)": weighted(rows, sel, lambda r: 1.0),
                 "one over the automorphisms": weighted(rows, sel, lambda r: 1.0 / r["aut"]),
                 "removable count over the automorphisms (the chain without its acceptance step)": weighted(rows, sel, lambda r: r["R"] / r["aut"]),
                 "patches in the class with an automorphism besides the identity": sum(1 for i in sel if rows[i]["aut"] > 1)}
            if n == 12:
                t["the weave start is in the open start's class"] = find(idx[starts["weave"]]) == home
                t["patches with no closed distinction: in the class, admissible, listed"] = [
                    sum(1 for i in sel if not rows[i]["closed"]), sum(1 for i in members if not rows[i]["closed"]),
                    sum(1 for r in rows if r["n"] == n and not r["closed"])]
            target[f"{name} n={n}"] = t
        # gate (vi): detailed balance of the kernel, exactly, for every pair of admissible patches of each size
        if name == "A3":
            for n in range(2, NMAX + 1):
                P = collections.defaultdict(Fraction)
                for D in rows:
                    if D["n"] != n - 1 or not D["kids"]:
                        continue
                    ks = [(idx[c], m) for c, m in D["kids"] if adm[idx[c]]]
                    for i, mi in ks:
                        C = rows[i]
                        nrem = dict(C["parents"]).get(D["code"], 0)
                        for j, mj in ks:
                            if i == j:
                                continue
                            C2 = rows[j]
                            acc = min(Fraction(1), Fraction(C2["aut"] * C["R"], C["aut"] * C2["R"]))
                            P[(i, j)] += Fraction(nrem, C["R"]) * Fraction(mj, D["A"]) * acc
                bad = sum(1 for (i, j), v in P.items() if P.get((j, i), Fraction(0)) != v)
                balance[n] = {"pairs with a transition": len(P), "pairs out of balance": bad}
            print("balance", json.dumps(balance), flush=True)
        print(name, json.dumps({k: v["admissible"] for k, v in target.items() if k.startswith(name)}), flush=True)
    with gzip.open(out, "wt") as fh:
        json.dump([{k: (repr(v) if k == "code" else v) for k, v in r.items() if k not in ("kids", "parents")} for r in rows], fh)
    json.dump({"targets": target, "gate (vi) detailed balance by size": balance,
               "provenance": f"exact.py {NMAX} (this file); per-class records in {Path(out).name}"},
              open(target_out, "w"), indent=1)
    print("done", round(time.time() - t0, 1), flush=True)
