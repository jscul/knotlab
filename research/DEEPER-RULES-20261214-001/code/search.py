"""Search for a later birth whose legality needs k contributions (THREE-INPUTS-20261214-001).

Seed names 1-8. Contribution j is the six issued by the seed birth (2j-1, 2j); with k = 3 the seed keeps 7 and 8 as
spares. Each contribution is grown two ways by two births inside it: A pays (u1, u2) then (u3, u4); B pays (u1, u2) then
(u3, v1), v1 the first name of the six issued by (u1, u2), with u4 and v1 swapped to match names. That gives 2^k
matched histories. Then common births: each is drawn uniformly among pairs that are legal in every history, among the
live names outside the contributions' interiors (a contribution may pay only its u5 and u6 outward), so each
contribution keeps exactly its two inside births. After every birth, each pair of live names gets its legality pattern
over the 2^k histories, and the inputs it depends on essentially are counted. A pattern with k essential inputs is a
witness. Legality is part membership (complete menus).
"""
import json, os, random, sys
from itertools import product
from engine import World
from law3 import TooBig

ENGINE = os.environ.get("ENGINE", "law3")


def make_world():
    if ENGINE == "law3":
        return World()
    from ref_engine import RefWorld
    return RefWorld()


def essential(bits, k):
    """bits[i] for i = sum(a_j << j); return the set of essential inputs."""
    return {j for j in range(k) if any(bits[i] != bits[i ^ (1 << j)] for i in range(1 << k))}


def monotone_dirs(bits, k):
    """For each input, +1 if switching it to way B never removes legality, -1 if never adds, 0 if constant, None if both."""
    out = []
    for j in range(k):
        up = any(bits[i] < bits[i | (1 << j)] for i in range(1 << k) if not i >> j & 1)
        down = any(bits[i] > bits[i | (1 << j)] for i in range(1 << k) if not i >> j & 1)
        out.append(None if up and down else (1 if up else (-1 if down else 0)))
    return out


def setup(k):
    """Return the 2^k worlds, their name maps, the next free name, the interiors and the outward names."""
    rows = [(2 * j + 1, 2 * j + 2) for j in range(k)]
    sixes = [tuple(range(9 + 6 * j, 15 + 6 * j)) for j in range(k)]
    nxt = 9 + 6 * k
    v1 = [nxt + 12 * j for j in range(k)]  # first name issued inside contribution j
    worlds, maps = [], []
    for ways in product((0, 1), repeat=k):
        idx = sum(a << j for j, a in enumerate(ways))
        w = make_world(); n = 9
        for x, y in rows:
            w.pay(x, y, tuple(range(n, n + 6))); n += 6
        sw = {}
        for j, a in enumerate(ways):
            u = sixes[j]
            w.pay(u[0], u[1], tuple(range(n, n + 6))); n += 6
            second = (u[2], u[3]) if a == 0 else (u[2], v1[j])
            w.pay(*second, tuple(range(n, n + 6))); n += 6
            if a:
                sw[u[3]] = v1[j]; sw[v1[j]] = u[3]
        worlds.append((idx, w, sw))
    worlds.sort(key=lambda t: t[0])
    W = [w for _, w, _ in worlds]
    M = [(lambda s: (lambda m: s.get(m, m)))(sw) for _, _, sw in worlds]
    interior = set()
    for j in range(k):
        interior |= set(sixes[j][:4]) | set(range(v1[j], v1[j] + 12))
    outward = {sixes[j][4] for j in range(k)} | {sixes[j][5] for j in range(k)}
    return W, M, nxt + 12 * k, interior, outward


def survey(W, M, k, skip=frozenset()):
    """Patterns of pairs of live names outside `skip` (the contributions' own names)."""
    names = [n for n in W[0].where if n not in skip]
    key = {n: tuple(W[i].where.get(M[i](n)) for i in range(len(W))) for n in names}
    groups = {}
    for n in names:
        groups.setdefault(key[n], []).append(n)
    items = list(groups.items())
    best = []
    for a in range(len(items)):
        for b in range(a, len(items)):
            ka, na = items[a]; kb, nb = items[b]
            if a == b and len(na) < 2:
                continue
            bits = [int(ka[i] is not None and ka[i] == kb[i]) for i in range(len(W))]
            e = essential(bits, k)
            pair = (na[0], na[1]) if a == b else (na[0], nb[0])
            best.append((len(e), bits, pair, monotone_dirs(bits, k)))
    return best


