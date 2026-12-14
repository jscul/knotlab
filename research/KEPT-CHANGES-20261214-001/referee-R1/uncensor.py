"""Reconstruct complete legal menus directly from the two-completion law.

Each local table permits one parity, less at most two rows. Shared bits form a
tree in each factor, and a fixed boundary determines all its shared bits. In a
two-input flip, just the two ports in each table on their unique path flip.
An old forbidden row kills one of the two orientations precisely when its
remaining ports match. Encode this shortened exclusion on the remainder and
one new bit equal to the remainder parity. Sum the old path parities and flip
the result to couple these new bits to the parity of the new mixed six.

Propagating a locally fixed bit deletes a shared bit and separates factors.
In a remaining nonempty local table with both values at every port, each pair
of ports can flip together: at >=4 ports the parity class has >=4 candidate
pairs and at most two exclusions. At 3 ports two exclusions fix a port. At 2
ports both rows survive. Flip witnesses extend along the unique path and one
port at a time off the path. Consequently the remaining factors are exactly
the complete legal menus. A factor's fixed parity excludes inter-factor
two-input flips. This representation has no predicate-size cutoff.
"""
import argparse
import copy
import json
from collections import deque
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import combinations
from pathlib import Path


def mask(names):
    return sum(1 << name for name in names)


