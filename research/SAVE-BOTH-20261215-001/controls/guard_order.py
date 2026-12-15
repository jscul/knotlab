"""Same literal updates under a variable order grouped by private side."""

from fractions import Fraction

from compose import issue_groups, literal_parts, trace
from paired import Diagram, SEED, compact, pay


class Names:
    def __init__(self, panel, rows):
        self.order = {}
        self.back = {}
        if len(panel["sites"]) == 1:
            return
        regions = {}
        for i, site in enumerate(panel["sites"], 1):
            for j, side in enumerate(site, 1):
                region = (i, j)
                first = 9 + 6 * ((side["raw"][0] - 9) // 6)
                for n in range(first, first + 6):
                    regions[n] = region
                prefix = f"site{i}_side{j}_"
                for row in rows:
                    if row.tag.startswith(prefix) or (row.tag == f"site{i}_decorate_second" and j == 2):
                        for n in row.issue:
                            regions[n] = region
        old = sorted(range(1, rows[-1].issue[-1] + 1), key=lambda n: (regions.get(n, (0, 0)), n))
        self.order = {n: code for code, n in enumerate(old, 1)}
        self.back = {code: n for n, code in self.order.items()}

    def encode(self, roster):
        return tuple(self.order.get(n, n) for n in roster)

    def decode(self, roster):
        return tuple(self.back.get(n, n) for n in roster)

    def parts(self, d, state):
        if not self.order:
            return literal_parts(d, state)
        root, current = state
        groups = issue_groups(self.decode(current))
        for group in groups:
            assert len(group) == 1 or d.meet(root, self.encode(group[:2]))
        result = []
        while groups:
            anchor, *rest = groups
            attached = [g for g in rest if d.meet(root, self.encode((anchor[0], g[0])))]
            result.append(frozenset(n for g in (anchor, *attached) for n in g))
            groups = [g for g in rest if g not in attached]
        return result


def physical_trace(panel, rows, checkpoints, omit=None):
    names = Names(panel, rows)
    if not names.order:
        return (*trace(rows, checkpoints, omit), names)
    d = Diagram()
    seed = names.encode(SEED)
    state = (d.primitive(seed), frozenset(seed))
    saved, prices = {}, []
    for rank, row in enumerate(rows, 1):
        if rank == omit:
            continue
        before = state
        state, status = pay(d, state, names.encode(row.pair), names.encode(row.issue))
        if status != "paid":
            return d, saved, prices, {"rank": rank, "status": status, "pair": row.pair}, names
        first = row.pair[0]
        size = sum(len(g) for g in issue_groups(names.decode(before[1]))
                   if first in g or d.meet(before[0], names.encode((first, g[0]))))
        prices.append({"rank": rank, "tag": row.tag, "paid": row.pair, "fresh": row.issue,
                       "population": len(before[1]), "price": Fraction(2, len(before[1]) * (size - 1))})
        if rank in checkpoints:
            saved[rank] = state
        if len(d.nodes) > 50000:
            d, kept = compact(d, {"current": state, **saved})
            state = kept.pop("current")
            saved = kept
    return d, saved, prices, None, names
