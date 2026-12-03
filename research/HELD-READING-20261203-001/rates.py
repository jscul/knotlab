"""rates.py: how often a reading is held under the named weightings.  HELD-READING-20261203-001.

The weightings are A342's W_one(b) and the registered W_pair(b) (`among.propose`): a proposal repeating a distinction
or a knot is drawn again; a proposal the gate refuses is not made and the next is drawn.  So the chance that the next
birth is the knot t is P(proposal = t) / P(proposal kept), both read exactly by listing every proposal with its chance.

Exact: the chance that the first three births beside P6^2 hold one reading (the gadget on one bottom block of group A or
B, in any of its six orders; one held reading is the least arrangement that holds any), under W_one(b) and W_pair(b),
b = 0.3 and 0.6.  Under W_pair(b) no first birth can hold two members of one block (they share no knot), so the least
route there has four births: a knot joining two block members to a partner of one of them, then the gadget; its chance
is read the same way for the cheapest such route.  Also counted (`TOWER-AMONG` samples): sampled stages that hold a
reading.
Usage: rates.py OUT.json"""
import sys, json, itertools, math
from pathlib import Path
from functools import lru_cache
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import held as hd
import among as am


def proposals(knots, b, weighting, nxt):
    """{knot: chance} of one proposal before redrawing (degenerate and repeated knots dropped, then renormalized)"""
    held = sorted({x for t in knots for x in t}); m = len(held)
    have = set(tuple(sorted(t)) for t in knots)
    dist = {}
    def add(base_items, p):
        # base_items: list of fixed distinctions; then draws: each old (b, uniform) or new
        pass
    if weighting == 'one':
        starts = [((u,), 1.0 / m) for u in held]; draws = 2
    else:
        pairs = sorted({p for t in knots for p in itertools.combinations(sorted(t), 2)})
        starts = [(p, 1.0 / len(pairs)) for p in pairs]; draws = 1
    for base, pb in starts:
        outcomes = [((), pb)]
        for d in range(draws):
            new = []
            for got, p in outcomes:
                for x in held:
                    new.append((got + (x,), p * b / m))
                new.append((got + ('new',), p * (1 - b)))
            outcomes = new
        for got, p in outcomes:
            k = 0; t = list(base)
            for x in got:
                if x == 'new':
                    t.append(nxt + k); k += 1
                else:
                    t.append(x)
            if len(set(t)) < 3:
                continue
            key = tuple(sorted(t))
            if key in have:
                continue
            dist[key] = dist.get(key, 0) + p
    s = sum(dist.values())
    return {k: v / s for k, v in dist.items()}


def next_birth_chance(knots, t, b, weighting, nxt, cache):
    """chance that the next birth (after redraws and refusals) is the knot t"""
    key = (tuple(sorted(tuple(sorted(x)) for x in knots)), b, weighting)
    if key not in cache:
        dist = proposals(knots, b, weighting, nxt)
        kept = {k: p for k, p in dist.items() if am.faithful(knots + [k])}
        cache[key] = (dist, sum(kept.values()))
    dist, pk = cache[key]
    t = tuple(sorted(t))
    if not am.faithful(knots + [t]):          # a refused proposal is never a birth (the advisor's fix)
        return 0.0
    return dist.get(t, 0.0) / pk if pk else 0.0


def route_chance(laws, route, b, weighting, nxt):
    """sum over orders of `route` in which every birth is legal (its new distinctions named next) of the product of
    next-birth chances"""
    total = 0.0; cache = {}
    for order in itertools.permutations(route):
        knots = list(laws); p = 1.0; nn = nxt; ok = True
        for t in order:
            held = {x for k in knots for x in k}
            newd = sorted(x for x in t if x not in held)
            if newd != list(range(nn, nn + len(newd))):
                ok = False; break
            p *= next_birth_chance(knots, t, b, weighting, nn, cache)
            if p == 0:
                break
            knots.append(tuple(sorted(t))); nn += len(newd)
        if ok:
            total += p
    return total


def main(outname):
    laws, n = am.stage(2)
    out = {'start': 'P6^2 (36 laws, 27 distinctions)'}
    ab_blocks = [i for i in range(9) if hd.group_of(i, 9) < 2]
    import os
    for w in os.environ.get('WEIGHTINGS', 'one,pair').split(','):
        for b in (0.3, 0.6):
            per = []
            for i in ab_blocks[:1]:                       # the blocks are alike under the tower's relabellings
                x, y, z = 3 * i, 3 * i + 1, 3 * i + 2
                g = hd.gadget(x, y, z, n)
                per.append(route_chance(list(laws), g, b, w, n))
            out['%s(%s): first three births hold the reading of one given block' % (w, b)] = per[0]
            out['%s(%s): first three births hold some A or B reading (6 blocks)' % (w, b)] = 6 * per[0]
            if w == 'pair':
                # least route: join x and y through a partner t of x in a law (the pair (x, t) is held), then the gadget
                x, y, z = 0, 1, 2
                # the least route the gate can keep (the advisor's): (x, t, o) with o new, t a partner of x in a law
                # (the pair (x, t) is held), then the three gadget knots; a knot joining two block members to an outside
                # distinction would make the finished gadget a bond of another shape
                # the partner is x's B member: with its C member the finished gadget is refused (checked)
                t = [l for l in laws if x in l][0][1]
                route = [tuple(sorted((x, t, n)))] + hd.gadget(x, y, z, n)
                out['pair(%s): four births, (x, t, o) then the gadget, one given block and partner' % b] = \
                    route_chance(list(laws), route, b, w, n)
            print(w, b, {k: v for k, v in out.items() if k.startswith(w)}, flush=True)
    p = HERE / outname
    if p.exists():
        old = json.load(open(p)); old.update(out); out = old
    json.dump(out, open(p, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
