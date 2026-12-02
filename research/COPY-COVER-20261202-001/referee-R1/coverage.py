"""Audit complete powers, the sampled class representatives and which deletions could score."""
import argparse
import json
import random
from itertools import combinations, permutations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
THREE = range(3)
SLOTS = tuple(product(THREE, repeat=3))
PERMS = tuple(permutations(THREE))


def read(file):
    return json.loads((OUT / file).read_text())


def power(pattern, height):
    """A triple of base-three words, one per group, in each law."""
    result = {(0, 0, 0)}
    for _ in range(height):
        result = {tuple(3 * x + y for x, y in zip(p, q)) for p in result for q in pattern}
    return result


def lifted_readings(stage, pattern, height):
    """Take majorities on all three-member blocks, with unused members free."""
    next_var = 0
    clauses = []
    levels = []
    for step in range(height, -1, -1):
        per_group = 3 ** step
        layer = []
        for g in THREE:
            group = []
            for word in range(per_group):
                next_var += 1
                group.append(next_var)
                if step != height:
                    kids = levels[-1][g][3 * word:3 * word + 3]
                    for a, b in combinations(kids, 2):
                        clauses.extend(([-a, -b, next_var], [a, b, -next_var]))
            layer.append(group)
        levels.append(layer)
    active = []
    for law in sorted(stage):
        next_var += 1
        active.append(next_var)
        bits = [levels[0][g][law[g]] for g in THREE]
        clauses.extend(([-next_var] + bits, [-next_var] + [-x for x in bits]))
    with Solver(name="g4", bootstrap_with=clauses) as sat:
        def bound(bits, keys):
            # Colour complement exchanges the only two words tested.
            return not sat.solve(assumptions=keys + [-v for v in bits])
        top = [group[0] for group in levels[-1]]
        top_bound = bound(top, active)
        needed = sum(not bound(top, active[:i] + active[i+1:]) for i in range(len(active))) if top_bound else None
        crossings = []
        for k in range(1, height):
            triples = power(pattern, height - k)
            nbound = sum(bound([levels[k][g][law[g]] for g in THREE], active) for law in triples)
            crossings.append({"layer": k, "crossings": len(triples), "bound": nbound})
    return {"top bound": top_bound, "laws needed at the top": needed, "crossings": crossings,
            "strict": needed == len(stage) and all(row["bound"] == row["crossings"] for row in crossings)}


def faithful(stage):
    """Only an unheld triple across all groups whose three pairs are held can fail."""
    groups = [set(law[g] for law in stage) for g in THREE]
    held_pairs = [{(law[a], law[b]) for law in stage} for a, b in ((0, 1), (0, 2), (1, 2))]
    unknown = [t for t in product(*groups) if t not in stage and
               (t[0], t[1]) in held_pairs[0] and (t[0], t[2]) in held_pairs[1] and
               (t[1], t[2]) in held_pairs[2]]
    if not unknown:
        return True
    pos = [{v: i+1 for i, v in enumerate(sorted(group), start=sum(map(len, groups[:g])))}
           for g, group in enumerate(groups)]
    def bits(law):
        return [pos[g][law[g]] for g in THREE]
    clauses = []
    for law in stage:
        triple = bits(law)
        clauses.extend((triple, [-v for v in triple]))
    with Solver(name="g4", bootstrap_with=clauses) as sat:
        return all(sat.solve(assumptions=bits(law)) for law in unknown)


def lay(held, proposals, skip=False):
    order = list(held)
    knots = set(held)
    used = [set(t[g] for t in held) for g in THREE]
    pending = [law for law in proposals if law not in knots]
    tried = 0
    refusals = []
    while pending:
        later = []
        for law in pending:
            if all(law[g] not in used[g] for g in THREE):
                later.append(law)
                continue
            tried += 1
            if not faithful(knots | {law}):
                refusals.append(tried)
                if not skip:
                    return order, refusals
            else:
                knots.add(law)
                order.append(law)
                for g in THREE:
                    used[g].add(law[g])
        if len(later) == len(pending):
            break
        pending = later
    return order, refusals


