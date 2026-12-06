"""Lazy clauses for rooting one selected history at its required output.

The full graph contains all writes before the observed closing write.
Each grown name induces a clique. A write with an upper-only paying
pair also has an undirected edge to every earlier actual donor.

If a selected component C omits the root, every rooted selection that
keeps a v in C must leave C somewhere along a path from v to the root.
It must therefore select a member of the full graph boundary of C.
The clause (-v OR boundary(C)) is valid for every rooted selection and
rejects the current selection. Applying this for every disconnected
component gives a complete lazy test, with selection of the root required.
"""

from collections import defaultdict
from collections.abc import Mapping
from itertools import combinations


class GrowthConnections:
    """Index a Tape's full preclosing graph without materializing the cliques."""

    def __init__(self, tape):
        self.ages = frozenset(range(1, tape.a0))
        self._roots = dict(tape.born)
        self._grown = {}
        incident = defaultdict(list)
        donors = defaultdict(set)
        for age in range(1, tape.a0):
            grown = tuple(v for v in tape.knots[age] if v in self._roots)
            self._grown[age] = grown
            for v in grown:
                incident[v].append(age)
            if tape.payers[age] in tape.lower_payers:
                continue
            for earlier in tape.donors[age]:
                if earlier not in self.ages or earlier >= age:
                    raise ValueError(f"Invalid earlier payer donor {earlier} at birth {age}")
                donors[age].add(earlier)
                donors[earlier].add(age)
        self._incident = {v: tuple(ages) for v, ages in incident.items()}
        self._donors = {age: tuple(sorted(neighbors)) for age, neighbors in donors.items()}
        self._supports = {}

    def _selection(self, selected):
        ages = set(selected)
        if not ages <= self.ages:
            raise ValueError("Selection contains an age outside the preclosing graph")
        return ages

    def _walk(self, start, allowed, *, boundary=False):
        visited, waiting = {start}, [start]
        expanded = set()
        outside = set() if boundary else None

        def use(neighbors):
            for age in neighbors:
                if age in allowed:
                    if age not in visited:
                        visited.add(age)
                        waiting.append(age)
                elif outside is not None:
                    outside.add(age)

        while waiting:
            age = waiting.pop()
            use(self._donors.get(age, ()))
            for name in self._grown[age]:
                if name not in expanded:
                    expanded.add(name)
                    use(self._incident[name])
        return visited, outside

    def available(self, operand):
        """Return all ages that could reach the output under any selection."""
        root = self._roots.get(operand)
        if root not in self.ages:
            return frozenset()
        if root not in self._supports:
            reached, _ = self._walk(root, self.ages)
            component = frozenset(reached)
            self._supports.update(dict.fromkeys(component, component))
        return self._supports[root]

    def connected(self, selected, operand):
        chosen = self._selection(selected)
        root = self._roots.get(operand)
        return root in chosen and self._walk(root, chosen)[0] == chosen

    def cut(self, selected, operand, selectors):
        """Return violating clauses as tuples of signed SAT literals.

        `selectors` can be an age-to-variable mapping, a callable on an age,
        or a flat sequence with birth 1 at index 0. Every variable is
        positive. Components, vertices and boundary literals are ordered
        by birth. An absent preclosing output gives an empty clause.
        """
        chosen = self._selection(selected)
        root = self._roots.get(operand)
        if root not in self.ages:
            return [()]
        if isinstance(selectors, Mapping):
            variable = selectors.__getitem__
        elif callable(selectors):
            variable = selectors
        else:
            def variable(age):
                return selectors[age - 1]

        if root in chosen:
            reachable, _ = self._walk(root, chosen)
            detached, clauses = chosen - reachable, []
        else:
            detached, clauses = chosen.copy(), [(variable(root),)]
        while detached:
            component, boundary = self._walk(min(detached), chosen, boundary=True)
            detached.difference_update(component)
            tail = tuple(variable(age) for age in sorted(boundary))
            clauses.extend((-variable(age), *tail) for age in sorted(component))
        return clauses

    def check(self, selected, operand, selectors):
        clauses = self.cut(selected, operand, selectors)
        return not clauses, clauses


