"""Level two on a jointly allowed birth (DEEPER-RULES-20261214-001).

Base: a level-one tape from THREE-INPUTS (prelude, contributions, common births, probe P), 2^k matched histories. Level
two: in every history pay P where it is legal and a fixed rival R (legal in every history) where it is not; both issue
the same six names, so names stay matched. Then common births, each legal in every history, drawn by a structured random
rule (two names issued by one birth with chance 0.7, else a uniform pair). After every birth every pair of live names
gets its legality pattern over the 2^k histories, read as a rule in the contributions' "wide" values (way A = wide).
Recorded per pattern: whether it is monotone (switching a contribution to wide never removes legality), and, for a
monotone rule, its prime clauses (the minimal sets of contributions of which at least one must be wide). On one shared
sequence the rules seen were an "or" (one clause) and an "and" of two "or"s on disjoint sets (two clauses). A rule with
three or more prime clauses, clauses that share a contribution, or no monotone reading is new.
"""
import json, os, random, sys, signal
from collections import Counter
from itertools import combinations

ENGINE = os.environ.get("ENGINE", "ref")


def make_world():
    if ENGINE == "law3":
        from engine import World
        return World()
    from ref_engine import RefWorld
    return RefWorld()


def build(prelude, contrib, tape):
    """The 2^k histories of a THREE-INPUTS tape (variation B), with name maps and the next free name."""
    k = len(contrib)
    issued = {i: tuple(range(9 + 6 * i, 15 + 6 * i)) for i in range(len(prelude))}
    sixes = [issued[i] for i in contrib]
    base = 9 + 6 * len(prelude)
    v1 = [base + 12 * j for j in range(k)]
    W, M = [], []
    for idx in range(1 << k):
        w = make_world(); m = 9
        for x, y in prelude:
            w.pay(x, y, tuple(range(m, m + 6))); m += 6
        sw = {}
        for j in range(k):
            u = sixes[j]; b = (idx >> j) & 1
            w.pay(u[0], u[1], tuple(range(m, m + 6))); m += 6
            w.pay(*((u[2], u[3]) if not b else (u[2], v1[j])), tuple(range(m, m + 6))); m += 6
            if b:
                sw[u[3]] = v1[j]; sw[v1[j]] = u[3]
        W.append(w); M.append((lambda s: (lambda q: s.get(q, q)))(sw))
    nn = base + 12 * k
    for x, y in tape:
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(len(W)):
            W[i].pay(M[i](x), M[i](y), V)
    return W, M, nn


def legal(W, M, i, x, y):
    a, b = W[i].where.get(M[i](x)), W[i].where.get(M[i](y))
    return a is not None and a == b


_cache = {}


def analyse(bits, k):
    """Return (monotone, prime clauses as tuples of contribution indices) for a pattern over ways (bit j of the index
    = contribution j took way B)."""
    key = tuple(bits)
    if key in _cache:
        return _cache[key]
    n = 1 << k
    f = lambda wide: bits[(n - 1) ^ wide]  # wide mask -> legality
    mono = all(f(wm) <= f(wm | (1 << j)) for wm in range(n) for j in range(k) if not wm >> j & 1)
    clauses = []
    if mono:
        forcing = []
        for T in range(n):  # T forces 0 when every contribution in T is narrow
            if all(f(wm) == 0 for wm in range(n) if not wm & T):
                forcing.append(T)
        for T in forcing:
            if not any(S != T and S & T == S for S in forcing):
                clauses.append(tuple(j for j in range(k) if T >> j & 1))
    _cache[key] = (mono, clauses)
    return _cache[key]


def closure_names(base):
    k = len(base["contrib"]); start = 9 + 6 * len(base["prelude"])
    out = set()
    for j, i in enumerate(base["contrib"]):
        out |= set(range(9 + 6 * i, 15 + 6 * i)) | set(range(start + 12 * j, start + 12 * j + 12))
    return out


SKIP = set()


LIVE_EVERYWHERE = os.environ.get("LIVE_EVERYWHERE", "1") == "1"


def survey(W, M, k):
    """Patterns of pairs of names outside SKIP. With LIVE_EVERYWHERE (the default since the advisor's check), only names
    unpaid in every history are read, so a pair is never counted as refused merely because the paying rule spent one of
    its names in some histories."""
    names = [nm for nm in W[0].where if nm not in SKIP]
    if LIVE_EVERYWHERE:
        names = [nm for nm in names if all(M[i](nm) in W[i].where for i in range(len(W)))]
    groups = {}
    for nm in names:
        groups.setdefault(tuple(W[i].where.get(M[i](nm)) for i in range(len(W))), []).append(nm)
    items = list(groups.items())
    found = []
    for a in range(len(items)):
        for b in range(a, len(items)):
            ka, na = items[a]; kb, nb = items[b]
            if a == b and len(na) < 2:
                continue
            bits = [int(ka[i] is not None and ka[i] == kb[i]) for i in range(len(W))]
            if len(set(bits)) == 1:
                continue
            mono, clauses = analyse(bits, k)
            found.append({"pair": [na[0], na[1]] if a == b else [na[0], nb[0]], "bits": bits, "monotone": mono,
                          "clauses": clauses})
    return found


