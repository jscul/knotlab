"""Recount auxiliary numerical claims from the archived stages and event lists."""
import argparse
import itertools as it
import json
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "out"
PRIOR = HERE.parent.parent / "PAIR-TOWER-20261202-001" / "out"
T7 = [(0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)]


def read(file):
    return json.loads(file.read_text())


def corpus():
    """Regenerate the archived comparison population and its proposal draws."""
    stages = []
    for bias in ["0.3", "0.6", "0.9"]:
        for run in read(PRIOR / f"rates_b{bias}_0.json")[:4]:
            stages.append(run["final stage"])
    stages.append(read(PRIOR / "tower_h2.json")["birth order (relabelled)"])
    rng = random.Random(20261202)
    for path in stages:
        for length in range(1, len(path) + 1):
            stage = tuple(tuple(t) for t in path[:length])
            yield stage, False
            n = max(map(max, stage)) + 1
            pairs = sorted({p for t in stage for p in it.combinations(t, 2)})
            a, b = rng.choice(pairs)
            trial = tuple(sorted((a, b, rng.randrange(n + 1))))
            if len(set(trial)) == 3 and trial not in stage:
                yield stage + (trial,), True


def projected(stage, n, witness):
    """Global complementation makes a fixed zero on the first variable sufficient."""
    held = set(stage)
    tied = {p for p in it.combinations(range(n), 2)
            if not all(witness(p, w) for w in (0, 2))}
    defects = [0, 0]
    for t in it.combinations(range(n), 3):
        if t in held or any(p in tied for p in it.combinations(t, 2)):
            continue
        missing = tuple(w for w in (0, 2, 4, 6) if not witness(t, w))
        if missing:
            assert len(missing) == 1
            defects[int(missing != (0,))] += 1
    return (True, bool(tied), *defects)


def sat_read(stage):
    n = max(map(max, stage)) + 1
    clauses = [[sign * (v + 1) for v in t] for t in stage for sign in (1, -1)]
    # Each newly found full witness supplies words to all subsequent projections.
    columns = [[0, 0] for _ in range(n)]
    bit = 1
    with Solver(name="m22", bootstrap_with=clauses) as solver:
        if not solver.solve():
            return (False, False, 0, 0)

        def witness(t, word):
            nonlocal bit
            values = tuple((word >> i) & 1 for i in range(len(t)))
            mask = columns[t[0]][values[0]]
            for v, b in zip(t[1:], values[1:]):
                mask &= columns[v][b]
            if mask:
                return True
            if not solver.solve(assumptions=[(v + 1) * (1 if b else -1) for v, b in zip(t, values)]):
                return False
            for v, literal in enumerate(solver.get_model()[:n]):
                b = int(literal > 0)
                columns[v][b] |= bit
                columns[v][1-b] |= bit << 1
            bit <<= 2
            return True

        return projected(stage, n, witness)