def self_check():
    """Compare every selector subset of a small graph to a pairwise reference."""
    from types import SimpleNamespace

    base = ((0, 1, 2), (0, 1, 3), (4, 5, 6), (7, 8, 9))
    raw = (
        ((0, 1, 27), (0, 1)), ((0, 2, 27), (0, 2)), ((1, 3, 27), (1, 3)),
        ((0, 4, 5), (4, 5)), ((0, 4, 6), (4, 6)), ((0, 4, 27), (0, 4)),
        ((7, 8, 28), (7, 8)), ((4, 5, 28), (4, 5)), ((0, 4, 28), (0, 4)),
        ((7, 8, 10), (7, 8)), ((0, 27, 29), (0, 27)),
    )
    lower = {pair for law in base for pair in combinations(law, 2)}
    holdings, donors = defaultdict(list), [None]
    for age, (law, payer) in enumerate(raw, 1):
        if payer not in lower and not holdings[payer]:
            raise AssertionError(f"Toy write {age} lacks its historical payer")
        donors.append(tuple(holdings[payer]))
        for pair in combinations(law, 2):
            holdings[pair].append(age)
    tape = SimpleNamespace(a0=len(raw), born={27: 1, 28: 7, 29: 11}, donors=donors, lower_payers=lower,
                           knots=(None, *(law for law, _ in raw)), payers=(None, *(payer for _, payer in raw)))
    indexed = GrowthConnections(tape)
    vertices = tuple(range(1, tape.a0))
    words = {i: set(tape.knots[i]) for i in vertices}
    graph = {i: set() for i in vertices}
    for i, j in combinations(vertices, 2):
        if words[i] & words[j] & tape.born.keys() or tape.payers[j] not in lower and set(tape.payers[j]) < words[i]:
            graph[i].add(j)
            graph[j].add(i)
    if 8 in graph[4] or not {4, 5, 6} <= graph[9] or not indexed.connected((3, 6, 7, 9), 28):
        raise AssertionError("The toy lost its lower-payer exclusion, alternate donor, or sparse clique")

    def brute(selected, root):
        if root not in selected:
            return False
        seen = {root}
        while True:
            reached = seen | {v for i in seen for v in graph[i] if v in selected}
            if reached == seen:
                return reached == selected
            seen = reached

    selectors = tuple(2 * age + 5 for age in vertices)
    by_age = dict(zip(vertices, selectors, strict=True))
    subsets = [set(picked) for count in range(len(vertices) + 1) for picked in combinations(vertices, count)]
    examined = 0
    for operand in (27, 28):
        root = tape.born[operand]
        clauses, rooted = set(), []
        for selection in subsets:
            expected = brute(selection, root)
            result, proposal = indexed.check(selection, operand, selectors)
            if result != expected or indexed.connected(selection, operand) != expected:
                raise AssertionError((operand, selection, result, expected))
            if proposal != indexed.cut(sorted(selection, reverse=True), operand, by_age):
                raise AssertionError("Cut order or selector indexing is unstable")
            truth = {by_age[age] for age in selection}
            if any(any(lit in truth if lit > 0 else -lit not in truth for lit in row) for row in proposal):
                raise AssertionError("The rejected model satisfies an emitted clause")
            if expected:
                rooted.append(truth)
            clauses.update(proposal)
            examined += 1
        if any(not any(lit in truth if lit > 0 else -lit not in truth for lit in row)
               for truth in rooted for row in clauses):
            raise AssertionError("A lazy clause rejects a valid rooted selection")
        support = {age for age in vertices if any(by_age[age] in truth for truth in rooted)}
        if indexed.available(operand) != support:
            raise AssertionError("Ground support reduction discards a possible rooted selection")
    if indexed.available(29) or indexed.check((), 29, selectors) != (False, [()]):
        raise AssertionError("The observed closing write entered the selectable graph")
    return {"selector_subsets_checked": examined, "selectable_births": len(vertices)}


if __name__ == "__main__":
    print(self_check())
