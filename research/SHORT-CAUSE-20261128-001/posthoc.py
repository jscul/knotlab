"""posthoc.py: readings added after the short-cause run (SHORT-CAUSE-20261128-001; not frozen, README "After the
run").

The frozen run stored each shortcut core's knots but only the null cores' readings. This script rebuilds the null cores
exactly as the run found them (first excluded pattern of the stored bond, deletion in the knots' order), checks that
they give the stored readings, and then reads one more departure on shortcut and null cores alike: the core holds all
three pairs of a knot of the base but not that knot (the frozen "triple with no knot" counted only triples that no knot
of the base holds), and the base's departures read with cycles of fewer than six knots around a distinction whether or
not it branches. It also compares disc bases with and without shortcuts, counts gate (iii)'s capped cores by rule and
P1's cores on the base seen before the freeze.
    posthoc.py            (writes posthoc.json beside it)
"""
import collections
import gzip
import itertools
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shortcause as sc                                    # noqa: E402


def lacked_knots(K, T):
    """the knots of the base whose three pairs the core's knots hold, the core lacking the knot itself"""
    pairs = {frozenset(e) for t in K for e in itertools.combinations(t, 2)}
    ks = {tuple(sorted(t)) for t in K}
    return [t for t in T if t not in ks and all(frozenset(e) in pairs for e in itertools.combinations(t, 2))]


def uses_short_group(K, h):
    """corrected after referee R1: two or more of the core's knots in one group of a distinction, that group itself a
    closed cycle of fewer than six knots (a split distinction's other groups lend it nothing)"""
    at = collections.defaultdict(list)
    for t in K:
        for z in t:
            at[z].append(tuple(sorted(t)))
    for z, ks in at.items():
        groups = collections.defaultdict(list)
        for t in ks:
            groups[h.group_of[(z, t)]].append(t)
        for gid, gk in groups.items():
            if len(gk) < 2:
                continue
            full = [t for t in h.T if z in t and h.group_of.get((z, t)) == gid]
            link = collections.defaultdict(set)
            for t in full:
                a, b = [w for w in t if w != z]
                link[a].add(b)
                link[b].add(a)
            if len(full) < 6 and all(len(v) == 2 for v in link.values()):
                return True
    return False


def short_rounds(T):
    """for each distinction z, the cycles of fewer than six knots around it: rows of knots at z, each sharing a pair
    through z with the next and closing, read in z's link (whether or not z also has a pair in three knots or is
    split); returned as sets of knots"""
    at = collections.defaultdict(list)
    for t in T:
        for z in t:
            at[z].append(t)
    out = collections.defaultdict(list)
    for z, ks in at.items():
        edge = {}
        nbr = collections.defaultdict(set)
        for t in ks:
            a, b = [w for w in t if w != z]
            edge[frozenset((a, b))] = t
            nbr[a].add(b)
            nbr[b].add(a)
        seen = set()
        for s in nbr:
            stack = [(s, (s,))]
            while stack:
                v, path = stack.pop()
                for w in nbr[v]:
                    if w == s and len(path) >= 3:
                        cyc = frozenset(edge[frozenset((path[i], path[(i + 1) % len(path)]))] for i in range(len(path)))
                        if cyc not in seen:
                            seen.add(cyc)
                            out[z].append(cyc)
                    elif w not in path and w > s and len(path) < 5:
                        stack.append((w, path + (w,)))
    return out


def uses_short_round(K, rounds):
    """two or more of the core's knots on one cycle of fewer than six knots around a distinction"""
    ks = {tuple(sorted(t)) for t in K}
    return any(len(c & ks) >= 2 for z in {x for t in ks for x in t} for c in rounds.get(z, ()))


