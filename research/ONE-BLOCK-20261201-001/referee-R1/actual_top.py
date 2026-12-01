"""Test two majority readings against complete raw states of the named stages."""
import argparse
import gzip
import json
import random
import resource
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'out'
SEED = 20261201
UNEQUAL = {1, 2, 3, 4, 5, 6}


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def mask(items):
    return sum(1 << x for x in items)


def majority(a, b, c):
    return (a & b) | (b & c) | (c & a)


def rows(path):
    with gzip.open(path, 'rt') as stream:
        for line in stream:
            yield json.loads(line)


def stage_key(row):
    return (row['form'], row['start'], row['round'])


def complete_states(laws, samples, rng):
    clauses = []
    for law in laws:
        lits = [i + 1 for i in law]
        clauses.extend((lits, [-i for i in lits]))
    n = max(max(law) for law in laws) + 1
    models = set()
    with Solver(bootstrap_with=clauses) as solver:
        for i in range(samples):
            # The extra requests diversify the bank; rejected requests carry no evidence.
            assignment = [v if rng.getrandbits(1) else -v for v in range(1, n + 1)]
            solver.set_phases(assignment)
            fix = rng.sample(assignment, k=min(n, i % 8))
            if solver.solve(assumptions=fix):
                model = mask(lit - 1 for lit in solver.get_model() if lit > 0)
                models.add(min(model, ((1 << n) - 1) ^ model))
    return sorted(models)


class RawCheck:
    def __init__(self, laws):
        self.laws = laws
        self.n = max(max(law) for law in laws) + 1
        self.last = self.n
        self.on = []
        self.variables = {}
        self.solver = Solver()
        for law in laws:
            self.last += 1
            self.on.append(self.last)
            lits = [i + 1 for i in law]
            self.solver.add_clause([-self.last, *lits])
            self.solver.add_clause([-self.last, *[-x for x in lits]])

    def vote(self, entries):
        key = tuple(sorted(entries))
        if key not in self.variables:
            self.last += 1
            self.variables[key] = self.last
            for x, y in combinations(key, 2):
                self.solver.add_clause([-x, -y, self.last])
                self.solver.add_clause([x, y, -self.last])
        return self.variables[key]

    def lower(self, block):
        return self.vote(v + 1 for v in block)

    def read(self, group):
        return self.vote(self.lower(block) for block in group)

    def state(self, conditions=(), drop=None):
        requirements = self.on if drop is None else [x if i != drop else -x for i, x in enumerate(self.on)]
        if self.solver.solve(assumptions=[*requirements, *conditions]):
            return mask(v - 1 for v in self.solver.get_model() if 0 < v <= self.n)
        return None

    def bound_result(self, grouping):
        upper = [self.read(group) for group in grouping]
        lower = [self.lower(b) for group in grouping for b in group]
        word_states = {}
        for word in range(8):
            s = self.state([v if (word >> j) & 1 else -v for j, v in enumerate(upper)])
            if s is not None:
                word_states[word] = hex(s)
        result = {'grouping': grouping, 'top_states': word_states}
        if set(word_states) != UNEQUAL:
            return result
        result['deletions_restoring_equal'] = [i for i in range(len(self.on)) if self.state([-v for v in upper], i) is not None]
        local = []
        for j, q in enumerate(lower + upper):
            for i, law in enumerate(self.laws):
                ambiguous = False
                for pattern in range(1, (1 << len(law)) - 1):
                    pins = [(v + 1) * (1 if pattern >> k & 1 else -1) for k, v in enumerate(law)]
                    if self.state(pins + [q]) is not None and self.state(pins + [-q]) is not None:
                        ambiguous = True
                        break
                if not ambiguous:
                    local.append((j, i))
        result['single_law_determinations_lower_then_upper'] = local
        return result

    def close(self):
        self.solver.delete()


def partitions(seq):
    if not seq:
        yield ()
        return
    a, *tail = seq
    for b, c in combinations(tail, 2):
        for parts in partitions([i for i in tail if i not in (b, c)]):
            yield ((a, b, c), *parts)


GROUPINGS = tuple(partitions(range(9)))


def top_word(w, parts):
    return sum((sum(w >> i & 1 for i in part) >= 2) << j for j, part in enumerate(parts))


