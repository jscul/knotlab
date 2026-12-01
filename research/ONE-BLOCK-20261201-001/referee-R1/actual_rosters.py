"""Direct equal-top witnesses for every regrouping of each tested nine-block roster."""
import argparse
import ctypes
import itertools
import json
import random
import resource
from collections import Counter
from functools import lru_cache
from pathlib import Path
from time import perf_counter

import numpy as np

from actual_top import (
    DATA, GROUPINGS, HERE, SEED, RawCheck, bits, complete_states,
    disjoint_indices, mask, rows, source_rows, stage_key, top_word,
)


def coverage_table():
    covers = np.zeros((512, 5), dtype=np.uint64)
    for w in range(512):
        for j, grouping in enumerate(GROUPINGS):
            if top_word(w, grouping) in (0, 7):
                covers[w, j//64] |= np.uint64(1) << np.uint64(j%64)
    full = np.bitwise_or.reduce(covers)
    assert len(GROUPINGS) == 280 and sum(int(x).bit_count() for x in full) == 280
    return covers, full


def model_reader():
    lib = ctypes.CDLL(str(HERE / 'actual_cover.so'))
    f = lib.audit_rosters
    f.argtypes = [ctypes.c_size_t, ctypes.c_size_t] + [ctypes.c_void_p] * 5
    f.restype = None
    return f


class RosterTester:
    def __init__(self, laws, model_bank, lookup, covers, full):
        self.laws = laws
        self.law_masks = [mask(law) for law in laws]
        self.models = model_bank
        self.covers = covers
        self.full = full
        self.native = lookup
        self.checker = RawCheck(laws)
        self.found = []
        self.extra = []

    def test(self, rosters, counts):
        # One batch has its own block dictionary so growth in a SAT reader's
        # cache cannot depend on how many arbitrary blocks were generated.
        pool = sorted({block for item in rosters for block in item})
        ids = {b: i for i, b in enumerate(pool)}
        bm = {b: mask(b) for b in pool}
        sample = list(self.models) + list(self.extra)
        values = np.array([[(s & bm[b]).bit_count() >= 2 for s in sample] for b in pool], dtype=np.uint8)
        local = np.array([[ids[b] for b in g] for g in rosters], dtype=np.uint32)
        missing = np.zeros((len(rosters), 5), dtype=np.uint64)
        self.native(len(rosters), len(sample), local.ctypes.data, values.ctypes.data, self.covers.ctypes.data, self.full.ctypes.data, missing.ctypes.data)
        counts['rosters'] += len(rosters)
        counts['groupings'] += 280 * len(rosters)
        for i in np.flatnonzero(np.any(missing != 0, axis=1)):
            roster = rosters[i]
            indices = [64*k + j for k, m in enumerate(missing[i]) for j in bits(int(m))]
            counts['uncovered_after_initial_bank'] += len(indices)
            for index in indices:
                group = tuple(tuple(roster[j] for j in g) for g in GROUPINGS[index])
                if any(len({sum((bm[b] & s).bit_count() >= 2 for b in t) >= 2 for t in group}) == 1 for s in self.extra):
                    counts['additional_witness_reuse'] += 1
                    continue
                ids_upper = [self.checker.read(t) for t in group]
                s = self.checker.state([-q for q in ids_upper])
                counts['direct_queries'] += 1
                if s is None:
                    self.found.append(self.checker.bound_result(group))
                    counts['unequal_only'] += 1
                else:
                    assert all(0 < (s & k).bit_count() < k.bit_count() for k in self.law_masks)
                    self.extra.append(s)

    def close(self):
        self.checker.close()


def read_rosters(iterable, tester, cap=None):
    counts = Counter()
    count = 0
    buf = []
    for roster in iterable:
        if cap is not None and count == cap:
            counts['reached_roster_limit_before_exhaustion'] += 1
            break
        buf.append(roster)
        count += 1
        if len(buf) == 2048:
            tester.test(buf, counts)
            buf = []
    if buf:
        tester.test(buf, counts)
    return counts


def internal_rosters(hits):
    after = disjoint_indices(hits)
    for i, later in enumerate(after):
        for j in bits(later):
            for k in bits(later & after[j]):
                yield hits[i] + hits[j] + hits[k]


def participating_rosters(pool, limit):
    if len({v for b in pool for v in b}) < 27:
        return
    names = {}
    for i, b in enumerate(pool):
        for v in b:
            names[v] = names.get(v, 0) | (1 << i)
    names_as_masks = list(names.values())
    overlaps = [names[u] | names[v] | names[w] for u,v,w in pool]

    @lru_cache(6000)
    def pivot(active, r):
        if r == 1:
            return active, False
        if active.bit_count() < r:
            return 0, False
        remaining = active
        first = 0
        for step in range(r):
            if not remaining:
                return 0, False
            section = max((part & remaining for part in names_as_masks), key=int.bit_count)
            if step == 0:
                first = section
            remaining ^= section
        return first, bool(remaining)

    def complete(active, chosen, r):
        if r == 1:
            for i in bits(active):
                yield (*chosen, pool[i])
            return
        same, can_skip = pivot(active, r)
        for i in bits(same):
            yield from complete(active & ~overlaps[i], (*chosen, pool[i]), r-1)
        if can_skip:
            yield from complete(active & ~same, chosen, r)
    yield from itertools.islice(complete((1 << len(pool))-1, (), 9), limit+1)


def signs(hits, rng, ns):
    byblock = {}
    unions = [mask(x for b in h for x in b) for h in hits]
    picked = []
    seen = 0
    for i, h in enumerate(hits):
        for b in h:
            m = mask(b)
            for j in byblock.get(b, ()):
                if unions[j] & unions[i] == m:
                    seen += 1
                    pair = (hits[j], h)
                    if len(picked) < ns:
                        picked.append(pair)
                    elif (k := rng.randrange(seen)) < ns:
                        picked[k] = pair
            byblock.setdefault(b, []).append(i)
    return picked, seen


def fill_raw(laws, used, rng):
    available = set().union(*map(set,laws)).difference(v for b in used for v in b)
    coheld = {}
    for law in laws:
        for v in law:
            coheld.setdefault(v, set()).update(law)
    group = list(used)
    while len(group) < 9:
        choices = sorted(available)
        rng.shuffle(choices)
        b = []
        bad = set()
        for v in choices:
            if v not in bad:
                b.append(v)
                bad.update(coheld[v])
                if len(b) == 3:
                    break
        if len(b) != 3:
            return None
        group.append(tuple(sorted(b)))
        available.difference_update(b)
    return tuple(sorted(group))


def varied_rosters(laws, hits, mode, sign_seeds, trials, rng):
    seen = set()
    for i in range(trials):
        if mode == 'no_seed':
            base = []
        elif mode == 'one_strict_triple':
            if not hits:
                break
            base = list(rng.choice(hits))
        else:
            if not sign_seeds or i >= len(sign_seeds):
                break
            lo, hi = sign_seeds[i]
            # A fixed sign pair supplies five distinct strict blocks.
            base = sorted(set(lo).union(hi))
            assert len(base) == 5
        attempt = fill_raw(laws, base, rng)
        if attempt is not None and attempt not in seen:
            assert len({v for b in attempt for v in b}) == 27
            seen.add(attempt)
            yield attempt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--inventory', type=Path)
    p.add_argument('--limit', type=int)
    p.add_argument('--cases')
    p.add_argument('--all-stages', action='store_true')
    p.add_argument('--models', type=int, default=256)
    p.add_argument('--participant-limit', type=int, default=1000)
    p.add_argument('--trials', type=int, default=48)
    p.add_argument('--internal', action='store_true')
    p.add_argument('--participating', action='store_true')
    p.add_argument('--varied', action='store_true')
    args = p.parse_args()
    start = perf_counter()
    covers, full = coverage_table()
    reader = model_reader()
    raw = {stage_key(r): r['stage'] for r in rows(DATA/'later_stages.jsonl.gz')}
    selected = {tuple([f, int(i), int(j)]) for f,i,j in (x.split(',') for x in args.cases.split(';'))} if args.cases else None
    stage_rows = []
    archive_positive = {tuple(r['key']) for r in json.loads((DATA/'screen_seeded.json').read_text())}
    for row, raw_triples in source_rows(args):
        key = stage_key(row)
        if selected is not None:
            if key not in selected:
                continue
        elif not args.all_stages and not row.get('sign_pairs', int(key in archive_positive)):
            continue
        laws = raw[key]
        hits = sorted({tuple(sorted(tuple(sorted(b)) for b in h)) for h in raw_triples})
        rng = random.Random(SEED + 1009*key[1] + 13*key[2] + int(key[0] != 'MN'))
        samples = complete_states(laws, args.models, rng)
        stage = RosterTester(laws, samples, reader, covers, full)
        assert all(all(0 < (s & k).bit_count() < k.bit_count() for k in stage.law_masks) for s in samples)
        out = {'key': key, 'counts': {}, 'states': list(map(hex, samples))}
        if args.internal:
            out['counts']['regroup_three_disjoint_triples'] = read_rosters(internal_rosters(hits), stage)
        if args.participating:
            pool = sorted({b for h in hits for b in h})
            out['counts']['participating_blocks'] = read_rosters(participating_rosters(pool,args.participant_limit), stage, args.participant_limit)
        if args.varied:
            sign_seeds, sign_count = signs(hits, rng, args.trials) if row.get('sign_pairs', int(key in archive_positive)) else ([], 0)
            out['signs_found'] = sign_count
            for mode in ('no_seed','one_strict_triple','sign_pair'):
                out['counts'][mode] = read_rosters(varied_rosters(laws,hits,mode,sign_seeds,args.trials,rng), stage)
        out['additional_states'] = list(map(hex, stage.extra))
        out['unequal_only_groupings'] = stage.found
        stage.close()
        stage_rows.append(out)
        if args.limit and len(stage_rows) >= args.limit:
            break
    total = {}
    for r in stage_rows:
        for method, counts in r['counts'].items():
            total.setdefault(method, Counter()).update(counts)
    result = {'seed': SEED, 'attempted_models': args.models, 'participant_limit_per_stage': args.participant_limit, 'trials_per_mode_and_stage': args.trials, 'source': str(args.inventory) if args.inventory else 'archived narrow triple listings', 'case_prefix': args.limit, 'rows': stage_rows, 'counts': total, 'wall_seconds': round(perf_counter()-start,3), 'peak_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    args.out.write_text(json.dumps(result,separators=(',',':'))+'\n')
    print({k: result[k] for k in ('counts','wall_seconds','peak_kib')}, flush=True)


if __name__ == '__main__':
    main()
