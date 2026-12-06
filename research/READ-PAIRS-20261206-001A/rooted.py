"""Exact setwise-payer keys and action images for induced written rosters."""

from collections import defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from struct import Struct


FRESH = -1


def pair(a,b):
    return (a,b) if a < b else (b,a)


@lru_cache(maxsize=512)
def format_roster(words):
    return Struct(f'>{words}H')


def exact_key(rows,names,labels):
    roster = sorted(tuple(sorted(labels[v] for v in row)) for row in rows)
    return format_roster(1+3*len(roster)).pack(len(names),*(v for row in roster for v in row))


@dataclass(frozen=True,slots=True)
class Canonical:
    key: bytes
    maps: tuple
    branch: str

    def action_images(self,actions):
        # An old name must really be present. In these histories it is on an
        # old side sharing an endpoint with the payer, so every r≥1 sees it.
        return tuple(sorted({tuple(sorted(FRESH if v == FRESH else label[v] for v in actions)) for label in self.maps}))


def pairing(rows):
    owners = defaultdict(list)
    for i,row in enumerate(rows):
        for p in combinations(row,2):
            owners[p].append(i)
    return owners


def flag_labels(rows,owners,rooting,first):
    labels = {}
    a,b = rooting
    seen = {first}
    queue = [(first,a,b)]
    for i,x,y in queue:
        z = sum(rows[i])-x-y
        for v in (x,y,z):
            labels.setdefault(v,len(labels))
        for u,v in ((x,y),(y,z),(z,x)):
            for j in owners[pair(u,v)]:
                if j not in seen:
                    seen.add(j)
                    queue.append((j,v,u))
    return labels, len(seen) == len(rows)


def refined_maps(rows,names,order):
    """Exact incidence partition backtracking for a disconnected written-pair traversal."""
    dense = {v:i for i,v in enumerate(names)}
    root = tuple(dense[v] for v in order)
    n = len(names)
    incident = [set() for _ in range(n+len(rows))]
    for i,row in enumerate(rows,n):
        for v in row:
            j = dense[v]
            incident[i].add(j)
            incident[j].add(i)
    partition = tuple((v,) for v in root) + (tuple(i for i in range(n) if i not in root),tuple(range(n,len(incident))))
    stack = [tuple(group for group in partition if group)]
    while stack:
        partition = stack.pop()
        while True:
            cell = {v:i for i,group in enumerate(partition) for v in group}
            refined = []
            for group in partition:
                buckets = defaultdict(list)
                for v in group:
                    signature = tuple(sorted(cell[w] for w in incident[v]))
                    buckets[signature].append(v)
                refined.extend(tuple(buckets[signature]) for signature in sorted(buckets))
            if len(refined) == len(partition):
                break
            partition = tuple(refined)
        index = next((i for i,group in enumerate(partition) if len(group) > 1),None)
        if index is None:
            chosen = [names[group[0]] for group in partition if group[0] < n]
            yield {v:i for i,v in enumerate(chosen)}
            continue
        group = partition[index]
        for v in group:
            others = tuple(w for w in group if w != v)
            stack.append((*partition[:index],(v,),others,*partition[index+1:]))


@lru_cache(maxsize=32768)
def canonicalize(rows,payer):
    """A literal complete key and all optimal images of the unlabelled view."""
    owners = pairing(rows)
    names = tuple(sorted({v for row in rows for v in row}))
    first, = owners[payer]
    maps = []
    for root in (payer,payer[::-1]):
        labels, reaches_every_knot = flag_labels(rows,owners,root,first)
        if reaches_every_knot:
            assert len(labels) == len(names)
            maps.append(labels)
    branch = 'directed_pair_flags'
    if not maps:
        branch = 'incidence_partition'
        maps = [m for root in (payer,payer[::-1]) for m in refined_maps(rows,names,root)]
    encoded = [(exact_key(rows,names,m),m) for m in maps]
    key = min(x for x,_ in encoded)
    normalized = tuple(m for candidate,m in encoded if candidate == key)
    return Canonical(key,normalized,branch)


def name_graph(n,rows):
    undirected = tuple(set() for _ in range(n))
    for row in rows:
        for a,b in combinations(row,2):
            undirected[a].add(b)
            undirected[b].add(a)
    return tuple(tuple(sorted(group)) for group in undirected)


def induced_views(rows,graph,payer,max_radius):
    depth = [-1] * len(graph)
    a,b = payer
    depth[a] = depth[b] = 0
    queue = deque([a,b])
    while queue:
        v = queue.popleft()
        if depth[v] == max_radius:
            continue
        for w in graph[v]:
            if depth[w] == -1:
                depth[w] = depth[v]+1
                queue.append(w)
    release = [max((depth[v] if depth[v] >= 0 else max_radius+1) for v in row) for row in rows]
    previous = None
    old = None
    for r in range(1,max_radius+1):
        local = tuple(row for row,k in zip(rows,release,strict=True) if k <= r)
        n_here = sum(0 <= d <= r for d in depth)
        n_written = len(local)
        if n_written != previous:
            old = canonicalize(local,payer)
            previous = n_written
        assert int.from_bytes(old.key[:2],'big') == n_here
        yield old,n_here,n_written
