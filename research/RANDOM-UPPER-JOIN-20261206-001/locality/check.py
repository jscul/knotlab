"""Deterministic checks of the remote write and of the exact fresh cutoff."""
import argparse
from collections import defaultdict, deque
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / 'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A/screens/rough-01-47.json.gz'
SOURCE = ROOT / 'experiments/CHANGING-READINGS-20261206-001C/CHANGING-READINGS-20261206-001C-E001_join_frequency'
sys.path.insert(0, str(SOURCE))
from physical import inherited_gate


def canonical(*items):
    return tuple(sorted(items))


def operands(index, kind, color):
    left = [3 * index + g for g in range(3)]
    right = [x + 3 for x in left]
    if kind == 'B':
        right, left = left, right
    return canonical(right[color], *(v for g, v in enumerate(left) if g != color))


def words(rows, triple):
    cnf = []
    for row in rows:
        literals = [v + 1 for v in row]
        cnf.extend((literals, [-x for x in literals]))
    with Glucose4(bootstrap_with=cnf) as solver:
        masks = [format(i, '03b') for i in range(8)]
        return [w for w in masks if solver.solve(
            assumptions=[v + 1 if b == '1' else -(v + 1) for v, b in zip(triple, w)])]


def step_view(rows, roots, radius):
    adj = defaultdict(set)
    for row in rows:
        for x, y in combinations(row, 2):
            adj[x].add(y)
            adj[y].add(x)
    dist = dict.fromkeys(roots, 0)
    queue = deque(roots)
    while queue:
        start = queue.popleft()
        for end in adj[start]:
            if end not in dist:
                dist[end] = dist[start] + 1
                queue.append(end)
    near = {x: d for x, d in dist.items() if d <= radius}
    view = [sorted(near.items()), sorted(row for row in rows if all(v in near for v in row)),
            sorted((x, y) for x in near for y in adj[x] if x < y and y in near)]
    return view, dist


def checksum(obj):
    return sha256(json.dumps(obj, separators=(',', ':')).encode()).hexdigest()


class Stage:
    """Same archived physical writer; the enrolment supplies our finite start."""
    def __init__(self, rows):
        held, book, self.writer, self.digest = inherited_gate()
        self._physical = held(rows)
        self._gate_book = book()

    @property
    def width(self):
        return self._physical.n

    def offer(self, pair, third, expect):
        pair = canonical(*pair)
        assert pair in self._physical.fans and 0 <= third <= self.width and third not in pair
        row = canonical(*pair, third)
        assert row not in self._physical.have
        before = len(self._physical.knots)
        funded_by = list(self._physical.fans[pair])
        fresh = third == self.width
        accept, reason = self.writer(self, row, third)
        assert bool(accept) is expect and len(self._physical.knots) == before + expect, (pair, third, accept, reason)
        return {'pair': pair, 'third': third, 'fresh': fresh, 'holder_thirds': sorted(funded_by),
                'accepted': bool(accept), 'gate': reason}


def fixture(radius, hosted):
    t, j = 2 * radius + 3, 4 * radius + 8
    first = operands(0, 'F', 2)
    pending = {operands(i, kind, color) for i in range(j) for kind in ('F', 'B') for color in range(3)
               if i != t or (kind, color) in (('F', 0), ('F', 1), ('B', 2))}
    prefix = []
    if hosted:
        base = [tuple(row) for row in json.loads(gzip.decompress(ARCHIVE.read_bytes()))['base']]
        names = {0: 4, 1: 33}
        assert any({4, 33} <= set(row) for row in base)
        outside = set(range(47))
    else:
        base = [(0, 1, 2)]
        names = dict(zip(first, range(3)))
        pending.remove(first)
        outside = set()
    rows = list(base)
    held = set(pair for row in base for pair in combinations(row, 2))
    next_id = 1 + max(v for row in rows for v in row)
    while pending:
        candidates = []
        for row in pending:
            for pair in combinations(row, 2):
                if all(x in names for x in pair) and canonical(*(names[x] for x in pair)) in held:
                    candidates.append((row, pair))
        if hosted and not prefix:
            row, pair = first, (0, 1)
            assert (row, pair) in candidates
        else:
            row, pair = min(candidates)
        third = next(x for x in row if x not in pair)
        old_pair = canonical(*(names[x] for x in pair))
        if third not in names:
            names[third] = next_id
            next_id += 1
        real = canonical(*old_pair, names[third])
        assert real not in rows
        prefix.append((old_pair, names[third]))
        rows.append(real)
        held.update(combinations(real, 2))
        pending.remove(row)
    assert set(names) == set(range(3 * (j + 1)))
    assert not hosted or outside.intersection(names.values()) == {4, 33}
    def spell(x, y, third):
        return canonical(names[x], names[y]), names[third]
    return base, prefix, rows, spell(0, 4, 3*j+2), spell(3*t, 3*t+1, 3*t+5), spell(0, 1, 3*j+2), [names[z] for z in (0,1,2)]