def main():
    t0 = time.time()
    rows = [json.loads(l) for l in gzip.open(HERE / "rows.jsonl.gz", "rt")]
    nulls = [json.loads(l) for l in gzip.open(HERE / "null.jsonl.gz", "rt")]
    census = json.load(open(sc.CENSUS))
    runs = {(r["rule"], r["bias"], r["seed"]): r for r in census["runs"] if r["law"] in ("NAE", "nae")}
    out = {"note": "read after the run; not frozen"}
    bases, holds = {}, {}

    def base_of(key):
        if key not in bases:
            bases[key] = sc.Base(runs[key]["T"], seed=runs[key]["seed"])
            holds[key] = sc.BaseHolds(bases[key].T)
        return bases[key], holds[key]

    # null cores rebuilt and checked against the stored readings
    rebuilt, agree = [], 0
    for n in nulls:
        key = (n["rule"], n["bias"], n["seed"])
        base, h = base_of(key)
        B = tuple(n["bond"])
        vals = base.excluded(B)[0]
        K, minimal = base.core(B, vals, 0)
        Vk = sorted({z for t in K for z in t})
        same = h.used(K) == n["used"] and h.present(Vk) == n["present"] and minimal
        agree += same
        rebuilt.append((n, K))
    out["null cores rebuilt, readings equal to the run's and minimal"] = [agree, len(nulls)]

    table = {}
    for rule in ("free", "open", "disc"):
        sh = [(r, r["bonds"][0]["cores"][0]) for r in rows if r["rule"] == rule and r["steps"] == 3]
        nn = [(n, K) for n, K in rebuilt if n["rule"] == rule]

        def lacks(key, K):
            return bool(lacked_knots([tuple(t) for t in K], base_of(key)[0].T))
        s_l = sum(lacks((r["rule"], r["bias"], r["seed"]), c["knots"]) for r, c in sh)
        n_l = sum(lacks((n["rule"], n["bias"], n["seed"]), K) for n, K in nn)
        s_none = [(r, c) for r, c in sh if not c["used"]]
        s_none_l = sum(lacks((r["rule"], r["bias"], r["seed"]), c["knots"]) for r, c in s_none)
        n_none = [(n, K) for n, K in nn if not n["used"]]
        n_none_l = sum(lacks((n["rule"], n["bias"], n["seed"]), K) for n, K in n_none)
        table[rule] = {
            "cores holding a base knot's three pairs without the knot: shortcut / null": [s_l, n_l],
            "counts (shortcut cores, null cores)": [len(sh), len(nn)],
            "cores using none of the five frozen departures: shortcut / null": [len(s_none), len(n_none)],
            "of those, holding a base knot's three pairs without it: shortcut / null": [s_none_l, n_none_l]}
    out["after the run, by rule (first bond, first order)"] = table

    # the base's own departures read with cycles around a distinction whether or not it branches: two knots on a cycle
    # of fewer than six knots around a distinction, a triple with no knot, an unfilled cycle (the literature's failures
    # of a systolic base: local six-largeness, flagness, simple connection)
    rounds = {}
    out["uses a base departure: two knots on a cycle of fewer than six around a distinction, a triple with no knot, or an unfilled cycle"] = {}
    out["two knots on a cycle of fewer than six around a distinction: shortcut / null"] = {}
    for rule in ("free", "open", "disc"):
        sc_all = [(r, c) for r in rows if r["rule"] == rule and r["steps"] == 3
                  for bi, b in enumerate(r["bonds"]) for c in b["cores"] if rule == "disc" or bi == 0]
        nn = [(n, K) for n, K in rebuilt if n["rule"] == rule]

        def rnd(key, K):
            if key not in rounds:
                rounds[key] = short_rounds(base_of(key)[0].T)
            return uses_short_round([tuple(t) for t in K], rounds[key])

        def base_dep(key, used, K):
            return rnd(key, K) or bool(set(used) & {"uses a triple with no knot", "goes around an unfilled cycle"})
        out["two knots on a cycle of fewer than six around a distinction: shortcut / null"][rule] = [
            sum(rnd((r["rule"], r["bias"], r["seed"]), c["knots"]) for r, c in sc_all), len(sc_all),
            sum(rnd((n["rule"], n["bias"], n["seed"]), K) for n, K in nn), len(nn)]
        out["uses a base departure: two knots on a cycle of fewer than six around a distinction, a triple with no knot, or an unfilled cycle"][rule] = {
            "shortcut cores (every core read)": [sum(base_dep((r["rule"], r["bias"], r["seed"]), c["used"], c["knots"])
                                                     for r, c in sc_all), len(sc_all)],
            "null cores": [sum(base_dep((n["rule"], n["bias"], n["seed"]), n["used"], K) for n, K in nn), len(nn)]}

    # referee R1's correction of the frozen label at split distinctions: the short cycle read in the core's own group
    corr = {}
    for rule in ("free", "open", "disc"):
        sh = [(r, r["bonds"][0]["cores"]) for r in rows if r["rule"] == rule and r["steps"] == 3]
        nn = [(n, K) for n, K in rebuilt if n["rule"] == rule]

        def grp(key, K):
            return uses_short_group([tuple(t) for t in K], base_of(key)[1])

        def used_corr(key, c):
            u = set(c["used"]) - {"uses a cycle under six"}
            if grp(key, c["knots"]):
                u.add("uses a cycle under six")
            return u
        corr[rule] = {
            "uses a cycle under six, corrected: shortcut / null": [
                sum(grp((r["rule"], r["bias"], r["seed"]), cs[0]["knots"]) for r, cs in sh),
                sum(grp((n["rule"], n["bias"], n["seed"]), K) for n, K in nn)],
            "the two orders' cores use the same departures, corrected": sum(
                used_corr((r["rule"], r["bias"], r["seed"]), cs[0]) == used_corr((r["rule"], r["bias"], r["seed"]), cs[1])
                for r, cs in sh)}
    out["referee R1: the short-cycle label read in the core's own group (frozen outputs unchanged)"] = corr

    # every disc core (every bond, both orders), the same reading
    dc = [(r, c) for r in rows if r["rule"] == "disc" and r["steps"] == 3 for b in r["bonds"] for c in b["cores"]]
    out["disc rule, every core of every bond: holding a base knot's three pairs without it"] = [
        sum(bool(lacked_knots([tuple(t) for t in c["knots"]], base_of(("disc", r["bias"], r["seed"]))[0].T))
            for r, c in dc), len(dc)]

    # disc bases: whether a base has a three-step shortcut, against whether it has a distinction at a cycle under six
    bb = json.load(open(HERE / "bases.json"))
    cross = collections.Counter()
    per = []
    for x in bb:
        if x["rule"] != "disc":
            continue
        h = base_of(("disc", x["bias"], x["seed"]))[1]
        under = sum("cycle under six" in h.labels[z] for z in h.labels)
        short = x["counts"].get("shortcuts at 3", 0)
        cross[f"shortcuts {'yes' if short else 'no'}, a cycle under six {'yes' if under else 'no'}"] += 1
        per.append([x["bias"], x["seed"], under, short])
    out["disc bases: a three-step shortcut against a distinction at a cycle under six"] = dict(sorted(cross.items()))
    out["disc bases: bias, seed, distinctions at a cycle under six, three-step shortcuts"] = per

    # gate (iii)'s capped cores by rule, and P1 on the base seen before the freeze
    cores = [(r, c) for r in rows for b in r["bonds"] for c in b["cores"]]
    out["gate (iii) cores at the cap (only the largest set between tested), by rule: capped / cores"] = {
        rule: [sum(c["gap above the cap"] for r, c in cores if r["rule"] == rule),
               sum(1 for r, c in cores if r["rule"] == rule)] for rule in ("free", "open", "disc")}
    seen = sc.seen_disc(list(runs.values()))
    sr = [r for r in rows if r["rule"] == "disc" and (r["bias"], r["seed"]) == seen]
    out["P1 on the disc base seen before the freeze: shortcut pairs, bonds, cores"] = [
        len(sr), sum(len(r["bonds"]) for r in sr), sum(2 * len(r["bonds"]) for r in sr)]
    out["seconds"] = round(time.time() - t0, 1)
    (HERE / "posthoc.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
