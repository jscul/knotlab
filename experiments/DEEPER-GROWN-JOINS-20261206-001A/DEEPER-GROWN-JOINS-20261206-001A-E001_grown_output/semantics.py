"""Exact word and fixed-original comparisons for append-only continuations."""

from collections import defaultdict
from contextlib import ExitStack
from itertools import combinations, product

from pysat.solvers import Cadical195

from sources import ORIGINALS, require


def clauses(stage):
    return [[polarity*(v+1) for v in law] for law in stage for polarity in (1, -1)]


def pins(axes, word):
    return tuple((v+1) if b == '1' else -(v+1) for v, b in zip(axes, word, strict=True))


def flip(word):
    return word.translate(str.maketrans('01', '10'))


def words(width, canonical=False):
    return (''.join(row) for row in product('01', repeat=width) if not canonical or row[0] == '0')


def value(code, name):
    return (code >> name) & 1


def bits(code, names):
    return ''.join(str(value(code, v)) for v in names)


def read_model(solver, mapping=None):
    positive = {p for p in solver.get_model() if p > 0}
    if mapping is None:
        return sum(1 << (v-1) for v in positive)
    return sum(1 << at for at, physical in enumerate(mapping) if physical in positive)


def equal_clause(knot):
    """A violated NAE row is a monochromatic triple of either sign."""
    a, b, c = (v+1 for v in knot)
    return ((-a, b), (a, -b), (-b, c), (b, -c))


class State:
    def __init__(self, stage, width, *, extra=()):
        self.width = width
        self.sat = Cadical195(bootstrap_with=clauses(stage) + list(extra))

    def model(self, assumptions=()):
        return read_model(self.sat) if self.sat.solve(assumptions=assumptions) else None

    def table(self, axes):
        return tuple(w for w in words(len(axes)) if self.sat.solve(assumptions=pins(axes, w)))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.sat.delete()


class SharedOriginal:
    """Several separate grown realizations on one complete original assignment."""

    def __init__(self, stages, width, *, extra=None):
        start = len(ORIGINALS)
        private_width = width-start
        self.mapping = tuple(tuple(v+1 if v < start else v+1+side*private_width for v in range(width))
                             for side in range(len(stages)))
        imposed = extra if extra is not None else [()] * len(stages)
        rows = []
        for stage, additional, name_map in zip(stages, imposed, self.mapping, strict=True):
            rows.extend(self._map(row, name_map) for row in (*clauses(stage), *additional))
        self.sat = Cadical195(bootstrap_with=rows)

    @staticmethod
    def _map(units, renaming):
        return tuple(renaming[a-1] if a > 0 else -renaming[-a-1] for a in units)

    def models(self, conditions):
        units = tuple(p for given, names in zip(conditions, self.mapping, strict=True) for p in self._map(given, names))
        if not self.sat.solve(assumptions=units):
            return None
        return tuple(read_model(self.sat, specific) for specific in self.mapping)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.sat.delete()


def signed_classes(state, fixed, first):
    """Prove exactly which names have constant XOR under the fixed word.

    A witness distinguishing one representative pair can refine every unproved
    group. The reference model retains the orientation within each proven class.
    """
    pending = [tuple(range(state.width))]
    finished = []
    while pending:
        group = pending.pop()
        if len(group) == 1:
            finished.append(group)
            continue
        head = group[0]
        distinction = None
        for v in group[1:]:
            expected = value(first, head) ^ value(first, v)
            for bit in (0, 1):
                opposite = bit ^ expected ^ 1
                witness = state.model(fixed + ((2*bit-1)*(head+1), (2*opposite-1)*(v+1)))
                if witness is not None:
                    distinction = first ^ witness
                    break
            if distinction is not None:
                break
        if distinction is None:
            finished.append(group)
            continue
        finer = []
        for other in (*pending, group):
            for bit in (0, 1):
                members = tuple(v for v in other if value(distinction, v) == bit)
                if members:
                    finer.append(members)
        pending = finer
    return tuple(sorted(finished))


def equal_groups(categories, first):
    return tuple(tuple(v for v in group if value(first, v) == bit)
                 for group in categories for bit in (0, 1))


def uniform_knots(groups):
    return (law for group in groups for law in combinations(group, 3))


class WordFloor:
    """Candidate-independent, monotone requirements on a preceding roster."""

    def __init__(self, parent, prep=()):
        self.parent = parent
        self.prep = prep
        self.intact = parent.written + prep
        self.width = max(v for law in self.intact for v in law)+1
        self.context = ExitStack()
        self.reader = self.context.enter_context(State(self.intact, self.width))
        self.mate = self.context.enter_context(SharedOriginal((self.intact, self.intact), self.width))
        self.defeats = {}
        for cut in parent.cuts:
            earlier = parent.starting_stage(cut) + prep
            violated = equal_clause(cut.knot)
            if cut.lower is not None:
                self.defeats[cut.name] = self.context.enter_context(State(earlier, self.width, extra=violated))
            else:
                self.defeats[cut.name] = self.context.enter_context(SharedOriginal((self.intact, earlier), self.width,
                                                                                   extra=((), violated)))

    def potential(self, axes, word, *, needs_mate=True):
        fixed = pins(axes, word)
        first = self.reader.model(fixed)
        if first is None:
            return 'no_intact_preclose_word', None
        if needs_mate:
            opposite = pins(axes, word[:-1]+flip(word[-1]))
            if not self.mate.models((fixed, opposite)):
                return 'no_earlier_complete_original_sibling', None
        for cut in self.parent.cuts:
            arm = self.defeats[cut.name]
            result = arm.model(fixed) if cut.lower is not None else arm.models((fixed, fixed))
            if result is None:
                return f'no_earlier_defect_{cut.name}', None
        return 'viable', first

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.context.close()