def family_case(radius, hosted, whole):
    start = perf_counter()
    base, prefix, rows, q, d, test, watch = fixture(radius, hosted)
    if whole:
        live = Stage(base)
        prefix_gates = defaultdict(int)
        for pair, third in prefix:
            event = live.offer(pair, third, True)
            prefix_gates[event['gate']] += 1
        assert list(live._physical.knots) == rows
    else:
        prefix_gates = None
        live = Stage(rows)
    qevent = live.offer(*q, True)
    before = tuple(live._physical.knots)
    marks = [*test[0], test[1]]
    other = Stage(before)
    good = other.offer(*test, True)
    goodness = words(other._physical.knots, watch)
    devent = live.offer(*d, True)
    after = tuple(live._physical.knots)
    bad = live.offer(*test, False)
    assert tuple(live._physical.knots) == after
    trow = canonical(*marks)
    pre, pre_dist = step_view(before, marks, radius)
    post, post_dist = step_view(after, marks, radius)
    assert pre == post
    assert all(pre_dist[x] > radius and post_dist[x] > radius for x in (*d[0], d[1]))
    assert pre_dist[marks[2]] == 0 and any(marks[0] in row and marks[2] in row for row in before)
    full = [format(i, '03b') for i in range(8)]
    mixed = full[1:-1]
    values = {'T_before_good': words(before, marks), 'T_before_bad': words(after, marks),
              'X0_after_good_T': goodness, 'X0_after_D': words(after, watch),
              'X0_after_D_and_T': words([*after, trow], watch)}
    assert values == {'T_before_good': full, 'T_before_bad': full, 'X0_after_good_T': full,
                      'X0_after_D': full, 'X0_after_D_and_T': mixed}
    return {'radius':radius, 'A454_ready_exterior':hosted, 'initial_names':1+max(max(row) for row in base),
            'initial_rows':len(base), 'prefix_paid_writes':len(prefix), 'prefix_original_gate_counts':prefix_gates,
            'prefix_sha256':checksum(prefix), 'native_names_at_Q':live.width,
            'rows_before_D':len(before), 'rows_after_D':len(after), 'whole_writer_stage_sha256':live.digest,
            'complete_marked_view':[len(pre[0]),len(pre[1]),len(pre[2])], 'view_sha256':checksum(pre),
            'D_min_steps_before_after':[min(pre_dist[x] for x in (*d[0], d[1])),min(post_dist[x] for x in (*d[0], d[1]))],
            'Q':qevent, 'T_at_earlier_stage':good, 'D':devent, 'T_at_later_stage':bad,
            'X0':watch, 'whole_roster_signed_words':values,'elapsed_seconds': round(perf_counter()-start,3)}


def fresh_case(hosted):
    if hosted:
        base = [tuple(row) for row in json.loads(gzip.decompress(ARCHIVE.read_bytes()))['base']]
        live = Stage(base)
        u, v, p, q, h = 4, 33, 47, 48, 49
        preparation = [live.offer((u, v), p, True), live.offer((p, u), q, True)]
    else:
        p, q, u, v, h = range(5)
        live = Stage([(p, q, u)])
        preparation = [live.offer((p, u), v, True)]
    before = tuple(live._physical.knots)
    good = Stage(before).offer((p, q), h, True)
    closing = live.offer((u, v), q, True)
    after = tuple(live._physical.knots)
    bad = live.offer((p, q), h, False)
    view0, _ = step_view(before, (p, q), 0)
    view1, _ = step_view(after, (p, q), 0)
    assert view0 == view1
    proposed = canonical(p, q, h)
    all_words = {format(i, '03b') for i in range(8)}
    assert set(words((*before, proposed), (u,v,h))) == all_words
    assert set(words((*after, proposed), (u,v,h))) == all_words - {'001','110'}
    return {'A454_ready_exterior':hosted, 'preparation':preparation, 'closing':closing,
            'fresh_before':good,'fresh_after':bad,'lost_on_u_v_h':['001','110'],'u_v_h':[u,v,h],
            'radius_zero_identity':view0==view1}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', choices=['fresh','family'], required=True)
    parser.add_argument('--radius', type=int, default=0)
    parser.add_argument('--ready', action='store_true')
    parser.add_argument('--whole', action='store_true')
    args = parser.parse_args()
    result = fresh_case(args.ready) if args.case == 'fresh' else family_case(args.radius, args.ready, args.whole)
    print(json.dumps(result, indent=2, sort_keys=True))
