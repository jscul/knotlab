"""sixweight.py: how closing counts are weighted when the only refusals are the law's own (SIX-WEIGHT-20261129-001;
README.md, frozen gates and predictions).

The free-growth study's disc-rule growth (GROW-COUNT-20261111-001A census.py, through the kept-ruler study's loop) with
the law's own refusals only: a knot is kept while the not-all-equal law reads the pattern faithfully and with no
shortcut three steps apart (the kept-ruler study's check) and, here, none four steps apart. The counts at which
distinctions close, and the closings offered and kept at each count, are tabulated for free growth, the three-step
check and both checks on the same seeds, beside the even-only rule's recorded growths; a second set of seeds repeats
the free and three-step arms.
    sixweight.py --set population|replication [--out DIR] [--workers 8]     (a run; resumes from its .jsonl)
    sixweight.py --summarise-only [--out DIR]                                (gates.json and summary.json)
    sixweight.py --probe --seeds 50-52 --biases 0.6,0.9 --out DIR            (a smoke run capped at 30 knots)
    sixweight.py --time-one 0.6,50 [--local R]
"""
import argparse
import collections
import gzip
import json
import random
import resource
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research" / "KEPT-RULER-20261128-001"))
sys.path.insert(0, str(ROOT / "research" / "EVEN-BOUND-20261129-001"))
import keptruler as kr                                    # noqa: E402  (its Reader, readers and cores; census as gc)
import evenbound as eb                                    # noqa: E402  (its test of an even patch)
gc = kr.gc

KR_RESULTS = ROOT / "research" / "KEPT-RULER-20261128-001" / "results.json.gz"
EB_GROWN = ROOT / "research" / "EVEN-BOUND-20261129-001" / "grown.json.gz"
PROBE_KNOTS = 30                                          # the smoke run's cap, in place of the census's 80
SETS = {"population": {"seeds": range(0, 20), "biases": (0.6, 0.9), "depths": (4, 3, 0), "file": "results"},
        "replication": {"seeds": range(100, 140), "biases": (0.6, 0.9), "depths": (3, 0), "file": "replication"}}
ARMS = {0: "free growth", 3: "three-step check", 4: "both checks"}
KEPT_ARM = {0: "free growth", 3: "kept ruler"}            # the kept-ruler study's names for the same growths
VERDICTS = ("kept", "refused by faithfulness", "refused at three steps", "refused at four steps")
BOOT_SEED, BOOT_DRAWS = 20261129, 2000
SECTION_SIX = {"the even-count proof's section-6 patch (a cycle of seven)": [
    (0, 1, 2), (0, 1, 3), (0, 2, 4), (0, 3, 6), (0, 4, 7), (0, 6, 8), (0, 7, 8), (1, 2, 5), (3, 6, 9), (4, 7, 10)]}


def first_short(T, seed, near=(), depth=4, local=None):
    """the first shortcut three steps apart (every pair), then four steps apart (every pair, or only pairs with a member
    within `local` steps of the new knot's distinctions), pairs near the new knot first; or None"""
    r = kr.Reader(T, seed=seed)
    nearset = {r.idx[z] for z in near if z in r.idx}
    ring = set(nearset)
    for _ in range(2):
        ring |= {w for u in ring for w in r.adj[u]}
    pairs = r.pairs_at(3)
    pairs.sort(key=lambda p: (not (p[0] in ring or p[1] in ring), p))
    for x, y in pairs:
        F = r.bond4(x, y)
        if F is not None:
            return r.names(F), 3, r.sat_calls
    if depth >= 4:
        dist_near = {}
        for s in nearset:
            for v, d in r.dist[s].items():
                dist_near[v] = min(d, dist_near.get(v, 1 << 30))
        pairs = r.pairs_at(4)
        if local is not None:
            pairs = [p for p in pairs if min(dist_near.get(p[0], 99), dist_near.get(p[1], 99)) <= local]
        pairs.sort(key=lambda p: (min(dist_near.get(p[0], 99), dist_near.get(p[1], 99)), p))
        for x, y in pairs:
            F = r.shortcut(x, y, 4)
            if F is not None:
                return r.names(F), 4, r.sat_calls
    return None, None, r.sat_calls