def full_table(pre, post, axes, width):
    with State(pre, width) as before, State(post, width) as after:
        earlier, later = before.table(axes), after.table(axes)
    proper = tuple(len({word[:j]+word[j+1:] for word in later}) for j in range(len(axes)))
    return {'before': earlier, 'after': later, 'new_lost_words': tuple(sorted(set(earlier)-set(later))),
            'one_name_forgotten_counts': proper, 'full_proper_projections': all(n == 1 << (len(axes)-1) for n in proper)}


def pair_record(pair):
    return {'complete_original': hex(pair[0] & ((1 << len(ORIGINALS))-1)), 'states': tuple(map(hex, pair))}


def symmetric_pair(pair, width):
    return [pair_record(pair), pair_record(tuple(v ^ ((1 << width)-1) for v in pair))]


def reimposition(post, retained, lost, fixed, original, width):
    added = tuple(tuple(-v for v in pins(retained, word)) for word in lost)
    with State(post, width, extra=added) as rerun:
        any_background = rerun.model(fixed)
        original_bits = pins(tuple(range(len(ORIGINALS))), bits(original, range(len(ORIGINALS))))
        same_background = rerun.model(fixed+original_bits)
    return {'axes': retained, 'reimposed_losses': lost, 'stops_all_returns': any_background is None,
            'stops_returns_at_exhibited_original': same_background is None,
            'countermodel': None if any_background is None else hex(any_background)}


def literal(parent, prep, closing, axes, word):
    """All eight real semantics, with chronology checked later for each spelling."""
    pre = parent.written + prep
    post = pre + (closing,)
    width = max(v for law in post for v in law)+1
    fixed, mate_word = pins(axes, word), word[:-1]+flip(word[-1])
    with SharedOriginal((pre, post), width) as same:
        sibling = same.models((fixed, pins(axes, mate_word)))
    if sibling is None:
        return {'status': 'no_same_original_survivor'}
    table = full_table(pre, post, axes, width)
    if word not in table['new_lost_words'] or flip(word) not in table['new_lost_words']:
        return {'status': 'not_a_two_sign_loss'}
    if not table['full_proper_projections'] or not table['after']:
        return {'status': 'proper_projection_restricted'}
    outcomes = {}
    jointly_possible = [pre]
    for i, cut in enumerate(parent.cuts):
        missing = parent.starting_stage(cut) + prep + (closing,)
        defect = equal_clause(cut.knot)
        if cut.lower is not None:
            with State(missing, width, extra=defect) as arm:
                restored = arm.model(fixed)
            aligned = None
        else:
            with SharedOriginal((pre, missing), width, extra=((), defect)) as arm:
                aligned = arm.models((fixed, fixed))
            restored = None if aligned is None else aligned[1]
            jointly_possible.append(missing)
        if restored is None:
            return {'status': f'no_retained_close_return_{cut.name}'}
        other_mask = (1 << width)-1
        outcome = {'omitted_knot': cut.knot, 'return': (hex(restored), hex(restored ^ other_mask)),
                   'complete_original': (hex(restored & ((1 << 27)-1)), hex((restored ^ other_mask) & ((1 << 27)-1))),
                   'old_outputs_and_top_original': bits(restored, tuple(a[-1] for a in parent.source_axes) + (parent.events[-1]['held_pair'][0],))}
        if aligned is not None:
            outcome['paired_preclose'] = symmetric_pair(aligned, width)
            outcome['changed_upper_distinctions_relative_to_preclose'] = tuple(v for v in range(27, width) if value(aligned[0] ^ aligned[1], v))
        if cut.name == 'older_top':
            prior_axes, lost = parent.axes, parent.lost
        else:
            side = i//2 if cut.lower is not None else i-4
            prior_axes, loss = parent.source_axes[side], parent.source_lost[side]
            lost = loss, flip(loss)
        outcome['earlier_reading_only'] = reimposition(missing, prior_axes, lost, fixed, restored, width)
        outcomes[cut.name] = outcome
    with SharedOriginal(tuple(jointly_possible), width) as common:
        same_upper_original = common.models((fixed,) * len(jointly_possible))
    return {'status': 'all_literal_returns', 'axes': axes, 'word': word, 'complement': flip(word), 'table': table,
            'intact_same_original_words': (word, mate_word), 'intact_same_original_states': symmetric_pair(sibling, width),
            'literal_sign_returns': outcomes, 'common_original_across_all_upper_returns': None if same_upper_original is None else pair_record(same_upper_original)}
