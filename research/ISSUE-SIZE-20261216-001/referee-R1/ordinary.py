"""The ordinary comparison process, written from the last paragraph of design.md alone
(and renewal.md's restatement of its order of operations):

Complete parts. A birth group per issue, initially one eight (not an issued six). Spend
two in one part and put the new six in that part. Ordinarily separate every shortened
group when it reaches two. For a double of an intact (issued) six in a part larger than
six, link its four survivors R to the fresh U. Suspend separation at two for linked R.
When one R pays elsewhere leaving one, release U intact. When one U pays elsewhere,
cancel the link and separate R if already two. On an internal R-R, R-U or U-U payment
cancel before ordinary splitting of R and before any new linking. Two links touched
together: same rule for each, an outside payer meaning outside that link. Remove any
link across a split. A double of a separate pair leaves a part of six.
links=False gives the rival that omits the associations. seed_links=True also links a
double of six survivors of the original eight (the version before the review change).
"""


class Ordinary:
    def __init__(self, groups, issued, parts, q=6, links=True, seed_links=False):
        self.seed_links = seed_links
        self.groups = {g: set(v) for g, v in groups.items()}
        self.issued = dict(issued)
        self.parts = [set(p) for p in parts]
        self.links = {}
        self.q = q
        self.use_links = links

    def copy(self):
        o = Ordinary(self.groups, self.issued, self.parts, self.q, self.use_links, self.seed_links)
        o.links = dict(self.links)
        return o

    def gof(self, x):
        return next(g for g, v in self.groups.items() if x in v)

    def pof(self, x):
        return next(i for i, p in enumerate(self.parts) if x in p)

    def legal(self, x, y):
        return x != y and self.pof(x) == self.pof(y)

    def split_off(self, names):
        names = set(names)
        i = next(i for i, p in enumerate(self.parts) if names <= p)
        if self.parts[i] == names:
            return
        self.parts[i] -= names
        self.parts.append(names)

    def pay(self, x, y, new_gid, new_names):
        o = self.copy()
        A, B = o.gof(x), o.gof(y)
        pi = o.pof(x)
        assert y in o.parts[pi]
        size_before = len(o.parts[pi])
        intact_double = (A == B and (o.issued[A] or o.seed_links) and len(o.groups[A]) == o.q)
        cancelled, sep_if_two, release = [], [], []
        if o.use_links:
            for R, U in list(o.links.items()):
                pay_set = [A, B]
                inside = [g for g in pay_set if g in (R, U)]
                if not inside:
                    continue
                if len(inside) == 2:                      # internal R-R, R-U, U-U
                    del o.links[R]
                    cancelled.append(R)
                elif U in pay_set:                         # one U member pays outside
                    del o.links[R]
                    sep_if_two.append(R)
                else:                                      # one R member pays outside
                    if len(o.groups[R]) - 1 == 1:
                        del o.links[R]
                        release.append(U)
        # shorten, add issue to the part
        for g, z in ((A, x), (B, y)):
            o.groups[g].discard(z)
            o.parts[pi].discard(z)
        for g in {A, B}:
            if not o.groups[g]:
                del o.groups[g]
                o.issued.pop(g, None)
        o.groups[new_gid] = set(new_names)
        o.issued[new_gid] = True
        o.parts[pi] |= set(new_names)
        # ordinary separation at two (not for linked R)
        cand = []
        for g in [A, B] + cancelled + sep_if_two:
            if g not in cand:
                cand.append(g)
        for g in cand:
            if g in o.groups and len(o.groups[g]) == 2 and g not in o.links:
                o.split_off(o.groups[g])
        for U in release:
            if U in o.groups:
                o.split_off(o.groups[U])
        # new link
        if o.use_links and intact_double and size_before > 6:
            o.links[A] = new_gid
        # remove links across a split
        for R, U in list(o.links.items()):
            if o.pof(next(iter(o.groups[R]))) != o.pof(next(iter(o.groups[U]))):
                del o.links[R]
        o.parts = [p for p in o.parts if p]
        return o

    def partition(self):
        return sorted(tuple(sorted(p)) for p in self.parts)
