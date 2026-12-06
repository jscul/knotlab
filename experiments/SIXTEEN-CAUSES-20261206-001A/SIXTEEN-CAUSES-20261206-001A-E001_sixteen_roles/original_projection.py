"""Classify old-original readings with literal complements and exact projections."""

from collections import defaultdict
from dataclasses import dataclass

from pysat.solvers import Glucose4, Minisat22


def names(mask):
    while mask:
        bit = mask & -mask
        mask ^= bit
        yield bit.bit_length() - 1


def mask(names):
    return sum(1 << name for name in set(names))


def literal(name, value):
    return name + 1 if value else -name - 1


def clauses(roster):
    return tuple(tuple(literal(n, b) for n in triple) for triple in roster for b in (0, 1))


def flip(pins):
    return tuple((n, 1 - b) for n, b in pins)


def literal_pins(values):
    return tuple(sorted((abs(value) - 1, int(value > 0)) for value in values))


@dataclass(frozen=True)
class Limits:
    first_words: int = 64
    resolution_pairs: int = 100_000
    resolution_clauses: int = 30_000
    exact_words: int = 1 << 24


def indexed_elimination(original_masks, observed, limits):
    """Eliminate internal Boolean names by exact existential resolution."""
    clauses = {(row, 0) for row in original_masks} | {(0, row) for row in original_masks}
    pos, neg = defaultdict(set), defaultdict(set)
    for clause in clauses:
        for name in names(clause[0]):
            pos[name].add(clause)
        for name in names(clause[1]):
            neg[name].add(clause)
    hidden = set(pos) - set(names(observed))
    order, steps, work = [], [], 0
    while hidden:
        variable = min(hidden, key=lambda v: (len(pos[v]) * len(neg[v]), v))
        hidden.remove(variable)
        bit = 1 << variable
        left, right = pos[variable], neg[variable]
        work += len(left) * len(right)
        if work > limits.resolution_pairs:
            return 'fallback', {'resolution_pairs_attempted': work, 'eliminated_names': len(order)}
        additions = set()
        for p, n in sorted(left):
            for q, m in sorted(right):
                positive, negative = (p | q) ^ bit, (n | m) ^ bit
                if positive & negative:
                    continue
                if (positive | negative) & ~observed == 0:
                    forbidden = tuple((v, (negative >> v) & 1) for v in names(positive | negative))
                    return 'missing', forbidden
                additions.add((positive, negative))
        erasures = left | right
        clauses.difference_update(erasures)
        additions.difference_update(clauses)
        if len(clauses) + len(additions) > limits.resolution_clauses:
            return 'fallback', {'resolution_pairs_attempted': work, 'eliminated_names': len(order)}
        for clause in erasures:
            for name in names(clause[0]):
                pos[name].remove(clause)
            for name in names(clause[1]):
                neg[name].remove(clause)
        for clause in additions:
            for name in names(clause[0]):
                pos[name].add(clause)
            for name in names(clause[1]):
                neg[name].add(clause)
        clauses.update(additions)
        order.append(variable)
        steps.append(len(clauses))
    if clauses:
        raise AssertionError('The caller sets aside all initially visible clauses')
    return 'full', {'resolution_pairs': work, 'elimination_order': order, 'clauses_after_each_elimination': steps}


def replay_full_elimination(initial, observed, receipt):
    """Check a full table with a separate signed-literal replay of the projection proof."""
    old = {frozenset(row) for row in initial}
    order = tuple(name + 1 for name in receipt['elimination_order'])
    if len(set(order)) != len(order) or any(x < 1 or observed & (1 << (x - 1)) for x in order):
        raise AssertionError('A projected proof attempted to erase a visible name')
    for x, expected_size in zip(order, receipt['clauses_after_each_elimination'], strict=True):
        positive = {row - {x} for row in old if x in row}
        negative = {row - {-x} for row in old if -x in row}
        kept = {row for row in old if x not in row and -x not in row}
        for a in positive:
            for b in negative:
                joined = a | b
                if all(-p not in joined for p in joined):
                    kept.add(joined)
        if len(kept) != expected_size:
            raise AssertionError('The independent projection replay disagrees on the intermediate clauses')
        old = kept
    if old:
        raise AssertionError('The independent projection replay did not prove a full reading')
    return len(order)


def gray_word_queries(solver, axes, stop):
    """Fix the first bit to zero; global complement covers the remaining words."""
    test = [-name - 1 for name in reversed(axes)]
    for i in range(stop):
        if i:
            place = (i & -i).bit_length() - 1
            test[place] *= -1
        if not solver.solve(assumptions=test):
            return i + 1, tuple(test), tuple(solver.get_core() or test)
    return stop, None, None