def other_route_control(slices):
    # Four six-law replacements at indices 0,1. Three five-law gadgets make
    # the raw inputs at index 2 of the first and second groups take opposite values.
    laws = []
    for i, shift, j, successor in product(range(2), range(2), range(3), range(2)):
        laws.append((3*i+j, 9+3*i+j, 18+3*((i+shift) % 3)+(j+successor) % 3))
    for j in range(3):
        x, y = 6+j, 15+j
        a, b, c, d = range(27+4*j, 31+4*j)
        laws.extend(((x,y,a),(x,y,b),(a,b,c),(a,b,d),(c,d,x)))
    blocks = [tuple(range(3*i, 3*i+3)) for i in range(9)]
    checker = RawCheck(laws)
    lower = [checker.lower(b) for b in blocks]
    image = set()
    for w in range(512):
        if checker.state([q if w >> i & 1 else -q for i, q in enumerate(lower)]) is not None:
            image.add(w)
    triples = []
    for ids in combinations(range(9), 3):
        proj = {sum((w >> i & 1) << j for j, i in enumerate(ids)) for w in image}
        if proj == UNEQUAL:
            triples.append(ids)
    counts = Counter()
    survivors = []
    for parts in GROUPINGS[:slices]:
        counts['groupings'] += 1
        if {top_word(w, parts) for w in image} != UNEQUAL:
            continue
        crossing = [t for t in triples if all(len(set(t).intersection(part)) == 1 for part in parts)]
        free_top = set()
        for w in range(512):
            if all(len({w >> i & 1 for i in t}) > 1 for t in crossing):
                free_top.add(top_word(w, parts))
        counts['actual_six'] += 1
        counts['free_crossing_six'] += free_top == UNEQUAL
        grouped = [[blocks[j] for j in part] for part in parts]
        exact = checker.bound_result(grouped)
        assert set(exact['top_states']) == UNEQUAL
        survivors.append({'parts': parts, 'crossing_triples': len(crossing), 'needed_laws': len(exact['deletions_restoring_equal']), 'local_comparisons': exact['single_law_determinations_lower_then_upper']})
    checker.close()
    return {'laws': laws, 'middle_words': sorted(image), 'middle_NAE_triples': triples, 'counts': counts, 'hits': survivors}


def single_state_exclusion(laws, pool):
    # Two disjoint participating majority-one blocks are necessary for even
    # one upper majority to be one. Forbid every such pair in a complete state.
    checker = RawCheck(laws)
    ids = [checker.lower(b) for b in pool]
    masks = [mask(b) for b in pool]
    for j, u in enumerate(masks):
        for i in range(j):
            if not masks[i] & u:
                checker.solver.add_clause([-ids[j], -ids[i]])
    s = checker.state()
    checker.close()
    if s is not None:
        possible = [u for u in masks if (u & s).bit_count() >= 2]
        assert all(a & b for a, b in combinations(possible, 2))
    return s


def disjoint_indices(triples):
    contain = {}
    for i, t in enumerate(triples):
        places = {v for b in t for v in b}
        assert len(places) == 9
        for v in places:
            contain[v] = contain.get(v, 0) | (1 << i)
    after = []
    for i, t in enumerate(triples):
        clash = (2 << i) - 1
        for b in t:
            for v in b:
                clash |= contain[v]
        after.append(((1 << len(triples)) - 1) ^ clash)
    return after


def append_state(state, laws, bank):
    assert all(0 < (state & k).bit_count() < k.bit_count() for k in laws)
    bank.append(state)


