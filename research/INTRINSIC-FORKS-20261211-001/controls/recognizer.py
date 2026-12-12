"""An intrinsic delayed reading of a small unordered E8 roster."""

from itertools import combinations, permutations, product


class Record:
    def __init__(self, roster):
        self.holders = tuple(frozenset(row) for row in roster)
        self.names = tuple(range(len(self.holders)))
        self.links = {i: {} for i in self.names}
        for a, b in combinations(self.names, 2):
            shared = self.holders[a] & self.holders[b]
            if shared:
                assert len(shared) in (1, 2)
                self.links[a][b] = self.links[b][a] = shared
        inferred = []
        for seed in self.names:
            order = [seed]
            waiting = set(self.names) - {seed}
            while waiting:
                old = set(order)
                candidate = next((v for v in sorted(waiting) if sum(len(names) for u, names in self.links[v].items() if u in old) == 2), None)
                if candidate is None:
                    break
                order.append(candidate)
                waiting.remove(candidate)
            if not waiting:
                inferred.append(order)
        assert inferred
        self.stops = {order[0] for order in inferred}

        def outside_arcs(order):
            seen = set()
            directed = {}
            for v in order:
                if v not in self.stops:
                    directed[v] = {u: ns for u, ns in self.links[v].items() if u in seen}
                    assert sum(map(len, directed[v].values())) == 2
                seen.add(v)
            return directed

        self.parents = outside_arcs(inferred[0])
        assert all(outside_arcs(order) == self.parents for order in inferred)
        self.types = {}

    def type(self, root):
        if root in self.types:
            return self.types[root]
        vertices = [root]
        for v in vertices:
            for p in self.parents.get(v, {}):
                if p not in vertices:
                    vertices.append(p)

        def encode(signatures):
            key = {s: k for k, s in enumerate(sorted(set(signatures.values())))}
            return {i: key[s] for i, s in signatures.items()}

        colors = encode({v: (v != root, v in self.stops) for v in vertices})
        while True:
            refined = encode({v: (colors[v],
                                  tuple(sorted((colors[a], len(ls)) for a, ls in self.parents.get(v, {}).items())),
                                  tuple(sorted((colors[b], len(self.parents[b][v])) for b in vertices
                                               if v in self.parents.get(b, {})))) for v in vertices})
            if refined == colors:
                break
            colors = refined
        bins = [tuple(v for v in vertices if colors[v] == c) for c in sorted(set(colors.values()))]
        least = None
        for cells in product(*(tuple(permutations(b)) for b in bins)):
            order = sum(cells, ())
            assert order[0] == root
            code = (len(order), tuple(int(v in self.stops) for v in order),
                    tuple(len(self.parents.get(v, {}).get(a, ())) for v in order for a in order))
            if least is None or code < least:
                least = code
        self.types[root] = least
        return least

    def unfold(self, root):
        if root in self.stops:
            return ()
        return tuple(sorted(self.unfold(parent) for parent, names in self.parents[root].items() for _ in names))

    def single_children(self, root):
        result = []
        for child, old in self.parents.items():
            if len(old.get(root, ())) == 1:
                other, = set(old) - {root}
                result.append((child, other))
        assert len(result) <= 4
        return result

    def ancestors(self, root, depth):
        levels = [(root,)]
        for _ in range(depth):
            if any(v in self.stops for v in levels[-1]):
                return None
            levels.append(tuple(a for v in levels[-1] for a, links in self.parents[v].items() for _ in links))
        all_vertices = [v for group in levels for v in group]
        return levels if len(all_vertices) == len(set(all_vertices)) else None

    def physical_edges(self, chosen):
        return {next(iter(names)) for i in chosen for j, names in self.links[i].items()
                if j in chosen and len(names) == 1}, sum(
            len(names) for i in chosen for j, names in self.links[i].items() if j in chosen) // 2

    def read(self, root):
        assert root not in self.stops
        chosen, boundary = {root}, {root}
        edges, completed = set(), []
        depth = 0

        def report(status):
            return {"status": status, "selected": frozenset(chosen), "boundary": frozenset(boundary), "levels": completed}

        while True:
            count = depth + 1
            want = 2 if count & (count - 1) == 0 else 1
            height = count.bit_length() - 1
            stage = []
            if any(len(self.single_children(parent)) < 4 for parent in boundary):
                return report("pending")
            for parent in boundary:
                ranked = sorted((self.type(other), child, other) for child, other in self.single_children(parent))
                if len({record[0] for record in ranked}) != 4:
                    return report("type tie")
                for ty, child, other in ranked[:want]:
                    ancestry = self.ancestors(other, height + 1)
                    if ancestry is None:
                        return report("incomplete side")
                    stage.append((parent, child, other, ty, ancestry))

            neighborhood = chosen | {a for v in chosen for a in self.links[v]}
            extras = set()
            growing = chosen.copy()
            expected_edges = edges.copy()
            encountered = set()
            for parent, child, other, _, ancestry in stage:
                all_extra = {x for layer in ancestry for x in layer}
                if (all_extra & (extras | neighborhood)) or child in growing:
                    return report("intersecting side or child")
                extras.update(all_extra)
                encountered.add(child)
                side = {x for layer in ancestry[:-1] for x in layer}
                growing.update(side | {child})
                for a, b in ((child, parent), (child, other)):
                    link, = self.parents[a][b]
                    expected_edges.add(link)
                for group in ancestry[:-2]:
                    for a in group:
                        for links in self.parents[a].values():
                            link, = links
                            expected_edges.add(link)
            if encountered & extras:
                return report("child meets extra generation")
            measured, total = self.physical_edges(growing)
            if measured != expected_edges or total != len(growing) - 1:
                return report("unwanted physical sharing")
            suppliers = {}
            for v in growing:
                for a, same in self.parents.get(v, {}).items():
                    if a not in growing:
                        suppliers[a] = suppliers.get(a, 0) + len(same)
            if any(n > 2 for n in suppliers.values()):
                return report("outside supplier exceeds two")
            completed.append(tuple(stage))
            chosen, boundary, edges = growing, encountered, expected_edges
            depth += 1

    def index(self, physical_row):
        return self.holders.index(frozenset(physical_row))

    def named(self, decision, rename=None):
        rename = {} if rename is None else rename

        def holder(i):
            return tuple(sorted(rename.get(x, x) for x in self.holders[i]))

        return {"status": decision["status"], "selected": sorted(holder(i) for i in decision["selected"]),
                "boundary": sorted(holder(i) for i in decision["boundary"]),
                "levels": [sorted((holder(parent), holder(child), holder(other), ty,
                                    tuple(tuple(sorted(holder(i) for i in layer)) for layer in side))
                                   for parent, child, other, ty, side in stage) for stage in decision["levels"]]}
