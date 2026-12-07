"""Exact ternary checks for paid physical moves and their private replacements."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from sys import modules

from pysat.solvers import Glucose4

from earlier import paid_join
from measured_projection import assumptions, clauses


search = paid_join.old_search
native = modules['paid_top']
menus = modules['role_menu']
engine = modules['paid']
advance, Refused = engine.advance, engine.Refused
held_pairs, lift, rename, shifted = engine.held_pairs, engine.lift, engine.rename, engine.shifted
law, offer, without = menus.law, menus.offer, menus.without
realizes, signed_word = menus.realizes, menus.signed_word


def pair_families(stage):
    partners = defaultdict(set)
    for knot in stage:
        for x in knot:
            partners[x].add(tuple(v for v in knot if v != x))
    return partners


def fresh_refusal(stage, sponsor):
    a, b = sponsor
    partners = pair_families(stage)
    common = partners[a] & partners[b]
    if not common:
        return None
    pin = min(common)
    return {'failure': 'private_fresh_name_cannot_reverse', 'common_pair': pin, 'old_knots': (tuple(sorted((*pin, a))), tuple(sorted((*pin, b))))}


def private_gate(real, anchor, p, q=None, z=None):
    """The decoded old stage is faithful. Check PRIVATE triples exactly."""
    refused = fresh_refusal(real, anchor)
    if refused:
        return {'passes': False, 'new_name': p, **refused}
    assert (z is None or q is not None) and (z is None or z not in anchor)
    if z is not None:
        a, b = anchor
        payer = tuple(sorted((a, z)))
        offending = next((row for row in real if set(payer) <= set(row)), None)
        if offending is not None:
            old, = set(offending) - set(payer)
            return {'passes': False, 'failure': 'private_equal_requires_two_equal_old_neighbours',
                    'triple': (old, p, q), 'word_in_triple_order': '100', 'forcing_real_knot': offending}
    return {'passes': True, 'method': 'exact_private_ternaries_via_old_ternary_faithfulness',
            'private': (p,) if q is None else (p, q), 'neutral_real_third': z}


def color_certificate(stage):
    """Three classes and exact written cliques imply the complete ternary law."""
    present = set(v for row in stage for v in row)
    meta = defaultdict(set)
    written = set(stage)
    for a, b in held_pairs(stage):
        meta[a].add(b)
        meta[b].add(a)
    count = sum(sum(c > b for c in meta[a] & meta[b]) for a, b in held_pairs(stage))
    if count != len(written):
        return None
    classes = {}
    for triple in stage:
        old = {classes[x] for x in triple if x in classes}
        missing = [x for x in triple if x not in classes]
        if len(old) + len(missing) != 3:
            return None
        classes.update(zip(missing, sorted({0, 1, 2} - old), strict=True))
    assert classes.keys() == present
    return {'passes': True, 'method': 'three_classes_and_only_written_cliques', 'classified_names': len(classes),
            'total_ternary_projections': len(present) * (len(present) - 1) * (len(present) - 2) // 6}


def exact_gate(stage, inherited_states=()):
    """Cover all ternary words in O(n²) batches, using SAT only for missing coverage."""
    active = tuple(sorted({v for k in stage for v in k}))
    universe = sum(1 << v for v in active)
    exempt = defaultdict(int)
    for a, b, c in stage:
        exempt[a, b] |= 1 << c
    models = list(dict.fromkeys(x & universe for x in inherited_states if realizes(stage, x)))
    asked = 0
    with Glucose4(bootstrap_with=clauses(stage)) as board:
        for i, a in enumerate(active):
            oriented = [universe ^ w if w & (1 << a) else w for w in models]
            for b in active[i + 1:-1]:
                allow = universe & ~((2 << b) - 1)
                have = [0, 0, 0, 0]
                bbit = 1 << b
                for word in oriented:
                    branch = 2 if word & bbit else 0
                    have[branch] |= universe ^ word
                    have[branch + 1] |= word
                for code in range(4):
                    need = allow & ~exempt[a, b] if code == 0 else allow
                    while absent := need & ~have[code]:
                        c = (absent & -absent).bit_length() - 1
                        word = f'{code:03b}'
                        pins = assumptions((a, b, c), word)
                        asked += 1
                        if not board.solve(assumptions=pins):
                            return {'passes': False, 'failure': 'whole_stage_missing_word', 'triple': (a, b, c),
                                    'word': word, 'literal_sat_queries': asked}, tuple(models)
                        w = sum(1 << (v - 1) for v in board.get_model() if v > 0) & universe
                        assert not w & (1 << a)
                        models.append(w)
                        oriented.append(w)
                        branch = 2 if w & bbit else 0
                        have[branch] |= universe ^ w
                        have[branch + 1] |= w
    return {'passes': True, 'method': 'literal_whole_ternary_witness_cover', 'literal_sat_queries': asked,
            'full_states_in_cover': len(models)}, tuple(models)


def companion(stage, move):
    """The same two-write lemma as in the supplied-copy construction."""
    (a, b), offered, fresh = move
    if fresh:
        return None
    joined = set((a, b, offered))
    partners = pair_families(stage)
    held = held_pairs(stage)
    for h in sorted(joined):
        if len(partners[h]) != 1:
            continue
        prior, = partners[h]
        for x in sorted((joined - {h}) & set(prior)):
            mate, = set(prior) - {x}
            y, = joined - {x, h}
            if mate == y or any(mate not in row for row in partners[x]):
                continue
            if tuple(sorted((mate, y))) in held:
                continue
            return {'passes': True, 'method': 'proved_two_birth_common_companion', 'old_output': x,
                    'new_output': h, 'common_companion': mate, 'other_output': y}
    return None


class NativeReplay:
    def __init__(self, base):
        self.base = base
        self.check = lru_cache(maxsize=128)(self._check)
        self.start = color_certificate(base)
        if self.start is None:
            self.start, _ = exact_gate(base)
        assert self.start['passes']
        self.cover = ()

    def _check(self, stage, move):
        after = stage + (law(move),)
        if move[2]:
            failure = fresh_refusal(stage, move[0])
            return failure | {'passes': False} if failure else {'passes': True, 'method': 'proved_fresh_ternary_gate'}
        short = companion(stage, move) or color_certificate(after)
        if short is not None:
            return short
        receipt, self.cover = exact_gate(after, self.cover)
        return receipt

    def replay(self, tape):
        stage = self.base
        trace = []
        for age, move in enumerate(tape, 1):
            try:
                after, row = advance(stage, move, age, 'actual')
            except Refused as error:
                return {'passes': False, 'first_refusal': error.row, 'trace': trace}
            checked = self.check(stage, move)
            trace.append(row | {'whole_stage': checked})
            if not checked['passes']:
                return {'passes': False, 'first_refusal': trace[-1], 'trace': trace}
            stage = after
        return {'passes': True, 'source_gate': self.start, 'trace': trace, 'stage': stage}


def verified_cuts(replay, tape, signed, cuts):
    base = replay.base
    intact = replay.replay(tape)
    if not intact['passes']:
        return {'passes': False, 'stage': 'literal', 'failed_role': 'intact', 'literal': {'intact': intact}}
    rows = {'intact': intact}
    for label, (low, birth) in cuts.items():
        actual = native.run(base, tape, cut=(low, birth))
        rows[label] = actual
        if not actual['passes']:
            return {'passes': False, 'stage': 'literal', 'failed_role': label, 'literal': rows}
        omitted = base[low] if low is not None else law(tape[birth - 1])
        states = tuple(int(row['cuts'][label]['crossed'], 16) for row in signed)
        assert all(realizes(actual['stage'], val) and not realizes((omitted,), val) for val in states)
        # If a listed signed witness uses the same missing bit at the cut, its
        # complement covers the other now-unwritten word at every prefix.
        complement = ((2 << max(v for row in actual['stage'] for v in row)) - 1) ^ states[0]
        assert realizes(actual['stage'], complement)
        assert {signed_word(val, omitted) for val in (states[0], complement)} == {'000', '111'}
        rows[label] |= {'whole_stage_proof': 'all intact ternary words and both equal words lifted backwards from the terminal cut',
                        'omitted_row': omitted, 'new_equal_states': (hex(states[0]), hex(complement))}
    return {'passes': True, 'literal': rows}
