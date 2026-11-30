"""sixchain.py: every patch of n knots that the law reads faithfully to three steps, weighted equally
(SIX-CHAIN-20261130-001; README.md, frozen gates and predictions).

A patch (knots connected through shared pairs, each pair in at most two knots, one path or cycle of knots at each
distinction, Euler count 1) is read faithfully to three steps when the not-all-equal law reads it faithfully and no two
distinctions at most three steps apart are a shortcut (the kept-ruler study's check); the code's word for this is
"admissible". The four-step check (A325) is read on the sampled patches. A chain at a fixed number of knots swaps one
knot at a time: it removes a knot whose removal leaves a patch, adds one of the patch moves (a new distinction on a
selvage pair, or a closing), and accepts by Metropolis-Hastings so that its stationary weighting is uniform over those
patches, each once up to relabelling, in the swap-connected class of its start. Half the chains start from a patch of
the six-regular weave, half from an open start with no closed distinction.
    sixchain.py --time 24,9001,300           (time one chain)
    sixchain.py [--out DIR] [--workers 16]   (the frozen run)
    sixchain.py --summarise-only
"""
import argparse
import collections
import gzip
import itertools
import json
import random
import resource
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research" / "SIX-WEIGHT-20261129-001"))
import sixweight as sw                                    # noqa: E402  (first_short; its kr, gc and eb)
kr, gc, eb = sw.kr, sw.gc, sw.eb


def canon_aut(T):
    """the even-count study's least traversal code (evenbound.canon), and how many start knots and orderings reach it:
    the patch's automorphisms"""
    T = [tuple(t) for t in T]
    by_pair = collections.defaultdict(list)
    for t in T:
        for e in itertools.combinations(sorted(t), 2):
            by_pair[frozenset(e)].append(t)
    best, count = None, 0
    for t0 in T:
        for a, b, c in itertools.permutations(t0):
            name = {a: 0, b: 1, c: 2}
            seen = {frozenset(t0)}
            queue = [(a, b, c)]
            code = [(0, 1, 2)]
            qi = 0
            while qi < len(queue):
                x, y, z = queue[qi]
                qi += 1
                for (p, q, r) in ((x, y, z), (y, z, x), (z, x, y)):
                    for u in by_pair[frozenset((p, q))]:
                        if frozenset(u) in seen:
                            continue
                        w = [v for v in u if v not in (p, q)][0]
                        seen.add(frozenset(u))
                        if w not in name:
                            name[w] = len(name)
                        queue.append((q, p, w))
                        code.append(tuple(sorted((name[q], name[p], name[w]))))
            key = tuple(code)
            if best is None or key < best:
                best, count = key, 1
            elif key == best:
                count += 1
    return best, count


def is_patch(U):
    sh = eb.shape(U)
    return sh["connected through pairs"] and sh["one group at each distinction"] and sh["euler count"] == 1


def removable(T):
    """the knots whose removal leaves a patch (only knots holding a selvage pair can)"""
    mult = eb.pair_counts(T)
    return [t for t in T if any(mult[frozenset(e)] == 1 for e in itertools.combinations(t, 2))
            and is_patch([u for u in T if u != t])]


def compact(T):
    V = sorted({v for t in T for v in t})
    m = {v: i for i, v in enumerate(V)}
    return sorted(tuple(sorted(m[v] for v in t)) for t in T), m


