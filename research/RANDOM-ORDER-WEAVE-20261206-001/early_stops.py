"""Combine the complete seed frontier with the first two fork decisions on the marked nine."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'G1-MARK-AND-PAYER-20261206-001A'
sys.path.insert(0, str(PREVIOUS))
from exception import Law, Roster, SEED, gate

NINE = 'ABC ACD ADG BCE CDF DFH DGI DHI HIJ'


def encode(row):
    return tuple(sorted(ord(letter) - ord('A') for letter in row))


def letters(names):
    return ''.join(chr(ord('A') + n) for n in names)


def menu(board, law):
    actions, _, _ = law.menu(board)
    return actions


def all_six_births(nine, law):
    """Accumulate physical-action mass, including every payer of any repeated write."""
    current = {nine.rows: Fraction(1)}
    levels = []
    for n in range(9, 16):
        following = Counter()
        dead, live = Fraction(0), Fraction(0)
        dead_rosters, live_rosters = set(), set()
        for rows, mass in current.items():
            board = Roster(rows)
            gate(board)
            options = menu(board, law)
            if not options:
                dead += mass
                dead_rosters.add(board.unrooted()[0])
                continue
            live += mass
            live_rosters.add(board.unrooted()[0])
            if n < 15:
                for action in options:
                    following[board.child(action.knot)] += mass / len(options)
        levels.append({'knots': n, 'first_dead': str(dead), 'live_menu': str(live),
                       'dead_classes': len(dead_rosters), 'live_classes': len(live_rosters)})
        current = following
    assert sum(Fraction(x['first_dead']) for x in levels) + Fraction(levels[-1]['live_menu']) == 1
    return levels


def report():
    frontier_path = HERE / 'referee' / 'seed_exact.json'
    frontier = json.loads(frontier_path.read_bytes())
    assert [(level['written'], level['unlabelled_classes'], level['number_of_dead_classes'])
            for level in frontier['complete_levels'][:10]] == [(n, 1, 0) for n in range(1, 11)]
    path = frontier['first_dead_classes'][0]['path']
    tenth_reached = Roster(tuple(sorted((SEED, *(tuple(s['written_row']) for s in path[:9])))))
    law = Law()
    nine = Roster(tuple(sorted(encode(s) for s in NINE.split())))
    initial, = menu(nine, law)
    assert initial.knot == encode('BEK')
    tenth_marked = Roster(nine.child(initial.knot))
    key, _ = tenth_reached.unrooted()
    assert tenth_marked.unrooted()[0] == key
    initial_menu = menu(tenth_marked, law)
    results, chance = [], Counter()
    for a in initial_menu:
        eleven = Roster(tenth_marked.child(a.knot))
        gate(eleven)
        at_eleven = menu(eleven, law)
        p = Fraction(1, len(initial_menu))
        row = {'eleventh': letters(a.knot), 'payer': letters(a.payer), 'offer_count_after': len(at_eleven),
               'probability': str(p), 'children': []}
        if not at_eleven:
            chance['first_dead_at_11'] += p
        for b in at_eleven:
            twelve = Roster(eleven.child(b.knot))
            gate(twelve)
            at_twelve = menu(twelve, law)
            q = p / len(at_eleven)
            chance['live_at_12' if at_twelve else 'first_dead_at_12'] += q
            row['children'].append({'twelfth': letters(b.knot), 'payer': letters(b.payer),
                                    'offer_count_after': len(at_twelve), 'probability': str(q)})
        results.append(row)
    assert sum(chance.values()) == 1
    seed_nine = Roster(tuple(sorted((SEED, *(tuple(s['written_row']) for s in path[:8])))))
    assert seed_nine.unrooted()[0] == nine.unrooted()[0]
    return {'native_six_birth_front_from_the_unique_nine': all_six_births(nine, law),
            'seed_frontier_sha256': sha256(frontier_path.read_bytes()).hexdigest(),
            'tenth_unrooted_key_sha256': sha256(key).hexdigest(), 'complete_tenth_menu': len(initial_menu),
            'branches': results, 'probability_from_ABC': {k: str(v) for k, v in sorted(chance.items())}}


if __name__ == '__main__':
    print(json.dumps(report(), indent=2))
