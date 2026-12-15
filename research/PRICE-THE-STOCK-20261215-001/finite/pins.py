"""Exact supported arities, constant incidences and exposure on physical trees."""

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from pathlib import Path

from guards import RESEARCH, SEED_TO_EVEN, law, meets, part, pay, phase

sys.path.insert(0, str(RESEARCH / "TWO-COUNTS-20261212-001" / "tree"))
from trees import SEED, adj, birth


def values(mask):
    return tuple(i for i in (0, 1) if mask & (1 << i))


def affine(rows):
    assert rows
    first = min(rows)
    shifted = {w ^ first for w in rows}
    return all(a ^ b in shifted for a,b in combinations(shifted, 2))


def route(graph, a, b):
    onto = {a: None}
    found = [a]
    for w in found:
        if w == b:
            break
        for u in graph[w]:
            if u not in onto:
                onto[u] = w
                found.append(u)
    back = [b]
    while back[-1] != a:
        back.append(onto[back[-1]])
    return tuple(reversed(back))


class Reduced:
    def __init__(self, shape, physical, spent_inside):
        sizes, _ = shape
        graph = tuple(map(tuple, adj(shape)))
        holders = len(sizes)
        names = [set() for _ in graph]
        outside_parts = []
        for part in physical:
            outside_parts.append(set(part.names))
            for name in part.names:
                names[law.origin(name)].add(name)
        assert tuple(map(len, names[:holders])) == sizes

        @cache
        def stem(u, parent):
            return frozenset(names[u]).union(*(stem(v, u) for v in graph[u] if v != parent))

        @cache
        def raw(u):
            arity = sizes[u] + len(graph[u])
            forbidden = (1 << sizes[u]) - 1
            for i,v in enumerate(graph[u], sizes[u]):
                forbidden |= (len(stem(v, u)) % 2) << i
            assert arity <= 8 and forbidden.bit_count() % 2 == 0
            return tuple(n for n in range(1 << arity) if n not in (0, forbidden) and n.bit_count() % 2 == 0)

        @cache
        def cut(u, apart):
            permitted = raw(u)
            for i, v in enumerate(graph[u], sizes[u]):
                if v != apart:
                    reachable = values(support(v, u))
                    permitted = tuple(w for w in permitted if (w >> i) % 2 in reachable)
            return permitted

        @cache
        def support(u, v):
            if u < holders:
                i = sizes[u] + graph[u].index(v)
                return sum(1 << x for x in {(w >> i) % 2 for w in cut(u, v)})
            parity = {0}
            for z in graph[u]:
                if z != v:
                    parity = {a ^ b for a in parity for b in values(support(z, u))}
            target = (len(graph[u])-1) % 2
            return sum(1 << (target ^ a) for a in parity)

        self.live = {}
        self.pins = {}
        self.owners = {}
        for u, edges in enumerate(graph):
            for v in edges:
                if u > v:
                    continue
                such = support(u, v) & support(v, u)
                assert such
                side = stem(u, v)
                crossing = [i for i,p in enumerate(outside_parts) if p.intersection(side) and p.difference(side)]
                assert len(crossing) == int(such == 3), (u,v,crossing,such,shape)
                if such == 3:
                    self.live[u,v] = crossing[0]
                else:
                    self.pins[u,v] = values(such)[0]

        for u in range(holders):
            ways = cut(u, -1)
            nr = sizes[u]
            live_ports = tuple((i, self.live[min(u,v),max(u,v)]) for i,v in enumerate(graph[u],nr)
                               if (min(u,v),max(u,v)) in self.live)
            a = nr + len(live_ports)
            selected = tuple(range(nr)) + tuple(i for i,_ in live_ports)
            rows = {sum(((w >> original) & 1) << j for j,original in enumerate(selected)) for w in ways}
            assert rows
            spot = {i for _,i in live_ports}.union(i for i,p in enumerate(outside_parts) if p & names[u])
            assert len(spot) <= 1
            if selected:
                assert len(spot) == 1
                assert all(sum(1 << v for v in {(w >> b) % 2 for w in rows}) == 3 for b in range(a))
            other = not affine(rows)
            if other:
                assert a >= 3 and len(spot) == 1
                scar = tuple(self.pins[min(u,v),max(u,v)] for v in graph[u] if (min(u,v),max(u,v)) in self.pins)
                assert 1 not in scar
                if len(live_ports) <= 1:
                    if u != 0 or nr != 8:
                        assert 3 <= nr <= 6
                    loose = {w & ((1 << nr)-1) for w in rows}
                    expected = {w for w in range(1,(1 << nr)-1)
                                if live_ports or w.bit_count()%2 == 0}
                    assert loose == expected, (u,nr,ways,loose,expected)
            self.owners[u] = dict(loose=nr, live_incidence=len(live_ports), arity=a,
                                  owner=next(iter(spot), None), nonaffine=other,
                                  previously_doubled=u in spent_inside,
                                  z=(a-2) if other and len(live_ports)>=2 else 0,
                                  marked=int(other and u in spent_inside), supported=len(rows))
        self.graph = graph
        self.physical = outside_parts
        self.z = sum(o["z"] for o in self.owners.values())
        self.historical_z = sum(o["arity"]-2 for o in self.owners.values() if o["marked"])
        self.k = sum(o["marked"] for o in self.owners.values())
        self.v = sum(1+F(o["arity"]-3,4) for o in self.owners.values() if o["marked"])

    def test_hits(self):
        """All first-holder rows at full physical partner multiplicity."""
        worst_margin, historical_margin = None, None
        for i, external in enumerate(self.physical):
            appearances = Counter(map(law.origin, external))
            exceptional = {h for h,o in self.owners.items() if o["owner"] == i and o["z"]}
            inherited = {h for h,o in self.owners.items() if o["owner"] == i and o["marked"]}
            required = sum(self.owners[h]["z"] for h in exceptional)
            history_required = sum(self.owners[h]["arity"]-2 for h in inherited)
            marked_weight = sum(1+F(self.owners[h]["arity"]-3,4) for h in inherited)
            for h in appearances:
                count, history_count = 0, 0
                for j, n in appearances.items():
                    way = route(self.graph, h, j)
                    if h == j:
                        n -= 1
                    if not n:
                        continue
                    assert all((min(a,b),max(a,b)) not in self.pins for a,b in zip(way,way[1:]))
                    if exceptional.intersection(way):
                        count += n
                    if inherited.intersection(way):
                        history_count += n
                assert count >= required and history_count >= history_required >= marked_weight
                if required:
                    margin = count-required
                    worst_margin = margin if worst_margin is None else min(worst_margin,margin)
                if history_required:
                    margin = history_count-history_required
                    historical_margin = margin if historical_margin is None else min(historical_margin,margin)
        return worst_margin, historical_margin