def novel(rule):
    if not rule["monotone"]:
        return True
    cl = rule["clauses"]
    if len(cl) >= 3:
        return True
    return len(cl) == 2 and set(cl[0]) & set(cl[1])


def origin_group(n):
    return 0 if n <= 8 else (n - 9) // 6 + 1


def trial(rng, base, rival, follow, inside=0.7):
    W, M, nn = build(base["prelude"], base["contrib"], base["tape"])
    k = len(base["contrib"]); P = tuple(base["probe"])
    V = tuple(range(nn, nn + 6)); nn += 6
    paidP = []
    for i in range(len(W)):
        if legal(W, M, i, *P):
            W[i].pay(M[i](P[0]), M[i](P[1]), V); paidP.append(1)
        else:
            W[i].pay(M[i](rival[0]), M[i](rival[1]), V); paidP.append(0)
    rec = {"rival": list(rival), "births": [], "novel": None, "kinds": Counter()}

    def look(step):
        for r in survey(W, M, k):
            kind = "not monotone" if not r["monotone"] else "%d clause(s)" % len(r["clauses"])
            rec["kinds"][kind] += 1
            if rec["novel"] is None and novel(r):
                rec["novel"] = {"step": step, **r}

    look(0)
    for step in range(follow):
        if rec["novel"]:
            break
        cand = list(W[0].where)
        pairs = []
        if rng.random() < inside:
            groups = {}
            for nm in cand:
                groups.setdefault(origin_group(nm), []).append(nm)
            gs = [g for g in groups.values() if len(g) >= 2]
            rng.shuffle(gs)
            for g in gs:
                pairs = [(x, y) for a, x in enumerate(g) for y in g[a + 1:]
                         if all(legal(W, M, i, x, y) for i in range(len(W)))]
                if pairs:
                    break
        if not pairs:
            pairs = [(x, y) for a, x in enumerate(cand) for y in cand[a + 1:]
                     if all(legal(W, M, i, x, y) for i in range(len(W)))]
        if not pairs:
            rec["stopped"] = "no common legal pair"; break
        x, y = pairs[rng.randrange(len(pairs))]
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(len(W)):
            W[i].pay(M[i](x), M[i](y), V)
        rec["births"].append([x, y])
        look(step + 1)
    rec["kinds"] = dict(rec["kinds"])
    return rec


def rivals(base, limit):
    W, M, nn = build(base["prelude"], base["contrib"], base["tape"])
    names = list(W[0].where)
    out = [(x, y) for a, x in enumerate(names) for y in names[a + 1:]
           if all(legal(W, M, i, x, y) for i in range(len(W))) and set((x, y)) != set(base["probe"])]
    return out[:limit] if limit else out


if __name__ == "__main__":
    src, key, seed, n_rivals, trials, follow = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
    data = json.load(open(src))
    base = data[key] if isinstance(data, dict) else next(r for r in data if str(r["k"]) == key)
    base = {"prelude": [tuple(p) for p in base["prelude"]], "contrib": base.get("contrib") or
            [(s - 9) // 6 for s in base["contrib_sixes"]], "tape": [tuple(p) for p in base["tape"]],
            "probe": base["probe"]}
    rng = random.Random(seed)
    if os.environ.get("OUTSIDE", "1") == "1":
        SKIP.update(closure_names(base))
    cands = rivals(base, 0)
    rng.shuffle(cands)
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError()))
    results = []; total = Counter()
    for rv in cands[:n_rivals]:
        for t in range(trials):
            signal.alarm(int(os.environ.get("TRIAL_SECONDS", "30")))
            try:
                r = trial(rng, base, rv, follow)
            except TimeoutError:
                total["over time cap"] += 1; continue
            except Exception as e:
                total[type(e).__name__] += 1; continue
            finally:
                signal.alarm(0)
            total["completed"] += 1
            for kk, vv in r["kinds"].items():
                total["pattern-steps: " + kk] += vv
            if r["novel"]:
                total["trials with a new rule"] += 1
                results.append(r)
    out = {"source": src, "base": key, "seed": seed, "rivals_available": len(cands), "rivals_tried": min(n_rivals, len(cands)),
           "trials_per_rival": trials, "follow": follow, "engine": ENGINE, "outside_only": bool(SKIP), "totals": dict(total), "witnesses": results[:20]}
    tag = os.path.basename(src).replace(".json", "")
    json.dump(out, open(f"../results/depth_{ENGINE}_{tag}_{key}_{seed}.json", "w"))
    print(json.dumps({x: out[x] for x in out if x != "witnesses"}))
    for r in results[:3]:
        print(json.dumps({"rival": r["rival"], "births": r["births"], "novel": r["novel"]}))
