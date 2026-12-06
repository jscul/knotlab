"""Enumerate every distinct physical payment and verify native ternary faithfulness."""

from collections import Counter, deque
from dataclasses import dataclass
from itertools import combinations, permutations, product
from pathlib import Path
import sys

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHANGED = HERE.parent / 'G1-MARK-AND-PAYER-20261206-001A'

initial_path = sys.path[:]
try:
    sys.path.insert(0, str(CHANGED))
    from exception import EXCEPTION, FRESH, LANGUAGE, SEED, Law, Roster, digest, read, row_hash
    from grow import exact_key, flag_labels, link_check
finally:
    sys.path[:] = initial_path


def rigid_colours(board):
    """Propagate the three colours through actual shared pairs, using no development."""
    first = board.rows.index(SEED)
    colours = dict(zip(SEED, range(3), strict=True))
    seen = {first}
    queue = deque([first])
    while queue:
        row = board.rows[queue.popleft()]
        for a, b in combinations(row, 2):
            for index in board.owners[a, b]:
                if index in seen:
                    continue
                third, = set(board.rows[index]).difference((a, b))
                colour = 3 - colours[a] - colours[b]
                if colours.setdefault(third, colour) != colour:
                    return None
                seen.add(index)
                queue.append(index)
    assert len(seen) == board.m and len(colours) == board.n
    return tuple(colours[v] for v in range(board.n))


def unwritten_cliques(board):
    return tuple((a, b, c) for a, b in sorted(board.owners)
                 for c in sorted(board.graph[a].intersection(board.graph[b]))
                 if c > b and (a, b, c) not in board.used)


def added_cliques(board, knot):
    extras = set()
    for a, b in combinations(knot, 2):
        if (a, b) not in board.owners:
            for c in board.graph[a].intersection(board.graph[b]):
                triple = tuple(sorted((a, b, c)))
                if triple != knot:
                    extras.add(triple)
    return tuple(sorted(extras))


def signed_clauses(rows):
    return [[(v + 1) * sign for v in row] for row in rows for sign in (-1, 1)]


def projection_failure(rows, names, cliques):
    """Return a missing required word, or certify every required word.

    With a rigid colouring, each mixed word on different colours extends by
    colouring. Repeated colours are free when the other two are opposite.
    An unwritten monochrome triple on distinct colours extends by flipping a
    non-co-knotted pair. Thus only unwritten cliques need further queries.
    When this shortcut is unavailable, enumerate all ternary projections.
    Global complementation makes queries with first bit zero sufficient.
    """
    if cliques == ():
        return None
    with Glucose4(bootstrap_with=signed_clauses(rows)) as solver:
        if cliques is not None:
            for triple in cliques:
                if not solver.solve(assumptions=[-(v + 1) for v in triple]):
                    return {'triple': triple, 'word': '000', 'reason': 'missing_unwritten_word'}
            return None
        written = set(rows)
        for triple in combinations(range(names), 3):
            for a, b in product((0, 1), repeat=2):
                if triple in written and (a, b) == (0, 0):
                    continue
                word = (0, a, b)
                pins = [(v + 1) * (2 * bit - 1) for v, bit in zip(triple, word, strict=True)]
                if not solver.solve(assumptions=pins):
                    return {'triple': triple, 'word': ''.join(map(str, word)),
                            'reason': 'missing_required_word'}
    return None


def raw_action(offer):
    return {'payer': offer.payer, 'third': offer.third, 'knot': offer.knot, 'source': offer.source}


@dataclass(frozen=True, slots=True)
class Menu:
    offers: tuple
    summary: dict
    details: tuple


