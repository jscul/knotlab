"""Minimum hidden originals separating two measured sides of a fixed lower."""

from collections import deque
from dataclasses import dataclass
from itertools import combinations


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def mask(positions):
    result = 0
    for u in positions:
        result |= 1<<u
    return result


class Flow:
    """Integral augmentations for sparse graphs with at most 164 vertices."""

    def __init__(self,size):
        self.edges = [[] for _ in range(size)]

    def arc(self,a,b,cap):
        self.edges[a].append([b,cap,len(self.edges[b])])
        self.edges[b].append([a,0,len(self.edges[a])-1])

    def reach(self,start,stop=None):
        path = [None]*len(self.edges)
        frontier = deque((start,))
        path[start] = (-1,-1)
        while frontier:
            a = frontier.popleft()
            for j,(b,capacity,_back) in enumerate(self.edges[a]):
                if not capacity or path[b] is not None:
                    continue
                path[b] = a,j
                if b==stop:
                    return path
                frontier.append(b)
        return path

    def minimize(self,start,stop):
        charge = 0
        while True:
            path = self.reach(start,stop)
            if path[stop] is None:
                return charge,path
            at = stop
            while at!=start:
                u,j = path[at]
                _next,cap,back = self.edges[u][j]
                if cap<1:
                    raise ValueError('augmenting path exhausted')
                self.edges[u][j][1] -= 1
                self.edges[at][back][1] += 1
                at = u
            charge += 1


@dataclass(frozen=True, slots=True)
class Split:
    hidden: int
    cut: int
    mandatory: int
    direct_pairs: tuple
    direct_rows: tuple
    flow: int

    @property
    def protected(self):
        return None if self.direct_pairs else self.hidden


class Lower:
    def __init__(self, rows, width):
        self.rows = tuple(map(tuple,rows))
        self.free_names = (1<<width)-1
        self.adjacency = [0]*width
        self.pair_rows = {}
        for i,row in enumerate(self.rows):
            for a,b in combinations(sorted(row),2):
                self.adjacency[a] |= 1<<b
                self.adjacency[b] |= 1<<a
                self.pair_rows.setdefault((a,b),[]).append(i)

    def neighbors(self,vertices):
        result = 0
        for u in bits(vertices):
            result |= self.adjacency[u]
        return result

    def reach(self,start,allowed):
        found = wave = start&allowed
        while wave:
            wave = self.neighbors(wave)&allowed&~found
            found |= wave
        return found

    def split(self, left, right):
        shared = left&right
        if shared.bit_count()!=1 or (left|right)&~self.free_names:
            raise ValueError('two measured sides must share exactly one available original')
        hidden = self.free_names&~(left|right)
        left ^= shared
        right ^= shared
        boundary_left = self.neighbors(left)&hidden
        boundary_right = self.neighbors(right)&hidden
        mandatory = boundary_left&boundary_right
        relevant = self.reach(boundary_left,hidden^mandatory)&self.reach(boundary_right,hidden^mandatory)
        a,b = boundary_left&relevant,boundary_right&relevant
        cut,flow = self.residual_cut(relevant,a,b) if relevant else (0,0)
        removed = mandatory | cut
        if self.reach(boundary_left,hidden^removed)&boundary_right:
            raise ValueError('the output originals do not separate the two hidden boundaries')
        direct = tuple(sorted((min(u,v),max(u,v)) for u in bits(left) for v in bits(self.adjacency[u]&right)))
        rows = tuple(sorted({i for p in direct for i in self.pair_rows[p]}))
        return Split(removed.bit_count(),removed,mandatory,direct,rows,flow)

    def residual_cut(self, available,a,b):
        vertices = tuple(bits(available))
        local = {v:i for i,v in enumerate(vertices)}
        start,stop = 2*len(vertices),2*len(vertices)+1
        graph = Flow(stop+1)
        unlimited = len(vertices)+1
        for i,v in enumerate(vertices):
            graph.arc(2*i,2*i+1,1)
            if a&(1<<v):
                graph.arc(start,2*i,unlimited)
            if b&(1<<v):
                graph.arc(2*i+1,stop,unlimited)
            for w in bits(self.adjacency[v]&available):
                graph.arc(2*i+1,2*local[w],unlimited)
        flow,path = graph.minimize(start,stop)
        cut = mask(v for i,v in enumerate(vertices) if path[2*i] is not None and path[2*i+1] is None)
        if cut.bit_count()!=flow or flow>min(a.bit_count(),b.bit_count()):
            raise ValueError('vertex-splitting flow and residual cut disagree')
        return cut,flow