def faithful_pool(r):
    """the law reads the pattern faithfully: no tied pair, and every constrained triple a knot (no distinction is ever
    frozen, since the law's states are closed under flipping every distinction). Read on the reader's flip-closed pool
    of states; a pattern the pool does not show is asked of the solver, so the answer is exact"""
    import numpy as np
    S = r.matrix().astype(bool)
    n = r.n
    D = S[:, :, None] ^ S[:, None, :]                       # D[s, a, b]: a and b differ in state s
    diff = D.any(axis=0)
    same = (~D).any(axis=0)
    for a in range(n):
        for b in range(a + 1, n):
            if not diff[a, b] and not r.extends((a, b), (0, 1)):
                return False
            if not same[a, b] and not r.extends((a, b), (0, 0)):
                return False
    for a in range(n):
        Da = D[:, a, :].astype(np.float32)                  # rows: states; columns: b, whether a and b differ
        Na = 1.0 - Da
        present = {(0, 0): Na.T @ Na, (0, 1): Na.T @ Da, (1, 0): Da.T @ Na, (1, 1): Da.T @ Da}
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                if (a, b, c) in r.knots:
                    continue
                for (i, j), M in present.items():
                    if M[b, c] == 0 and not r.extends((a, b, c), (0, i, j)):
                        return False
    return True


def refusal(T, near, depth, seed):
    """None when the law reads the patch faithfully with no shortcut within `depth` steps; else the reason"""
    C, m = compact(T)
    r = kr.Reader(C, seed=seed)
    if not faithful_pool(r):
        return "faithfulness"
    if depth >= 3:
        F, d = first_short_r(r, tuple(m[v] for v in near if v in m), depth)
        if F is not None:
            return f"{d} steps"
    return None


def first_short_r(r, near, depth):
    """the six-weight study's first_short on a reader already built: a three-step shortcut, then a four-step one"""
    nearset = {r.idx[z] for z in near if z in r.idx}
    ring = set(nearset)
    for _ in range(2):
        ring |= {w for u in ring for w in r.adj[u]}
    pairs = r.pairs_at(3)
    pairs.sort(key=lambda p: (not (p[0] in ring or p[1] in ring), p))
    for x, y in pairs:
        F = r.bond4(x, y)
        if F is not None:
            return r.names(F), 3
    if depth >= 4:
        for x, y in r.pairs_at(4):
            F = r.shortcut(x, y, 4)
            if F is not None:
                return r.names(F), 4
    return None, None


def weave(a, b):
    """a patch of the six-regular weave: distinctions (i, j), 0 <= i <= a, 0 <= j <= b; 2ab knots"""
    vid = {(i, j): i * (b + 1) + j for i in range(a + 1) for j in range(b + 1)}
    T = []
    for i in range(a):
        for j in range(b):
            T.append(tuple(sorted((vid[i, j], vid[i + 1, j], vid[i, j + 1]))))
            T.append(tuple(sorted((vid[i + 1, j], vid[i, j + 1], vid[i + 1, j + 1]))))
    return sorted(T)


def open_start(n):
    """n knots in a row, (i, i + 1, i + 2): no closed distinction"""
    return [(i, i + 1, i + 2) for i in range(n)]


WEAVE = {12: (2, 3), 24: (3, 4), 36: (3, 6)}


def chain(n, start, seed, steps, thin, depth=3, four_every=0):
    """a swap chain at n knots from `start` ("weave" or "open"); samples every `thin` steps"""
    rng = random.Random(seed)
    T = weave(*WEAVE[n]) if start == "weave" else open_start(n)
    assert len(T) == n and is_patch(T) and refusal(T, T[0], depth, seed) is None
    aut = canon_aut(T)[1]
    rem = removable(T)
    stats = collections.Counter()
    samples, refused = [], []
    t0 = time.time()
    for it in range(1, steps + 1):
        s = rng.choice(rem)
        U = [u for u in T if u != s]
        t = rng.choice(eb.moves(U, eb.any_ok))
        T2 = U + [t]
        if sorted(T2) == sorted(T):
            stats["same patch"] += 1
        else:
            rem2 = removable(T2)
            aut2 = canon_aut(T2)[1]
            if rng.random() >= min(1.0, (aut2 / aut) * (len(rem) / len(rem2))):
                stats["metropolis"] += 1
            else:
                why = refusal(T2, t, depth, seed * 7919 + it)
                if why:
                    stats[why] += 1
                    if stats[why] % REFUSAL_EVERY == 1 and len(refused) < REFUSAL_KEEP:
                        refused.append({"it": it, "why": why, "T": [list(u) for u in sorted(T2)]})
                else:
                    T, aut, rem = T2, aut2, rem2
                    stats["accepted"] += 1
        if it % thin == 0:
            h = kr.holds(T)
            sh = eb.shape(T)
            rec = {"it": it, "closed": h["closed distinctions by count of knots"], "V": h["distinctions"],
                   "on the selvage": len(sh["counts on the selvage"]), "aut": aut, "surrounded": surrounded(T)}
            if it % 2000 == 0:
                rec["T"] = [list(u) for u in sorted(T)]
            if four_every and it % four_every == 0:
                C, m = compact(T)
                rd = kr.Reader(C, seed=seed + it)
                rec["four-step shortcuts"] = sum(1 for x, y in rd.pairs_at(4) if rd.shortcut(x, y, 4) is not None)
            samples.append(rec)
    return {"n": n, "start": start, "seed": seed, "steps": steps, "stats": dict(stats), "samples": samples,
            "refused": refused, "T": [list(t) for t in sorted(T)], "seconds": round(time.time() - t0, 1)}


