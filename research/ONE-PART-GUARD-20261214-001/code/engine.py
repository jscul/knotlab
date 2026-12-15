"""History, losses and single-omission causal links on top of law.py."""

import random
from law3 import Part, birth, meets, seed_part, TooBig


class World:
    def __init__(self, root_parts=None):
        self.parts = {}
        self.where = {}
        self.next_id = 0
        for p in (root_parts or [seed_part()]):
            self._add(p)

    def _add(self, p):
        pid = self.next_id
        self.next_id += 1
        self.parts[pid] = p
        for n in p.names:
            self.where[n] = pid
        return pid

    def pay(self, x, y, U):
        """Apply one birth. Returns (acting part, resulting parts, old-name groups)."""
        pid = self.where[x]
        assert self.where[y] == pid, ("not in one part", x, y)
        part = self.parts.pop(pid)
        for n in part.names:
            del self.where[n]
        res = birth(part, x, y, U)
        groups = []
        for q in res:
            self._add(q)
            old = [n for n in q.names if n not in U]
            if old:
                groups.append(old)
        return part, res, groups


def lost_pairs(groups):
    tot = 0
    sizes = [len(g) for g in groups]
    s = sum(sizes)
    for z in sizes:
        tot += z * (s - z)
    return tot // 2


def check_complete(part):
    names = part.names
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if not meets(part, names[i], names[j]):
                return (names[i], names[j])
    return None


tape_stop = [None]


