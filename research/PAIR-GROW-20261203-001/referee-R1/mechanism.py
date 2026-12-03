"""Read a spare knot and the two neighbours that exclude its top-equal states.

Names of distinctions and knots use the raw file's zero-based numbering. A
three-bit word lists a block's members in increasing order. The exhaustive
upper count and nine-bit contents tables use only Boolean enumeration. A
separate solver checks the whole lower stage and the deletion controls.
Exchanging zero and one preserves every knot and complements every majority.
Fixing the broken parent to 000 represents both possible equal readings.
"""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
SOURCE = 'h3_h2_P6_r0_pair_s_k0_R20_11_r0_pair_s_k0_R20_21.json'
STRICT_SOURCE = 'h3_h2_P6_r0_pair_s_full_R20_13_r0_pair_s_k0_R20_52.json'
PARENT = (5, 14, 23)
DELETED = (17, 42, 70)
SIBLING = (15, 42, 69)
NEIGHBOURS = ((3, 13, 23), (5, 13, 24))
OBSERVED = (3, 13, 24)
WORDS = tuple(product((0, 1), repeat=3))
ZERO_WORDS = tuple(w for w in WORDS if sum(w) <= 1)
ONE_WORDS = tuple(w for w in WORDS if sum(w) >= 2)


def block(knot):
    return tuple(d // 3 for d in knot)


def holds(state, knot):
    return len({state[d] for d in knot}) > 1


def readings(state):
    return tuple(int(sum(state[i:i+3]) >= 2) for i in range(0, len(state), 3))


def word(bits):
    return ''.join(map(str, bits))


def positive_values(lits, model):
    positive = {v for v in model if v > 0}
    return tuple(int(lit in positive) for lit in lits)


def literal(var, bit):
    return var if bit else -var


class Readings:
    """Zero-based distinction names in each list. SAT variables start at one."""

    def __init__(self, size, knots):
        self.bottom = list(range(1, size + 1))
        self.levels = [self.bottom]
        self.clauses = []
        for knot in knots:
            lits = [self.bottom[d] for d in knot]
            self.clauses.extend((lits, [-v for v in lits]))
        next_var = size + 1
        level = self.bottom
        while len(level) > 3:
            following = []
            for start in range(0, len(level), 3):
                inputs = level[start:start+3]
                out = next_var
                next_var += 1
                following.append(out)
                for bits in WORDS:
                    exclude = [-literal(v, b) for v, b in zip(inputs, bits)]
                    self.clauses.append(exclude + [literal(out, sum(bits) >= 2)])
            self.levels.append(following)
            level = following

    def equal_top(self):
        a, b, c = self.levels[-1]
        return [[-a, b], [-b, a], [-b, c], [-c, b]]

    def state(self, *, clauses=(), fixed=()):
        with Solver(bootstrap_with=self.clauses + list(clauses)) as solver:
            if solver.solve(assumptions=list(fixed)):
                model = solver.get_model()
                state = positive_values(self.bottom, model)
                actual = state
                for level in self.levels[1:]:
                    actual = readings(actual)
                    assert actual == positive_values(level, model)
                return state
        return None


def local_contents(parent, knots, values):
    """Exhaust all block contents of given majority bits for this parent alone."""
    slots = [tuple(d % 3 for d in t) for t in knots]
    allowed = []
    for blocks in product(*(ONE_WORDS if b else ZERO_WORDS for b in values)):
        if all(len({w[s] for w, s in zip(blocks, kt)}) > 1 for kt in slots):
            allowed.append(dict(zip(parent, blocks)))
    return allowed


def study():
    data = json.loads((HERE.parent / 'out' / SOURCE).read_text())
    row = data['rows'][0]
    assert row['finished'] and row['run'] == 0
    upper = sorted(map(tuple, data['layers']['2']))
    lower = sorted(map(tuple, row['thinned list']))
    family = {p: [t for t in lower if block(t) == p] for p in upper}
    assert sum(map(len, family.values())) == len(lower)
    return upper, lower, family


def majority_masks(masks):
    following = []
    for i in range(0, len(masks), 3):
        a, b, c = masks[i:i+3]
        following.append((a & b) | (a & c) | (b & c))
    return following


def upper_census(upper, group_count):
    """Visit every 27-bit word with the parent 000 in groups of 4096 words."""
    free = [d for d in range(27) if d not in PARENT]
    width = 12
    size = 1 << width
    all_rows = (1 << size) - 1
    masks = [0] * 27
    for place, d in enumerate(free[:width]):
        masks[d] = sum(1 << i for i in range(size) if (i >> place) & 1)
    counts = Counter()
    examples = {}
    other_knots = [q for q in upper if q != PARENT]
    for group in range(group_count):
        for place, d in enumerate(free[width:]):
            masks[d] = all_rows if (group >> place) & 1 else 0
        allowed = all_rows
        for x, y, z in other_knots:
            a, b, c = masks[x], masks[y], masks[z]
            allowed &= (a | b | c) & ~(a & b & c)
        if not allowed:
            continue
        a, b, c = majority_masks(majority_masks(masks))
        for top, same in enumerate((allowed & ~(a | b | c), allowed & a & b & c)):
            if not same:
                continue
            for values in WORDS:
                survivors = same
                for d, bit in zip(OBSERVED, values):
                    survivors &= masks[d] if bit else ~masks[d]
                if survivors:
                    key = (top, values)
                    counts[key] += survivors.bit_count()
                    if key not in examples:
                        i = (survivors & -survivors).bit_length() - 1
                        state = tuple((m >> i) & 1 for m in masks)
                        assert all(holds(state, q) for q in other_knots)
                        assert not holds(state, PARENT)
                        assert readings(readings(state)) == (top,) * 3
                        assert tuple(state[d] for d in OBSERVED) == values
                        examples[key] = word(state)
    return [{'top': word((top,) * 3), 'readings': word(values), 'states': count,
             'upper_state': examples[(top, values)]}
            for (top, values), count in sorted(counts.items())]


def private_pair_control():
    """Test the specific private-distinction condition used in the hand argument."""
    data = json.loads((HERE.parent / 'out' / STRICT_SOURCE).read_text())
    upper = sorted(map(tuple, data['layers']['2']))
    p = (0, 10, 21)
    assert p in upper and all(len(set(p) & set(q)) < 2 for q in upper if q != p)
    witnesses = {d: next(q for q in upper if q != p and d in q) for d in p}
    # In the written second power, A and B at one word occur in the same knots.
    base = data['layers']['1']
    plain = {tuple(3 * a + b % 3 for a, b in zip(q, r)) for q in base for r in base}

    def same_holders(knots):
        holders = [{q for q in knots if d in q} for d in range(27)]
        return [(a, b) for a, b in combinations(range(27), 2) if holders[a] and holders[a] == holders[b]]

    grown_pairs = same_holders(upper)
    plain_pairs = same_holders(plain)
    assert not grown_pairs and plain_pairs == [(a, a + 9) for a in range(9)]
    return {'upper_source': STRICT_SOURCE, 'parent': p, 'unit_size': 1,
            'outside_parent_sharing_each_distinction': witnesses,
            'distinction_pairs_tested_per_layer': 351,
            'grown_pairs_with_identical_nonempty_holders': grown_pairs,
            'written_second_power_pairs_with_identical_nonempty_holders': plain_pairs}


def lower_controls(upper, lower):
    reduced = [k for k in lower if k != DELETED]
    reader = Readings(81, reduced)
    mid = reader.levels[1]
    freed = [q for q in upper if reader.state(fixed=[-mid[d] for d in q]) is not None]
    assert freed == [PARENT]
    parent_witness = reader.state(fixed=[-mid[d] for d in PARENT])
    assert all(holds(parent_witness, k) for k in reduced)
    assert [q for q in upper if not holds(readings(parent_witness), q)] == freed
    assert reader.state(clauses=reader.equal_top()) is None

    sibling_reduced = [k for k in lower if k != SIBLING]
    sibling_reader = Readings(81, sibling_reduced)
    sibling_mid = sibling_reader.levels[1]
    other_upper = [[sign * sibling_mid[d] for d in q] for q in upper if q != PARENT for sign in (1, -1)]
    sibling_witness = sibling_reader.state(clauses=sibling_reader.equal_top() + other_upper,
                                           fixed=[-sibling_mid[d] for d in PARENT])
    assert all(holds(sibling_witness, k) for k in sibling_reduced)
    assert [q for q in upper if not holds(readings(sibling_witness), q)] == [PARENT]
    top = readings(readings(readings(sibling_witness)))
    assert len(set(top)) == 1
    return {'upper_parents_tested': len(upper), 'freed_parents': freed,
            'lower_state_freeing_parent': word(parent_witness),
            'top_equal_possible': False, 'sibling_deleted': SIBLING,
            'sibling_top_equal_state': word(sibling_witness), 'sibling_top': word(top)}


def check(pilot):
    upper, lower, family = study()
    assert len(upper) == 33 and len(lower) == 177
    assert DELETED in family[PARENT] and SIBLING in family[PARENT]
    assert all(len(set(PARENT) & set(q)) < 2 for q in upper if q != PARENT)
    intact = local_contents(PARENT, family[PARENT], (0, 0, 0))
    remaining = [k for k in family[PARENT] if k != DELETED]
    contents = local_contents(PARENT, remaining, (0, 0, 0))
    assert not intact and len(contents) == 1
    local, = contents
    group_count = 256 if pilot else 4096
    projections = upper_census(upper, group_count)
    if pilot:
        return {'upper_words_tested': 4096 * group_count,
                'local_contents': {d: word(w) for d, w in local.items()}}
    assert [(r['top'], r['readings']) for r in projections] == [('000', '110')]
    bit_by_block = dict.fromkeys(PARENT, 0)
    bit_by_block.update(zip(OBSERVED, map(int, projections[0]['readings'])))
    neighbours = []
    for q in NEIGHBOURS:
        shared, = set(q) & set(PARENT)
        values = tuple(bit_by_block[d] for d in q)
        accepted = [row for row in local_contents(q, family[q], values)
                    if row[shared] == local[shared]]
        neighbours.append({'parent': q, 'knots': family[q], 'readings': word(values),
                           'shared_with_deleted_parent': shared, 'contents_count': len(accepted),
                           'accepted_block_13': sorted({word(row[13]) for row in accepted})})
    first, second = (set(n['accepted_block_13']) for n in neighbours)
    assert first and second and first.isdisjoint(second)
    return {'source': SOURCE, 'run': 0, 'thinned_knots': len(lower),
            'parent': PARENT, 'deleted': DELETED, 'parent_unit_size': 1,
            'parent_knots': family[PARENT], 'intact_parent_000_contents': len(intact),
            'parent_000_contents_after_deletion': [{d: word(w) for d, w in local.items()}],
            'upper_words_with_parent_000_tested': 4096 * group_count,
            'observed_blocks': OBSERVED, 'equal_top_upper_states': projections,
            'neighbours': neighbours, 'jointly_accepted_block_13': sorted(first & second),
            'lower_controls': lower_controls(upper, lower),
            'strict_substitution_upper_incidence': private_pair_control()}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true', help='time one sixteenth of the upper census')
    args = parser.parse_args()
    print(json.dumps(check(args.pilot), indent=2))