def compare_stage(laws, triples, key, args):
    rng = random.Random(SEED + 1009 * key[1] + 13 * key[2] + int(key[0] != 'MN'))
    law_masks = [mask(k) for k in laws]
    pool = sorted({b for t in triples for b in t})
    masks = {b: mask(b) for b in pool}
    n = len(set().union(*map(set,laws)))
    sufficient_size = n >= 27
    participating_names = len({v for b in pool for v in b})
    counts = Counter()
    output = {'key': key, 'names': n, 'strict_triples': len(triples), 'participating_blocks': len(pool), 'participating_names': participating_names}
    if not sufficient_size or participating_names < 27:
        return {**output, 'no_participating_roster_by_size': True, 'counts': counts}
    present = single_state_exclusion(laws, pool)
    if present is not None:
        output['one_state_excludes_all_participating_rosters'] = hex(present)
        assert all(0 < (present & k).bit_count() < k.bit_count() for k in law_masks)
    states = []
    if present is not None:
        append_state(present, law_masks, states)
    for s in complete_states(laws, args.models, rng):
        append_state(s, law_masks, states)
    block_values = {}
    for b, bm in masks.items():
        block_values[b] = mask(j for j, s in enumerate(states) if (bm & s).bit_count() >= 2)
    upper = [majority(*(block_values[b] for b in t)) for t in triples]
    all_tests = (1 << len(states))-1
    by_state = [mask(i for i, val in enumerate(upper) if val >> m & 1) for m in range(len(states))]
    after = disjoint_indices(triples)
    extra = []
    survivors = []
    checker = RawCheck(laws)
    for i, later in enumerate(after):
        for j in bits(later):
            ks = later & after[j]
            counts['disjoint_pairs'] += 1
            if not ks:
                continue
            counts['three_disjoint_triples'] += ks.bit_count()
            # Group k makes a witness if all three readings agree on any bank state.
            both_ones = upper[i] & upper[j]
            both_zeros = all_tests ^ (upper[i] | upper[j])
            while ks:
                first = ks & -ks
                k = first.bit_length() - 1
                witness = upper[k] & both_ones
                if witness:
                    trial = (witness & -witness).bit_length() - 1
                    ks &= ~by_state[trial]
                    continue
                witness = both_zeros & ~upper[k]
                if witness:
                    trial = (witness & -witness).bit_length() - 1
                    ks &= by_state[trial]
                    continue
                ks ^= first
                group = (triples[i], triples[j], triples[k])
                if any(len({sum((masks[b] & s).bit_count() >= 2 for b in t) >= 2 for t in group}) == 1 for s in extra):
                    counts['additional_witness_reuse'] += 1
                    continue
                ids = [checker.read(t) for t in group]
                s = checker.state([-q for q in ids])
                counts['direct_queries'] += 1
                if s is None:
                    survivors.append(checker.bound_result(group))
                else:
                    append_state(s, law_masks, extra)
    checker.close()
    output['bank_states'] = list(map(hex, states))
    output['added_states'] = list(map(hex, extra))
    output['unequal_only_candidates'] = survivors
    output['counts'] = counts
    return output


def source_rows(args):
    if args.inventory:
        for x in rows(args.inventory):
            yield x, x['triples']
    else:
        for path in sorted((DATA/'later').glob('*.gz')):
            for x in rows(path):
                yield x, [h['blocks'] for h in x['hits']]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--control', action='store_true')
    p.add_argument('--limit', type=int)
    p.add_argument('--models', type=int, default=96)
    p.add_argument('--inventory', type=Path)
    p.add_argument('--all-stages', action='store_true')
    p.add_argument('--cases', help='Semicolon-separated FORM,START,ROUND settings')
    args = p.parse_args()
    began = perf_counter()
    if args.control:
        out = {'other_route': other_route_control(args.limit or 280)}
    else:
        raw = {stage_key(r): r['stage'] for r in rows(DATA/'later_stages.jsonl.gz')}
        selected = {tuple([f, int(i), int(j)]) for f,i,j in (x.split(',') for x in args.cases.split(';'))} if args.cases else None
        archive_positive = {tuple(r['key']) for r in json.loads((DATA/'screen_seeded.json').read_text())}
        table = []
        for r, items in source_rows(args):
            key = stage_key(r)
            if selected is not None:
                if key not in selected:
                    continue
            elif not args.all_stages:
                positive = r.get('sign_pairs', int(key in archive_positive))
                if not positive:
                    continue
            triples = sorted({tuple(sorted(tuple(sorted(b)) for b in t)) for t in items})
            row = compare_stage(raw[key], triples, key, args)
            table.append(row)
            if args.limit and len(table) >= args.limit:
                break
        out = {'selected': 'requested settings' if selected is not None else 'all stages' if args.all_stages else 'stages with a sign', 'models_tried_per_stage': args.models, 'source': str(args.inventory) if args.inventory else 'archived narrow triple listings', 'seed': SEED, 'rows': table}
        total = Counter()
        for row in table:
            total.update(row['counts'])
        out['totals'] = dict(total)
    out['wall_seconds'] = round(perf_counter()-began, 3)
    out['peak_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    args.out.write_text(json.dumps(out, separators=(',', ':'))+'\n')
    print({k: v for k,v in out.items() if k in ('totals','wall_seconds','peak_kib')})
    if args.control:
        print(out['other_route']['counts'])


if __name__ == '__main__':
    main()
