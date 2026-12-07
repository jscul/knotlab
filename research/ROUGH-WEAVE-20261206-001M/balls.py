"""Read step balls from co-held names, all finite-size denominators included."""
from collections import Counter, deque
from hashlib import sha256
from heapq import nsmallest
from itertools import combinations
from math import comb, log, log2, sqrt
from statistics import mean


FIT_RADII = (2, 3, 4, 6, 8, 12, 16)
DOUBLINGS = (2, 4, 8, 16, 32)


class Roster:
    """Reconstruct each lookup from chronological ternary knots alone."""
    def __init__(self, knots):
        self.knots = [tuple(sorted(t)) for t in knots]
        assert self.knots[0] == (0, 1, 2)
        self.written = set(self.knots)
        assert len(self.written) == len(self.knots)
        n = max(max(t) for t in self.knots) + 1
        self.graph = [set() for _ in range(n)]
        self.counts = [0] * n
        self.colors = [-1] * n
        self.colors[:3] = [0, 1, 2]
        self.holders = Counter()
        self.attachments = Counter()
        for i, t in enumerate(self.knots):
            assert len(t) == len(set(t)) == 3
            fresh = [v for v in t if self.counts[v] == 0]
            pairs = tuple(combinations(t, 2))
            old = [pair for pair in pairs if self.holders[pair]]
            if i:
                # A triangle joined on one or two sides (or last cap) preserves
                # simple connectivity. Every touched side was singly held.
                assert (len(fresh), len(old)) in ((1, 1), (0, 2), (0, 3))
                assert all(self.holders[p] == 1 for p in old)
                self.attachments[len(old)] += 1
                if fresh:
                    x, = fresh
                    u, v = old[0]
                    assert x not in (u, v)
                    self.colors[x] = 3 - self.colors[u] - self.colors[v]
            assert set(self.colors[v] for v in t) == {0, 1, 2}
            for v in t:
                self.counts[v] += 1
            for u, v in pairs:
                self.holders[u, v] += 1
                self.graph[u].add(v)
                self.graph[v].add(u)
        assert min(self.counts) > 0
        self.boundary = {v for p, c in self.holders.items() if c == 1 for v in p}
        self.cliques = sum(sum(w > v for w in self.graph[u] & self.graph[v]) for u, v in self.holders)
        assert self.cliques == len(self.written)  # every written triple is a clique

    def structural(self):
        n = len(self.graph)
        pop = lambda items: dict(sorted(Counter(items).items()))
        return {'knots': len(self.written), 'names': n, 'coheld_pairs': len(self.holders),
                'singly_held_pairs': sum(c == 1 for c in self.holders.values()),
                'selvage_names': len(self.boundary), 'colour_counts': pop(self.colors),
                'written_six': len(self.written), 'unwritten_eight': comb(n, 3) - len(self.written),
                'attachments_by_old_pair_count': dict(sorted(self.attachments.items())),
                'three_pair_cliques': self.cliques,
                'incident_knots_all': pop(self.counts),
                'incident_knots_off_selvage': pop(c for v, c in enumerate(self.counts) if v not in self.boundary),
                'incident_knots_on_selvage': pop(self.counts[v] for v in self.boundary)}


def keyrank(seed, stratum, v):
    return sha256(f'ROUGH-WEAVE-20261206-001M | {seed} | {stratum} | {v}'.encode()).digest()


def root_panel(roster, seed):
    grown = range(3, len(roster.graph))
    def take(label, population, k):
        return nsmallest(k, population, key=lambda v: (keyrank(seed, label, v), v))
    return {'seed': [0, 1, 2], 'grown': take('grown', grown, 12),
            'interior': take('interior', (v for v in grown if v not in roster.boundary), 8),
            'boundary': take('boundary', (v for v in grown if v in roster.boundary), 8)}


def distances(graph, sources):
    result = [-1] * len(graph)
    todo = deque(sources)
    for v in todo:
        result[v] = 0
    while todo:
        v = todo.popleft()
        next_distance = result[v] + 1
        for w in graph[v]:
            if result[w] < 0:
                result[w] = next_distance
                todo.append(w)
    return result


