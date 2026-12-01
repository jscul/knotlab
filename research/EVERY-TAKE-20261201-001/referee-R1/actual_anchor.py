"""Three allowed states can exclude every completion of a given sign pair."""

import argparse
import json
import random
import resource
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.formula import IDPool
from pysat.solvers import Solver

from actual_states import (
    RawStates, archive, built_control, indices, inventory, majority_clauses, mask,
    sign_placements,
)


class ThreeStates:
    def __init__(self, laws, blocks):
        self.laws = [mask(law) for law in laws]
        self.names = tuple(sorted({v for law in laws for v in law}))
        self.pool = IDPool()
        self.copies = [{v: self.pool.id() for v in self.names} for _ in range(3)]
        self.outside = {v: self.pool.id() for v in self.names}
        self.solver = Solver()
        self.majorities = []
        for copy in self.copies:
            for law in laws:
                self.solver.add_clause([copy[v] for v in law])
                self.solver.add_clause([-copy[v] for v in law])
            majority = {b: self.pool.id() for b in blocks}
            for b, ref in majority.items():
                self.solver.append_formula(majority_clauses(ref, [copy[v] for v in b]))
            self.majorities.append(majority)
        for v, outside in self.outside.items():
            for x, y in combinations(self.copies, 2):
                self.solver.add_clause([-outside, -x[v], -y[v]])

    def check(self, signature):
        shared, *other = signature
        used = {v for b in signature for v in b}
        fixed_readings = []
        for majority in self.majorities:
            fixed_readings.append(majority[shared])
            fixed_readings.extend(-majority[b] for b in other)
        disjoint_names = [x if v not in used else -x for v, x in self.outside.items()]
        if not self.solver.solve(assumptions=[*fixed_readings, *disjoint_names]):
            profile_exists = self.solver.solve(assumptions=fixed_readings)
            return profile_exists, None
        model = set(self.solver.get_model())
        states = [mask(v for v, x in copy.items() if x in model) for copy in self.copies]
        for state in states:
            assert all(0 < (state & law) < law for law in self.laws)
            assert (state & mask(shared)).bit_count() >= 2
            assert all((state & mask(b)).bit_count() <= 1 for b in other)
        occupied = mask(v for v in self.names if v not in used)
        assert all((x & y & occupied) == 0 for x, y in combinations(states, 2))
        return True, [hex(x) for x in states]

    def close(self):
        self.solver.delete()


def anchor_signature(placement):
    return (placement[0], *sorted(placement[1:]))


def two_filler_cover(raw, signature, seed, limit):
    outside = raw.full ^ mask(v for b in signature for v in b)
    fillers = [block for block in combinations(indices(outside), 3)
               if all((a, b) not in raw.conflicts for a, b in combinations(block, 2))]
    masks = [mask(block) for block in fillers]
    holders = [0] * raw.n
    for i, block in enumerate(fillers):
        for v in block:
            holders[v] |= 1 << i
    full = (1 << len(fillers)) - 1
    later = [full & ~((1 << (i + 1)) - 1 | holders[a] | holders[b] | holders[c])
             for i, (a, b, c) in enumerate(fillers)]
    pins = [raw.lower(signature[0]), *(-raw.lower(b) for b in signature[1:])]
    rng = random.Random(seed)
    coverage = []
    saved = []

    def witness(state):
        assert all(((state & mask(b)).bit_count() >= 2) == (i == 0) for i, b in enumerate(signature))
        coverage.append(mask(i for i, bitset in enumerate(masks) if (bitset & state).bit_count() >= 2))
        saved.append(state)

    for _ in range(16):
        raw.solver.set_phases([v + 1 if rng.randrange(4) == 0 else -v - 1 for v in raw.raw_names])
        state = raw.witness(pins)
        if state is None:
            return dict(verdict='anchor word is absent', candidate_pairs=0, structural_blocks=len(fillers))
        if state not in saved:
            witness(state)

    tested = 0
    alternative = None
    verdict = 'proposal budget reached'
    for tested in range(limit + 1):
        alternative = None
        for i, pending in enumerate(later):
            for high in reversed(coverage):
                if not (high >> i & 1):
                    pending &= high
                    if not pending:
                        break
            if pending:
                alternative = (fillers[i], fillers[next(indices(pending))])
                break
        if alternative is None:
            verdict = 'all filler pairs witnessed'
            break
        if tested == limit:
            break
        a, b = alternative
        state = raw.witness([*pins, -raw.lower(a), -raw.lower(b)])
        if state is None:
            tested += 1
            verdict = 'a pair covers the anchor word'
            break
        assert state not in saved and all((state & mask(b)).bit_count() < 2 for b in alternative)
        witness(state)
    return dict(
        verdict=verdict, candidate_pairs=tested, structural_blocks=len(fillers),
        last_pair=alternative, complete_raw_witnesses=[hex(x) for x in saved],
    )