def run_random(n_births, rng, weighting="name", validate=False, max_part=None):
    """Grow from the seed. weighting='name': uniform live name, then uniform partner in its part.
    weighting='pair': uniform legal unordered pair over all parts."""
    w = World()
    tape_stop[0] = None
    live = list(range(1, 9))
    pos = {n: i for i, n in enumerate(live)}
    nxt = 9
    tape = []
    for k in range(1, n_births + 1):
        if weighting == "name":
            x = live[rng.randrange(len(live))]
            part = w.parts[w.where[x]]
            others = [n for n in part.names if n != x]
            y = others[rng.randrange(len(others))]
        else:
            # uniform legal pair: part chosen with weight C(s,2)
            pids = list(w.parts)
            wts = [len(w.parts[p].names) * (len(w.parts[p].names) - 1) // 2 for p in pids]
            pid = rng.choices(pids, weights=wts)[0]
            x, y = rng.sample(w.parts[pid].names, 2)
        U = tuple(range(nxt, nxt + 6))
        nxt += 6
        try:
            part, res, groups = w.pay(x, y, U)
        except TooBig:
            tape_stop[0] = k
            break
        if validate:
            for q in res:
                bad = check_complete(q)
                assert bad is None, ("incomplete menu", k, bad)
                assert len(q.names) >= 2, ("dead name", k)
        for z in (x, y):
            i = pos.pop(z)
            last = live.pop()
            if last != z:
                live[i] = last
                pos[last] = i
        for u in U:
            pos[u] = len(live)
            live.append(u)
        tape.append({"k": k, "x": x, "y": y, "U": U, "part": part,
                     "groups": groups, "lost": lost_pairs(groups),
                     "size": len(part.names)})
        if max_part and max(len(q.names) for q in res) > max_part:
            break
    return tape


def replay_rows(rows, validate=True):
    """rows: list of [x, y, u1..u6] in order. Returns tape like run_random."""
    w = World()
    tape = []
    for k, row in enumerate(rows, 1):
        x, y, U = row[0], row[1], tuple(row[2:8])
        part, res, groups = w.pay(x, y, U)
        if validate:
            for q in res:
                bad = check_complete(q)
                assert bad is None, ("incomplete menu", k, bad)
        tape.append({"k": k, "x": x, "y": y, "U": U, "part": part,
                     "groups": groups, "lost": lost_pairs(groups),
                     "size": len(part.names)})
    return tape


def links_from(tape, hi, window_out=None):
    """Single omission of birth tape[hi] (0-based). Follow its family until its six is
    first used. Returns {later index: restored lost meetings} for later losses."""
    h = tape[hi]
    Uh = set(h["U"])
    cf = World([h["part"]])
    out = {}
    end = len(tape)
    for gi in range(hi + 1, len(tape)):
        g = tape[gi]
        if g["x"] in Uh or g["y"] in Uh:
            end = gi
            break
        if g["x"] not in cf.where:
            assert g["y"] not in cf.where
            continue
        assert g["y"] in cf.where
        assert cf.where[g["x"]] == cf.where[g["y"]], "omission made a retained payment illegal"
        if g["lost"]:
            for gr in g["groups"]:
                for n in gr:
                    if n in cf.where:
                        assert cf.where[n] == cf.where[g["x"]], "omission not coarser"
        try:
            cf.pay(g["x"], g["y"], g["U"])
        except TooBig:
            if window_out is not None:
                window_out[hi] = -gi  # undetermined from here
            return out
        if g["lost"]:
            # restored: lost pair (a in group i, b in group j) in one omitted part after g
            cnt = {}
            for gidx, gr in enumerate(g["groups"]):
                for n in gr:
                    if n not in cf.where:
                        continue  # issued by the withheld birth: absent
                    pid = cf.where[n]
                    cnt.setdefault(pid, {}).setdefault(gidx, 0)
                    cnt[pid][gidx] += 1
            restored = 0
            for pid, per in cnt.items():
                sz = list(per.values())
                s = sum(sz)
                restored += sum(z * (s - z) for z in sz) // 2
            if restored:
                out[gi] = restored
    if window_out is not None:
        window_out[hi] = end
    return out


def _pairs_together(world, names):
    cnt = {}
    for n in names:
        p = world.where.get(n)
        if p is not None:
            cnt[p] = cnt.get(p, 0) + 1
    return sum(c * (c - 1) // 2 for c in cnt.values())


def kept_and_cascade_links(tape, hi, horizon):
    """Withhold h and every later birth using a name issued by a withheld birth.
    Returns (links {g: restored}, K trajectory [(family births, K)], healed_at)."""
    h = tape[hi]
    act = World([h["part"]])
    act.pay(h["x"], h["y"], h["U"])
    cas = World([h["part"]])
    withheld = set(h["U"])          # names issued by withheld births
    links, traj, healed = {}, [], None
    fam = 0
    for gi in range(hi + 1, len(tape)):
        g = tape[gi]
        if g["x"] not in act.where:
            continue
        fam += 1
        act.pay(g["x"], g["y"], g["U"])
        if g["x"] in withheld or g["y"] in withheld:
            withheld.update(g["U"])
        else:
            for n in (g["x"], g["y"]):
                assert n in cas.where
            assert cas.where[g["x"]] == cas.where[g["y"]], "cascade made a payment illegal"
            cas.pay(g["x"], g["y"], g["U"])
            if g["lost"]:
                cnt = {}
                for gidx, gr in enumerate(g["groups"]):
                    for n in gr:
                        if n in cas.where:
                            cnt.setdefault(cas.where[n], {}).setdefault(gidx, 0)
                            cnt[cas.where[n]][gidx] += 1
                r = 0
                for per in cnt.values():
                    sz = list(per.values()); s = sum(sz)
                    r += sum(z * (s - z) for z in sz) // 2
                if r:
                    links[gi] = r
        common = [n for n in act.where if n in cas.where]
        K = _pairs_together(cas, common) - _pairs_together(act, common)
        assert K >= 0, "cascade not coarser"
        traj.append((fam, K))
        if K == 0 and healed is None:
            healed = fam
        if fam >= horizon:
            break
    return links, traj, healed


def switched_links(tape, hi, rng):
    """h pays a uniformly chosen rival pair of its part instead (same six).
    A later birth using a name the rival spent, or illegal on the switched tape,
    ends the comparison. Returns ({g: restored}, end index)."""
    h = tape[hi]
    names = h["part"].names
    while True:
        a, b = rng.sample(names, 2)
        if {a, b} != {h["x"], h["y"]}:
            break
    sw = World([h["part"]])
    try:
        sw.pay(a, b, h["U"])
    except TooBig:
        return {}, None
    out = {}
    for gi in range(hi + 1, len(tape)):
        g = tape[gi]
        if g["x"] in (a, b) or g["y"] in (a, b):
            return out, gi
        if g["x"] not in sw.where and g["y"] not in sw.where:
            continue
        if g["x"] not in sw.where or g["y"] not in sw.where or sw.where[g["x"]] != sw.where[g["y"]]:
            return out, -gi
        before = {}
        if g["lost"]:
            for gr in g["groups"]:
                for n in gr:
                    if n in sw.where:
                        before[n] = sw.where[n]
        try:
            sw.pay(g["x"], g["y"], g["U"])
        except TooBig:
            return out, None
        if g["lost"]:
            r = 0
            G = g["groups"]
            for i in range(len(G)):
                for j in range(i + 1, len(G)):
                    for p in G[i]:
                        if p not in before:
                            continue
                        for q in G[j]:
                            if q in before and before[p] == before[q] and sw.where[p] == sw.where[q]:
                                r += 1
            if r:
                out[gi] = r
    return out, len(tape)