def surrounded(T):
    """the closed distinctions whose co-knotted distinctions are all closed, by count of knots"""
    at = collections.defaultdict(list)
    for t in T:
        for v in t:
            at[v].append(t)
    mult = eb.pair_counts(T)
    closed = {v for v, ks in at.items() if all(mult[frozenset((v, w))] == 2 for t in ks for w in t if w != v)}
    out = collections.Counter()
    for v in closed:
        if all(w in closed for t in at[v] for w in t if w != v):
            out[len(at[v])] += 1
    return dict(sorted(out.items()))


SIZES = {12: 50000, 24: 50000, 36: 30000}
THIN, FOUR_EVERY = 50, 500
REFUSAL_EVERY, REFUSAL_KEEP = 100, 10                     # every 100th refusal of each kind, at most 10 per chain
T15 = 2.131                                               # Student's t, 15 degrees of freedom, two-sided 95%


def task(args):
    kind = args[0]
    if kind == "chain":
        _, n, start, seed = args
        return {"kind": "chain", **chain(n, start, seed, SIZES[n], THIN, four_every=FOUR_EVERY)}
    if kind == "gate-ii":
        return {"kind": "gate-ii", **gate_ii(*args[1:])}
    if kind == "gate-iii":
        return {"kind": "gate-iii", **gate_iii(*args[1:])}
    raise ValueError(kind)


def aut_direct(T):
    """the number of relabellings of the distinctions that keep the set of knots, by the literature's graph matching on
    the knots-and-distinctions incidence graph"""
    import networkx as nx
    from networkx.algorithms import isomorphism
    G = nx.Graph()
    for i, t in enumerate(T):
        G.add_node(("k", i), kind="k")
        for v in t:
            G.add_node(("d", v), kind="d")
            G.add_edge(("k", i), ("d", v))
    gm = isomorphism.GraphMatcher(G, G, node_match=lambda a, b: a["kind"] == b["kind"])
    return sum(1 for _ in gm.isomorphisms_iter())


def gate_ii(nmax, nmax_direct):
    pats = eb.enumerate_patches(nmax, eb.any_ok)
    bad_code, bad_aut, n_code, n_aut = 0, 0, 0, 0
    for k, lst in pats.items():
        for T in lst:
            code, aut = canon_aut(T)
            n_code += 1
            bad_code += code != eb.canon(T)
            if k <= nmax_direct:
                n_aut += 1
                bad_aut += aut != aut_direct(T)
    return {"patches compared (code)": n_code, "code disagreements": bad_code,
            "patches compared (automorphisms)": n_aut, "automorphism disagreements": bad_aut}