def members(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def choose_two(n):
    return n * (n - 1) // 2


@lru_cache(maxsize=None)
def certify_local_pairs(n, parity, forbidden):
    """Check every pair of ports in a normalized non-pure table."""
    assert 2 <= n <= 8 and len(forbidden) <= 2
    assert all(w.bit_count() % 2 == parity for w in forbidden)
    allowed = {w for w in range(1 << n) if w.bit_count() % 2 == parity} - set(forbidden)
    for x, y in combinations(range(n), 2):
        delta = (1 << x) | (1 << y)
        assert any(w ^ delta in allowed for w in allowed)


@dataclass
class Table:
    external: set
    parity: int
    forbidden: set
    adjacent: dict = field(default_factory=dict)  # table -> shared port
    external_bits: int = field(init=False)

    def __post_init__(self):
        self.external_bits = mask(self.external)

    def restrict(self, port, bit):
        self.parity ^= bit
        self.forbidden = {row - {port} for row in self.forbidden
                          if (port in row) == bit}


class Menus:
    def __init__(self):
        seed = set(range(1, 9))
        self.tables = {0: Table(seed, 0, {frozenset(), frozenset(seed)})}
        self.next_table = 1
        self.next_shared = -1
        self.next_part = 1
        self.owner = dict.fromkeys(seed, 0)
        self.family = dict.fromkeys(seed, 0)
        self.parts = {0: mask(seed)}

    def table(self, external, parity, forbidden):
        key = self.next_table
        self.next_table += 1
        self.tables[key] = Table(set(external), parity, forbidden)
        for name in external:
            assert name not in self.owner
            self.owner[name] = key
        return key

    def join(self, a, b):
        assert a != b and b not in self.tables[a].adjacent
        shared = self.next_shared
        self.next_shared -= 1
        self.tables[a].adjacent[b] = shared
        self.tables[b].adjacent[a] = shared
        return shared

    def unlink(self, a, b):
        shared = self.tables[a].adjacent.pop(b)
        assert self.tables[b].adjacent.pop(a) == shared
        return shared

    def path(self, start, end):
        parents = {start: None}
        pending = [start]
        while end not in parents:
            here = pending.pop()
            adj = self.tables[here].adjacent
            if end in adj:
                parents[end] = here
                break
            for other in adj:
                if other not in parents:
                    parents[other] = here
                    pending.append(other)
        out = [end]
        while out[-1] != start:
            out.append(parents[out[-1]])
        return out[::-1]

    def absorb_pure(self, target, source):
        main = self.tables[target]
        old = self.tables.pop(source)
        assert not old.forbidden
        for other, shared in old.adjacent.items():
            neighbor = self.tables[other]
            assert neighbor.adjacent.pop(source) == shared
            assert target not in neighbor.adjacent
            neighbor.adjacent[target] = shared
            main.adjacent[other] = shared
        main.external.update(old.external)
        main.external_bits |= old.external_bits
        for name in old.external:
            self.owner[name] = target

    def propagate(self, candidates):
        todo = deque(candidates)
        cuts = set()
        while todo:
            key = todo.popleft()
            tab = self.tables.get(key)
            if tab is None:
                continue
            n = len(tab.external) + len(tab.adjacent)
            # There are 2**(n-2) assignments per fixed port and value.
            if n >= 2 and (n >= 4 or 1 << (n - 2) > len(tab.forbidden)):
                continue
            ports = list(tab.external) + list(tab.adjacent.values())
            rows = [word for word in range(1 << n)
                    if word.bit_count() % 2 == tab.parity and
                    frozenset(p for j, p in enumerate(ports) if word & 1 << j)
                    not in tab.forbidden]
            assert rows, "an asserted legal birth has an empty missing set"
            if n == 0:
                del self.tables[key]
                continue
            both = 0
            for word in rows[1:]:
                both |= rows[0] ^ word
            if both == (1 << n) - 1:
                continue
            free_or_fixed = ((1 << n) - 1) ^ both
            j = (free_or_fixed & -free_or_fixed).bit_length() - 1
            port, value = ports[j], (rows[0] >> j) & 1
            assert port < 0, "an exterior name would violate complement symmetry"
            other = next(v for v, p in tab.adjacent.items() if p == port)
            assert self.unlink(key, other) == port
            tab.restrict(port, value)
            self.tables[other].restrict(port, value)
            cuts.update((key, other))
            todo.extend((key, other))
        return cuts

    def components(self, roots):
        seen = set()
        out = []
        for root in roots:
            if root in seen or root not in self.tables:
                continue
            pending = [root]
            seen.add(root)
            exterior = 0
            while pending:
                key = pending.pop()
                t = self.tables[key]
                exterior |= t.external_bits
                for other in t.adjacent:
                    if other not in seen:
                        seen.add(other)
                        pending.append(other)
            if exterior:
                out.append(exterior)
        return out

    def certify_tables(self, changed):
        for key in changed:
            t = self.tables.get(key)
            if t is None:
                continue
            n = len(t.external) + len(t.adjacent)
            assert n >= 2
            if t.forbidden:
                ports = sorted(t.external) + sorted(t.adjacent.values())
                index = {p:i for i,p in enumerate(ports)}
                excluded = tuple(sorted(sum(1 << index[p] for p in row)
                                        for row in t.forbidden))
                certify_local_pairs(n, t.parity, excluded)
            # A pure parity table with n >= 2 admits every two-port flip.

    def step(self, row):
        x, y, *six = row
        assert len(set(row)) == len(row) == 8
        part = self.family.pop(x)
        assert self.family.pop(y) == part, (x, y, "illegal pair")
        before = self.parts[part]
        xid, yid = self.owner.pop(x), self.owner.pop(y)
        path = self.path(xid, yid)
        used = [{x} if i == 0 else set() for i in range(len(path))]
        used[-1].add(y)
        for i, (a, b) in enumerate(zip(path, path[1:])):
            shared = self.unlink(a, b)
            used[i].add(shared)
            used[i + 1].add(shared)
        for name, tid in ((x, xid), (y, yid)):
            t = self.tables[tid]
            t.external.remove(name)
            t.external_bits ^= 1 << name
        total = 1
        for tid in path:
            total ^= self.tables[tid].parity
        center = self.table((), total, set())
        for tid, ports in zip(path, used):
            tab = self.tables[tid]
            assert len(ports) == 2
            if not tab.forbidden:
                self.absorb_pure(center, tid)
                continue
            shortened = {row - ports for row in tab.forbidden}
            shared = self.join(tid, center)
            tab.parity = 0
            tab.forbidden = {r | {shared} if len(r) % 2 else r for r in shortened}
        fresh = self.table(six, 0, {frozenset(), frozenset(six)})
        self.join(fresh, center)
        cuts = self.propagate([*path, center])
        self.certify_tables(cuts | set(path) | {center, fresh})
        after = (before ^ mask((x, y))) | mask(six)
        self.family.update(dict.fromkeys(six, part))
        groups = [after] if not cuts else self.components(cuts | {center, fresh})
        union = 0
        for group in groups:
            assert not group & union
            union |= group
        assert union == after
        assert all(g.bit_count() >= 2 and g.bit_count() % 2 == 0 for g in groups)
        groups.sort(key=lambda g: (g.bit_count(), g), reverse=True)
        self.parts[part] = groups[0]
        for group in groups[1:]:
            new = self.next_part
            self.next_part += 1
            self.parts[new] = group
            for name in members(group):
                self.family[name] = new
        return before, tuple(groups)


def physical_menus(rows):
    """Cross-check each factor by the physical block equations and messages.

    Rebuild from the knots on the tape. On a holder/block incidence the shared
    bit is the parity of that block's branch charge. Each holder permits even
    parity except its constant completions. Each block permits one total
    parity. In two traversals find each incidence bit's global support, then
    put external names together exactly across the unfixed incidences.
    """
    import networkx as nx

    holders = nx.Graph()
    owner = dict.fromkeys(range(1, 9), 0)
    holders.add_node(0)
    for i, (x, y, *six) in enumerate(rows, 1):
        for name in (x, y):
            old = owner.pop(name)
            total = holders.get_edge_data(i, old, {}).get("names", 0)
            holders.add_edge(i, old, names=total+1)
        owner.update(dict.fromkeys(six, i))

    # Physical holders have nonnegative IDs. New block IDs are negative.
    tree = nx.Graph()
    tree.add_nodes_from(holders)
    exterior = {i:set() for i in holders}
    for name,i in owner.items():
        exterior[i].add(name)
    q = dict.fromkeys(holders, 0)
    ones = {i:set(names) for i,names in exterior.items()}
    port = {}  # Each incidence variable gets its own negative ID.
    for j,block in enumerate(nx.biconnected_components(holders), 1):
        b = -j
        exterior[b] = set()
        q[b] = (len(block) - 1) % 2
        attachment = dict.fromkeys(block, 0)
        for a in block:
            for other, data in holders.adj[a].items():
                if other in block:
                    attachment[a] += data["names"]
        for a in block:
            shared = -len(port)//2 - 1
            port[a,b] = port[b,a] = shared
            tree.add_edge(a,b)
            if attachment[a] % 2:
                ones[a].add(shared)
    assert nx.is_tree(tree)
    slots = {v:exterior[v] | {port[v,w] for w in tree[v]} for v in tree}
    bad = {v:{frozenset(), frozenset(ones[v])} if v >= 0 else set() for v in tree}
    directed = {}

    def supports(v, target, zero, one):
        keyed = port[v,target]
        zero = zero - {keyed}
        one = one - {keyed}
        free = len(slots[v]) - len(zero) - len(one) - 1
        if free >= 3:
            return 3  # At least four choices with each parity, at most two exclusions.
        out = 0
        for bit in (0,1):
            normal = 1 << (free-1) if free else int((len(one)+bit)%2 == q[v])
            excluded = sum(1 for r in bad[v] if (keyed in r) == bit and
                           one <= r and not r & zero)
            if normal > excluded:
                out |= 1 << bit
        assert out
        return out

    rooted = list(nx.bfs_edges(tree, 0))
    forced_zero = {v:set() for v in tree}
    forced_one = {v:set() for v in tree}

    def message(v, w):
        allowed = supports(v, w, forced_zero[v], forced_one[v])
        directed[v,w] = allowed
        if allowed in (1,2):
            (forced_zero if allowed == 1 else forced_one)[w].add(port[w,v])

    for parent,child in reversed(rooted):
        message(child,parent)
    for parent,child in rooted:
        message(parent,child)
    for parent,child in rooted:
        joint = directed[parent,child] & directed[child,parent]
        assert joint
        if joint != 3:
            tree.remove_edge(parent,child)
    parts = []
    for c in nx.connected_components(tree):
        names = set().union(*(exterior[t] for t in c))
        if names:
            parts.append(mask(names))
    return frozenset(parts)


def literal_control(rows):
    """Compare every missing exterior word to the literal eight-place knots."""
    model = Menus()
    for row in rows:
        model.step(row)
    knots = [list(range(1,9)), *rows]
    external = sorted(model.owner)
    hidden = sorted({n for row in knots for n in row} - set(external))
    index = {p:j for j,p in enumerate(external)}
    private = {p:j for j,p in enumerate(hidden)}
    n_hidden_assignments = 1 << len(hidden)
    tables = []
    for row in knots:
        outside = mask(index[p] for p in row if p in index)
        inside = mask(private[p] for p in row if p in private)
        even = odd = zeros = ones = 0
        for a in range(n_hidden_assignments):
            picked = a & inside
            if picked.bit_count() % 2:
                odd |= 1 << a
            else:
                even |= 1 << a
            if picked == 0:
                zeros |= 1 << a
            if picked == inside:
                ones |= 1 << a
        tables.append((outside, (odd,even), zeros, ones))

    # Compile the independently derived table relation to a tree elimination.
    for t in model.tables.values():
        for p in t.adjacent.values():
            if p not in index:
                index[p] = len(index)
    ops, seen = [], set()
    for root in model.tables:
        if root in seen:
            continue
        pending = [(root,None)]
        for v, prev in pending:
            seen.add(v)
            pending.extend((w,v) for w in model.tables[v].adjacent if w != prev)
        for v,prev in reversed(pending):
            tab = model.tables[v]
            par_bit = 1 << index[tab.adjacent[prev]] if prev is not None else 0
            all_bits = mask(index[p] for p in list(tab.external) + list(tab.adjacent.values()))
            bad = {mask(index[p] for p in r) for r in tab.forbidden}
            ops.append((all_bits ^ par_bit, par_bit, tab.parity, bad))

    literal_missing = set()
    for word in range(1 << len(external)):
        allowed = (1 << n_hidden_assignments) - 1
        for pub, parity, zero, one in tables:
            local = pub & word
            options = parity[local.bit_count() % 2]
            if local == 0:
                options |= zero
            if local == pub:
                options |= one
            allowed &= options
        if not allowed:
            literal_missing.add(word)
        assignment = word
        in_tree = True
        for others, parent_bit, required, forbidden in ops:
            here = assignment & others
            if here.bit_count() % 2 != required:
                if not parent_bit:
                    in_tree = False
                    break
                assignment |= parent_bit
                here |= parent_bit
            if here in forbidden:
                in_tree = False
                break
        assert in_tree == (not allowed)
    same = 0
    for a,b in combinations(external,2):
        delta = (1 << index[a]) | (1 << index[b])
        can_flip = any((word ^ delta) in literal_missing for word in literal_missing)
        assert can_flip == (model.family[a] == model.family[b])
        same += can_flip
    return {"births":len(rows), "external_words":1 << len(external),
            "missing_words":len(literal_missing), "legal_pairs":same,
            "pairs_checked":choose_two(len(external))}


def issue_record(tape, h, children):
    owner = {n:0 for n in range(1,9)}
    old_six = {}
    for i,row in enumerate(tape[:h-1],1):
        o = row[2:]
        owner.update(dict.fromkeys(o,i))
        old_six[mask(o)] = i
    fresh = mask(tape[h-1][2:])
    out = []
    for c in children:
        old = c & ~fresh
        record = {"post_names":c.bit_count(), "survivors":old.bit_count(),
                  "new_names":(c & fresh).bit_count(), "intact_six_issued_at":old_six.get(c)}
        if old.bit_count() <= 8:
            record["old_names_by_issuer"] = {}
            for name in members(old):
                record["old_names_by_issuer"].setdefault(str(owner[name]),[]).append(name)
        out.append(record)
    return out


def crossing(parts, groups):
    """Pairs inside a part whose two common names have different group labels."""
    total = 0
    for part in parts:
        seen = 0
        for group in groups:
            count = (part & group).bit_count()
            total += seen * count
            seen += count
    return total


def summary(twin, actual, labels, common):
    parts = {}
    for group in actual:
        shared = group & common
        if shared:
            sample = (shared & -shared).bit_length() - 1
            n = twin.family[sample]
            assert shared & ~twin.parts[n] == 0, "replay subdivides actual common names"
            parts[n] = twin.parts[n] & common
    direct = crossing(parts.values(), labels)
    whole = (sum(choose_two(g.bit_count()) for g in parts.values()) -
             sum(choose_two((g & common).bit_count()) for g in actual))
    assert 0 <= direct <= whole
    return {"kdir": direct, "K": whole, "common": common.bit_count()}, parts.values()


def replay(tape, facts, h, twin, long):
    _, _, *six = tape[h - 1]
    before, children = facts[h - 1]
    labels = list(children)
    actual = set(children)
    missing = mask(six)
    common = (sum(labels) & ~missing)
    t0, _ = summary(twin, actual, labels, common)
    was_live = bool(t0["kdir"])
    acted = set()
    family = 0
    withheld = []
    transfers = {}
    at = {}
    prefix = {}
    emptied = None
    how = None
    last = h
    last_result = {**t0, "all_sides_acted": False}
    check_count = 1
    replay_pairs = 0
    kept_rows = list(tape[:h-1])
    physical_checks = []

    def crosscheck(cut):
        assert physical_menus(kept_rows) == frozenset(twin.parts.values())
        physical_checks.append(cut)

    crosscheck(h)
    for i in range(h, len(tape)):
        k, row = i + 1, tape[i]
        before, children = facts[i]
        if before not in actual:
            assert all(not (before & g) for g in labels)
            if not long:
                prefix[str(k)] = {"family_birth": False, **last_result}
            continue
        family += 1
        x, y, *six = row
        inputs, outputs = mask((x,y)), mask(six)
        left = next(j for j, names in enumerate(labels) if (names >> x) & 1)
        assert (labels[left] & inputs) == inputs
        labels[left] = (labels[left] ^ inputs) | outputs
        acted.add(left)
        removed = bool(missing & inputs)
        if removed:
            missing |= outputs
            withheld.append(k)
        else:
            twin.step(row)
            kept_rows.append(row)
            common |= outputs
            replay_pairs += 1
        common &= ~inputs
        actual.remove(before)
        actual.update(children)
        measure, parts = summary(twin, actual, labels, common)
        check_count += 1
        if not removed and len(children) > 1:
            count = crossing(parts, [child & ~outputs for child in children])
            if count:
                transfers[str(k)] = count
        if was_live and not measure["kdir"]:
            emptied, how = family, ("used up" if removed else "healed")
        assert was_live or not measure["kdir"], "an empty direct set reappeared"
        was_live = bool(measure["kdir"])
        measure["all_sides_acted"] = len(acted) == len(labels)
        if family in (60, 120, 240):
            at[str(family)] = measure.copy()
            crosscheck(k)
        last, last_result = k, measure
        if not long:
            prefix[str(k)] = {"family_birth": True, **measure}
        if long and family == 240:
            break
    if physical_checks[-1] != last:
        crosscheck(last)
    return {"k": h, "kdir0": t0["kdir"], "size": facts[h - 1][0].bit_count(),
            "labels": len(labels), "at": at, "fam": family,
            "resulting_parts":issue_record(tape,h,facts[h-1][1]),
            "physical_reconstruction_cuts":physical_checks,
            "reached_240": family == 240, "earliest_empty_family_birth": emptied,
            "how": how, "last_family_cut": last, "last": last_result,
            "transfers": transfers, "num_transfers": len(transfers),
            "withheld_after_h": withheld, "verified_coarsenings": check_count,
            "verified_kept_births": replay_pairs, **({"by_cut": prefix} if not long else {})}


def read(path):
    return json.loads(path.read_text())


def run_tape(tape, selected, long):
    law = Menus()
    facts, twins = [], {}
    for k, row in enumerate(tape, 1):
        if k in selected:
            twins[k] = copy.deepcopy(law)
        facts.append(law.step(row))
    out = {}
    for h, orig in selected.items():
        result = replay(tape, facts, h, twins.pop(h), long)
        cutoff = orig["undetermined_from"]
        assert result["size"] == orig["size"]
        if "kdir0" in orig:
            assert result["kdir0"] == orig["kdir0"]
        for k,v in orig.get("at", {}).items():
            assert v == result["at"][k], (h, k, v, result["at"][k])
        if orig.get("emptied") is not None:
            assert (orig["emptied"], orig["how"]) == (result["earliest_empty_family_birth"],
                                                       result["how"])
        matched = {k:v for k,v in result["transfers"].items() if int(k) < cutoff}
        if isinstance(orig["transfers"], int):
            assert orig["transfers"] == len(matched), (h, orig["transfers"], matched)
        else:
            # Random-history rows identify transfer targets by zero-based tape
            # position. Our saved keys and the recorded 83-birth keys are births.
            expected = {str(int(k) + int(long)):v for k,v in orig["transfers"].items()}
            assert expected == matched, (h, expected, matched)
        if not long:
            for birth, val in orig["kdir_by_birth"].items():
                assert result["by_cut"][birth]["kdir"] == val
            for birth, val in orig["common_by_birth"].items():
                assert result["by_cut"][birth]["common"] == val
        result["author_censoring_birth"] = cutoff
        result["author_observed_family_births"] = orig["fam"]
        out[str(h)] = result
    return out


HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "results"


def effect_of_censoring(rebuilt):
    losses, controls = [], []
    depths = {}
    for seed in range(101,111):
        original = read(DATA / f"task3_name_{seed}_1500.json")
        repaired = rebuilt.get(str(seed), {})
        # A chain counts births. Random raw destinations use zero-based positions.
        depth = {r["k"]:1 for r in original["rows"]}
        for r in original["rows"]:
            h = r["k"]
            recovery = repaired.get(str(h))
            links = ([int(x) for x in recovery["transfers"]] if recovery
                     else [int(x)+1 for x in r["transfers"]])
            for k in links:
                assert k > h and k in depth
                depth[k] = max(depth[h]+1,depth[k])
            source = recovery or r
            if "240" in source["at"]:
                losses.append((seed,r["size"],len(links),source["at"],source["how"]))
        depths[str(seed)] = {"published":original["depth_kept"], "uncensored":max(depth.values())}
        for r in read(DATA / f"control_{seed}_1500.json"):
            recovery = repaired.get(str(r["k"]))
            if (recovery or r)["fam"] == 240:
                transfers = recovery["num_transfers"] if recovery else r["transfers"]
                controls.append((seed,r["size"],transfers))

    def rates(loss_rows,control_rows):
        def counts(rows):
            return {"observations":len(rows), "transfers":sum(v[2] for v in rows)}
        return {"loss":counts(loss_rows), "control":counts(control_rows)}

    side_counts = {}
    for acted in (False,True):
        cohort = [at["240"] for _,_,_,at,_ in losses if at["240"]["all_sides_acted"] == acted]
        side_counts["acted" if acted else "idle"] = {
            "observations":len(cohort), "directly_kept":sum(bool(c["kdir"]) for c in cohort)}
    return {
        "source":"Rebuilt formerly size-censored rows, original per-loss JSON for the other rows.",
        "eligible":len(losses), "after_240_by_side_status":side_counts,
        "after_family_births":{n:{"directly_kept":sum(bool(at[n]["kdir"]) for _,_,_,at,_ in losses),
                                   "whole_nonempty":sum(bool(at[n]["K"]) for _,_,_,at,_ in losses)}
                               for n in ("60","120","240")},
        "healed_by_240":sum(how == "healed" for _,_,_,_,how in losses),
        "used_up_by_240":sum(how is not None and how != "healed" for _,_,_,_,how in losses),
        "transfer_counts":rates(losses,controls),
        "transfer_counts_by_size":{
            f"{lo}-{hi}":rates([r for r in losses if lo <= r[1] <= hi],
                               [r for r in controls if lo <= r[1] <= hi])
            for lo,hi in ((0,99),(100,399),(400,10000))},
        "transfer_counts_by_seed":{
            str(s):rates([r for r in losses if r[0] == s], [r for r in controls if r[0] == s])
            for s in range(101,111)},
        "depths":depths}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recorded", action="store_true")
    parser.add_argument("--seed", type=int, action="append", default=[])
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    all_cases = not (args.recorded or args.seed)
    out = {}
    if args.recorded or all_cases:
        raw = read(HERE.parents[1] / "CARRY-CAUSES-20261213-001/replay/recharge.json")
        opening = list(raw["actual_rows"].values())
        out["literal_controls"] = {
            "seed":literal_control([]), "first":literal_control(opening[:1]),
            "second_cross":literal_control(opening[:2]),
            "second_double":literal_control([opening[0], [9,10,*range(15,21)]])}
        selected = {int(k):r for k,r in read(DATA / "task1.json").items()
                    if r["undetermined_from"] is not None}
        out["recorded"] = run_tape(opening, selected, False)
    out["random"] = {}
    for seed in args.seed if args.seed else (range(101,111) if all_cases else []):
        losses = read(DATA / f"task3_name_{seed}_1500.json")["rows"]
        controls = read(DATA / f"control_{seed}_1500.json")
        selected = {r["k"]:r for r in [*losses, *controls] if r["undetermined_from"] is not None}
        if not selected:
            continue
        rows = read(DATA / f"tapes/tape_name_{seed}.json")["rows"]
        results = run_tape(rows, selected, True)
        loss_ids = {r["k"] for r in losses}
        for r in results.values():
            r["type"] = "loss" if r["k"] in loss_ids else "control"
        out["random"][str(seed)] = results
    if all_cases:
        out["updated_random_totals"] = effect_of_censoring(out["random"])
    if args.write:
        assert all_cases
        (HERE / "uncensor_results.json").write_text(json.dumps(out, indent=2) + "\n")
    for k,r in out.get("recorded",{}).items():
        print("recorded", k, r["last"], r["transfers"])
    for s,results in out["random"].items():
        for k,r in results.items():
            print(s,k,r["type"],r["fam"],r["last"],r["num_transfers"])


if __name__ == "__main__":
    main()
