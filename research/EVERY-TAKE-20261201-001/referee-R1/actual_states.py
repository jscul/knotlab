"""Recompute two majority readings from archived raw stage laws."""

import argparse
import gzip
import hashlib
import json
import random
import resource
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, islice, product
from pathlib import Path
from time import perf_counter

from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
RAW_PATH = HERE.parent / 'out' / 'run'
UNEQUAL = frozenset(range(1, 7))
SEED = 2026120107


def mask(names):
    value = 0
    for name in names:
        value |= 1 << name
    return value


def indices(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def majority(left, middle, right):
    return (left & middle) | (left & right) | (middle & right)


def top_word(state, groups):
    return sum(
        (sum((state & mask(block)).bit_count() >= 2 for block in group) >= 2) << j
        for j, group in enumerate(groups)
    )


def majority_clauses(out, votes):
    for a, b in combinations(votes, 2):
        yield [-a, -b, out]
        yield [a, b, -out]


def top_partitions(items):
    if not items:
        yield ()
        return
    first, *remaining = items
    for two in combinations(remaining, 2):
        for tail in top_partitions(tuple(v for v in remaining if v not in two)):
            yield ((first, *two), *tail)


PARTITIONS = tuple(top_partitions(tuple(range(9))))


def grouped_lower_word(word, parts):
    return sum((sum((word >> i) & 1 for i in part) >= 2) << j for j, part in enumerate(parts))


@lru_cache(maxsize=1)
def partition_coverage():
    rows = []
    for word in range(512):
        covers = 0
        for k, parts in enumerate(PARTITIONS):
            if grouped_lower_word(word, parts) in (0, 7):
                covers |= 1 << k
        rows.append(covers)
    return tuple(rows)


@lru_cache(maxsize=1)
def packed_partition_coverage():
    import numpy as np

    word = (1 << 64) - 1
    return np.array([[covers >> shift & word for shift in range(0, 320, 64)] for covers in partition_coverage()], dtype=np.uint64)


def archive():
    stages, files = {}, {}
    for file in sorted(RAW_PATH.glob('*.jsonl.gz')):
        counts = Counter(rows=0, stored_stages=0, missing_trailer=0, partial_line=0)
        try:
            with gzip.open(file, 'rt') as stream:
                for line in stream:
                    if not line.endswith('\n'):
                        counts['partial_line'] += 1
                        continue
                    history = json.loads(line)
                    counts['rows'] += 1
                    for row in history.get('rounds', ()):
                        if 'stage' not in row:
                            continue
                        key = (history['mode'], history['start'], history['history'], row['round'])
                        laws = tuple(tuple(law) for law in row['stage'])
                        digest = hashlib.sha1(json.dumps(sorted(laws)).encode()).hexdigest()[:16]
                        names = {v for law in laws for v in law}
                        assert key not in stages and digest == row['stage hash']
                        assert len(laws) == row['knots'] and names == set(range(row['distinctions']))
                        stages[key] = laws, row
                        counts['stored_stages'] += 1
        except EOFError:
            counts['missing_trailer'] += 1
        files[file.name] = counts
    return dict(sorted(stages.items())), files


class RawStates:
    def __init__(self, laws):
        self.laws = laws
        self.raw_names = tuple(sorted({v for law in laws for v in law}))
        assert self.raw_names == tuple(range(len(self.raw_names)))
        assert all(len(set(law)) == len(law) >= 2 for law in laws)
        self.n = len(self.raw_names)
        self.full = (1 << self.n) - 1
        self.law_masks = [mask(law) for law in laws]
        self.holders = [[held for held in self.law_masks if held & (1 << v)] for v in self.raw_names]
        self.conflicts = {tuple(sorted(pair)) for law in laws for pair in combinations(law, 2)}
        self.incompatible = [0] * self.n
        for a, b in self.conflicts:
            self.incompatible[a] |= 1 << b
            self.incompatible[b] |= 1 << a
        self.solver = Solver()
        self.select = list(range(self.n + 1, self.n + 1 + len(laws)))
        self.last = self.n + len(laws)
        self.votes = {}
        for law, selection in zip(laws, self.select):
            self.solver.add_clause([-selection, *(v + 1 for v in law)])
            self.solver.add_clause([-selection, *(-v - 1 for v in law)])

    def valid(self, state, drop=None):
        return not (state & ~self.full) and all(
            i == drop or 0 < (state & law) < law for i, law in enumerate(self.law_masks)
        )

    def structural(self, group):
        return all(
            len(block) == 3 and all(tuple(sorted(pair)) not in self.conflicts for pair in combinations(block, 2))
            for part in group for block in part
        ) and len({v for part in group for block in part for v in block}) == 27

    def vote(self, entries):
        entries = tuple(sorted(entries))
        if entries not in self.votes:
            self.last += 1
            self.votes[entries] = self.last
            self.solver.append_formula(majority_clauses(self.last, entries))
        return self.votes[entries]

    def lower(self, block):
        return self.vote(tuple(v + 1 for v in block))

    def upper(self, group):
        return self.vote(tuple(self.lower(block) for block in group))

    def witness(self, pins=(), *, drop=None):
        enabled = self.select if drop is None else [s if i != drop else -s for i, s in enumerate(self.select)]
        if not self.solver.solve(assumptions=[*enabled, *pins]):
            return None
        state = mask(v - 1 for v in self.solver.get_model() if 0 < v <= self.n)
        assert self.valid(state, drop)
        return state

    def find_word(self, groups, word, *, drop=None):
        pins = [self.upper(group) * (1 if word & (1 << j) else -1) for j, group in enumerate(groups)]
        state = self.witness(pins, drop=drop)
        if state is not None:
            assert top_word(state, groups) == word
        return state

    def certificate(self, groups, *, importance=False):
        assert self.structural(groups)
        words = {}
        for word in range(4):
            state = self.find_word(groups, word)
            if state is None:
                continue
            words[word] = hex(state)
            other = state ^ self.full
            assert self.valid(other) and top_word(other, groups) == word ^ 7
            words[word ^ 7] = hex(other)
        result = dict(groups=groups, witnesses=words, strict=set(words) == UNEQUAL)
        if result['strict'] and importance:
            result['single_law_deletions_restoring_equal'] = [
                i for i in range(len(self.laws)) if self.find_word(groups, 0, drop=i) is not None
            ]
            readings = [self.lower(b) for g in groups for b in g] + [self.upper(g) for g in groups]
            local = []
            for i, law in enumerate(self.laws):
                for j, reading in enumerate(readings):
                    ambiguous = False
                    for w in range(1, (1 << len(law)) - 1):
                        pins = [(v + 1) * (1 if (w >> k) & 1 else -1) for k, v in enumerate(law)]
                        if self.witness([*pins, reading]) is not None and self.witness([*pins, -reading]) is not None:
                            ambiguous = True
                            break
                    if not ambiguous:
                        local.append([i, j])
            result['single_law_determinations_lower_then_upper'] = local
        return result

    def sparse(self, state, order):
        for v in order:
            if state & (1 << v):
                candidate = state ^ (1 << v)
                if all(candidate & law for law in self.holders[v]):
                    state = candidate
        assert self.valid(state)
        return state

    def bank(self, rng, trials):
        states = {}

        def keep(state):
            if state is not None:
                states.setdefault(min(state, state ^ self.full), None)

        for i in range(trials):
            phases = [(v + 1) * (1 if rng.getrandbits(1) else -1) for v in self.raw_names]
            self.solver.set_phases(phases)
            pins = rng.sample(phases, min(len(phases), i % 9))
            state = self.witness(pins)
            if state is None:
                continue
            keep(state)
            if (i % 3) == 0:
                order = rng.sample(self.raw_names, self.n)
                keep(self.sparse(state, order))
                keep(self.sparse(state ^ self.full, order))
        return list(states)

    def close(self):
        self.solver.delete()


class GroupingSearch:
    def __init__(self, raw, placements=None):
        self.raw = raw
        self.pool = IDPool()
        self.solver = Solver()
        self.placements = placements
        self.fixed = {0, 3, 4, 6, 7} if placements is not None else set()
        self.choose = [dict(zip(raw.raw_names, (self.pool.id((i, v)) for v in raw.raw_names))) for i in range(9)]
        for choices in self.choose:
            self.solver.append_formula(CardEnc.equals(list(choices.values()), bound=3, vpool=self.pool))
            self.solver.append_formula([-choices[a], -choices[b]] for a, b in sorted(raw.conflicts))
        for v in raw.raw_names:
            self.solver.append_formula([-a[v], -b[v]] for a, b in combinations(self.choose, 2))

        if placements is None:
            self.add_order([(a, a + 1) for a in (0, 1, 3, 4, 6, 7)] + [(0, 3), (3, 6)])
        else:
            self.add_order([(1, 2)])
            self.selectors = [self.pool.id() for _ in placements]
            self.solver.append_formula(CardEnc.equals(self.selectors, bound=1, vpool=self.pool))
            for selection, placement in zip(self.selectors, placements):
                for i, block in zip(sorted(self.fixed), placement):
                    self.solver.append_formula([-selection, self.choose[i][v]] for v in block)

    def add_order(self, ordered):
        prefixes = {}
        for pos in {i for pair in ordered for i in pair}:
            choices = list(self.choose[pos].values())
            current = [choices[0]]
            for choice in choices[1:-1]:
                seen = self.pool.id()
                self.solver.append_formula(([-current[-1], seen], [-choice, seen], [current[-1], choice, -seen]))
                current.append(seen)
            prefixes[pos] = current
        for left, right in ordered:
            self.solver.append_formula([-b, a] for a, b in zip(prefixes[left], prefixes[right]))

    def require_mixed(self, state):
        raw = self.raw
        assert raw.valid(state)
        lower = [self.pool.id() for _ in range(9)]
        upper = [self.pool.id() for _ in range(3)]
        zero = list(indices(state ^ raw.full))
        one = list(indices(state))
        for choices, vote in zip(self.choose, lower):
            for names, expected in ((one, vote), (zero, -vote)):
                possible = [choices[v] for v in names]
                if len(possible) < 2:
                    self.solver.add_clause([-expected])
                else:
                    # With three selected names, a claimed majority needs two agreeing names.
                    self.solver.append_formula(
                        [-expected, *possible[:i], *possible[i + 1:]] for i in range(len(possible))
                    )
        for j, vote in enumerate(upper):
            self.solver.append_formula(majority_clauses(vote, lower[3 * j:3 * j + 3]))
        self.solver.add_clause(upper)
        self.solver.add_clause([-v for v in upper])

    def candidate(self, budget):
        if budget is None:
            status = self.solver.solve()
        else:
            self.solver.conf_budget(budget)
            status = self.solver.solve_limited()
        if status is not True:
            return status, None
        model = set(self.solver.get_model())
        blocks = [tuple(v for v, x in choices.items() if x in model) for choices in self.choose]
        groups = tuple(tuple(blocks[i:i + 3]) for i in (0, 3, 6))
        assert self.raw.structural(groups)
        if self.placements is not None:
            selections = [i for i, selector in enumerate(self.selectors) if selector in model]
            assert len(selections) == 1
            assert tuple(blocks[i] for i in sorted(self.fixed)) == self.placements[selections[0]]
        return True, groups

    def close(self):
        self.solver.delete()


def global_check(raw, bank, proposals, conflicts, placements=None):
    candidate = GroupingSearch(raw, placements)
    witnesses = list(bank)
    counts = Counter(proposals=0, raw_word_queries=0)
    misses = []
    verdict = 'proposal budget reached'
    order = sorted(raw.raw_names, key=lambda v: (-len(raw.holders[v]), v))
    try:
        for state in witnesses:
            candidate.require_mixed(state)
        for _ in range(proposals):
            status, group = candidate.candidate(conflicts)
            if status is None:
                verdict = 'conflict budget reached'
                break
            if status is False:
                verdict = 'all candidates witnessed'
                break
            counts['proposals'] += 1
            assert all(top_word(state, group) not in (0, 7) for state in witnesses)
            state = raw.find_word(group, 0)
            counts['raw_word_queries'] += 1
            if state is None:
                misses.append(raw.certificate(group, importance=True))
                verdict = 'equal top excluded on a candidate'
                break
            state = raw.sparse(state, order)
            assert top_word(state, group) == 0
            state = min(state, state ^ raw.full)
            assert state not in witnesses
            witnesses.append(state)
            candidate.require_mixed(state)
    finally:
        candidate.close()
    return dict(
        verdict=verdict, **counts, candidates_excluding_equal=misses,
        complete_raw_witnesses=[hex(state) for state in witnesses],
    )


def inventory(path):
    by_key = {}
    with gzip.open(path, 'rt') as stream:
        for line in stream:
            row = json.loads(line)
            laws = tuple(tuple(law) for law in row['stage'])
            triples = tuple(sorted({tuple(sorted(tuple(sorted(b)) for b in t)) for t in row['triples']}))
            for reference in row['refs']:
                key = tuple(reference)
                assert key not in by_key
                by_key[key] = laws, triples
    return by_key


def sign_placements(triples):
    by_common = defaultdict(list)
    signs = []
    placements = set()
    for triple in triples:
        for common in triple:
            a, b = (block for block in triple if block != common)
            occupied = mask(a + b)
            for other, c, d in by_common[common]:
                if occupied & other:
                    continue
                signs.append((common, a, b, c, d))
                for left, right in ((c, d), (d, c)):
                    groups = sorted((tuple(sorted((a, left))), tuple(sorted((b, right)))))
                    placements.add((common, *groups[0], *groups[1]))
            by_common[common].append((occupied, a, b))
    return signs, tuple(sorted(placements))


def raw_masks(triples):
    return tuple(tuple(mask(b) for b in t) for t in triples)


def disjoint_successors(triples, n):
    holders = [0] * n
    supports = [a | b | c for a, b, c in triples]
    for i, support in enumerate(supports):
        assert support.bit_count() == 9
        for v in indices(support):
            holders[v] |= 1 << i
    full = (1 << len(triples)) - 1
    successors = []
    for i, support in enumerate(supports):
        blocked = (1 << (i + 1)) - 1
        for v in indices(support):
            blocked |= holders[v]
        successors.append(full ^ blocked)
    return successors


def within_groups(raw, triples, bank):
    """All words on every grouping whose upper groups are strict bound triples."""
    mapped = raw_masks(triples)
    after = disjoint_successors(mapped, raw.n)
    state_votes = []
    triple_votes = [0] * len(triples)
    block_masks = {b for t in mapped for b in t}

    def feed(state):
        high = {b for b in block_masks if (state & b).bit_count() >= 2}
        provides = [i for i, t in enumerate(mapped) if sum(b in high for b in t) >= 2]
        for i in provides:
            triple_votes[i] |= 1 << len(state_votes)
        state_votes.append(mask(provides))

    for state in bank:
        feed(state)
    counts = Counter(disjoint_pairs=sum(a.bit_count() for a in after), groupings=0, direct_word_queries=0)
    missing_words = defaultdict(list)
    additional = []
    sample = None
    for i, later in enumerate(after):
        for j in indices(later):
            thirds = later & after[j]
            if not thirds:
                continue
            counts['groupings'] += thirds.bit_count()
            if sample is None:
                sample = (i, j, next(indices(thirds)))
            for j_high in (0, 1):
                pending_low = pending_high = thirds
                pairs = triple_votes[i] ^ triple_votes[j]
                full_states = (1 << len(state_votes)) - 1
                on_target = pairs if j_high else pairs ^ full_states
                for example in indices(on_target):
                    high = state_votes[example]
                    if high >> i & 1:
                        pending_low &= ~high
                        pending_high &= high
                    else:
                        pending_low &= high
                        pending_high &= ~high
                    if not (pending_low | pending_high):
                        break
                for k_high, pending in enumerate((pending_low, pending_high)):
                    for k in indices(pending):
                        pairs = triple_votes[i] ^ triple_votes[j]
                        last = triple_votes[i] ^ triple_votes[k]
                        whole = (1 << len(state_votes)) - 1
                        if (pairs if j_high else pairs ^ whole) & (last if k_high else last ^ whole):
                            counts['new_witness_reuse'] += 1
                            continue
                        word = (j_high << 1) | (k_high << 2)
                        group = (triples[i], triples[j], triples[k])
                        state = raw.find_word(group, word)
                        counts['direct_word_queries'] += 1
                        if state is None:
                            missing_words[(i, j, k)].extend((word, word ^ 7))
                        else:
                            additional.append(hex(state))
                            feed(state)
    counts['groupings_with_all_eight'] = counts['groupings'] - len(missing_words)
    kinds = Counter()
    for missing in missing_words.values():
        kinds[tuple(v for v in range(8) if v not in missing)] += 1
    exceptional = next(iter(missing_words), None)
    return dict(
        **counts,
        exceptional_top_images=[dict(words=words, groupings=count) for words, count in sorted(kinds.items())],
        example_exception=None if exceptional is None else raw.certificate(tuple(triples[i] for i in exceptional), importance=True),
        additional_raw_witnesses=additional,
        first_grouping=None if sample is None else tuple(triples[i] for i in sample),
    )


def fill(raw, seeds, order):
    """Greedily complete supplied blocks, in the declared raw-name order."""
    out = list(seeds)
    free = raw.full ^ mask(v for b in seeds for v in b)
    for _ in range(9 - len(seeds)):
        added = None
        for a in order:
            a_bit = 1 << a
            if not free & a_bit:
                continue
            compatible = free & ~(raw.incompatible[a] | a_bit)
            for b in order:
                b_bit = 1 << b
                if not compatible & b_bit:
                    continue
                thirds = compatible & ~(raw.incompatible[b] | b_bit)
                if thirds:
                    c = next(v for v in order if thirds & (1 << v))
                    added = tuple(sorted((a, b, c)))
                    break
            if added is not None:
                break
        if added is None:
            return None
        out.append(added)
        free ^= mask(added)
    return tuple(out)


def started_by_three(triples, n, count):
    after = disjoint_successors(raw_masks(triples), n)
    for i, choices in enumerate(after):
        for j in indices(choices):
            for k in indices(choices & after[j]):
                yield (*triples[i], *triples[j], *triples[k])
                count -= 1
                if count == 0:
                    return


def participant_rosters(blocks, n, limit):
    if len(blocks) < 9:
        return
    held = [[] for _ in range(n)]
    vars_ = list(range(1, len(blocks) + 1))
    for i, b in zip(vars_, blocks):
        for v in b:
            held[v].append(i)
    pool = IDPool(start_from=len(blocks) + 1)
    with Solver(bootstrap_with=CardEnc.equals(vars_, bound=9, vpool=pool)) as solver:
        for overlaps in held:
            if len(overlaps) > 1:
                solver.append_formula(CardEnc.atmost(overlaps, bound=1, vpool=pool))
        for _ in range(limit + 1):
            if not solver.solve():
                return
            selection = [v for v in solver.get_model() if 1 <= v <= len(blocks)]
            roster = tuple(blocks[v - 1] for v in selection)
            assert len(roster) == 9 and len({v for b in roster for v in b}) == 27
            yield roster
            solver.add_clause([-v for v in selection])


class WitnessPanel:
    def __init__(self, raw, bank):
        self.raw = raw
        self.states = list(bank)
        self.columns = {}
        self.extra = []
        self.hits = []
        self.cover = partition_coverage()
        self.all_parts = (1 << len(PARTITIONS)) - 1

    def readings(self, block):
        b = mask(block)
        if b not in self.columns:
            self.columns[b] = mask(i for i, state in enumerate(self.states) if (state & b).bit_count() >= 2)
        return self.columns[b]

    def resolve(self, groups, counts):
        if any(top_word(s, groups) in (0, 7) for s in self.extra):
            counts['additional_witness_reuse'] += 1
            return
        state = self.raw.find_word(groups, 0)
        counts['direct_equal_queries'] += 1
        if state is None:
            certificate = self.raw.certificate(groups, importance=True)
            counts['equal_excluding_groupings'] += 1
            counts['strict_top_groupings'] += certificate['strict']
            self.hits.append(certificate)
        else:
            self.extra.append(state)

    def one(self, groups, counts):
        values = [majority(*(self.readings(block) for block in group)) for group in groups]
        second, third = values[0] ^ values[1], values[0] ^ values[2]
        full = (1 << len(self.states)) - 1
        missing = []
        counts['groupings'] += 1
        for word in (0, 2, 4, 6):
            if (second if word & 2 else full ^ second) & (third if word & 4 else full ^ third):
                continue
            if any(top_word(s, groups) in (word, word ^ 7) for s in self.extra):
                counts['additional_witness_reuse'] += 1
                continue
            state = self.raw.find_word(groups, word)
            counts['direct_word_queries'] += 1
            if state is None:
                missing.extend((word, word ^ 7))
            else:
                self.extra.append(state)
        counts['groupings_with_all_eight'] += not missing
        if missing:
            certificate = self.raw.certificate(groups, importance=0 in missing)
            assert set(certificate['witnesses']) == set(range(8)).difference(missing)
            self.hits.append(certificate)
            counts['equal_excluding_groupings'] += 0 in missing
            counts['strict_top_groupings'] += certificate['strict']

    def regroup(self, roster, counts):
        cols = [self.readings(b) for b in roster]
        covered = 0
        for j in range(len(self.states)):
            low = sum(((col >> j) & 1) << i for i, col in enumerate(cols))
            covered |= self.cover[low]
            if covered == self.all_parts:
                break
        counts['rosters'] += 1
        counts['groupings'] += len(PARTITIONS)
        for i in indices(self.all_parts ^ covered):
            grouping = tuple(tuple(roster[j] for j in part) for part in PARTITIONS[i])
            self.resolve(grouping, counts)

    def regroup_many(self, rosters, blocks, counts):
        import numpy as np

        ids = {block: i for i, block in enumerate(blocks)}
        masks = [mask(block) for block in blocks]
        table = packed_partition_coverage()
        all_parts = np.bitwise_or.reduce(table, axis=0)
        phase_count = -1
        while batch := tuple(islice(rosters, 4096)):
            states = self.states + self.extra
            if phase_count != len(states):
                votes = np.array([[(m & s).bit_count() >= 2 for s in states] for m in masks], dtype=np.uint16)
                phase_count = len(states)
            encoded = np.array([[ids[b] for b in row] for row in batch], dtype=np.int32)
            local_words = np.zeros((len(batch), len(states)), dtype=np.uint16)
            for i in range(9):
                local_words |= votes[encoded[:, i]] << np.uint16(i)
            remaining = np.bitwise_or.reduce(table[local_words], axis=1) ^ all_parts
            for n in np.flatnonzero(np.any(remaining, axis=1)):
                missing = sum(int(v) << (64 * i) for i, v in enumerate(remaining[n]))
                roster = batch[n]
                for i in indices(missing):
                    grouping = tuple(tuple(roster[j] for j in part) for part in PARTITIONS[i])
                    self.resolve(grouping, counts)
            counts['rosters'] += len(batch)
            counts['groupings'] += len(PARTITIONS) * len(batch)


def sample_grouping_classes(raw, triples, signs, placements, bank, rng, args, within):
    panel = WitnessPanel(raw, bank)
    results = {}
    all_sampled = Counter(
        placements=len(placements), placements_with_a_completion=0, placements_without_a_completion=0,
        distinct_completions_per_placement=0, repeated_completions_per_placement=0, greedy_failures=0,
    )
    first_grouping = None
    for placement in placements:
        found = set()
        for i in range(args.sign_completions):
            order = raw.raw_names if i == 0 else rng.sample(raw.raw_names, raw.n)
            roster = fill(raw, placement, order)
            if roster is None:
                all_sampled['greedy_failures'] += 1
                continue
            x, a, b, c, d, p, q, r, s = roster
            groups = ((x, *sorted((p, q))), (a, b, r), (c, d, s))
            assert raw.structural(groups)
            if groups in found:
                all_sampled['repeated_completions_per_placement'] += 1
                continue
            found.add(groups)
            panel.one(groups, all_sampled)
            if first_grouping is None:
                first_grouping = groups
        if not found:
            solver = GroupingSearch(raw, (placement,))
            try:
                status, groups = solver.candidate(None)
            finally:
                solver.close()
            if status:
                found.add(groups)
                panel.one(groups, all_sampled)
            else:
                all_sampled['placements_without_a_completion'] += 1
        all_sampled['placements_with_a_completion'] += bool(found)
        all_sampled['distinct_completions_per_placement'] += len(found)
    results['placed_sign_completions'] = all_sampled

    blocks = sorted({b for t in triples for b in t})
    if within['groupings']:
        counts = Counter()
        limit = min(args.regroup_limit, within['groupings']) if not args.regroup_all else within['groupings']
        panel.regroup_many(started_by_three(triples, raw.n, limit), blocks, counts)
        assert counts['rosters'] == limit
        results['regrouped_triple_choices'] = dict(
            counts, total_triple_choices=within['groupings'], triple_choices_omitted=within['groupings'] - limit,
        )
    counts = Counter()
    for roster in participant_rosters(blocks, raw.n, args.participant_limit):
        if counts['rosters'] == args.participant_limit:
            counts['roster_limit_reached'] += 1
            break
        panel.regroup(roster, counts)
    results['participating_block_rosters'] = dict(counts, available_blocks=len(blocks))

    for label, choices in (
        ('no_fixed_block', [()]), ('one_strict_triple', triples), ('one_sign_pair', signs),
    ):
        counts = Counter()
        seen = set()
        if choices:
            for _ in range(args.varied_trials):
                selection = rng.choice(choices)
                counts['draws'] += 1
                roster = fill(raw, selection, rng.sample(raw.raw_names, raw.n))
                if roster is None:
                    counts['uncompleted'] += 1
                    continue
                ordered = tuple(sorted(roster))
                if ordered in seen:
                    counts['repeated'] += 1
                    continue
                seen.add(ordered)
                panel.regroup(ordered, counts)
        results[label] = counts

    return dict(
        results=results, new_raw_witnesses=[hex(w) for w in panel.extra], hits=panel.hits,
        first_grouping=first_grouping,
    )


def built_control():
    source = HERE.parents[1] / 'ONE-BLOCK-20261201-001' / 'referee-R1' / 'actual_control.json'
    control = json.loads(source.read_text())['other_route']
    return tuple(tuple(law) for law in control['laws']), tuple(tuple(range(k, k + 3)) for k in range(0, 27, 3))


def recoding(raw, groups, rng, first):
    use = rng.sample(raw.raw_names, raw.n)
    laws = [tuple(use[v] for v in reversed(law)) for law in reversed(raw.laws)]
    remapped = tuple(tuple(tuple(sorted(use[v] for v in b)) for b in reversed(g)) for g in groups)
    transformed = RawStates(laws)
    try:
        next_words = transformed.certificate(remapped)
        assert set(first['witnesses']) == set(next_words['witnesses'])
        for word, state in first['witnesses'].items():
            mapped = mask(use[v] for v in indices(int(state, 16)))
            assert transformed.valid(mapped) and top_word(mapped, remapped) == word
            assert transformed.valid(mapped ^ transformed.full)
            assert top_word(mapped ^ transformed.full, remapped) == word ^ 7
    finally:
        transformed.close()


def controls():
    laws, blocks = built_control()
    raw = RawStates(laws)
    rng = random.Random(SEED + 1)
    try:
        all_results = [raw.certificate(tuple(tuple(blocks[i] for i in part) for part in grouping)) for grouping in PARTITIONS]
        strict = [raw.certificate(row['groups'], importance=True) for row in all_results if row['strict']]
        assert strict and len(strict) < len(all_results)
        codings = [strict[0], next(row for row in all_results if 0 in row['witnesses'])]
        ids = [raw.lower(block) for block in blocks]
        lower_image = [
            w for w in range(512)
            if raw.witness([v if (w >> i) & 1 else -v for i, v in enumerate(ids)]) is not None
        ]
        for grouping, row in zip(PARTITIONS, all_results):
            assert set(row['witnesses']) == {grouped_lower_word(w, grouping) for w in lower_image}
        for row in codings:
            recoding(raw, row['groups'], rng, row)
        candidate_status = []
        for row in codings:
            canonical = tuple(sorted(tuple(sorted(group)) for group in row['groups']))
            search = GroupingSearch(raw)
            try:
                for given, choices in zip((b for g in canonical for b in g), search.choose):
                    search.solver.append_formula([choices[v]] for v in given)
                assert search.candidate(None) == (True, canonical)
                bank = raw.bank(rng, 15)
                if 0 in row['witnesses']:
                    bank.append(int(row['witnesses'][0], 16))
                for state in bank:
                    search.require_mixed(state)
                status, _ = search.candidate(None)
                assert status == row['strict']
                candidate_status.append(status)
            finally:
                search.close()
        known = [raw.witness([v if (w >> i) & 1 else -v for i, v in enumerate(ids)]) for w in lower_image]
        non_null = [v for v in known if v is not None]
        assert len(non_null) == len(known)
        panel = WitnessPanel(raw, non_null)
        coverage_counts = Counter()
        panel.regroup_many(iter((blocks,)), blocks, coverage_counts)
        assert coverage_counts['strict_top_groupings'] == len(strict)
        exact_counts = Counter()
        for row in codings:
            panel.one(row['groups'], exact_counts)
        assert exact_counts['groupings_with_all_eight'] == 1
        assert exact_counts['strict_top_groupings'] == exact_counts['equal_excluding_groupings'] == 1
        complement_words = Counter(tuple(sorted(row['witnesses'])) for row in all_results)
        removal = strict[0]['single_law_deletions_restoring_equal'][0]
        witness = raw.find_word(strict[0]['groups'], 0, drop=removal)
        assert witness is not None and not raw.valid(witness)
    finally:
        raw.close()
    internal = tuple(tuple(blocks[i:i + 3]) for i in (0, 3, 6))
    independent = RawStates(tuple(law for group in internal for law in product(*group)))
    try:
        for group in internal:
            readings = [independent.lower(b) for b in group]
            admitted = {w for w in range(8) if independent.witness([
                v if (w >> j) & 1 else -v for j, v in enumerate(readings)
            ]) is not None}
            assert admitted == UNEQUAL
        within_control = within_groups(independent, internal, [])
        assert within_control['groupings'] == within_control['groupings_with_all_eight'] == 1
        assert within_control['direct_word_queries'] == 4
    finally:
        independent.close()
    return dict(
        groupings=len(all_results), strict=len(strict), equal=sum(0 in r['witnesses'] for r in all_results),
        top_images_by_groupings=[{'words': words, 'groupings': count} for words, count in sorted(complement_words.items())],
        lower_words=len(lower_image), recomputed_upper_images=len(all_results),
        positive_then_negative_candidate_status=candidate_status,
        regrouping_witness_panel_control=coverage_counts,
        direct_within_groups_control=within_control,
        strict_certificates=strict, recoded_groupings=[r['groups'] for r in codings],
        single_law_deletion_control=dict(removed_law=removal, equal_witness=hex(witness)),
    )


def stage_rng(key, offset=0):
    return random.Random(f'{SEED}:{offset}:{"/".join(map(str, key))}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--case', action='append', default=[])
    parser.add_argument('--raw-only', action='store_true')
    parser.add_argument('--exact-sign', action='store_true')
    parser.add_argument('--inventory', type=Path)
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--bank-trials', type=int, default=32)
    parser.add_argument('--proposals', type=int, default=160)
    parser.add_argument('--conflicts', type=int, default=20000)
    parser.add_argument('--sign-completions', type=int, default=2)
    parser.add_argument('--participant-limit', type=int, default=1000)
    parser.add_argument('--regroup-limit', type=int, default=1000)
    parser.add_argument('--regroup-all', action='store_true')
    parser.add_argument('--varied-trials', type=int, default=32)
    args = parser.parse_args()
    start = perf_counter()
    stages, files = archive()
    cases = [tuple([part[0], *(int(x) for x in part[1:])]) for s in args.case if (part := s.split(','))]
    settings = {k: getattr(args, k) for k in (
        'bank_trials', 'proposals', 'conflicts', 'sign_completions', 'participant_limit', 'regroup_limit', 'varied_trials',
    )}
    assert all(v > 0 for v in settings.values())
    settings['regroup_all'] = args.regroup_all
    source = inventory(args.inventory) if args.inventory else None
    if args.exact_sign:
        assert source is not None
    targets = cases or [key for key in stages if args.raw_only or (source is not None and key in source)]
    if source is not None and cases:
        assert all(key in source for key in cases)
    results = dict(
        archive=dict(stages=len(stages), histories=len({key[:3] for key in stages}), files=files),
        trial_seed=SEED, settings=settings, stages=[], lower_inventory=args.inventory.name if args.inventory else None,
        stored_stages_without_lower_inventory=[] if source is None else [key for key in stages if key not in source],
    )
    if args.controls:
        control_start = perf_counter()
        results['controls'] = controls()
        results['control_seconds'] = round(perf_counter() - control_start, 3)
    if args.raw_only or source is not None:
        for key in targets:
            laws, stage = stages[key]
            t = perf_counter()
            raw = RawStates(laws)
            try:
                bank = raw.bank(stage_rng(key), args.bank_trials)
                summary = dict(
                    key=key, stage_hash=stage['stage hash'], raw_distinctions=raw.n, raw_laws=len(laws),
                    initial_witnesses=[hex(s) for s in bank],
                )
                if args.raw_only:
                    t_raw = perf_counter()
                    report = global_check(raw, bank, args.proposals, args.conflicts)
                    report['seconds'] = round(perf_counter() - t_raw, 3)
                    summary['all_structural_search'] = report
                if source is not None and key in source:
                    lower_laws, triples = source[key]
                    assert laws == lower_laws
                    signs, placements = sign_placements(triples)
                    sign_blocks = {row[0] for row in signs}
                    summary['opportunities'] = dict(
                        strict_triples=len(triples), sign_pairs=len(signs), sign_bearing_blocks=len(sign_blocks),
                        disjoint_sign_bearers=any(not (mask(a) & mask(b)) for a, b in combinations(sign_blocks, 2)),
                        anchored_placements_with_multiplicity=2 * len(signs),
                        distinct_anchored_placements=len(placements),
                        archived_sign_pairs=stage['sign pairs'], archived_strict_triples=stage['triples'],
                    )
                    t_within = perf_counter()
                    within = within_groups(raw, triples, bank)
                    within['seconds'] = round(perf_counter() - t_within, 3)
                    summary['within_groups'] = within
                    t_sample = perf_counter()
                    sampled = sample_grouping_classes(raw, triples, signs, placements, bank, stage_rng(key, 1), args, within)
                    sampled['seconds'] = round(perf_counter() - t_sample, 3)
                    summary['samples'] = sampled
                    grouping = within['first_grouping'] or sampled['first_grouping']
                    if grouping is not None:
                        words = raw.certificate(grouping)
                        recoding(raw, grouping, stage_rng(key, 2), words)
                        summary['recoded_grouping'] = dict(groups=grouping, words=sorted(words['witnesses']))
                    if args.exact_sign and placements:
                        t_sign = perf_counter()
                        extra = [int(w, 16) for w in sampled['new_raw_witnesses']]
                        search = global_check(raw, list(dict.fromkeys([*bank, *extra])), args.proposals, args.conflicts, placements)
                        search['seconds'] = round(perf_counter() - t_sign, 3)
                        summary['all_sign_search'] = search
                summary['seconds'] = round(perf_counter() - t, 3)
                results['stages'].append(summary)
            finally:
                raw.close()
            print(f'{key} {summary["seconds"]:.3f} s', flush=True)
    results['stage_verdicts'] = {
        which: Counter(row[which]['verdict'] for row in results['stages'] if which in row)
        for which in ('all_structural_search', 'all_sign_search')
    }
    for which in ('within_groups', 'opportunities'):
        totals = Counter()
        for row in results['stages']:
            totals.update({k: v for k, v in row.get(which, {}).items() if isinstance(v, int)})
        results[f'{which}_totals'] = totals
    totals = defaultdict(Counter)
    for row in results['stages']:
        for k, v in row.get('samples', {}).get('results', {}).items():
            totals[k].update(v)
    results['sample_totals'] = totals
    results['seconds'] = round(perf_counter() - start, 3)
    results['peak_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    args.output.write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps({k: results[k] for k in ('stage_verdicts', 'seconds', 'peak_kib')}))


if __name__ == '__main__':
    main()