def gate_iii(nmax):
    """n_add(D -> C) / |Aut(D)| = n_rem(C -> D) / |Aut(C)| on every pair of listed patches up to nmax knots"""
    from fractions import Fraction
    pats = eb.enumerate_patches(nmax, eb.any_ok)
    add, rem, aut = collections.Counter(), collections.Counter(), {}
    for k, lst in pats.items():
        for T in lst:
            code, a = canon_aut(T)
            aut[code] = a
            if k < nmax:
                for t in eb.moves(T, eb.any_ok):
                    add[(code, canon_aut(T + [t])[0])] += 1
            if k > 1:
                for s0 in removable(T):
                    rem[(canon_aut([u for u in T if u != s0])[0], code)] += 1
    pairs = set(add) | set(rem)
    bad = [p for p in pairs if Fraction(add[p], aut[p[0]]) != Fraction(rem[p], aut[p[1]])]
    return {"pairs (smaller, larger)": len(pairs), "pairs breaking the identity": len(bad)}


def run(out, workers):
    part = out / "results.jsonl"
    done = set()
    if part.exists():
        for line in part.read_text().splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue                                 # a line cut short when a run was stopped
            done.add(json.dumps(r["key"]))
    jobs = [("gate-ii", 10, 7), ("gate-iii", 10)]
    for n in (36, 24, 12):                                # longest first
        for i in range(16):
            jobs.append(("chain", n, "weave" if i < 8 else "open", 1000 * n + i))
    jobs = [j for j in jobs if json.dumps(list(j)) not in done]
    print(f"{len(jobs)} tasks to run, {len(done)} done", flush=True)
    t0 = time.time()
    with Pool(workers) as pool:
        for res in pool.imap_unordered(task, jobs):
            key = (["chain", res["n"], res["start"], res["seed"]] if res["kind"] == "chain"
                   else [res["kind"]] + ([10, 7] if res["kind"] == "gate-ii" else [10]))
            res["key"] = key
            with open(part, "a") as fh:
                fh.write(json.dumps(res) + "\n")
            msg = (f"{res['n']} {res['start']} {res['seed']}: {res['stats']}, {res['seconds']}s"
                   if res["kind"] == "chain" else json.dumps(res))
            print(msg, flush=True)
    print(f"done in {round(time.time() - t0, 1)}s (wall), peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MiB",
          flush=True)


def pooled(chains, admissible_four=False):
    """pooled closed counts over the second halves, and each chain's own shares at four and six"""
    tot = collections.Counter()
    per = []
    for c in chains:
        cc = collections.Counter()
        npatch = 0
        for smp in c["samples"]:
            if smp["it"] <= c["steps"] // 2:
                continue
            if admissible_four and smp.get("four-step shortcuts", None) != 0:
                continue
            cc.update({int(k): v for k, v in smp["closed"].items()})
            npatch += 1
        tot.update(cc)
        m = sum(cc.values())
        per.append({"four": cc[4] / m if m else None, "six": cc[6] / m if m else None,
                    "closed per patch": m / npatch if npatch else None, "patches": npatch, "closed": m})
    return tot, per


def mean_se(xs):
    xs = [x for x in xs if x is not None]
    k = len(xs)
    if k < 2:
        return None, None
    mu = sum(xs) / k
    sd = (sum((x - mu) ** 2 for x in xs) / (k - 1)) ** 0.5
    return mu, sd / k ** 0.5


def second_half(c, key):
    """a chain's second-half samples of one quantity: closed distinctions in all, at four, or at six"""
    out = []
    for smp in c["samples"]:
        if smp["it"] <= c["steps"] // 2:
            continue
        cl = {int(k): v for k, v in smp["closed"].items()}
        out.append(sum(cl.values()) if key == "closed" else cl.get(key, 0))
    return out