class NativeLaw:
    def __init__(self):
        self.instrument = Law()

    def menu(self, board, *, details=False):
        proposed, status, audit = self.instrument.menu(board, details=details)
        accepted = []
        rejected = []
        colours = rigid_colours(board)
        cliques = unwritten_cliques(board) if colours is not None else None
        for action in proposed:
            if action.third == FRESH and colours is not None:
                # Every real assignment extends through a fresh NAE third;
                # the only co-knotted clique containing it is its own knot.
                accepted.append(action)
                continue
            chord = action.knot
            retains_colours = colours is not None and (
                action.third == FRESH or len({colours[v] for v in chord}) == 3
            )
            held = (tuple(sorted(set(cliques).difference((chord,)).union(added_cliques(board, chord))))
                    if retains_colours else None)
            failure = projection_failure(board.child(chord), board.n + (action.third == FRESH), held)
            if failure is None:
                accepted.append(action)
            else:
                rejected.append(raw_action(action) | failure)
        assert len({(offer.payer, offer.third) for offer in accepted}) == len(accepted)
        earlier = status['earlier_rule']
        invalid = sum(n for why, n in earlier.items() if why.startswith('physical_refusal_'))
        proposed_extra = status['added_three_three']
        extra = sum(offer.source == EXCEPTION for offer in accepted)
        summary = {
            'boundary_payers': len(board.boundary),
            'earlier_payments': len(accepted) - extra,
            'added_payments': extra,
            'earlier_ineligible': earlier.get('absent_from_complete_active_language', 0) - proposed_extra,
            'physical_refusals': invalid,
            'faithfulness_refusals': len(rejected),
        }
        # Each payer has at most one offer under this frozen law. The newly
        # enabled count-three pairs were all absent in the inherited law.
        assert sum(n for name, n in summary.items() if name != 'boundary_payers') == len(board.boundary)
        if details:
            why = {item['payer']: item for item in rejected}
            for item in audit:
                item['endpoint_counts'] = tuple(board.count[v] for v in item['payer'])
                if item['payer'] in why:
                    item['status'] = 'faithfulness_refusal'
                    item['refused_projection'] = why[item['payer']]
            assert len(audit) == len(board.boundary)
        return Menu(tuple(accepted), summary, tuple(audit))


def gate(board):
    assert len(board.used) == board.m and min(board.count) > 0
    assert max(board.count) <= 6 and all(len(owners) in (1, 2) for owners in board.owners.values())
    connections = [link_check(board.link_edges[v], board.count[v]) for v in range(board.n)]
    assert not any(isinstance(ends, str) for ends in connections)

    colours = rigid_colours(board)
    cliques = None if colours is None else unwritten_cliques(board)
    assert projection_failure(board.rows, board.n, cliques) is None
    # These developability observations cannot reject a physical write.
    try:
        _, places = board.develop()
    except AssertionError:
        development = {'consistent': False, 'coincident': None}
    else:
        fibers = {}
        for name, where in sorted(places.items()):
            fibers.setdefault(where, []).append(name)
        development = {'consistent': True, 'coincident': [
            {'position': key, 'distinct_names': group} for key, group in sorted(fibers.items())
            if len(group) > 1
        ]}
    return {'names': board.n, 'knots': board.m, 'boundary_payers': len(board.boundary),
            'closed_at_six': sum(not ends for ends in connections),
            'euler_characteristic': board.n - len(board.owners) + board.m,
            'faithful': True,
            'faithfulness_check': 'all_ternary_words' if cliques is None else 'three_colours_and_cliques',
            'queried_unwritten_cliques': cliques,
            'development': development}


def whole_key(board):
    """Exact unlabelled roster key, also on a physically lawful collision."""
    if board.boundary:
        try:
            return board.unrooted()[0]
        except AssertionError:
            # The fast key uses a single boundary cycle. A complete ordered
            # seed-knot pair traversal remains available for other rosters.
            pass
    keys = []
    for i, row in enumerate(board.rows):
        for a, b in permutations(row, 2):
            labels, complete = flag_labels(board.rows, board.owners, (a, b), i)
            assert complete
            keys.append(exact_key(board.rows, range(board.n), labels))
    return min(keys)