def cumulative(hist, R=64):
    balls = []
    for r in range(R + 1):
        balls.append((balls[-1] if balls else 0) + hist.get(r, 0))
    return balls


def fit_scores(balls, radii):
    """Leave one radius out. All three laws predict log(B(r)-1)."""
    r = list(radii)
    if len(r) < 4 or r[-1] < 3 * r[0]:
        return None
    y = [log(balls[i]-1) for i in r]
    scores = {}
    for name in ('quadratic', 'quartic', 'exponential'):
        errors = []
        for i in range(len(r)):
            train = [j for j in range(len(r)) if j != i]
            if name == 'exponential':
                xm = mean(r[j] for j in train)
                ym = mean(y[j] for j in train)
                slope = sum((r[j]-xm)*(y[j]-ym) for j in train) / sum((r[j]-xm)**2 for j in train)
                prediction = ym + (r[i]-xm)*slope
            else:
                power = 2 if name == 'quadratic' else 4
                offset = mean(y[j] - power*log(r[j]) for j in train)
                prediction = offset + power*log(r[i])
            errors.append((y[i] - prediction)**2)
        scores[name] = sqrt(mean(errors))
    ordered = sorted(scores, key=scores.get)
    return {'radii': r, 'rmse': scores,
            'read': ordered[0] if scores[ordered[0]] <= 0.8*scores[ordered[1]] else 'ambiguous'}


def fit_views(balls, n, boundary_distance):
    mass = [r for r in FIT_RADII if balls[r] <= n/4]
    inside = [r for r in mass if boundary_distance < 0 or r < boundary_distance]
    return {'mass': fit_scores(balls, mass), 'inside': fit_scores(balls, inside)}


def step_panel(roster, seed):
    n = len(roster.graph)
    panel = root_panel(roster, seed)
    to_boundary = distances(roster.graph, roster.boundary)
    roots = {}
    for v in sorted(set().union(*panel.values())):
        d = distances(roster.graph, (v,))
        assert min(d) == 0
        counts = Counter(d)
        balls = cumulative(counts)
        bdist = to_boundary[v]
        roots[v] = {'name': v, 'boundary_steps': bdist, 'incident_knots': roster.counts[v],
                    'eccentricity': max(d), 'shells': [counts.get(r, 0) for r in range(max(d)+1)],
                    'balls': balls, 'fits': fit_views(balls, n, bdist), 'doublings': {}}
        for r in DOUBLINGS:
            α = log2((balls[2*r]-1)/(balls[r]-1))
            roots[v]['doublings'][r] = {'alpha': α, 'mass': balls[2*r] <= n/4,
                                         'inside': (bdist < 0 or 2*r < bdist) and balls[2*r] <= n/4}
    seed_distances = distances(roster.graph, panel['seed'])
    seed_shells = Counter(seed_distances)
    return {'seed_union': {'starting_names': panel['seed'], 'balls': cumulative(seed_shells),
                           'shells': [seed_shells.get(r, 0) for r in range(max(seed_distances)+1)],
                           'eccentricity': max(seed_distances),
                           'boundary_steps': min(to_boundary[i] for i in panel['seed'])},
            'populations': {'seed': 3, 'grown': n-3,
                            'interior': sum(v not in roster.boundary for v in range(3, n)),
                            'boundary': sum(v in roster.boundary for v in range(3, n))},
            'root_ids': panel, 'roots': roots, 'depth_to_selvage_hist': dict(sorted(Counter(to_boundary).items()))}


def controls():
    curves = {'regular_weave_quadratic': [1 + 3*r*(r+1) for r in range(65)],
              'fourfold_chain_quartic': [sum(2**j*comb(4, j)*comb(r, j) for j in range(min(4,r)+1)) for r in range(65)],
              'six_regular_tree_exponential': [1+6*(5**r-1)//4 for r in range(65)]}
    return {k: {'balls': vals,
                'fits_to_cutoffs': {cap: fit_scores(vals, [r for r in FIT_RADII if r <= cap]) for cap in (6,8,12,16)},
                'doubling_exponents': {r: log2((vals[2*r]-1)/(vals[r]-1)) for r in DOUBLINGS}}
            for k, vals in curves.items()}