def replay_square(R, skip=False):
    first, refused = lay([(0, 0, 0)], R)
    if refused:
        return first, [1, refused[0]]
    def word(p, q):
        return tuple(3*a+b for a,b in zip(p,q))
    stage, refused = lay([word(p, p) for p in first], [word(p, q) for p in first for q in first], skip)
    return stage, [2, refused[0]] if refused else None


def minimal_parts(R):
    """Every subset binding the top, all its immediate deletions free."""
    bad = [s for s in product(range(8), repeat=3) if all(v.bit_count() <= 1 for v in s)]
    full = (1 << len(bad)) - 1
    excludes = [sum(1 << i for i, s in enumerate(bad) if
                    len({(s[g] >> law[g]) & 1 for g in THREE}) == 1) for law in R]
    covered = [0] * (1 << len(R))
    least = []
    for mask in range(1, len(covered)):
        bit = mask & -mask
        covered[mask] = covered[mask ^ bit] | excludes[bit.bit_length()-1]
        if covered[mask] == full and all(covered[mask ^ (1 << i)] != full for i in range(len(R)) if mask >> i & 1):
            least.append(frozenset(R[i] for i in range(len(R)) if mask >> i & 1))
    return least


def orbit(R):
    for p in PERMS:
        for a, b, c in product(PERMS, repeat=3):
            yield frozenset((a[t[p[0]]], b[t[p[1]]], c[t[p[2]]]) for t in R)


def local(t):
    return tuple(x-3*g for g,x in enumerate(t))