def closing_at(w, t):
    """census.closings with each closed distinction named: [(distinction, its count with t)]; the same add and remove,
    so the distinction count moves as there"""
    before = {v: w.link_components(v)[2] for v in t}
    w.add(t)
    out = [(v, sum(1 for k in w.knots if v in k)) for v in t if w.link_components(v)[2] and not before[v]]
    w.remove(t)
    return out


def grow_ruled(rule, bias, seed, depth=4, local=None, law="NAE", n_knots=None):
    """the kept-ruler study's loop (grow_kept) with no check (depth 0), the three-step check (depth 3) or both checks
    (depth 4). The growth's random choices use the free-growth study's own stream; a faithfulness refusal keeps
    census.grow's raised distinction count and a refusal by a check restores it, as in grow_kept, so depth 0 is
    grow_kept with its ruler off and depth 3 with it on. Every closing offered (a proposal the disc rule allows that
    would close a distinction) is tallied by its count and verdict, once per proposal and once per distinct trial (one
    knot on one pattern: between two kept knots the pattern does not change, so a repeated proposal repeats its
    verdict). A knot closing two distinctions is tallied at both counts with its one verdict"""
    cap = n_knots or gc.N_KNOTS
    rng = random.Random(1000 * gc.RULES.index(rule) + 100 * gc.CLOSE_BIAS.index(bias) + seed + 20261115)
    w = gc.World()
    order = sorted(w.knots)                                  # the kept knots in the order kept
    tries, accepted, rej_faith, rej_rule, rej3, rej4, sat_calls = 0, 0, 0, 0, 0, 0, 0
    closed_ok, closed_no_faith = collections.Counter(), collections.Counter()
    refused_close = {3: collections.Counter(), 4: collections.Counter()}
    tally = {"proposals": collections.defaultdict(collections.Counter),
             "distinct trials": collections.defaultdict(collections.Counter)}
    tried, first_offer, closed_from = set(), {}, collections.Counter()
    first4 = None
    events = []
    t0 = time.time()

    def record(closing, verdict, trial):
        for v, k in closing:
            tally["proposals"][k][verdict] += 1
            if trial not in tried:
                tally["distinct trials"][k][verdict] += 1
        tried.add(trial)
    while len(w.knots) < cap and tries < gc.MAX_TRIES:
        tries += 1
        offered = w.pairs(1) if rule in ("open", "disc") else w.pairs()
        if not offered:
            break
        x, y = rng.choice(sorted(offered))
        z = rng.randrange(w.V) if (rng.random() < bias and w.V > 3) else w.V
        t = tuple(sorted((x, y, z)))
        v_before = w.V                                       # before legal() and closings(), which raise it
        if not gc.legal(w, t, rule):
            rej_rule += 1
            continue
        closing = closing_at(w, t)
        would_close = [k for v, k in closing]
        trial = (len(w.knots), t)
        for v, k in closing:
            first_offer.setdefault(v, k)
        w.add(t)
        if not gc.faithful(w, law):
            w.remove(t)                                      # as census.grow: the count stays raised
            rej_faith += 1
            closed_no_faith.update(would_close)
            record(closing, "refused by faithfulness", trial)
            continue
        F, d = None, None
        if depth >= 3:
            F, d, calls = first_short(sorted(w.knots), seed=len(w.knots) * 7919 + seed, near=t, depth=depth,
                                      local=local)
            sat_calls += calls
        if F is not None:
            candidate = [list(u) for u in sorted(w.knots)]
            w.remove(t)
            w.V = v_before                                   # a refusal by a check leaves no unused distinction label
            if d == 3:
                rej3 += 1
            else:
                rej4 += 1
                if first4 is None:
                    first4 = len(w.knots)
            refused_close[d].update(would_close)
            record(closing, VERDICTS[d - 1], trial)
            events.append({"knots": len(w.knots), "knot": list(t), "would close": would_close, "steps": d,
                           "repeat": any(e["knots"] == len(w.knots) and e["knot"] == list(t) for e in events),
                           "shortcut": F, "candidate": candidate})
            continue
        accepted += 1
        tries = 0
        order.append(t)
        closed_ok.update(would_close)
        record(closing, "kept", trial)
        for v, k in closing:
            closed_from[(first_offer[v], k)] += 1
    T = sorted(w.knots)
    closed_v = {v for v in first_offer if w.link_components(v)[2]}
    return {"rule": rule, "bias": bias, "seed": seed, "depth": depth, "local": local, "knots": len(T),
            "stopped before 80 knots": len(T) < gc.N_KNOTS, "accepted": accepted, "refused by the disc rule": rej_rule,
            "refused by faithfulness": rej_faith, "refused at three steps": rej3, "refused at four steps": rej4,
            "knots at the first refusal at four steps": first4,
            "closings by count and verdict": {kind: {str(k): dict(c) for k, c in sorted(tab.items())}
                                              for kind, tab in tally.items()},
            "closed distinctions by first offered count and closing count": {
                f"{a}->{b}": n for (a, b), n in sorted(closed_from.items())},
            "distinctions offered a closing and never closed, by first offered count": dict(sorted(collections.Counter(
                k for v, k in first_offer.items() if v not in closed_v).items())),
            "closings kept by count": dict(sorted(closed_ok.items())),
            "closings refused by faithfulness by count": dict(sorted(closed_no_faith.items())),
            "closings refused at three steps by count": dict(sorted(refused_close[3].items())),
            "closings refused at four steps by count": dict(sorted(refused_close[4].items())),
            "refusals": events, "SAT calls": sat_calls, "faithful at end": gc.faithful(w, law),
            "unused distinction labels": w.V - len({v for u in T for v in u}),
            "seconds": round(time.time() - t0, 1), "T": [list(u) for u in T], "order": [list(u) for u in order]}


