"""Capped exact observer for a single actual accepted growth event."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import combinations, product

from pysat.solvers import Glucose4, Minisat22

from reading import ALL, ORIGINALS, Tape, compare, complement, selected_names
from grown_census import cnf, pins
from grown_inputs import digest


@dataclass(frozen=True)
class Limits:
    colorings_per_pair: int = 384
    distinct_quartets: int = 8192
    conflicts_per_query: int = 60000
    backgrounds_per_comparison: int = 128
    original_private_measurement: bool = True


def related(tape):
    graph = {i: set() for i in range(1, tape.a0)}
    grown = defaultdict(list)
    for i in graph:
        for name in tape.knots[i]:
            if name in tape.born:
                grown[name].append(i)
        if tape.payers[i] not in tape.lower_payers:
            for earlier in tape.donors[i]:
                graph[earlier].add(i)
                graph[i].add(earlier)
    for holders in grown.values():
        for i, j in combinations(holders, 2):
            graph[i].add(j)
            graph[j].add(i)
    return graph


def connected_to(graph, names, first):
    reached, waiting = {first}, deque((first,))
    while waiting:
        n = waiting.popleft()
        for near in (graph[n] & names) - reached:
            reached.add(near)
            waiting.append(near)
    return reached


def component_boundary(graph, selected, first):
    detached = selected - connected_to(graph, selected, first)
    if detached:
        node = min(detached)
        component = connected_to(graph, detached, node)
        border = set().union(*(graph[i] for i in component)) - component
        return node, border
    return None


class Separate:
    def __init__(self, tape, outputs, graph, limits):
        n = tape.a0 - 1
        self.select = tuple(tuple(2 * i + side + 1 for i in range(n)) for side in (0, 1))
        self.first = tuple(tape.born[v] for v in outputs)
        self.graph = graph
        self.limits = limits
        key = lambda s, i: self.select[s][i-1]
        constraints = [(-a, -b) for a, b in zip(*self.select, strict=True)]
        for s, age in enumerate(self.first):
            allowed = connected_to(graph, set(graph), age)
            constraints.append((key(s, age),))
            constraints.extend((-key(s, i),) for i in set(graph) - allowed)
            if not limits.original_private_measurement:
                permitted = [key(s, i) for v, i in tape.born.items() if i in allowed and v not in tape.closing]
                constraints.append(permitted)
        for i in graph:
            grown = tuple(v for v in tape.knots[i] if v in tape.born)
            for a, b in combinations(grown, 2):
                h, j = tape.born[a], tape.born[b]
                constraints.extend(((-key(0, h), -key(1, j)), (-key(1, h), -key(0, j))))
            for s in (0, 1):
                step = key(s, i)
                for v in grown:
                    earlier = tape.born[v]
                    if earlier != i:
                        constraints.append((-step, key(s, earlier)))
                if tape.payers[i] not in tape.lower_payers:
                    constraints.append((-step, *(key(s, earlier) for earlier in tape.donors[i])))
        self.board = Minisat22(bootstrap_with=constraints)

    def search(self):
        self.board.conf_budget(self.limits.conflicts_per_query)
        found = self.board.solve_limited()
        if found is not True:
            return found, None
        model = set(self.board.get_model())
        selected = tuple({i for i, k in enumerate(side, 1) if k in model} for side in self.select)
        for s, (chosen, first) in enumerate(zip(selected, self.first, strict=True)):
            detached = component_boundary(self.graph, chosen, first)
            if detached:
                at, border = detached
                self.board.add_clause([-self.select[s][at-1], *(self.select[s][j-1] for j in sorted(border))])
                return True, None
        self.board.add_clause([-k if i in selected[s] else k for s, side in enumerate(self.select) for i, k in enumerate(side, 1)])
        return True, tuple(tuple(sorted(choices)) for choices in selected)

    def close(self):
        self.board.delete()


def read_axes(board, axes):
    half = tuple(w for w in ALL[:8] if board.solve(assumptions=pins(axes, w)))
    return half + tuple(complement(w) for w in reversed(half))


def stages(tape, parts, limits):
    names = tuple(selected_names(tape, ages) for ages in parts)
    reads = tuple(tuple(sorted((side - other - set(tape.closing)) - (set() if limits.original_private_measurement else ORIGINALS)))
                  for side, other in (names, names[::-1]))
    for own in product(*reads):
        for original in combinations(sorted(ORIGINALS - set(own)), 2):
            axes = original + own
            if any(tuple(sorted(triple)) in tape.stage for triple in combinations(axes, 3)):
                continue
            yield own, axes


def evaluate(base, prior_accepted_events, current_accepted_event, *, limits=None):
    """Return qualified, absent, or unresolved on one actual stable prebirth stage."""
    limits = Limits(**limits) if isinstance(limits, dict) else limits or Limits()
    events = tuple(prior_accepted_events) + (current_accepted_event,)
    tape = Tape(base, events)
    result = {"birth": tape.a0, "actual_offer": current_accepted_event, "before_sha256": digest(tape.before),
              "status": "absent", "pair_searches": [], "counts": Counter()}
    if tape.a0 in tape.introduced:
        return result | {"reason": "fresh_third_extends_every_prior_word"}
    old_outputs = tuple(v for v in tape.closing if v in tape.born)
    if len(old_outputs) < 2 or len(tape.born) < (2 if limits.original_private_measurement else 4):
        return result | {"reason": "not_enough_earlier_grown_distinctions"}
    graph = related(tape)
    resolved_words, open_reasons = {}, set()
    with Glucose4(bootstrap_with=cnf(tape.before)) as before, Glucose4(bootstrap_with=cnf(tape.stage)) as after:
        for joined in combinations(old_outputs, 2):
            row = {"joined": joined, "assigned": 0, "connected": 0}
            result["pair_searches"].append(row)
            if any(set(joined) <= set(law) for law in tape.before):
                row["status"] = "earlier_joint_use"
                continue
            chooser = Separate(tape, joined, graph, limits)
            try:
                while row["assigned"] < limits.colorings_per_pair:
                    found, parts = chooser.search()
                    if found is not True:
                        row["status"] = "exhausted" if found is False else "conflict_budget"
                        if found is None:
                            open_reasons.add("conflict_budget")
                        break
                    row["assigned"] += 1
                    if parts is None:
                        continue
                    row["connected"] += 1
                    for own, axes in stages(tape, parts, limits):
                        if axes not in resolved_words:
                            if len(resolved_words) >= limits.distinct_quartets:
                                open_reasons.add("quartet_budget")
                                break
                            allowed = read_axes(after, axes)
                            prior = read_axes(before, axes) if len(allowed) < 16 else allowed
                            resolved_words[axes] = (prior, allowed)
                        tables = resolved_words[axes]
                        if tables[0] == tables[1]:
                            continue
                        result["counts"]["changed_quartet_comparisons"] += 1
                        check = compare(tape.base, events, parts=parts, joined=joined, axes=axes, private_outputs=own,
                                        raw_tables=tables, background_limit=limits.backgrounds_per_comparison)
                        result["counts"][check["at"]] += 1
                        if check.get("unresolved"):
                            open_reasons.add("background_budget")
                        if check["passes"]:
                            row["status"] = "qualified"
                            return result | {"status": "qualified", "certificate": check, "distinct_read_tables": len(resolved_words)}
                    if "quartet_budget" in open_reasons:
                        row["status"] = "quartet_budget"
                        break
                else:
                    row["status"] = "coloring_budget"
                    open_reasons.add("coloring_budget")
            finally:
                chooser.close()
            if "quartet_budget" in open_reasons:
                break
    return result | {"status": "unresolved" if open_reasons else "absent", "unresolved_reasons": sorted(open_reasons),
                     "distinct_read_tables": len(resolved_words)}