def origin_group(n):
    return 0 if n <= 8 else (n - 9) // 6 + 1


def trial(rng, k, follow, aimed, inside=0.7):
    """Phase 1 pays every outward name to an outward name of another contribution (random pairing, legal in all).
    Phase 2 makes `follow` common births: with chance `inside`, two live names issued by one birth (or the seed), else
    a uniform pair; always legal in every history and outside the interiors."""
    W, M, nn, interior, outward = setup(k)
    rec = {"births": [], "max_essential": 0, "witness": None, "nonmonotone": 0}

    def ok(x, y):
        return all(W[i].where.get(M[i](x)) is not None and W[i].where.get(M[i](x)) == W[i].where.get(M[i](y))
                   for i in range(len(W)))

    def pay(x, y):
        nonlocal nn
        V = tuple(range(nn, nn + 6)); nn += 6
        for i in range(len(W)):
            W[i].pay(M[i](x), M[i](y), V)
        rec["births"].append([x, y])

    def check(step):
        for e, bits, pair, dirs in survey(W, M, k, interior | outward):
            if None in dirs:
                rec["nonmonotone"] += 1
            if e > rec["max_essential"]:
                rec["max_essential"] = e
                if e == k:
                    rec["witness"] = {"step": step, "pair": pair, "pattern": bits, "directions": dirs}

    contrib = {n: (n - 9) // 6 for n in outward}
    while aimed:
        left = [n for n in outward if n in W[0].where]
        pairs = [(x, y) for a, x in enumerate(left) for y in left[a + 1:] if contrib[x] != contrib[y] and ok(x, y)]
        if not pairs:
            break
        pay(*pairs[rng.randrange(len(pairs))])
    check(0)
    for step in range(follow):
        if rec["witness"]:
            break
        cand = [n for n in W[0].where if n not in interior]
        legal = []
        if rng.random() < inside:
            groups = {}
            for n in cand:
                groups.setdefault(origin_group(n), []).append(n)
            gs = [g for g in groups.values() if len(g) >= 2]
            rng.shuffle(gs)
            for g in gs:
                legal = [(x, y) for a, x in enumerate(g) for y in g[a + 1:] if ok(x, y)]
                if legal:
                    break
        if not legal:
            legal = [(x, y) for a, x in enumerate(cand) for y in cand[a + 1:] if ok(x, y)]
        if not legal:
            rec["stopped"] = "no common legal pair"; break
        pay(*legal[rng.randrange(len(legal))])
        check(step + 1)
    return rec


if __name__ == "__main__":
    k, seed, trials, follow = map(int, sys.argv[1:5])
    aimed = int(os.environ.get("JOINS", "1"))
    rng = random.Random(seed)
    import signal
    class Slow(Exception):
        pass
    def alarm(*_):
        raise Slow()
    signal.signal(signal.SIGALRM, alarm)
    cap = int(os.environ.get("TRIAL_SECONDS", "20"))
    slow = 0
    from collections import Counter
    dist = Counter(); witnesses = []; nonmono = 0; censored = 0
    for t in range(trials):
        signal.alarm(cap)
        try:
            r = trial(rng, k, follow, aimed)
        except TooBig:
            censored += 1; continue
        except Slow:
            slow += 1; continue
        finally:
            signal.alarm(0)
        dist[r["max_essential"]] += 1; nonmono += r["nonmonotone"]
        if r["witness"]:
            witnesses.append({"trial": t, "births": r["births"], **r["witness"]})
    out = {"k": k, "seed": seed, "trials": trials, "follow": follow, "aimed": aimed, "engine": ENGINE,
           "max_essential_per_trial": dict(dist), "nonmonotone_patterns": nonmono, "censored": censored, "over_time_cap": slow, "trial_seconds": cap,
           "witnesses": witnesses[:20]}
    json.dump(out, open(f"../results/search_{ENGINE}_k{k}_{seed}_{trials}_{follow}.json", "w"))
    print(json.dumps({k2: v for k2, v in out.items() if k2 != "witnesses"}), len(witnesses))
    if witnesses:
        print(json.dumps(witnesses[0]))