@lru_cache(maxsize=10)
def truth_columns(n):
    size = 1 << n
    universe = (1 << size) - 1
    columns = []
    for v in range(n):
        stride = 1 << v
        ones = (universe // ((1 << stride) + 1)) << stride
        columns.append((universe ^ ones, ones))
    return universe, columns


def brute_read(stage):
    n = max(map(max, stage)) + 1
    valid, columns = truth_columns(n)
    for a, b, c in stage:
        valid &= ~((columns[a][0] & columns[b][0] & columns[c][0])
                   | (columns[a][1] & columns[b][1] & columns[c][1]))
    if not valid:
        return (False, False, 0, 0)

    def witness(t, word):
        bits = valid
        for i, v in enumerate(t):
            bits &= columns[v][word >> i & 1]
        return bool(bits)

    return projected(stage, n, witness)


def reader(pilot):
    items = list(corpus())
    if pilot:
        items = items[::40]
    stats = Counter()
    cases = {}
    for stage, extra in items:
        key = tuple(sorted(stage))
        if key not in cases:
            result = sat_read(key)
            n = max(map(max, key)) + 1
            if n <= 20:
                assert brute_read(key) == result
            cases[key] = result
        allowed, tied, forced, signed = cases[key]
        stats["rows"] += 1
        stats["extra proposals"] += int(extra)
        stats["unfaithful"] += int(not allowed or tied or forced > 0 or signed > 0)
        stats["unsigned extra"] += int(forced > 0)
        stats["signed extra"] += int(signed > 0)
        stats["brute with state"] += int(max(map(max, key)) < 20 and allowed)
        stats["without state"] += int(not allowed)
        stats["tied"] += int(tied)
        stats["sole fault unsigned extra"] += int(allowed and not tied and forced and not signed)
    stats["distinct labelled stages"] = len(cases)
    if not pilot:
        raw = read(SOURCE / "check_reader.json")
        for key, field in [("rows","stages read"),("extra proposals","extra proposals"),
                           ("unfaithful","unfaithful (registered)"),("unsigned extra","with a forced triple"),
                           ("signed extra","with a twisted triple"),("brute with state","forced and twisted agree")]:
            assert stats[key] == raw[field]
    return dict(stats)


def catalogue(pilot):
    """All labelled six- and seven-law patterns. Materialize just pair-connected sets."""
    laws = list(it.product(range(3), range(3,6), range(6,9)))
    bit = [1 << i for i in range(27)]
    neighbors = [sum(bit[j] for j,y in enumerate(laws) if len(set(x)&set(y)) == 2) for x in laws]
    universe, cols = truth_columns(9)
    good = [universe ^ ((cols[a][0] & cols[b][0] & cols[c][0])
                         | (cols[a][1] & cols[b][1] & cols[c][1])) for a,b,c in laws]
    top_equal = sum(1 << state for state in range(512) if
                    len({((state >> (3*g)) & 7).bit_count() >= 2 for g in range(3)}) == 1)
    # Freeing one group and making the other two opposite supplies every mixed-group
    # non-crossing word and every unequal crossing word. Test 000 on all unlisted crossings.
    zeros = [cols[a][0] & cols[b][0] & cols[c][0] for a,b,c in laws]
    cur = set(bit)
    stats = {}
    for size in range(2, 6 if pilot else 8):
        nxt = set()
        for mask in cur:
            members = mask
            eligible = 0
            while members:
                low = members & -members
                eligible |= neighbors[low.bit_length()-1]
                members ^= low
            eligible &= ~mask
            while eligible:
                low = eligible & -eligible
                nxt.add(mask | low)
                eligible ^= low
        cur = nxt
        counts = Counter({"connected":len(cur),"all slots":0,"faithful all slots":0,"bound all slots":0})
        if size >= 6 or pilot:
            for mask in cur:
                ids = [i for i in range(27) if mask & bit[i]]
                if len({x for i in ids for x in laws[i]}) != 9:
                    continue
                counts["all slots"] += 1
                valid = universe
                for i in ids:
                    valid &= good[i]
                counts["bound all slots"] += int(not (valid & top_equal))
                counts["faithful all slots"] += int(all(valid & zeros[i] for i in range(27) if not (mask & bit[i])))
        stats[size] = counts
    if not pilot:
        raw = read(SOURCE / "nine_slot_patterns.json")["counts (sizes 6 then 7, cumulative)"]
        assert stats[6]["all slots"] == 0
        assert (stats[7]["all slots"],stats[7]["faithful all slots"],stats[7]["bound all slots"]) == (
            raw["all nine held, connected"], raw["faithful"], raw["top bound"])
    return stats


def digit_number(word, base):
    result = 0
    for i in word:
        result = base * result + i
    return result


def cubes(h):
    """Lift base law pairs that agree in the two other groups, fixing unused letters."""
    choices = [[pair for pair in it.combinations(range(7), 2)
                if [i for i in range(3) if T7[pair[0]][i] != T7[pair[1]][i]] == [g]]
               for g in range(3)]
    sets = []
    for where in it.permutations(range(h), 3):
        unused = sorted(set(range(h)) - set(where))
        for pairs in it.product(*choices):
            for fixed in it.product(range(7), repeat=len(unused)):
                indices = set()
                for pick in it.product(*pairs):
                    w = [0] * h
                    for pos,v in zip(where,pick):
                        w[pos] = v
                    for pos,v in zip(unused,fixed):
                        w[pos] = v
                    indices.add(digit_number(w,7))
                sets.append(indices)
    return sets


def evidence(pilot):
    stats = {}
    files = ["reach_h3_take_knot_bfs_0","reach_h3_take_below_bfs_0","peel1_h3_knot_0",
             "reach_h4_take_knot_bfs_0"]
    if pilot:
        files = files[:1]
    for f in files:
        row = read(SOURCE / (f+".json"))
        h = row["height"]
        laws = [tuple(digit_number([T7[i][g] % 3 for i in seq],3) for g in range(3))
                for seq in it.product(range(7),repeat=h)]
        boxes = cubes(h)
        through = defaultdict(list)
        for j,s in enumerate(boxes):
            for i in s:
                through[i].append(j)
        held = set(row.get("start set",[0]))
        laid = opportunities = sharing = sharing_pair = 0
        misses = []
        for num,(birth,forced) in enumerate(row["events"],1):
            after = held | {birth}
            queue = [birth]
            while queue:
                j = queue.pop()
                for i in through[j]:
                    missing = boxes[i] - after
                    if len(missing) == 1:
                        after |= missing
                        queue.extend(missing)
            if after != held | {birth} | set(forced):
                misses.append(num)
            for t in forced:
                common = sum(a==b for a,b in zip(laws[t],laws[birth]))
                sharing += common > 0
                sharing_pair += common >= 2
            opportunities += bool(forced)
            laid += len(forced)
            held |= {birth} | set(forced)
        stats[f] = {"sets used":len(boxes),"births":num,"births laying":opportunities,"laid":laid,
                    "births with unexplained laying":misses,"share with birth":sharing,
                    "share a pair with birth":sharing_pair}
    checks = [read(f) for f in sorted(SOURCE.glob("reach*.json"))]
    stats["stored reach checks"] = {
        "walks":len(checks),"checked births":sum(len(c["checks"]) for c in checks),
        "brute state comparisons":sum("states unchanged by the uptake (brute force)" in x
                                      for c in checks for x in c["checks"]),
        "implied knots checked against born clauses":sum(c["laws taken up"] for c in checks),
        "all reported born-clause checks pass":all(c["every taken-up law implied by the born laws (independent solver)"] for c in checks)}
    rows = [read(f) for f in sorted(SOURCE.glob("peel1_h4*.json"))]
    stats["backward search"] = {"tried":{start:{s["seed"]:s["left"] for r in rows if r["start"]==start
                                                  for s in r["tried"]} for start in ["below","knot"]},
                                "initial three-seed batch log":read(SOURCE/"peel1_h4_knot_0.log")}
    return stats


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("mode",choices=["reader","catalogue","evidence"])
    p.add_argument("--pilot",action="store_true")
    args = p.parse_args()
    t = time.monotonic()
    data = globals()[args.mode](args.pilot)
    row = {"counts":data,"elapsed seconds":round(time.monotonic()-t,3),"pilot":args.pilot}
    dest = HERE/("record_"+args.mode+("_pilot" if args.pilot else "")+".json")
    dest.write_text(json.dumps(row,indent=2)+"\n")
    print(dest.name,row["elapsed seconds"])
