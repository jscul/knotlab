"""Referee R2's own growth code: the engine of allowed_bdd.py, legality tested per pair of knots (living names of one knot
are interchangeable, since a living name sits in one knot and every rule only counts), blocks from networkx.

usage: python grow_r2.py <W as 0,1,3,5,7> <payments> <seed> [control|blind] [--check-study]
  default draw: the study's draw replayed (a name uniformly among sorted names with a partner, then a partner uniformly);
  control: a name uniformly among all living names, a partner uniformly among the rest (stops when every word is allowed);
  blind: as control, but the table is not consulted and never stops (a pure multigraph process; the rule is unused).
One JSON line per payment and a summary line.
"""
import sys, os, json, random, time
from math import comb
import networkx as nx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allowed_bdd import Engine, transfer, OneApart


class Growth:
    def __init__(self, W, blind=False):
        self.blind = blind
        self.E = Engine(W)
        self.issuer = {z: 0 for z in range(1, 9)}
        self.living = {0: list(range(1, 9))}
        self.A = None if blind else self.E.seed(list(range(1, 9)))
        self.links = []
        self.R = 1
        self.next = 9

    def names(self):
        return sorted(z for L in self.living.values() for z in L)

    def legal_knot_pairs(self, check_all=False):
        """Legal pairs of knots: for one living name x of each knot, the names one apart from x in M|x0 vs M|x1."""
        E, A = self.E, self.A
        M = E.NOT(A)
        names = self.names()
        oa = OneApart(E, names)
        knots = sorted(k for k, L in self.living.items() if L)
        legal = set()
        reps = names if check_all else [self.living[k][0] for k in knots]
        per_name = {}
        for x in reps:
            mask = oa.partners(M, x)
            per_name[x] = mask
            a = self.issuer[x]
            for y in self.living_positions(mask):
                b = self.issuer[y]
                legal.add((min(a, b), max(a, b)))
        if check_all:   # interchangeable names of one knot must have the same partners
            for k in knots:
                L = self.living[k]
                own = sum(1 << z for z in L)
                outside = {per_name[x] & ~own for x in L}
                inside = {bool(per_name[x] & own) for x in L}
                assert len(outside) == 1 and len(inside) == 1, ('knot symmetry fails', k)
                if len(L) >= 2 and inside == {True}:
                    assert all(per_name[x] & own == own & ~(1 << x) for x in L), ('knot symmetry fails', k)
        E.clear()
        return legal

    @staticmethod
    def living_positions(mask):
        while mask:
            low = mask & -mask
            yield low.bit_length() - 1
            mask ^= low

    def gc(self):
        E2 = Engine(self.E.W)
        self.A = transfer(self.E, self.A, E2)
        self.E = E2

    def name_menu(self, legal):
        part = {}
        for z in self.names():
            k = self.issuer[z]
            part[z] = sorted(w for w in self.names() if w != z and (min(k, self.issuer[w]), max(k, self.issuer[w])) in legal)
        return part

    def pay(self, x, y):
        fresh = list(range(self.next, self.next + 6))
        a, b = self.issuer[x], self.issuer[y]
        newA = None if self.blind else self.E.pay(self.A, x, y, fresh)
        return newA, fresh, a, b

    def commit(self, newA, fresh, x, y, a, b):
        self.A = newA
        self.living[a].remove(x)
        self.living[b].remove(y)
        k = self.R
        self.living[k] = fresh
        for z in fresh:
            self.issuer[z] = k
        self.links += [(a, k), (b, k)]
        self.R += 1
        self.next += 6
        if not self.blind:
            self.gc()


def blocks_of(R, links):
    """Blocks of the knot multigraph via the subdivision: each link becomes its own vertex."""
    G = nx.Graph()
    G.add_nodes_from(range(R))
    for e, (a, b) in enumerate(links):
        G.add_edge(a, ('e', e)); G.add_edge(('e', e), b)
    parent = list(range(len(links)))

    def find(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]; u = parent[u]
        return u
    for comp in nx.biconnected_component_edges(G):
        es = sorted({v[1] for ed in comp for v in ed if isinstance(v, tuple)})
        for e in es[1:]:
            parent[find(e)] = find(es[0])
    cls = {}
    for e in range(len(links)):
        cls.setdefault(find(e), set()).update(links[e])
    blocks = list(cls.values())
    count = {v: sum(v in B for B in blocks) for v in range(R)}
    cut = {v for v in range(R) if count[v] >= 2}
    return blocks, cut, count


def knot_distance(R, links, a, b):
    if a == b:
        return 0
    G = nx.Graph(); G.add_nodes_from(range(R)); G.add_edges_from(links)
    try:
        return nx.shortest_path_length(G, a, b)
    except nx.NetworkXNoPath:
        return -1


def run(W, P, seed, mode='menu'):
    rng = random.Random(seed)
    g = Growth(W, blind=(mode == 'blind'))
    t0 = time.time(); linked = 0; out = []
    stop = None
    legal = None if mode == 'blind' else g.legal_knot_pairs()
    for k in range(1, P + 1):
        living = g.names()
        if mode == 'menu':
            part = g.name_menu(legal)
            elig = [z for z in living if part[z]]
            n_before = len(elig)
            if not elig:
                stop = ('menu empty', k); break
            x = rng.choice(elig); y = rng.choice(part[x])
        else:
            n_before = None
            x = rng.choice(living); y = rng.choice([z for z in living if z != x])
        a, b = g.issuer[x], g.issuer[y]
        dist = knot_distance(g.R, g.links, a, b)
        newA, fresh, a, b = g.pay(x, y)
        if mode != 'blind' and newA == 1:
            stop = ('table emptied', k); break
        linked += (dist == 1)
        g.commit(newA, fresh, x, y, a, b)
        bl, cut, cnt = blocks_of(g.R, g.links)
        spent = [v for v in range(g.R) if not g.living[v]]
        rec = dict(payment=k, pair=[x, y], knots=[a, b], distance=dist, eligible_before=n_before,
                   names=len(g.names()), largest_block=max(len(B) for B in bl), blocks=len(bl),
                   cut_knots=len(cut), spent_knots=len(spent), spent_not_cut=[v for v in spent if v not in cut],
                   spent_block_counts=[cnt[v] for v in spent])
        if mode != 'blind':
            legal = g.legal_knot_pairs()
            part2 = g.name_menu(legal)
            n2 = sum(1 for z in part2 if part2[z])
            rec.update(no_partner=rec['names'] - n2, legal_name_pairs=sum(len(v) for v in part2.values()) // 2,
                       legal_knot_pairs=len(legal), bdd_size=g.E.size(g.A))
        rec['seconds'] = round(time.time() - t0, 2)
        out.append(rec)
    npay = len(g.links) // 2
    bl, cut, cnt = blocks_of(g.R, g.links) if g.links else ([{0}], set(), {})
    summ = dict(summary=True, W=sorted(W), seed=seed, mode=mode, payments=npay, stop=stop,
                largest_block_share=max(len(B) for B in bl) / g.R, linked_share=linked / max(1, npay),
                seconds=round(time.time() - t0, 1))
    return out, summ


if __name__ == '__main__':
    W = [int(c) for c in sys.argv[1].split(',')]
    P, seed = int(sys.argv[2]), int(sys.argv[3])
    mode = sys.argv[4] if len(sys.argv) > 4 else 'menu'
    out, summ = run(W, P, seed, mode)
    for r in out:
        print(json.dumps(r))
    print(json.dumps(summ), flush=True)