def split_rhat(seqs):
    """the literature's split potential scale reduction over sequences (each chain's second half cut in two)"""
    parts = []
    for x in seqs:
        h = len(x) // 2
        if h >= 2:
            parts += [x[:h], x[h:2 * h]]
    if len(parts) < 2:
        return None
    L = min(len(q) for q in parts)
    parts = [q[:L] for q in parts]
    means = [sum(q) / L for q in parts]
    W = sum(sum((v - mu) ** 2 for v in q) / (L - 1) for q, mu in zip(parts, means)) / len(parts)
    mbar = sum(means) / len(means)
    B = L * sum((mu - mbar) ** 2 for mu in means) / (len(means) - 1)
    if W == 0:
        return 1.0 if B == 0 else float("inf")
    return ((((L - 1) / L) * W + B / L) / W) ** 0.5


def ess(seqs, batches=20):
    """the effective number of samples by batch means, summed over chains"""
    tot = 0.0
    for x in seqs:
        L = len(x)
        b = L // batches
        if b < 2:
            continue
        mu = sum(x) / L
        var = sum((v - mu) ** 2 for v in x) / (L - 1)
        bm = [sum(x[i * b:(i + 1) * b]) / b for i in range(batches)]
        bvar = sum((v - mu) ** 2 for v in bm) / (batches - 1)
        tot += L * var / (b * bvar) if bvar > 0 else L
    return tot