class OriginalScreen:
    def __init__(self, roster, limits=Limits()):
        self.roster = tuple(tuple(triple) for triple in roster)
        self.row_masks = tuple(mask(triple) for triple in self.roster)
        self.literal_clauses = clauses(self.roster)
        self.limits = limits
        self.finder = Glucose4(bootstrap_with=self.literal_clauses)
        self.referee = Minisat22(bootstrap_with=self.literal_clauses)
        self.core_bank = {}
        self.panels = {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.finder.delete()
        self.referee.delete()

    def simpler(self, observable):
        hidden_rows = defaultdict(list)
        for index, row in enumerate(self.row_masks):
            outside = row & ~observable
            if not outside:
                return 'contained_original_knot', tuple((n, 0) for n in self.roster[index]), {'lower_indices': (index,)}
            if outside & (outside - 1) == 0:
                hidden_rows[outside].append((index, row ^ outside))
        for hidden, rows in hidden_rows.items():
            for i, (left_i, left) in enumerate(rows):
                for right_i, right in rows[i+1:]:
                    if left & right == 0:
                        pins = tuple((n, int(bool(right & (1 << n)))) for n in names(left | right))
                        return 'opposite_demands_on_hidden_original', pins, {
                            'lower_indices': (left_i, right_i), 'hidden_original': hidden.bit_length() - 1}
        return None

    def reject(self, axes, method, pins, details):
        if not pins:
            raise AssertionError('A coherent native lower cannot forbid an empty word')
        if pins[0][1]:
            pins = flip(pins)
        pin_map = dict(pins)
        if not pin_map.keys() <= set(axes):
            raise AssertionError('The obstruction uses an unmeasured original in its signed word')
        exemplar = dict.fromkeys(axes, 0) | pin_map
        if not any(exemplar.values()):
            other = next((n for n in axes if n not in pin_map), None)
            if other is not None:
                exemplar[other] = 1
        full = tuple(exemplar.items())
        for values in (pins, flip(pins), full, flip(full)):
            if self.referee.solve(assumptions=[literal(n, b) for n,b in values]):
                raise AssertionError('MiniSat refutes a claimed original-word exclusion')
        return {'status': 'missing', 'cause': method, 'forbidden_pins': pins,
                'full_missing_word': ''.join(str(b) for _,b in full),
                'independent_queries': 4, **details}

    def implied(self, axes, literals, proof_method):
        core = list(literals)
        for p in tuple(core):
            trial = [q for q in core if q != p]
            if not self.finder.solve(assumptions=trial):
                core = trial
        if self.finder.solve(assumptions=core):
            raise AssertionError('Glucose refutes a claimed original-word exclusion')
        pins = literal_pins(core)
        if pins[0][1]:
            pins = flip(pins)
        self.core_bank.setdefault(mask(n for n,_ in pins), pins)
        return self.reject(axes, 'other_implied_original_loss', pins, {'method': proof_method})

    def check(self, observable):
        cached = self.panels.get(observable)
        if cached is not None:
            return cached
        axes = tuple(names(observable))
        if not axes:
            raise ValueError('The measured originals must be nonempty')
        result = self._check(observable, axes)
        self.panels[observable] = {'axes': axes, **result}
        return self.panels[observable]

    def _check(self, observable, axes):
        simple = self.simpler(observable)
        if simple is not None:
            method, pins, details = simple
            return self.reject(axes, method, pins, details)
        for subword_axes, pins in self.core_bank.items():
            if subword_axes & observable == subword_axes:
                return self.reject(axes, 'other_implied_original_loss', pins, {'method': 'retained_signed_core'})
        count = 1 << (len(axes) - 1)
        checked, _, core = gray_word_queries(self.finder, axes, min(count, self.limits.first_words))
        if core:
            return self.implied(axes, core, 'first_signed_words')
        if checked == count:
            independent, bad, _ = gray_word_queries(self.referee, axes, count)
            if bad:
                raise AssertionError('The independent solver rejects the claimed complete small panel')
            return {'status': 'full', 'method': 'complete_literal_tables', 'half_words_per_solver': independent}
        disposition, proof = indexed_elimination(self.row_masks, observable, self.limits)
        if disposition == 'missing':
            return self.implied(axes, [literal(n, b) for n, b in proof], 'existential_resolution')
        if disposition == 'full':
            checked = replay_full_elimination(self.literal_clauses, observable, proof)
            return {'status': 'full', 'method': 'independently_replayed_existential_resolution', 'replayed_eliminations': checked,
                    **proof}
        examined = min(count, self.limits.exact_words)
        checked, bad, core = gray_word_queries(self.finder, axes, examined)
        if bad:
            return self.implied(axes, core, 'literal_table_after_resolution_cap')
        if checked == count:
            independent, bad, _ = gray_word_queries(self.referee, axes, count)
            if bad:
                raise AssertionError('The independent solver rejects the claimed complete panel')
            return {'status': 'full', 'method': 'complete_literal_tables', 'half_words_per_solver': independent, **proof}
        return {'status': 'unresolved', 'method': 'fixed_limits', 'half_words_checked': checked, 'half_words_needed': count, **proof}
