"""What deepens inside one part? Widths of joint conditions and kinds of newly separated parts.

A part is blocks coupled by one total parity (law3.py). A block that is a single name or a single
mixed group adds no condition beyond mixing; any other block is a joint condition that does not
factor (law3.refine splits Cartesian products). Its width is the number of names it binds.
"""
import json, random, sys, time
from collections import Counter
from engine import World
from law3 import is_group, var_names, TooBig


def width(b):
    return sum(len(var_names(v)) for v in b.vars)


def is_joint(b):
    """A joint condition: more than one variable, and not just the mixed words of explicit
    names (an opposite pair, or a mixed group written out name by name)."""
    if len(b.vars) <= 1:
        return False
    if all(not is_group(v) for v in b.vars):
        k = len(b.vars)
        full = (1 << k) - 1
        ps = b.parities()
        if 0 not in b.words and full not in b.words and \
                len(b.words) == sum(1 for m in range(1, full) if (m.bit_count() & 1) in ps):
            return False
    return True


def signature(part):
    """Kind of a part up to renaming, coarsely: its size, total parity and the sorted list of
    (width, number of variables, number of words, parities, group sizes) of its blocks."""
    blocks = []
    for b in part.blocks:
        groups = tuple(sorted(len(v) for v in b.vars if is_group(v)))
        blocks.append((width(b), len(b.vars), len(b.words), tuple(sorted(b.parities())), groups))
    return (len(part.names), part.parity, tuple(sorted(blocks)))


def run(seed, n, weighting, checkpoints):
    rng = random.Random(seed)
    w = World()
    live = list(range(1, 9))
    pos = {m: i for i, m in enumerate(live)}
    nxt = 9
    cps = {}
    kinds = Counter()
    first_seen = {}
    new_kind_births = []
    t0 = time.time()
    for k in range(1, n + 1):
        if weighting == "name":
            x = live[rng.randrange(len(live))]
            part = w.parts[w.where[x]]
            while True:
                y = part.names[rng.randrange(len(part.names))]
                if y != x:
                    break
        else:
            pids = list(w.parts)
            wts = [len(w.parts[p].names) * (len(w.parts[p].names) - 1) // 2 for p in pids]
            pid = rng.choices(pids, weights=wts)[0]
            x, y = rng.sample(w.parts[pid].names, 2)
        U = tuple(range(nxt, nxt + 6))
        nxt += 6
        try:
            acting, res, groups = w.pay(x, y, U)
        except TooBig as e:
            return {"seed": seed, "stopped_at": k, "checkpoints": cps, "kinds": len(kinds)}
        for z in (x, y):
            i = pos.pop(z); last = live.pop()
            if last != z:
                live[i] = last; pos[last] = i
        for u in U:
            pos[u] = len(live); live.append(u)
        if len(res) > 1:
            big = max(res, key=lambda q: len(q.names))
            for q in res:
                if q is big:
                    continue
                sig = signature(q)
                if sig not in kinds:
                    first_seen[sig] = k
                    new_kind_births.append(k)
                kinds[sig] += 1
        if k in checkpoints:
            joint = []
            largest = max(w.parts.values(), key=lambda q: len(q.names))
            jl = []
            nparts = len(w.parts)
            for q in w.parts.values():
                for b in q.blocks:
                    if is_joint(b):
                        joint.append(width(b))
                        if q is largest:
                            jl.append(width(b))
            widest = max(((width(b), len(q.names)) for q in w.parts.values() for b in q.blocks if is_joint(b)), default=(0, 0))
            cps[k] = {"parts": nparts, "largest": len(largest.names), "widest_in_part_of": widest[1],
                      "joint_count": len(joint), "joint_max": max(joint, default=0),
                      "joint_mean": sum(joint) / len(joint) if joint else 0,
                      "joint_hist": dict(Counter(joint)),
                      "largest_joint_count": len(jl), "largest_joint_max": max(jl, default=0),
                      "largest_joint_total": sum(jl),
                      "kinds_so_far": len(kinds), "time": round(time.time() - t0, 1)}
    top = kinds.most_common(10)
    tot = sum(kinds.values())
    return {"seed": seed, "weighting": weighting, "n": n, "stopped_at": None, "checkpoints": cps,
            "separated_parts": tot, "kinds": len(kinds),
            "top10_share": sum(c for _, c in top) / max(1, tot),
            "top5_share": sum(c for _, c in top[:5]) / max(1, tot),
            "top": [[list(map(str, s)), c] for s, c in top],
            "new_kind_births": new_kind_births}


if __name__ == "__main__":
    seed, n = int(sys.argv[1]), int(sys.argv[2])
    weighting = sys.argv[3] if len(sys.argv) > 3 else "name"
    cps = {c for c in (250, 500, 1000, 2000, 3000, 5000, 7000, 10000, 20000) if c <= n}
    out = run(seed, n, weighting, cps)
    json.dump(out, open(f"../results/deep_{weighting}_{seed}_{n}.json", "w"))
    print(json.dumps({k: v for k, v in out.items() if k not in ("checkpoints", "top", "new_kind_births")}
                     | {"cp": {c: (v["joint_max"], v["joint_count"], round(v["joint_mean"], 1), v["largest_joint_max"], v["kinds_so_far"], v["time"])
                               for c, v in out["checkpoints"].items()}}))