def summarise(rows, target):
    g, s = {}, {}
    chains = [r for r in rows if r["kind"] == "chain"]
    g2 = next((r for r in rows if r["kind"] == "gate-ii"), None)
    g3 = next((r for r in rows if r["kind"] == "gate-iii"), None)
    # gate (i): the faster faithfulness test against the free-growth study's, on the kept patches of each size
    agree, seen = 0, 0
    for n in (12, 24, 36):
        kept = []
        for c in chains:
            if c["n"] == n:
                kept += [smp["T"] for smp in c["samples"] if "T" in smp and smp["it"] > c["steps"] // 2][:3]
        for T in kept:
            C, m = compact([tuple(t) for t in T])
            old = gc.faithful(kr._world(C), "NAE")
            new = faithful_pool(kr.Reader(C, seed=seen))
            agree += old == new
            seen += 1
    g["(i) the faster faithfulness test agrees with the free-growth study's (listed patches to 9 knots: 1,145 of 1,145 before the freeze; sampled patches here)"] = (
        seen > 0 and agree == seen)
    s["gate (i) sampled patches compared, agreeing"] = [seen, agree]
    g["(ii) the automorphism code equals the canonical code on every patch listed to 10 knots, and the count a direct count to 7"] = (
        None if g2 is None else g2["code disagreements"] == 0 and g2["automorphism disagreements"] == 0)
    s["gate (ii)"] = g2
    g["(iii) n_add(D -> C) / |Aut(D)| = n_rem(C -> D) / |Aut(C)| on every pair of listed patches to 10 knots"] = (
        None if g3 is None else g3["pairs breaking the identity"] == 0)
    s["gate (iii)"] = g3
    T12 = target["targets"]["A3 n=12"]
    tgt = T12["once each (the chain's target)"]
    ctl = T12["removable count over the automorphisms (the chain without its acceptance step)"]
    c12 = [c for c in chains if c["n"] == 12]
    tot12, per12 = pooled(c12)
    est = {key: mean_se([p[key] for p in per12]) for key in ("four", "six", "closed per patch")}
    names = {"four": "share at four", "six": "share at six", "closed per patch": "closed per patch"}
    match = all(v[1] is not None and abs(v[0] - tgt[names[k]]) < 3 * v[1] for k, v in est.items())
    apart = any(v[1] is not None and abs(v[0] - ctl[names[k]]) > 3 * v[1] for k, v in est.items())
    g["(iv) at 12 knots the chains match the exact once-each shares at four and six and closed distinctions per patch within three standard errors, and differ by more than three from the weighting without the acceptance step"] = match and apart
    s["gate (iv)"] = {"exact, once each": tgt, "exact, without the acceptance step": ctl,
                      "chains (mean over chains, standard error)": {k: list(v) for k, v in est.items()},
                      "matches the target": match, "apart from the control": apart}
    g["(vi) the chain's kernel is in detailed balance for every pair of patches read faithfully to three steps, at each size to 12 knots (exact fractions)"] = all(
        v["pairs out of balance"] == 0 for v in target["gate (vi) detailed balance by size"].values())
    fin = []
    for c in chains:
        T = [tuple(t) for t in c["T"]]
        C, m = compact(T)
        three, n3 = kr.independent_three(C, seed=c["seed"] + 1)
        fin.append(is_patch(T) and gc.faithful(kr._world(C), "NAE") and not three)
    g["(v) every final patch is a patch, read faithfully (free-growth test), with no three-step shortcut (short-cause reader)"] = all(fin) and bool(fin)
    wrong, read_ = 0, 0
    for c in chains:
        if c["n"] == 12:
            continue
        for r in c.get("refused", []):
            C, m = compact([tuple(t) for t in r["T"]])
            f = gc.faithful(kr._world(C), "NAE")
            if r["why"] == "faithfulness":
                ok = not f
            else:
                three, n3 = kr.independent_three(C, seed=c["seed"] + 2)
                ok = f and bool(three)
            read_ += 1
            wrong += not ok
    g["(vii) every sampled refusal at 24 and 36 knots is confirmed by the free-growth test and the short-cause reader"] = read_ > 0 and wrong == 0
    s["gate (vii) refusals read, not confirmed"] = [read_, wrong]
    g["all gates"] = all(v for v in g.values() if v is not None) and None not in g.values()
    by = {}
    for n in (12, 24, 36):
        cs = [c for c in chains if c["n"] == n]
        if not cs:
            continue
        tot, per = pooled(cs)
        totw, perw = pooled([c for c in cs if c["start"] == "weave"])
        toto, pero = pooled([c for c in cs if c["start"] == "open"])
        conv = {}
        for key in ("four", "six", "closed per patch"):
            mw, sw_ = mean_se([p[key] for p in perw])
            mo, so = mean_se([p[key] for p in pero])
            conv[key] = {"weave": [mw, sw_], "open": [mo, so],
                         "agree within three standard errors": None if None in (sw_, so) else abs(mw - mo) < 3 * (sw_ ** 2 + so ** 2) ** 0.5}
        mix = {}
        for key in ("closed", 4, 6):
            seqs = [second_half(c, key) for c in cs]
            mix[str(key)] = {"split R-hat": split_rhat(seqs), "effective samples": round(ess(seqs), 1)}
        converged = (all(v["agree within three standard errors"] for v in conv.values())
                     and all(v["split R-hat"] is not None and v["split R-hat"] <= 1.05 for v in mix.values())
                     and all(v["effective samples"] >= 400 for v in mix.values()))
        est = {key: mean_se([p[key] for p in per]) for key in ("four", "six", "closed per patch")}
        tot4, per4 = pooled(cs, admissible_four=True)
        n_samples = sum(1 for c in cs for smp in c["samples"] if smp["it"] > c["steps"] // 2)
        n_four = sum(1 for c in cs for smp in c["samples"] if smp["it"] > c["steps"] // 2 and "four-step shortcuts" in smp)
        n_four_ok = sum(1 for c in cs for smp in c["samples"] if smp["it"] > c["steps"] // 2 and smp.get("four-step shortcuts") == 0)
        sur = collections.Counter()
        none = 0
        for c in cs:
            for smp in c["samples"]:
                if smp["it"] > c["steps"] // 2:
                    sur.update({int(k): v for k, v in smp.get("surrounded", {}).items()})
                    none += not smp["closed"]
        stats = collections.Counter()
        for c in cs:
            stats.update(c["stats"])
        allc = sum(tot.values())
        by[n] = {"chains": len(cs), "samples read": n_samples,
                 "closed distinctions by count (pooled)": dict(sorted(tot.items())),
                 "shares by count (pooled)": {k: round(v / allc, 4) for k, v in sorted(tot.items())} if allc else {},
                 "share at four, at six, closed per patch (mean over chains, standard error)": [list(est["four"]), list(est["six"]), list(est["closed per patch"])],
                 "convergence (weave against open starts)": conv, "mixing": mix, "converged": converged,
                 "share of patches with no closed distinction": round(none / n_samples, 4) if n_samples else None,
                 "surrounded closed distinctions by count (pooled)": dict(sorted(sur.items())),
                 "samples read at four steps; faithful to four steps": [n_four, n_four_ok],
                 "closed by count among those faithful to four steps": dict(sorted(tot4.items())),
                 "mean count of a closed distinction": round(sum(k * v for k, v in tot.items()) / allc, 3) if allc else None,
                 "closed share of distinctions (pooled)": round(allc / sum(smp["V"] for c in cs for smp in c["samples"]
                                                                       if smp["it"] > c["steps"] // 2), 4),
                 "steps by outcome": dict(stats)}
    s["by size"] = by
    for n in (24, 36):
        if n not in by:
            s[f"P3 (measured) at {n}: four strictly first, six under a third"] = "not run"
            continue
        b = by[n]
        tot = {int(k): v for k, v in b["closed distinctions by count (pooled)"].items()}
        allc = sum(tot.values())
        first = bool(tot) and all(tot.get(4, 0) > v for k, v in tot.items() if k != 4)
        third = bool(allc) and 3 * tot.get(6, 0) < allc
        s[f"P3 (measured) at {n}: four strictly first, six under a third"] = [first, third]
    if 24 in by and 36 in by:
        m24, se24 = by[24]["share at four, at six, closed per patch (mean over chains, standard error)"][1]
        m36, se36 = by[36]["share at four, at six, closed per patch (mean over chains, standard error)"][1]
        if not (by[24]["converged"] and by[36]["converged"]):
            verdict, lo, hi = "not scored (not converged)", None, None
        else:
            d = m36 - m24
            half = T15 * (se24 ** 2 + se36 ** 2) ** 0.5
            lo, hi = d - half, d + half
            verdict = "holds" if (lo > -0.03 and hi < 0.03) else "fails" if abs(d) >= 0.03 else "inconclusive"
        s["P1"] = {"verdict": verdict, "six's share at 24 and 36 knots (standard errors)": [[m24, se24], [m36, se36]],
                   "difference and its 95% interval": [None if lo is None else m36 - m24, lo, hi]}
        s["P3 (measured): six's share at 36 knots against the exact 12-knot share"] = [m36, se36, tgt["share at six"]]
    return g, s


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--time", default=None)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--workers", type=int, default=20)
    ap.add_argument("--summarise-only", action="store_true")
    a = ap.parse_args()
    if a.time:
        n, seed, steps = (int(x) for x in a.time.split(","))
        for start in ("weave", "open"):
            r = chain(n, start, seed, steps, thin=max(1, steps // 20), four_every=0)
            sh6 = [smp["closed"].get(6, 0) for smp in r["samples"]]
            print(start, n, r["stats"], r["seconds"], "s; closed at the end", r["samples"][-1]["closed"],
                  "; sixes along the chain", sh6, flush=True)
        raise SystemExit
    out = Path(a.out)
    if not a.summarise_only:
        run(out, a.workers)
    part, full = out / "results.jsonl", out / "results.json.gz"
    if full.exists():
        rows = json.load(gzip.open(full, "rt"))
    else:
        rows = []
        for x in part.read_text().splitlines():
            try:
                rows.append(json.loads(x))
            except ValueError:
                pass
    target = json.load(open(HERE / "exact_target.json"))
    g, s = summarise(rows, target)
    if part.exists() and not full.exists():
        with gzip.open(full, "wt") as fh:
            json.dump(rows, fh)
        part.unlink()
    (out / "gates.json").write_text(json.dumps(g, indent=1) + "\n")
    (out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")