def same_base(A, B):
    return sorted(tuple(sorted(t)) for t in A) == sorted(tuple(sorted(t)) for t in B)


def short_or_odd(core):
    return any(k < 6 or k % 2 for k in core["counts of the cycles other than six it uses"])


def read_three(T, seed):
    """a fresh reader's three-step shortcuts of a pattern (every pair three steps apart, a bond of four)"""
    r = kr.Reader(T, seed=seed)
    pairs = r.pairs_at(3)
    return {"pairs": len(pairs), "shortcuts": [[r.V[x], r.V[y]] for x, y in pairs if r.bond4(x, y) is not None]}


def task(args):
    rule, bias, seed, probe, recorded, which = args
    t0 = time.time()
    cap = PROBE_KNOTS if probe else None
    arms = {}
    for depth in SETS[which]["depths"]:
        g = grow_ruled(rule, bias, seed, depth=depth, n_knots=cap)
        g["holds"] = kr.holds(g["T"])
        arms[ARMS[depth]] = g
    out = {"set": which, "rule": rule, "bias": bias, "seed": seed, "arms": arms, "gates": {}}
    checked = [name for name in (ARMS[3], ARMS[4]) if name in arms]
    shapes = [(name, e, eb.shape(e["candidate"])) for name in checked for e in arms[name]["refusals"]]
    out["refused candidates that are even patches"] = [
        {"arm": name, "knots": e["knots"], "knot": e["knot"], "steps": e["steps"]} for name, e, sh in shapes
        if sh["even patch"]]
    out["refused candidates by Euler count"] = {name: dict(sorted(collections.Counter(
        str(sh["euler count"]) for n2, e, sh in shapes if n2 == name).items())) for name in checked}
    if which == "replication":
        g3 = arms[ARMS[3]]
        out["three-step read"] = read_three(g3["T"], seed=seed + 1) if g3["knots"] > 4 else None
    else:
        g, g3 = arms[ARMS[4]], arms[ARMS[3]]
        out["equals the kept-ruler record"] = {
            ARMS[d]: None if (probe or recorded is None) else same_base(arms[ARMS[d]]["T"], recorded[KEPT_ARM[d]])
            for d in (0, 3)}
        out["no refusal at four steps"] = g["refused at four steps"] == 0
        n0 = g["knots at the first refusal at four steps"]
        out["agrees with the three-step arm up to its first refusal at four steps"] = (
            same_base(g["T"], g3["T"]) and g["order"] == g3["order"]) if n0 is None else (
            g["order"][:n0] == g3["order"][:n0])
        if g["knots"] > 4:
            rd = kr.read(g["T"], seed=seed + 1)              # a fresh reader, every pair three and four steps apart
            out["read"] = rd
            mine3 = {tuple(sorted((q["x"], q["y"]))) for q in rd["by steps"]["3"]["shortcuts"]}
            theirs3, n3 = kr.independent_three(g["T"], seed=seed + 2)
            out["gates"]["three-step shortcuts equal the short-cause reader's"] = mine3 == theirs3
            r = kr.Reader(g["T"], seed=seed + 3, pool=50)
            allp = [(r.V[x], r.V[y]) for x, y in r.pairs_at(4)]
            shortp = {(q["x"], q["y"]) for q in rd["by steps"]["4"]["shortcuts"]}
            sample = random.Random(seed + 4).sample(allp, min(4, len(allp)))
            ind = kr.independent_four(g["T"], seed=seed + 5, pairs=sample)
            out["gates"][f"four-step verdicts equal the short-cause reader's on {len(sample)} pairs"] = all(
                ind[tuple(q)] == (tuple(q) in shortp) for q in sample)
        else:
            out["read"] = None
        out["four-step refusal cores"] = [
            dict(kr.core_reading(e["candidate"], e["shortcut"], seed=seed + 6), knots=e["knots"], knot=e["knot"],
                 **{"would close": e["would close"]}) for e in g["refusals"] if e["steps"] == 4]
    for name in arms:
        for e in arms[name]["refusals"]:
            e.pop("candidate")                               # kept only while read; the bases are recorded
    out["peak MiB in the worker"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    out["seconds"] = round(time.time() - t0, 1)
    return out


def load_regimes():
    """the comparison records on the same seeds: the kept-ruler study's free growth and three-step check (gates), and
    the even-count study's even-only growth (its final patterns only)"""
    kept = {(r["rule"], r["bias"], r["seed"]): r for r in json.load(gzip.open(KR_RESULTS, "rt"))}
    even = {(g["bias"], g["seed"]): g for g in json.load(gzip.open(EB_GROWN, "rt"))}
    return kept, even


def counter(d):
    return collections.Counter({int(k): v for k, v in d.items()})


def tallies(gs, kind):
    """pooled closings by count: offered, kept, refused by each test, and the share kept; kind is proposals or distinct
    trials"""
    tab = collections.defaultdict(collections.Counter)
    for g in gs:
        for k, c in g["closings by count and verdict"][kind].items():
            tab[int(k)].update(c)
    return {str(k): dict({v: tab[k][v] for v in VERDICTS}, offered=sum(tab[k].values()),
                         **{"share kept": round(tab[k]["kept"] / sum(tab[k].values()), 3)})
            for k in sorted(tab)}


def four_against_six(gs, kind="distinct trials", seed=BOOT_SEED, draws=BOOT_DRAWS):
    """the share kept at four less the share kept at six, pooled over growths, with a bootstrap over growths (draws in
    which a resampled pool has no closing at four or at six are skipped and counted). Three-way: holds when four is
    higher and the 95% interval lies above zero; fails when four is at most six; inconclusive otherwise"""
    per = []
    for g in gs:
        tab = g["closings by count and verdict"][kind]
        c4, c6 = tab.get("4", {}), tab.get("6", {})
        per.append((c4.get("kept", 0), sum(c4.values()), c6.get("kept", 0), sum(c6.values())))
    K4, N4, K6, N6 = (sum(p[i] for p in per) for i in range(4))
    if not N4 or not N6:
        return {"verdict": "not scored", "kept / offered at four, at six": [[K4, N4], [K6, N6]]}
    rng = random.Random(seed)
    diffs, skipped = [], 0
    for _ in range(draws):
        sample = [per[rng.randrange(len(per))] for _ in per]
        k4, n4, k6, n6 = (sum(p[i] for p in sample) for i in range(4))
        if n4 and n6:
            diffs.append(k4 / n4 - k6 / n6)
        else:
            skipped += 1
    diffs.sort()
    lo, hi = diffs[int(0.025 * len(diffs))], diffs[int(0.975 * len(diffs)) - 1]
    four_higher = K4 * N6 > K6 * N4
    by_growth = collections.Counter(
        "four higher" if a * d > c * b else "six higher" if a * d < c * b else "equal"
        for a, b, c, d in per if b and d)
    return {"verdict": "holds" if (four_higher and lo > 0) else "fails" if not four_higher else "inconclusive",
            "kept / offered at four, at six": [[K4, N4], [K6, N6]],
            "share kept at four, at six": [round(K4 / N4, 3), round(K6 / N6, 3)],
            "difference and its 95% interval": [round(K4 / N4 - K6 / N6, 3), round(lo, 3), round(hi, 3)],
            "bootstrap draws used, skipped": [len(diffs), skipped],
            "share of draws with six at least four": round(sum(1 for x in diffs if x <= 0) / len(diffs), 3),
            "growths with closings offered at both counts, by which kept the larger share": dict(by_growth)}


def closed_end(Ts):
    c = collections.Counter()
    for T in Ts:
        c.update(counter(kr.holds(T)["closed distinctions by count of knots"]))
    return c


def share(c, k):
    n = sum(c.values())
    return round(c[k] / n, 3) if n else None


def strictly_first(c, k):
    return bool(c) and all(c[k] > v for j, v in c.items() if j != k)


def handbuilt_gate():
    """gate (viii): the kept-ruler study's hand-built patterns and the even-count proof's section-6 patch, the reader's
    three- and four-step shortcuts against a truth table's"""
    out = {}
    for name, T in {**kr.HANDBUILT, **SECTION_SIX}.items():
        res = {}
        for d in (3, 4):
            r = kr.Reader(T, seed=1)
            mine = {(r.V[x], r.V[y]) for x, y in r.pairs_at(d) if r.shortcut(x, y, d) is not None}
            res[d] = (sorted(mine), sorted(kr.truth_shortcuts(T, d)))
        out[name] = {"three-step shortcuts (reader, truth table)": res[3], "four-step shortcuts (reader, truth table)": res[4],
                     "faithful": gc.faithful(kr._world(T), "NAE"), "equal": all(a == b for a, b in res.values())}
    return out


def summarise(results, replication, even):
    g, s = {}, {}
    A0, A3, A4 = ARMS[0], ARMS[3], ARMS[4]
    grown = [r for r in results if r["arms"][A4]["knots"] > 4]
    rep = [r for r in replication if r["arms"][A3]["knots"] > 4]
    for d, label in ((0, "(i) with no check"), (3, "(ii) with the three-step check")):
        v = [r["equals the kept-ruler record"][ARMS[d]] for r in results]
        g[f"{label}, the loop reproduces the kept-ruler study's growth knot for knot"] = (
            None if (not v or None in v) else all(v))
    g["(iii) both checks agree with the three-step check up to the first refusal at four steps, and to the end without one"] = all(
        r["agrees with the three-step arm up to its first refusal at four steps"] for r in results)
    g["(iv) every final pattern with both checks is read faithfully and, by a fresh reader, has no shortcut three or four steps apart"] = all(
        r["arms"][A4]["faithful at end"] and (r["read"] is None or not any(
            r["read"]["by steps"][d]["shortcuts"] for d in ("3", "4"))) for r in results)
    g["(v) the short-cause study's reader agrees on every final pattern read (three steps; four sampled four-step pairs)"] = all(
        v for r in results for v in r["gates"].values())
    cores = [c for r in results for c in r["four-step refusal cores"]]
    g["(vi) every core of a refusal at four steps is of a bond the short-cause reader confirms, is minimal, and neither it nor its full set is a weave patch"] = all(
        c["is a bond (short-cause reader)"] and c["minimal"] and not c["core or its full set is a weave patch"]
        for c in cores)
    g["(vii) no refused candidate of either checked arm, in either set, is an even patch (the even-count theorem)"] = not any(
        r["refused candidates that are even patches"] for r in results + replication)
    hb = handbuilt_gate()
    g["(viii) on six hand-built patterns, the reader's three- and four-step shortcuts equal a truth table's"] = all(
        v["equal"] for v in hb.values())
    g["(ix) every final pattern of the second set's three-step arm is read faithfully, with no three-step shortcut by a fresh reader"] = (
        None if not replication else all(r["arms"][A3]["faithful at end"] and (
            r["three-step read"] is None or not r["three-step read"]["shortcuts"]) for r in replication))
    g["all gates"] = all(v for v in g.values() if v is not None) and None not in g.values()
    closed = {name: closed_end([r["arms"][name]["T"] for r in grown]) for name in (A0, A3, A4)}
    closed["even-only rule (final patterns only)"] = closed_end(
        [even[(r["bias"], r["seed"])]["T"] for r in grown if (r["bias"], r["seed"]) in even])
    c3, c4 = closed[A3], closed[A4]
    n3, n4 = sum(c3.values()), sum(c4.values())
    below = bool(n3 and n4) and c4[6] * n3 * 100 < (c3[6] * 100 + 8 * n3) * n4
    s["P1"] = {"holds": (below and strictly_first(c4, 4)) if (n3 and n4) else "not scored",
               "share at six with both checks below the three-step share plus 0.08": below,
               "four strictly the most common count with both checks": strictly_first(c4, 4),
               "closed at six / all closed, both checks and three-step check": [[c4[6], n4], [c3[6], n3]],
               "growths past four knots": len(grown)}
    refused4 = collections.Counter()
    for r in grown:
        for k, c in r["arms"][A4]["closings by count and verdict"]["distinct trials"].items():
            refused4[int(k)] += c.get("refused at four steps", 0)
    odd7 = sum(v for k, v in refused4.items() if k >= 7 and k % 2)
    low = refused4[4] + refused4[5]
    s["P2"] = {"holds": (odd7 > low) if sum(refused4.values()) else "not scored",
               "closings refused at four steps, distinct trials, by count": dict(sorted(
                   (k, v) for k, v in refused4.items() if v)),
               "at odd counts of seven or more; at four and five": [odd7, low],
               "per proposal, by count": dict(sorted(sum((counter(r["arms"][A4]["closings refused at four steps by count"])
                                                         for r in grown), collections.Counter()).items()))}
    s["P3"] = four_against_six([r["arms"][A4] for r in grown])
    s["P3 repeated on the second set (three-step check)"] = (
        four_against_six([r["arms"][A3] for r in rep]) if rep else {"verdict": "not run"})
    both = [s["P3"]["verdict"], s["P3 repeated on the second set (three-step check)"]["verdict"]]
    s["P3 overall (holds in both sets; fails in either)"] = (
        "fails" if "fails" in both else "holds" if both == ["holds", "holds"] else
        "not scored" if "not scored" in both else "not run" if "not run" in both else "inconclusive")
    s["P4"] = {"holds": all(short_or_odd(c) for c in cores) if cores else "not scored",
               "four-step refusal cores": len(cores),
               "not using a cycle of fewer than six or of an odd count": sum(1 for c in cores if not short_or_odd(c)),
               "counts of the cycles other than six used": dict(sorted(collections.Counter(
                   k for c in cores for k in c["counts of the cycles other than six it uses"]).items())),
               "first": [{"bias": r["bias"], "seed": r["seed"], "knot": c["knot"], "used": c["used"],
                          "counts": c["counts of the cycles other than six it uses"]}
                         for r in results for c in r["four-step refusal cores"] if not short_or_odd(c)][:5]}

    def firsts(gs):
        c = collections.Counter()
        for gg in gs:
            c.update(gg["closed distinctions by first offered count and closing count"])
        return dict(sorted(c.items(), key=lambda kv: tuple(int(x) for x in kv[0].split("->"))))

    def never(gs):
        c = collections.Counter()
        for gg in gs:
            c.update(counter(gg["distinctions offered a closing and never closed, by first offered count"]))
        return dict(sorted(c.items()))
    s["P5 (measured): the regimes on the same growths"] = {
        "closed distinctions by count of knots": {n: dict(sorted(c.items())) for n, c in closed.items()},
        "share at six": {n: share(c, 6) for n, c in closed.items()},
        "share at four": {n: share(c, 4) for n, c in closed.items()},
        "is six typical: four strictly first, and six under a third (integer test)": {
            n: [strictly_first(c, 4), 3 * c[6] < sum(c.values())] for n, c in closed.items()},
        "even-only rule on all its growths of these seeds (none closes at four knots)": dict(sorted(closed_end(
            [even[(r["bias"], r["seed"])]["T"] for r in results if (r["bias"], r["seed"]) in even]).items())),
        "closings by count, distinct trials": {n: tallies([r["arms"][n] for r in grown], "distinct trials")
                                               for n in (A0, A3, A4)},
        "closings by count, proposals": {n: tallies([r["arms"][n] for r in grown], "proposals") for n in (A0, A3, A4)},
        "four against six, distinct trials, by arm": {n: four_against_six([r["arms"][n] for r in grown])
                                                      for n in (A0, A3)},
        "four against six, proposals, both checks": four_against_six([r["arms"][A4] for r in grown], kind="proposals"),
        "closed distinctions by first offered count -> closing count": {n: firsts([r["arms"][n] for r in grown])
                                                                        for n in (A0, A3, A4)},
        "distinctions offered a closing and never closed, by first offered count": {
            n: never([r["arms"][n] for r in grown]) for n in (A0, A3, A4)}}
    if rep:
        s["P5 (measured): the second set (seeds 100-139)"] = {
            "growths; grown past four knots": [len(replication), len(rep)],
            "closed distinctions by count of knots": {n: dict(sorted(closed_end([r["arms"][n]["T"] for r in rep]).items()))
                                                      for n in (A0, A3)},
            "closings by count, distinct trials": {n: tallies([r["arms"][n] for r in rep], "distinct trials")
                                                   for n in (A0, A3)},
            "four against six, distinct trials, free growth": four_against_six([r["arms"][A0] for r in rep]),
            "closed distinctions by first offered count -> closing count": {n: firsts([r["arms"][n] for r in rep])
                                                                            for n in (A0, A3)}}
    table = {}
    for bias in sorted({r["bias"] for r in results}):
        rr = [r for r in results if r["bias"] == bias]
        gg = [r for r in rr if r["arms"][A4]["knots"] > 4]

        def tot(f):
            return sum(f(r) for r in gg)
        table[str(bias)] = {
            "growths; grown past four knots": [len(rr), len(gg)],
            "stopped before 80 knots (past four knots), by arm": {
                n: sum(r["arms"][n]["stopped before 80 knots"] for r in gg) for n in (A0, A3, A4)},
            "growths with a refusal at four steps": sum(1 for r in gg if not r["no refusal at four steps"]),
            "refused by the disc rule / faithfulness / at three steps / at four steps, both checks": [
                tot(lambda r: r["arms"][A4]["refused by the disc rule"]),
                tot(lambda r: r["arms"][A4]["refused by faithfulness"]),
                tot(lambda r: r["arms"][A4]["refused at three steps"]),
                tot(lambda r: r["arms"][A4]["refused at four steps"])],
            "refusals at four steps that close nothing; repeats": [
                tot(lambda r: sum(1 for e in r["arms"][A4]["refusals"] if e["steps"] == 4 and not e["would close"])),
                tot(lambda r: sum(1 for e in r["arms"][A4]["refusals"] if e["steps"] == 4 and e["repeat"]))],
            "closed distinctions at the end, by arm": {
                n: dict(sorted(closed_end([r["arms"][n]["T"] for r in gg]).items())) for n in (A0, A3, A4)},
            "distinctions at a cycle of fewer than six; of them with every co-knotted distinction closed": [
                tot(lambda r: len(kr.short_cycles(r["arms"][A4]["T"]))),
                tot(lambda r: sum(1 for c in kr.short_cycles(r["arms"][A4]["T"]) if c["co-knotted on the selvage"] == 0))],
            "pairs three / four steps apart on the final patterns": [
                tot(lambda r: r["read"]["by steps"]["3"]["pairs"] if r["read"] else 0),
                tot(lambda r: r["read"]["by steps"]["4"]["pairs"] if r["read"] else 0)],
            "refused candidates by Euler count, by check (a check: 1, or 2 for a pattern with no selvage)": {
                n: dict(sorted(sum((collections.Counter(r["refused candidates by Euler count"][n]) for r in gg),
                                   collections.Counter()).items())) for n in (A3, A4)},
            "seconds of the growths with both checks, mean / most": [
                round(tot(lambda r: r["arms"][A4]["seconds"]) / max(1, len(gg)), 1),
                max([r["arms"][A4]["seconds"] for r in gg], default=0)]}
    s["P6 (measured): by closing bias"] = table
    s["gate (viii) patterns"] = hb
    return g, s


def load_set(out, which):
    part, full = out / f"{SETS[which]['file']}.jsonl", out / f"{SETS[which]['file']}.json.gz"
    if full.exists():
        return json.load(gzip.open(full, "rt"))
    if part.exists():
        return [json.loads(line) for line in part.read_text().splitlines() if line.strip()]
    return []


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--set", choices=sorted(SETS), default="population")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--seeds", default=None, help="a probe's seeds, lo-hi")
    ap.add_argument("--biases", default=None, help="a probe's closing biases")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--summarise-only", action="store_true")
    ap.add_argument("--time-one", default=None)
    ap.add_argument("--local", type=int, default=None)
    a = ap.parse_args()
    if a.time_one:
        b, sd = a.time_one.split(",")
        g = grow_ruled("disc", float(b), int(sd), depth=4, local=a.local)
        print({k: v for k, v in g.items() if k not in ("refusals", "T", "order")})
        return
    out = Path(a.out)
    kept, even = load_regimes()
    if not a.summarise_only:
        spec = SETS[a.set]
        seeds = spec["seeds"] if a.seeds is None else range(int(a.seeds.split("-")[0]), int(a.seeds.split("-")[1]) + 1)
        biases = spec["biases"] if a.biases is None else tuple(float(b) for b in a.biases.split(","))
        part = out / f"{spec['file']}.jsonl"
        done = {(r["rule"], r["bias"], r["seed"]) for r in load_set(out, a.set)}
        jobs = []
        for b in biases:                                     # closing bias 0.6 first: its growths are the longest
            for seed in seeds:
                if ("disc", b, seed) in done:
                    continue
                rec = kept.get(("disc", b, seed))
                jobs.append(("disc", b, seed, a.probe, None if rec is None else {
                    name: rec[name]["T"] for name in KEPT_ARM.values()}, a.set))
        print(f"{a.set}: {len(jobs)} tasks to run, {len(done)} already done", flush=True)
        t0 = time.time()
        with Pool(a.workers) as pool:
            for res in pool.imap_unordered(task, jobs):
                arm = res["arms"].get(ARMS[4]) or res["arms"][ARMS[3]]
                print(f"{res['set']} b={res['bias']} seed={res['seed']}: {arm['knots']} knots, refused at three "
                      f"steps {arm['refused at three steps']}, at four {arm['refused at four steps']}; closed "
                      f"{arm['holds']['closed distinctions by count of knots']}; equal to the record "
                      f"{res.get('equals the kept-ruler record')}; gates {all(res['gates'].values())}; "
                      f"{res['seconds']}s ({arm['seconds']}s for the longest arm), {res['peak MiB in the worker']} MiB",
                      flush=True)
                with open(part, "a") as fh:
                    fh.write(json.dumps(res) + "\n")
        print(f"done in {round(time.time() - t0, 1)}s (wall), peak "
              f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MiB in the parent", flush=True)
        results = load_set(out, a.set)
        if not a.probe and len(results) == len(seeds) * len(biases):
            results.sort(key=lambda r: (r["bias"], r["seed"]))
            with gzip.open(out / f"{spec['file']}.json.gz", "wt") as fh:
                json.dump(results, fh)
            part.unlink()
        if not a.probe:
            return
    results = load_set(out, "population")
    replication = load_set(out, "replication")
    results.sort(key=lambda r: (r["bias"], r["seed"]))
    replication.sort(key=lambda r: (r["bias"], r["seed"]))
    g, s = summarise(results, replication, even)
    if a.probe:
        print(json.dumps({"gates": g, "P1": s["P1"], "P2": s["P2"], "P3": s["P3"]}, indent=1))
        return
    s["population tasks; second-set tasks"] = [len(results), len(replication)]
    (out / "gates.json").write_text(json.dumps(g, indent=1) + "\n")
    (out / "summary.json").write_text(json.dumps(s, indent=1) + "\n")


if __name__ == "__main__":
    main()