def audit(tape=None, *, seed=None, limit=None):
    sampler = random.Random(seed) if tape is None else None
    if tape is not None:
        limit = len(tape)
    state, shape = (law.seed_part(),), SEED
    spent_inside = {0}
    old = Reduced(shape, state, spent_inside)
    samples, saved, transitions = {}, [], Counter()

    def save(label, rank, owner, state):
        samples.setdefault(label, {"rank": rank, "holder": owner, "detail": state.owners[owner],
                                   "pin_count_and_values": dict(Counter(state.pins.values()))})

    save("initial_eight", 0, 0, old)
    peak_z, peak_history, peak_k, peak_v = old.z, old.historical_z, old.k, old.v
    min_margin, min_historical_margin = None, None
    for rank in range(1, limit+1):
        if tape is not None:
            pair = tape[rank-1]
        else:
            first = sampler.choice(sorted(n for p in state for n in p.names))
            second = sampler.choice(sorted(n for n in part(state,first).names if n!=first))
            pair = (first,second)
        state = pay(state, pair, rank)
        a,b = sorted(map(law.origin,pair))
        way = route(old.graph,a,b)
        touches = any(old.owners[h]["z"] for h in way if h in old.owners)
        touched_history = any(old.owners[h]["marked"] for h in way if h in old.owners)
        charged_double = int(a == b and a not in spent_inside and old.owners[a]["nonaffine"])
        terminal_ordinary = sum(old.owners[h]["loose"] == 3 and old.owners[h]["nonaffine"] and h not in spent_inside
                                for h in (a,b)) if a != b else 0
        if a == b:
            spent_inside.add(a)
        shape = birth(shape,a,b)
        new = Reduced(shape,state,spent_inside)
        peak_z, peak_v = max(peak_z,new.z), max(peak_v,new.v)
        peak_history, peak_k = max(peak_history,new.historical_z), max(peak_k,new.k)
        zd, vd = new.z-old.z, new.v-old.v
        hzd = new.historical_z-old.historical_z
        assert zd <= (4 if a == b else 0) and (not touches or zd <= -1)
        assert hzd <= 4*charged_double and (not touched_history or hzd <= -1)
        assert vd <= (F(7,4) if a == b else 0) and (not touched_history or vd <= -F(1,4))
        assert len(new.physical)-len(old.physical)+new.k-old.k <= charged_double+terminal_ordinary
        assert zd <= 0 or new.owners[a]["z"] > old.owners[a]["z"]
        assert all(new.owners[h]["arity"] <= old.owners[h]["arity"] for h in old.owners)
        assert all(not new.owners[h]["nonaffine"] or old.owners[h]["nonaffine"] for h in old.owners)
        for h, info in new.owners.items():
            if info["z"] and not info["loose"] and info["arity"] == 3:
                save("zero_loose_arity_three", rank, h, new)
            if info["nonaffine"] and info["previously_doubled"] and info["live_incidence"] <= 1 and h:
                save("old_double_now_ordinary", rank, h, new)
            if info["loose"] == 1 and info["live_incidence"] == 1:
                save("one_loose_one_live_incidence", rank, h, new)
        if zd > 0:
            save("same_holder_positive", rank, a, new)
        if zd < 0:
            old_mark = next(h for h in way if h in old.owners and old.owners[h]["z"]) if touches else a
            save("exception_spent", rank, old_mark, new)
        if old.owners[a]["loose"] == 3 and a == b:
            save("ordinary_triple_after_double", rank, a, new)
        if 1 in new.pins.values():
            save("one_pin", rank, 0, new)
        found, historical = new.test_hits()
        if found is not None:
            min_margin = found if min_margin is None else min(min_margin,found)
        if historical is not None:
            min_historical_margin = historical if min_historical_margin is None else min(min_historical_margin,historical)
        transitions[("same holder" if a == b else "cross holder", zd, hzd, str(vd))] += 1
        saved.append({"rank": rank, "pair": pair, "two_live_ports_stock": new.z, "historical_arity_stock": new.historical_z,
                      "historical_count": new.k, "historical_mark_weight": new.v,
                      "pinned_incidences": len(new.pins), "physical_parts": sorted(map(len,new.physical)),
                      "ordinary_terminal_singles": terminal_ordinary, "ordinary_first_double": charged_double})
        old = new
    return {"seed": seed, "transitions": {str(k): v for k,v in transitions.items()},
            "max_two_live_ports_stock": peak_z, "max_historical_arity_stock": peak_history, "max_historical_count": peak_k,
            "max_historical_mark_weight": peak_v, "minimum_two_port_hit_slack": min_margin,
            "minimum_historical_hit_slack": min_historical_margin,
            "examples": samples, "tape": saved}


def fixed_inputs(full):
    ordinary, _, _, groups, _, _, _ = phase(0,"opening")
    lone = law.six(6)
    empty_holder = list(SEED_TO_EVEN) + [lone[i:i+2] for i in (0,2,4)]
    empty_holder += [(law.six(7)[0],law.six(8)[0])]
    triple = list(ordinary)+[groups[1][:2]]
    fresh_six_double = list(ordinary)+[groups[-1][:2]]
    yield "triple_double", triple
    yield "first_double_of_ordinary_six", fresh_six_double
    yield "zero_loose_holder", empty_holder
    if full:
        yield "four_guard_batches_chain", phase(4,"chain")[0]
        yield "four_guard_batches_release", phase(4,"release")[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    fixed = {label:audit(tape) for label,tape in fixed_inputs(not args.pilot)}
    seeds = [19] if args.pilot else [19,29,37,41,53,61]
    random_rows = [audit(seed=s,limit=12 if args.pilot else 36) for s in seeds]
    args.output.write_text(json.dumps({"fixed":fixed,"free_draws":random_rows},default=str,indent=2)+"\n")


if __name__ == "__main__":
    main()