def audit(laws, triples, pair_limit=0):
    signs, placements = sign_placements(triples)
    by_signature = Counter(anchor_signature(placement) for placement in placements)
    blocks = sorted({b for signature in by_signature for b in signature})
    checker = ThreeStates(laws, blocks)
    saved = []
    profiles = 0
    try:
        for signature in sorted(by_signature):
            profile_exists, witnesses = checker.check(signature)
            profiles += profile_exists
            if witnesses is not None:
                saved.append(dict(anchors=signature, placements=by_signature[signature], raw_states=witnesses))
    finally:
        checker.close()
    result = dict(
        sign_pairs=len(signs), distinct_placements=len(placements), anchor_signatures=len(by_signature),
        signatures_with_anchor_profile=profiles,
        signatures_with_three_disjoint_states=len(saved), certified_placements=sum(row['placements'] for row in saved),
        certificates=saved,
    )
    if pair_limit:
        raw = RawStates(laws)
        try:
            pairs = [dict(anchors=s, placements=by_signature[s], **two_filler_cover(raw, s, i, pair_limit))
                     for i, s in enumerate(sorted(by_signature))]
        finally:
            raw.close()
        result['filler_pair_results'] = pairs
        result['filler_pair_verdicts'] = Counter(row['verdict'] for row in pairs)
    return result


def controls():
    blocks = tuple(tuple(range(3 * i, 3 * i + 3)) for i in range(9))
    triples = ((blocks[0], blocks[1], blocks[2]), (blocks[0], blocks[3], blocks[4]))
    laws = [law for trio in triples for law in product(*trio)]
    laws.extend(blocks[5:])
    cert = audit(laws, triples)
    assert cert['certified_placements'] == cert['distinct_placements'] == 2

    built, blocks = built_control()
    fixed = (blocks[7], blocks[0], blocks[1], blocks[3], blocks[4])
    completed = ((blocks[7], blocks[2], blocks[8]), (blocks[0], blocks[1], blocks[5]), (blocks[3], blocks[4], blocks[6]))
    raw = RawStates(built)
    try:
        if not raw.certificate(completed)['strict']:
            for a, b in combinations(sorted(set(blocks) - set(fixed)), 2):
                left = set(blocks) - set(fixed) - {a, b}
                for c, d in (tuple(sorted(left)), tuple(reversed(sorted(left)))):
                    alternative = ((fixed[0], a, b), (fixed[1], fixed[2], c), (fixed[3], fixed[4], d))
                    if raw.certificate(alternative)['strict']:
                        completed = alternative
                        break
                else:
                    continue
                break
        words = raw.certificate(completed)
        assert words['strict']
    finally:
        raw.close()
    solver = ThreeStates(built, fixed)
    try:
        _profile, witnesses = solver.check(fixed)
        assert witnesses is None
    finally:
        solver.close()
    return dict(certificate_exists=cert, binding_control=words, certificate_for_binding_control=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--inventory', type=Path, required=True)
    parser.add_argument('--case', action='append', default=[])
    parser.add_argument('--pair-limit', type=int, default=0)
    args = parser.parse_args()
    start = perf_counter()
    stages, _files = archive()
    source = inventory(args.inventory)
    keys = [tuple([p[0], *(int(x) for x in p[1:])]) for s in args.case if (p := s.split(','))]
    results = []
    for key in keys or [key for key in stages if key in source]:
        t = perf_counter()
        laws, row = stages[key]
        lower_laws, triples = source[key]
        assert laws == lower_laws
        result = audit(laws, triples, args.pair_limit)
        results.append(dict(key=key, stage_hash=row['stage hash'], seconds=round(perf_counter() - t, 4), **result))
    totals = Counter()
    for result in results:
        totals.update({k: v for k, v in result.items() if isinstance(v, int)})
    counts = dict(
        stages=len(results), rows=results, totals=totals, controls=controls(),
        stages_with_certificates=sum(bool(result['certified_placements']) for result in results),
        seconds=round(perf_counter() - start, 3), peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
    args.output.write_text(json.dumps(counts, indent=2) + '\n')
    print(json.dumps({k: counts[k] for k in ('stages', 'totals', 'stages_with_certificates', 'seconds', 'peak_kib')}))


if __name__ == '__main__':
    main()