def audit(limit=None):
    begin = perf_counter()
    table = read("firstcover_bound_2000.json")["class table"]
    groups = {s: read(f"classcopy_{s}_r2.json")["runs"] for s in ("strict","control")}
    sample = [i for i,r in enumerate(table) if not r["strict at height 1"] and r["laws"] < 18]
    picks = sorted(set(random.Random(20261202).choices(sample, weights=[table[i]["seeds"] for i in sample], k=60)))
    assert picks == [r["class index"] for r in groups["control"]]
    assert [i for i,r in enumerate(table) if r["strict at height 1"]] == [r["class index"] for r in groups["strict"]]
    grown = set()
    for path in sorted((HERE.parents[1] / "ONE-HELD-20261202-001/out").glob("strict_h3*.json")):
        for row in json.loads(path.read_text())["classes"]:
            if row["strict at height 3"] and row["one held distinction"]["grown to the whole stage"]:
                grown.update(orbit(list(map(local,row["class"]))))
    offer_checks = {}
    for mode in ("bound", "bound-nogate", "all"):
        raw = read(f"firstcover_{mode}_2000.json")
        def to_local_set(row):
            return frozenset(map(local, row["class"]))
        rows = raw["runs"]
        marks = list(product(THREE, repeat=3))
        marked_classes = {frozenset(t for t in SLOTS if 0 < sum(a==b for a,b in zip(mark,t)) < 3)
                          for mark in marks}
        marked = [r for r in rows if to_local_set(r) in marked_classes]
        offer_checks[mode] = {"first 500 bound":sum(r["bound"] for r in rows[:500]),
                              "first 500 strict":sum(r["strict at height 1"] for r in rows[:500]),
                              "first 500 in four grown classes":sum(to_local_set(r) in grown for r in rows[:500]),
                              "18-law marked class":len(marked),
                              "bound in marked class":sum(r["bound"] for r in marked)}
    audited = {}
    for label, rows in groups.items():
        results = []
        for row in rows[:limit]:
            index = row["class index"]
            R = list(map(local,table[index]["class"]))
            stage, refusal = replay_square(R)
            assert refusal == row["first refusal"], (index,refusal,row)
            assert len(stage) + bool(refusal) == row["knots"]
            reading = lifted_readings(power(R,2), R, 2)
            if not refusal:
                assert set(stage) == power(R,2)
                assert all(reading[k] == row[k] for k in ("top bound","laws needed at the top","strict"))
            results.append({"class":index, "seeds":row["seeds"],"refusal":refusal,
                            "kept":len(stage),"whole square if built":reading})
        audited[label] = results
    regrets = []
    for row in read("classcopy_refused2_skip_r2.json")["runs"][:limit]:
        index = row["class index"]
        R = list(map(local,table[index]["class"]))
        least = minimal_parts(R)
        assert least and frozenset(R) not in least
        faithful_least = [s for s in least if faithful(s)]
        hits = [s for s in faithful_least if s in grown]
        stage, refusal = replay_square(R,True)
        assert len(stage) == row["knots"] and refusal == row["first refusal"]
        covers = {p:frozenset(tuple(v % 3 for v in t) for t in stage if tuple(v // 3 for v in t)==p) for p in R}
        edits = [p for p, c in covers.items() if c != frozenset(R)]
        assert all(p in c and c <= set(R) for p,c in covers.items())
        local_counts = row["covers laid by round"][1]
        binding = lambda c: any(s <= c for s in least)
        assert sum(map(binding,covers.values())) == local_counts["bound, a law spare"] + local_counts["bound, every law needed"]
        assert sum(c in least for c in covers.values()) == local_counts["bound, every law needed"]
        assert sum(c in grown for c in covers.values()) == local_counts["a grown strict class"]
        eligible = lambda p, candidates: any(p in c for c in candidates)
        regrets.append({"class":index,"parents":len(R),"distinct least subsets":len(least),
                        "distinct grown subsets":len(hits),"edited":len(edits),
                        "eligible parents for least subset retaining self":sum(eligible(p,least) for p in R),
                        "eligible parents for grown subset retaining self":sum(eligible(p,hits) for p in R),
                        "eligible edited for least":sum(eligible(p,least) for p in edits),
                        "eligible edited for faithful least":sum(eligible(p,faithful_least) for p in edits),
                        "eligible parents for faithful least":sum(eligible(p,faithful_least) for p in R),
                        "eligible edited for grown":sum(eligible(p,hits) for p in edits),
                        "bound after edit":sum(binding(covers[p]) for p in edits),
                        "least after edit":sum(covers[p] in least for p in edits),
                        "grown after edit":sum(covers[p] in grown for p in edits)})
    told = {}
    for path in sorted(OUT.glob("copy_*_r3.json")):
        d = json.loads(path.read_text())
        if d["skip"]:
            continue
        rounds = d["rounds"]
        refusal = [(r["round"],r["first refusal"]) for r in rounds if r["first refusal"] is not None]
        result = {"read":sum(r["prefixes read"] for r in rounds),"refusal":refusal,
                  "accepted laws":len(d["knots"]) - bool(refusal)}
        if not refusal and (limit is None or d["first cover"]=="F5"):
            R = list(map(tuple,rounds[0]["first cover (slots)"]))
            result["readings"] = lifted_readings(power(R,3),R,3)
            assert result["readings"] == d["readings"]
        told[d["first cover"]] = result
    return {"offer checks":offer_checks, "named forms in four grown classes":len(grown), "representatives":audited, "local deletion opportunities":regrets,
            "opportunities sum":{k:sum(r[k] for r in regrets) for k in regrets[0] if k!="class"},
            "classes containing grown subset":sum(bool(r["distinct grown subsets"]) for r in regrets),
            "told":told,"runtime seconds":round(perf_counter()-begin,3)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot",action="store_true")
    args = parser.parse_args()
    data = audit(1 if args.pilot else None)
    (HERE / ("coverage_pilot.json" if args.pilot else "coverage.json")).write_text(json.dumps(data,indent=2)+"\n")
    print(data["opportunities sum"],data["runtime seconds"])
