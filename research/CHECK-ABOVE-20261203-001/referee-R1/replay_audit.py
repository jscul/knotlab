"""Recount the active height-2 outputs and replay finished runs from their seeds.

Allowed states for the check are read using one base-four digit per block
to record its minority member or constancy. Binding uses a separate SAT
truth-table encoding. The registered gate reduces to asking for an all-zero
state on every absent triple with one distinction from each group. Every
nonconstant word on such a triple extends by assigning each group uniformly.
Every word on a triple using fewer groups extends by taking two other groups
opposite, or by taking the missing group opposite the group met only once.
The same extensions cover pairs and single distinctions.
"""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import sys
from time import perf_counter

import numpy as np
from pysat.solvers import Minicard


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
RESEARCH = HERE.parent.parent
P6 = tuple((i, 3 + i, 6 + i) for i in range(3)) + tuple(
    (i, 3 + i, 6 + (i + 1) % 3) for i in range(3)
)
FOUNDER = (0, 9, 18)
POOL = tuple(product(range(9), range(9, 18), range(18, 27)))
POOL_INDEX = {t: i for i, t in enumerate(POOL)}
SHUFFLES = tuple(product(permutations(range(3)), repeat=3))
DONE = {'finished', 'bound'}


def blocks(knot):
    return tuple(p // 3 for p in knot)


def mask(indices):
    return sum(1 << index for index in indices)


UPPER = tuple(
    word for word in range(512)
    if all((word & mask(knot)) not in (0, mask(knot)) for knot in P6)
)
UPPER_REPS = tuple(word for word in UPPER if word & 1 == 0)
CROSSING = frozenset(t for t in POOL if blocks(t) in P6)
HELD_POOL = tuple(t for t in POOL if blocks(t)[0] + 3 != blocks(t)[1] or t in CROSSING)
PATTERNS = {
    t: tuple(min(word, word ^ 7) for word in (
        sum((s >> j & 1) << i for i, j in enumerate(blocks(t))) for s in UPPER_REPS
    )) for t in POOL
}


def data(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def knots(row, field='knots list'):
    return tuple(tuple(t) for t in row[field])


def clauses(stages):
    for knot in stages:
        yield [p + 1 for p in knot]
        yield [-p - 1 for p in knot]


def pool_masks(group):
    single = [mask(i for i, t in enumerate(POOL) if t[group] == value + 9 * group)
              for value in range(9)]
    return tuple(mask_union(single[i] for i in range(9) if subset >> i & 1)
                 for subset in range(512))


def mask_union(masks):
    result = 0
    for value in masks:
        result |= value
    return result


POOL_MASKS = tuple(pool_masks(group) for group in range(3))
POOL_MASK = (1 << len(POOL)) - 1


@lru_cache(maxsize=8192)
def faithful(stage):
    unseen = POOL_MASK ^ mask(POOL_INDEX[t] for t in stage)
    with Minicard(bootstrap_with=clauses(stage)) as solver:
        while unseen:
            t = POOL[(unseen & -unseen).bit_length() - 1]
            if not solver.solve(assumptions=[-p - 1 for p in t]):
                return False
            ones = mask(p - 1 for p in solver.get_model() if p > 0)
            zeros = ((1 << 27) - 1) ^ ones
            seen = (POOL_MASKS[0][zeros & 511] & POOL_MASKS[1][zeros >> 9 & 511]
                    & POOL_MASKS[2][zeros >> 18 & 511])
            assert seen & unseen
            unseen &= ~seen
    return True


def truth_table_majority(inputs, output):
    return [[-x if value else x for x, value in zip((*inputs, output), values)]
            for values in product((0, 1), repeat=4) if (sum(values[:3]) >= 2) != values[3]]


class Reading:
    """Read restrictions of one stage, also allowing deletion of a named knot."""

    def __init__(self, stage):
        self.stage = stage
        self.selectors = list(range(40, 40 + len(stage)))
        definitions = [c for j in range(9) for c in
                       truth_table_majority(range(3 * j + 1, 3 * j + 4), 28 + j)]
        definitions.extend(c for j in range(3) for c in
                           truth_table_majority(range(28 + 3 * j, 31 + 3 * j), 37 + j))
        present = ([-selector, *c] for selector, t in zip(self.selectors, stage)
                   for c in clauses([t]))
        self.solver = Minicard(bootstrap_with=definitions + list(present))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def binds(self, act, top=False):
        if top:
            return not self.solver.solve(assumptions=act + [-37, -38, -39])
        return tuple(t for t in P6 if not self.solver.solve(
            assumptions=act + [-28 - j for j in t]))

    def complete(self, act):
        return all(not self.solver.solve(assumptions=act + [-28 - j for j in t]) for t in P6)

    def missing(self, act):
        lost = set()
        for word in UPPER_REPS:
            assumptions = [28 + j if word >> j & 1 else -28 - j for j in range(9)]
            if not self.solver.solve(assumptions=act + assumptions):
                lost.update((word, word ^ 511))
        return lost

    def removable(self, act, knot):
        return self.solver.solve(assumptions=act + [-p - 1 for p in knot])


class LiftCodes:
    """Exact membership using base-four codes, with one bit per lower state."""

    def __init__(self, bound):
        profiles = np.arange(4 ** 9, dtype=np.uint32)
        if bound != 9:
            mixed = np.zeros(len(profiles), np.uint8)
            for j in range(9):
                mixed += (profiles >> (2 * j) & 3) != 0
            profiles = profiles[mixed <= bound]
        self.all = (1 << len(profiles)) - 1
        self.flip = [int.from_bytes(np.packbits(
            (profiles >> (2 * (p // 3)) & 3) == p % 3 + 1, bitorder='little').tobytes(), 'little')
            for p in range(27)]
        self.allowed = {}
        self.combined = {}
        self.stride = (len(profiles) + 8) // 8
        self.low = int.from_bytes((b'\x01' + b'\x00' * (self.stride - 1)) * 63, 'little')
        self.high = self.low << (8 * self.stride - 1)

    def knot_masks(self, knot):
        if knot not in self.allowed:
            flips = [self.flip[p] for p in knot]
            allowed = []
            for word in range(4):
                a, b, c = (self.all ^ f if word >> j & 1 else f for j, f in enumerate(flips))
                allowed.append((a ^ b) | (b ^ c))
            self.allowed[knot] = tuple(allowed)
        return self.allowed[knot]

    def combined_mask(self, knot):
        if knot not in self.combined:
            regions = tuple(n.to_bytes(self.stride, 'little') for n in self.knot_masks(knot))
            self.combined[knot] = int.from_bytes(b''.join(regions[w] for w in PATTERNS[knot]), 'little')
        return self.combined[knot]

    def combine(self, current, batch):
        for knot in batch:
            current &= self.combined_mask(knot)
        return current

    def complete_combined(self, current):
        # The high bit is a guard in each separate block of bits.
        return ((current | self.high) - self.low) & self.high == self.high

    def apply_split(self, current, knot):
        keep = self.knot_masks(knot)
        return tuple(x & keep[w] for x, w in zip(current, PATTERNS[knot]))


@lru_cache(maxsize=6)
def lifts(bound):
    return LiftCodes(bound)


class Above:
    def __init__(self, bound, founder):
        self.bound = bound
        self.codes = None if bound in (None, 0) else lifts(bound)
        if bound is None:
            self.current = None
        elif bound == 0:
            self.current = founder in CROSSING
        elif bound == 9:
            self.current = self.codes.apply_split((self.codes.all,) * 63, founder)
            self.guaranteed = self.witness_mask(self.current)
        else:
            self.current = self.codes.combined_mask(founder)

    @staticmethod
    def witness_mask(current):
        guarantee = POOL_MASK
        for lifts_left, word in zip(current, UPPER_REPS):
            if not lifts_left:
                return 0
            profile = (lifts_left & -lifts_left).bit_length() - 1
            ones = 0
            for block in range(9):
                member = profile >> (2 * block) & 3
                bits = 7 if word >> block & 1 else 0
                if member:
                    bits ^= 1 << (member - 1)
                ones |= bits << (3 * block)
            a, b, c = [ones >> (9 * j) & 511 for j in range(3)]
            all_one = POOL_MASKS[0][a] & POOL_MASKS[1][b] & POOL_MASKS[2][c]
            all_zero = POOL_MASKS[0][511 ^ a] & POOL_MASKS[1][511 ^ b] & POOL_MASKS[2][511 ^ c]
            guarantee &= ~(all_one | all_zero)
        return guarantee

    def admits(self, batch, *, commit=False):
        if self.bound is None:
            return True
        if self.bound == 0:
            return self.current and all(t in CROSSING for t in batch)
        if self.bound == 9:
            if not commit and all(self.guaranteed >> POOL_INDEX[t] & 1 for t in batch):
                return True
            result = []
            rules = [self.codes.knot_masks(t) for t in batch]
            for i, live in enumerate(self.current):
                for t, keep in zip(batch, rules):
                    live &= keep[PATTERNS[t][i]]
                if not live:
                    return False
                result.append(live)
            if commit:
                self.current = tuple(result)
                self.guaranteed = self.witness_mask(result)
            return True
        result = self.codes.combine(self.current, batch)
        if not self.codes.complete_combined(result):
            return False
        if commit:
            self.current = result
        return True


def eligible(pool, rule, prefix):
    held = set(prefix)
    if rule == 'any':
        return [t for t in pool if t not in held]
    if rule == 'one':
        present = {x for t in held for x in t}
        return [t for t in pool if t not in held and any(x in present for x in t)]
    pairs = {pair for t in held for pair in combinations(t, 2)}
    return [t for t in pool if t not in held and any(pair in pairs for pair in combinations(t, 2))]


class Options:
    def __init__(self, possibilities, q):
        self.q = q
        self.on = [t for t in possibilities if t in CROSSING] if q != 'u' else possibilities
        self.off = [t for t in possibilities if t not in CROSSING] if q != 'u' else []

    def draw(self, rng):
        choices = self.off if self.off and (not self.on or rng.random() < float(self.q)) else self.on
        if choices:
            return choices, rng.randrange(len(choices))
        return [], None


def covers(stage):
    result = []
    for u in P6:
        spots = [tuple(p % 3 for p in t) for t in stage if blocks(t) == u]
        result.append(str(min(tuple(sorted(tuple(p[g][t[g]] for g in range(3)) for t in spots))
                              for p in SHUFFLES)))
    return result


def components(stage):
    pair_knots = defaultdict(set)
    for t in stage:
        for pair in combinations(t, 2):
            pair_knots[pair].add(t)
    remaining = set(stage)
    sizes = []
    while remaining:
        todo = [remaining.pop()]
        size = 0
        while todo:
            t = todo.pop()
            size += 1
            for pair in combinations(t, 2):
                new = pair_knots[pair] & remaining
                todo.extend(new)
                remaining -= new
        sizes.append(size)
    return sorted(sizes, reverse=True)


def profile(stage, registered=None):
    with Reading(stage) as reading:
        act = reading.selectors
        top = reading.binds(act, top=True)
        crossing = reading.binds(act)
        top_needed = 0
        layer_needed = 0
        gate_spare = []
        for i, t in enumerate(stage):
            left = act[:i] + act[i + 1:]
            if top and not reading.binds(left, top=True):
                top_needed += 1
            if len(reading.binds(left)) < len(crossing):
                layer_needed += 1
            elif not reading.removable(left, t):
                gate_spare.append(t)
        report = {
            'knots': len(stage), 'strict': top and top_needed == len(stage) and len(crossing) == 6,
            'top bound': top, 'knots needed at the top': top_needed if top else None,
            'knots needed for the layer': layer_needed, 'crossings bound': len(crossing),
            'states of P6 not realised': len(reading.missing(act)),
            'gate': faithful(tuple(sorted(stage))),
            'off the crossings': sum(t not in CROSSING for t in stage),
            'joining knots': sum(blocks(t)[0] + 3 != blocks(t)[1] for t in stage),
            'shared-pair components': components(stage), 'cover classes': covers(stage),
            'knots on each crossing': [sum(blocks(t) == u for t in stage) for u in P6],
        }
    if registered is not None:
        names = {x: i for i, x in enumerate(sorted({p for t in stage for p in t}))}
        assert registered(len(names), [tuple(names[p] for p in t) for t in stage]) == report['gate']
    return report, gate_spare


def thin(stage, rng, order, use_gate):
    # With a faithful parent, deleting t can fail the gate only by keeping
    # t implied. Every already absent triple keeps its witness on deletion.
    indices = list(range(len(stage)))
    with Reading(stage) as reading:
        while True:
            order_positions = list(range(len(indices)))
            if order == 'r':
                rng.shuffle(order_positions)
            else:
                order_positions.reverse()
            for p in order_positions:
                selected = indices[:p] + indices[p + 1:]
                assumed = [reading.selectors[i] for i in selected]
                if reading.complete(assumed) and (
                    not use_gate or reading.removable(assumed, stage[indices[p]])
                ):
                    indices = selected
                    break
            else:
                return tuple(stage[i] for i in indices)


def ensure(expected, actual, label):
    if expected != actual:
        raise ValueError(f'{label}: recorded {expected!r}, replayed {actual!r}')


def replay_row(params, row, rng, evidence, stage_examples):
    rule, pool_name, gate, cadence, q, founder_rule, order, _, _, *caps = params
    cadence = int(cadence)
    cap = int(caps[0]) if caps else 400
    pool = POOL if pool_name == 'all' else HELD_POOL
    expected = knots(row)
    selected = row['stop'] in DONE
    if founder_rule == 'f':
        founder = FOUNDER
    else:
        founders = pool if founder_rule == 'r' else [t for t in pool if t in CROSSING]
        founder = rng.choice(founders)
    ensure(tuple(row['founder']), founder, 'founder')
    assert expected[0] == founder
    kind = None if gate == 'gateonly' else int(gate[1:]) if gate.startswith('k') else 9
    above = Above(kind, founder)
    refused = Counter()
    rereads = 0
    first_loss = top_first = stop = None
    i = 1
    with Reading(expected) as reading:
        while True:
            active = reading.selectors[:i]
            if reading.complete(active):
                stop = 'bound' if gate == 'gateonly' else 'finished'
                break
            if i >= cap:
                stop = 'cap'
                break
            if top_first is None and reading.binds(active, top=True):
                top_first = i
            prefix = expected[:i]
            base_options = Options(eligible(pool, rule, prefix), q)
            for _ in range(200 if cadence == 2 else len(base_options.on) + len(base_options.off) + 1):
                options, j = base_options.draw(rng)
                if j is None:
                    stop = 'stuck' if cadence == 1 else 'no candidate'
                    break
                batch = (options[j],)
                if cadence == 2:
                    extra_choices, k = Options(eligible(pool, rule, prefix + batch), q).draw(rng)
                    if k is None:
                        stop = 'no candidate'
                        break
                    batch += (extra_choices[k],)
                retained = batch == expected[i:i + cadence]
                from_above = above.admits(batch, commit=retained)
                evidence['proposals classified for seed replay'] += 1
                if from_above:
                    ensure(retained, faithful(tuple(sorted(prefix + batch))), 'proposal gate')
                    evidence['proposals with gate independently read'] += 1
                elif selected and kind in (1, 2, 3) and kind not in stage_examples:
                    # Preserve an actual lost birth which the gate would have kept.
                    if Above(kind, founder).admits(batch) and faithful(tuple(sorted(prefix + batch))):
                        stage_examples[kind] = {'prefix': list(prefix), 'candidate': batch}
                if selected:
                    evidence['proposals in finished runs'] += 1
                    evidence['proposals in finished runs with gate independently read'] += from_above
                if retained:
                    assert from_above
                    rereads += 1
                    i += cadence
                    if selected:
                        evidence['retained batches in finished runs'] += 1
                    break
                if from_above:
                    refused['gate'] += 1
                    rereads += rng.random() < 0.05
                else:
                    refused['above'] += 1
                    if first_loss is None:
                        first_loss = i
                if cadence == 1:
                    options.pop(j)
            else:
                stop = 'stuck'
            if stop is not None:
                break
        if selected and cadence == 2:
            evidence['already binding after the first of the last two births'] += reading.complete(
                reading.selectors[:-1]
            )
    ensure(len(expected), i, 'length at first stop')
    ensure(row['stop'], stop, 'stop')
    ensure(row['refused'], dict(refused), 'refusals')
    ensure(row['gate checks'].get('gate verdicts read again', 0), rereads, 'gate rereads')
    ensure(0, row['gate checks'].get('disagreements', 0), 'registered gate disagreements')
    ensure(row['first refusal from above at size'], first_loss, 'first refusal from above at size')
    ensure(row['top first bound at size'], top_first, 'top first bound at size')
    if selected:
        evidence['finished seed replays'] += 1
        return thin(expected, rng, order, gate != 'none')
    evidence['earlier rows used to recover the shared seed stream'] += 1
    return None


def checked_bounded(prefix=3):
    zero = lifts(0)
    def passes(t):
        return zero.complete_combined(zero.combined_mask(t))

    ensure(set(CROSSING), {t for t in POOL if passes(t)}, 'k = 0 allowable knots')
    ensure(set(CROSSING) - {FOUNDER}, {t for t in POOL if t != FOUNDER and passes(t)
           and zero.complete_combined(zero.combine(zero.combined_mask(FOUNDER), [t]))},
           'k = 0 births beside the founder')
    code = lifts(9)
    checked = Counter()
    sources = {}
    for source in sorted((RESEARCH / 'HELD-TIE-20261203-001' / 'out').glob('grow_cover+join*.json'))[:3]:
        sources[str(source.relative_to(RESEARCH))] = digest(source)
        for row_index, row in enumerate(data(source)['rows'][:prefix]):
            stage = knots(row)
            current = (code.all,) * 63
            with Reading(stage) as reading:
                checked['runs'] += 1
                for i, t in enumerate(stage, start=1):
                    current = code.apply_split(current, t)
                    missing = {w for s, live in zip(UPPER_REPS, current) if not live for w in (s, s ^ 511)}
                    ensure(reading.missing(reading.selectors[:i]), missing, f'{source.name} {row_index} {i}')
                    checked['founders' if i == 1 else 'births read and exact lost sets agree'] += 1
                    if missing:
                        checked['identical first lost sets'] += 1
                        break
    four = ((0, 12, 18), (0, 13, 19), (1, 12, 19), (1, 13, 18))
    with Reading(four) as reading:
        assert len(reading.missing(reading.selectors)) == 24
        assert all(not reading.missing(list(act)) for act in combinations(reading.selectors, 3))
        assert not reading.complete(reading.selectors)
    assert not faithful(tuple(sorted(four))) and faithful(tuple(sorted(four[:3])))
    known_copy = tuple(
        tuple(3 * parent + child % 3 for parent, child in zip(top, bottom))
        for top, bottom in product(P6, repeat=2)
    )
    # Each bottom knot names the member within the corresponding group.
    known_profile, _ = profile(known_copy)
    assert known_profile['strict'] and known_profile['gate'] and known_profile['states of P6 not realised'] == 0
    checked['four-knot loss control'] = 24
    checked['36-knot strict positive control'] = len(known_copy)
    if prefix == 3:
        ensure({'k0 admits exactly the knots on a crossing': True, 'k0 admitted': len(CROSSING) - 1,
                'k9 against SAT: runs': checked['runs'],
                'births read': checked['births read and exact lost sets agree'],
                'verdicts agree': checked['births read and exact lost sets agree'],
                'first losses with the same lost states': checked['identical first lost sets']},
               data(OUT / 'checkbounded.json'), 'producer bounded recount')
    return {'k = 0 admissible pool with no founder': len(CROSSING),
            'k = 0 admitted beside founder': len(CROSSING) - 1,
            'k = 0 refused beside founder': len(POOL) - len(CROSSING),
            'k = 9': dict(checked), 'held-pair source digests': sources}


def recount(rows):
    def span(values):
        values = list(values)
        return f'{min(values)}–{max(values)}' if values else '—'

    successes = [r for r in rows if r['stop'] in DONE]
    thinned = [r['thinned'] for r in successes]
    return {
        'runs': len(rows), 'finished': len(successes), 'stuck': sum(r['stop'] == 'stuck' for r in rows),
        'grown': span(len(knots(r)) for r in successes), 'thinned': span(len(knots(r, 'thinned list')) for r in successes),
        'strict': sum(t['strict'] for t in thinned), 'needed': span(t['knots needed at the top'] for t in thinned),
        'off': span(t['off the crossings'] for t in thinned),
        'stages': len({tuple(sorted(knots(r, 'thinned list'))) for r in successes}),
        'covers': len({tuple(sorted(t['cover classes'])) for t in thinned}),
        'stuck size': span(len(knots(r)) for r in rows if r['stop'] not in DONE),
        'lost': span(t['states of P6 not realised'] for t in thinned),
    }


def replay_rethinnings(source, growth, prefix=None):
    strict_counts = defaultdict(Counter)
    for row in data(source)[:prefix]:
        stage = knots(growth[row['file']][row['run']])
        ensure(row['grown knots'], len(stage), 'remeasured grown length')
        strict = 0
        for record in row['thinnings']:
            result = thin(stage, random.Random(record['seed']), record['order'], True)
            ensure(knots(record, 'list'), result, 'seeded thinning order')
            observed, _ = profile(result)
            for key, actual in (('knots', 'knots'), ('strict', 'strict'), ('needed at the top', 'knots needed at the top'),
                                ('needed for the layer', 'knots needed for the layer'),
                                ('off the crossings', 'off the crossings'), ('states lost', 'states of P6 not realised'),
                                ('cover classes', 'cover classes')):
                ensure(record[key], observed[actual], f'remeasured thinning {key}')
            strict += observed['strict']
        ensure(row['strict in'], strict, 'remeasured strict counts')
        check = ('q = 0 finishes' if source.stem == 'rethin_crossing_first' and '_q0_' in row['file']
                 else 'other unbounded finishes' if source.stem == 'rethin_crossing_first'
                 else 'bounded finishes')
        strict_counts[check][strict] += 1
    return strict_counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', action='append', help='growth output basename, for a timed smoke replay')
    parser.add_argument('--prefix', type=int, help='limit rows per selected file')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--bounded-only', action='store_true')
    parser.add_argument('--rethin-only', action='store_true')
    args = parser.parse_args()
    started = perf_counter()
    paths = []
    growth = {}
    groups = defaultdict(list)
    for f in sorted(OUT.glob('grow_*.json')):
        if f.stem.rsplit('_', 1)[-1].isdigit():
            record = data(f)
            ensure(int(record['argv'][7]), len(record['rows']), f.name)
            ensure(list(range(len(record['rows']))), [r['run'] for r in record['rows']], f.name)
            paths.append(f)
            growth[f.name] = record['rows']
            groups[' '.join(record['argv'][:7])].extend(record['rows'])
    if args.bounded_only or args.rethin_only:
        if args.bounded_only:
            print(json.dumps(checked_bounded(args.prefix or 3), indent=2), flush=True)
        if args.rethin_only:
            for source in sorted(OUT.glob('rethin_*.json')):
                print(source.name, json.dumps(replay_rethinnings(source, growth, args.prefix)), flush=True)
        return
    grouped = {k: recount(rows) for k, rows in groups.items()}
    ensure(data(OUT / 'summary.json'), grouped, 'arm totals, counts, and ranges')
    assert len(UPPER) == 126 and len(POOL) == 729 and len(HELD_POOL) == 648
    result = {'P6 knots': P6, 'P6 states': len(UPPER), 'P6 allowed states as integer words': UPPER,
              'arm totals': grouped, 'sources': {p.name: digest(p) for p in paths}, 'individual files': {}}
    sys.path.insert(0, str(RESEARCH / 'TAKE-UP-20261202-001'))
    from takeup import registered

    totals = Counter()
    stage_examples = {}
    exceptional = []
    gate_only = []
    measured = []
    for path in paths:
        if args.file and path.name not in args.file:
            continue
        rows = growth[path.name][:args.prefix]
        completed = [r['run'] for r in rows if r['stop'] in DONE]
        if not completed and not args.file:
            continue
        params = data(path)['argv']
        rng = random.Random(int(params[8]))
        evidence = Counter()
        for row in rows[:completed[-1] + 1] if completed else rows:
            try:
                thinned = replay_row(params, row, rng, evidence, stage_examples)
                if thinned is None:
                    continue
                ensure(knots(row, 'thinned list'), thinned, 'actual seeded thinning order')
                for label, sequence in (('grown', knots(row)), ('thinned', thinned)):
                    observed, gate_spare = profile(sequence, registered)
                    ensure(row[label], observed, label)
                    evidence['endpoints independently read and registered gate compared'] += 1
                    if params[2].startswith('k'):
                        below = Above(int(params[2][1:]), sequence[0])
                        assert below.admits(sequence[1:])
                        evidence['bounded endpoints preserving all P6 states'] += 1
                    if label == 'thinned':
                        where = {'file': path.name, 'run': row['run']}
                        measured.append({'file': path.name, 'run': row['run'], 'grown knots': len(knots(row)),
                                         'thinned knots': len(thinned), 'strict': observed['strict'],
                                         'gate': observed['gate'], 'P6 states missing': observed['states of P6 not realised']})
                        if row['stop'] == 'bound':
                            gate_only.append(dict(where, missing_in_grown=row['grown']['states of P6 not realised'],
                                                  missing_in_thinned=observed['states of P6 not realised']))
                        if gate_spare:
                            exceptional.append(dict(where, implied_after_deletion=gate_spare))
            except (ValueError, AssertionError) as error:
                raise RuntimeError(f'{path.name}, run {row["run"]}: {error}') from error
        result['individual files'][path.name] = dict(evidence)
        totals.update(evidence)
        print(path.name, dict(evidence), round(perf_counter() - started, 1), flush=True)
    result['coverage'] = dict(totals)
    result['finished endpoints'] = measured
    result['stage-dependent refusals that pass the gate'] = stage_examples
    result['gate-only losses'] = gate_only
    result['thinned knots implied on removal'] = exceptional
    random_founders = growth['grow_any_all_k0_c1_qu_r_r_422.json']
    result['random all-pool founders at k = 0'] = {
        'on the crossing list': [r['run'] for r in random_founders if tuple(r['founder']) in CROSSING],
        'off the crossing list and stopped at the founder': [
            r['run'] for r in random_founders if tuple(r['founder']) not in CROSSING
            and len(knots(r)) == 1 and r['stop'] == 'stuck'
        ],
        'finished': [r['run'] for r in random_founders if r['stop'] in DONE],
    }
    if not args.file:
        ensure(sum(group['finished'] for group in grouped.values()), totals['finished seed replays'], 'all finishers')
        result['bounded checks'] = checked_bounded()
        result['thinning order counts by number of strict outcomes in six'] = {
            key: count for source in sorted(OUT.glob('rethin_*.json'))
            for key, count in replay_rethinnings(source, growth).items()
        }
        result['sources'].update({f.name: digest(f) for f in sorted(OUT.glob('rethin_*.json'))})
        result['sources'].update({name: digest(OUT / name) for name in ('summary.json', 'checkbounded.json')})
    if args.output:
        with args.output.open('x') as handle:
            json.dump(result, handle, indent=2)
            handle.write('\n')
    print('Coverage:', dict(totals), 'Seconds:', round(perf_counter() - started, 1), flush=True)


if __name__ == '__main__':
    main()
