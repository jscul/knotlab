"""Does a condition grow when births keep landing inside it?

Start: from the seed pay (1,2), then (3,4) inside the six seed survivors. The part then holds the
ten-name condition "if the new six is odd, the remaining four are mixed" beside one mixed six.
A run makes births with both names inside the current condition (the widest joint block of the
part, see joint() below), chosen by a rule (a scaffold), and records the condition after each.
The plain weighting (uniform name, then uniform partner in its part, over the whole family) is
run from the same start for comparison.
"""
import json, random, sys
from collections import Counter
from engine import World
from law3 import is_group, var_names, TooBig


def width(b):
    return sum(len(var_names(v)) for v in b.vars)


def is_joint(b):
    if len(b.vars) <= 1:
        return False
    if all(not is_group(v) for v in b.vars):
        k = len(b.vars); full = (1 << k) - 1; ps = b.parities()
        if 0 not in b.words and full not in b.words and \
                len(b.words) == sum(1 for m in range(1, full) if (m.bit_count() & 1) in ps):
            return False
    return True


def joint(w):
    """The widest joint block in the world and its part id (ties: the one with most words)."""
    best = None
    for pid, q in w.parts.items():
        for b in q.blocks:
            if is_joint(b):
                key = (width(b), len(b.words))
                if best is None or key > best[0]:
                    best = (key, pid, b)
    return best


def signature(b):
    """A relation invariant up to renaming: word count, parities, and per variable (group size,
    number of words where it is 1), sorted."""
    per = []
    for i, v in enumerate(b.vars):
        ones = sum(1 for x in b.words if x >> i & 1)
        per.append((len(v) if is_group(v) else 1, ones))
    return (len(b.vars), len(b.words), tuple(sorted(b.parities())), tuple(sorted(per)))


class Run:
    def __init__(self):
        self.w = World()
        self.next_o = 1
        self.pay(1, 2)
        self.pay(3, 4)

    def six(self):
        a = 9 + 6 * (self.next_o - 1)
        self.next_o += 1
        return tuple(range(a, a + 6))

    def pay(self, x, y):
        return self.w.pay(x, y, self.six())


def choose(rule, b, rng):
    names = [n for v in b.vars for n in var_names(v)]
    if rule == "uniform":
        return rng.sample(names, 2)
    if rule == "newest":
        # two names of the most recently issued group in the condition, if it has two
        groups = [v for v in b.vars if is_group(v)]
        if groups:
            g = max(groups, key=lambda v: v[0])
            return rng.sample(list(g), 2)
        return rng.sample(names, 2)
    if rule == "oldest":
        # the two oldest names of the condition (smallest numbers): births reach back
        return sorted(names)[:2]
    raise ValueError(rule)


def inside_run(rule, steps, rng):
    r = Run()
    traj = []
    sigs = []
    for t in range(steps):
        j = joint(r.w)
        if j is None:
            traj.append({"t": t, "width": 0, "end": "no joint condition"})
            break
        (_, _), pid, b = j[0], j[1], j[2]
        x, y = choose(rule, b, rng)
        try:
            r.pay(x, y)
        except TooBig:
            traj.append({"t": t, "end": "size limit"})
            break
        j2 = joint(r.w)
        if j2 is None:
            traj.append({"t": t + 1, "width": 0, "end": "dissolved"})
            break
        b2 = j2[2]
        sig = signature(b2)
        sigs.append(sig)
        traj.append({"t": t + 1, "width": width(b2), "vars": len(b2.vars), "words": len(b2.words),
                     "groups": sum(1 for v in b2.vars if is_group(v)),
                     "parts": len(r.w.parts), "new_sig": sig not in sigs[:-1], "sig": str(sig)})
    return traj


def plain_run(steps, rng):
    """Uniform name then partner over the whole family from the start; record for each birth
    whether both its names lay inside the widest joint condition."""
    r = Run()
    out = []
    for t in range(steps):
        j = joint(r.w)
        inside_names = set(n for v in j[2].vars for n in var_names(v)) if j else set()
        live = list(r.w.where)
        x = live[rng.randrange(len(live))]
        part = r.w.parts[r.w.where[x]]
        y = x
        while y == x:
            y = part.names[rng.randrange(len(part.names))]
        inside = x in inside_names and y in inside_names
        try:
            r.pay(x, y)
        except TooBig:
            out.append({"t": t, "end": "size limit"}); break
        j2 = joint(r.w)
        out.append({"t": t + 1, "inside": inside, "width": width(j2[2]) if j2 else 0})
    return out


if __name__ == "__main__":
    mode, seed, samples, steps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    rng = random.Random(seed)
    res = []
    for s in range(samples):
        res.append(plain_run(steps, rng) if mode == "plain" else inside_run(mode, steps, rng))
    json.dump(res, open(f"../results/{mode}_{seed}_{samples}_{steps}.json", "w"))
    if mode == "plain":
        runs = Counter()
        for tr in res:
            k = 0
            for e in tr:
                if e.get("inside"):
                    k += 1
                else:
                    break
            runs[k] += 1
        print(mode, "first run of inside births (length: count)", dict(sorted(runs.items())))
        print("max width per sample (hist):", dict(Counter(max((e.get("width", 0) for e in tr), default=0) for tr in res)))
    else:
        ends = Counter(tr[-1].get("end", "ran all steps") for tr in res)
        fin = [tr[-1].get("width", 0) for tr in res if "end" not in tr[-1]]
        allsig = set()
        print(mode, "ends", dict(ends), "final widths", dict(sorted(Counter(fin).items())))
        for t in (5, 10, 20, 30):
            ws = [e["width"] for tr in res for e in tr if e.get("t") == t and "width" in e and "end" not in e]
            if ws:
                print(f"  t={t}: samples {len(ws)}, width min {min(ws)} mean {sum(ws)/len(ws):.1f} max {max(ws)}")
        seen, cum = set(), []
        for t in range(1, steps + 1):
            for tr in res:
                for e in tr:
                    if e.get("t") == t and "sig" in e:
                        seen.add(e["sig"])
            cum.append(len(seen))
        print("  distinct relation kinds seen by step (all samples):", cum)
