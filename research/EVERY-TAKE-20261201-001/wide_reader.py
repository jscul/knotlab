"""Copied from research/ONE-BLOCK-20261201-001/wide_reader.py. reader.py of this folder (the outside-take referee's exact strict reader) widened to 127 distinctions: the search
library is wide_search.cpp (128-bit masks); masks cross the boundary as two words.  ONE-BLOCK-20261201-001.
Exact strict, disjoint majority triples in a finite unsigned not-all-equal stage.

The C++ finite projection and search returns every structural roster excluding 000.
This module verifies each remaining predicate with Boolean feasibility queries.
"""
from collections import Counter, defaultdict
from ctypes import CDLL, POINTER, c_int, c_uint64, c_void_p
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
import argparse
import gzip
import json
import resource

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
MASK = c_uint64
MASKP = POINTER(MASK)


@lru_cache(maxsize=1)
def search_library():
    lib = CDLL(str(HERE / 'wide_search.so'))
    lib.read_rosters.argtypes = (c_int, MASKP, c_int, MASKP)
    lib.read_rosters.restype = c_void_p
    lib.take_rosters.argtypes = (c_void_p, MASKP)
    lib.take_rosters.restype = None
    return lib


def roster_candidates(stage, names):
    if len(names) >= 128:
        raise ValueError("reader supports up to 127 distinctions")
    ix = {x: i for i, x in enumerate(names)}
    wide = [sum(1 << ix[x] for x in set(k)) for k in stage]
    masks = (MASK * (2 * len(stage)))(*(w for m in wide for w in (m & (2**64 - 1), m >> 64)))
    lib = search_library()
    summary = (MASK * 4)()
    handle = lib.read_rosters(len(names), masks, len(stage), summary)
    nout = 3 * summary[1]
    raw = (MASK * (2 * nout))()
    lib.take_rosters(handle, raw)
    flat = [raw[2 * i] | (raw[2 * i + 1] << 64) for i in range(nout)]
    def unpack(v):
        while v:
            x = v & -v
            yield names[x.bit_length()-1]
            v ^= x
    rosters = {tuple(sorted(tuple(unpack(m)) for m in flat[i:i+3])) for i in range(0, nout, 3)}
    return bool(summary[0]), sorted(rosters), summary[2], summary[3]


def majority_clauses(triple, output):
    for a, b in combinations(triple, 2):
        yield [-a, -b, output]
        yield [a, b, -output]


def make_checks(stage, names, rosters):
    """A positive selector enforces its law. Each majority gets its own output."""
    names_ix = {x: i+1 for i, x in enumerate(names)}
    indexed = [tuple(names_ix[x] for x in law) for law in stage]
    selectors = tuple(range(len(names)+1, len(names)+len(stage)+1))
    clauses = []
    for sel, law in zip(selectors, indexed):
        clauses.extend([[-sel, *law], [-sel, *(-x for x in law)]])
    blocks = set(b for r in rosters for b in r)
    majority = {b: max(selectors, default=len(names)) + i+1 for i, b in enumerate(sorted(blocks))}
    for b, t in majority.items():
        clauses.extend(majority_clauses([names_ix[x] for x in b], t))
    offset = max(majority.values())
    # Locality requires two states with identical values on an observed law.
    # For fixed law pattern, opposite majorities break determination. A doubled
    # query checks that existential condition simultaneously over all patterns.
    base_cl = [[sign*x for x in law] for law in indexed for sign in (1,-1)]
    majority_cl = [c for b,t in majority.items()
                   for c in majority_clauses([names_ix[x] for x in b], t)]
    single = base_cl + majority_cl
    two = single + [[(x+offset if x>0 else x-offset) for x in cl] for cl in single]
    same_law = [2*offset+i+1 for i in range(len(stage))]
    for sel, law in zip(same_law, indexed):
        for x in law:
            two.extend([[-sel, -x, x+offset], [-sel, x, -x-offset]])
    hits, used_laws, nonlocal_block = [], set(), {}
    rejected = Counter()
    n_words = 0
    law_set = frozenset(selectors)
    with Solver(bootstrap_with=clauses) as sat, Solver(bootstrap_with=two) as doubled:
        for blocks in rosters:
            tops = [majority[b] for b in blocks]
            zero = [-t for t in tops]
            if sat.solve(assumptions=[*selectors, *zero]):
                raise AssertionError("projected exclusion disagrees with exact query")
            # The instance is invariant under global complement. Three one-hot
            # words therefore check all six allowed unequal words.
            words = all(sat.solve(assumptions=[*selectors, *(t if i==j else -t for i,t in enumerate(tops))])
                        for j in range(3))
            if not words:
                rejected['missing_unequal_word'] += 1
                continue
            n_words += 1
            for b,t in zip(blocks, tops):
                if b not in nonlocal_block:
                    nonlocal_block[b] = all(doubled.solve(assumptions=[sel, t, -(t+offset)])
                                             for sel in same_law)
                if not nonlocal_block[b]:
                    break
            if not all(nonlocal_block.get(b, False) for b in blocks):
                rejected['locally_determined'] += 1
                continue
            assert not sat.solve(assumptions=[*selectors,*zero])
            # Omitting a law outside this UNSAT core leaves the core enforced.
            core = law_set.intersection(sat.get_core())
            needed = []
            for j, sel in enumerate(selectors):
                if sel in core and sat.solve(assumptions=[*(s for s in selectors if s!=sel), *zero]):
                    needed.append(j)
            alone = not sat.solve(assumptions=[*(selectors[j] for j in needed), *zero])
            used_laws.update(needed)
            held = {x for j in needed for x in stage[j]}
            hits.append(dict(blocks=blocks, needed=needed, alone=alone,
                             full=all(x in held for b in blocks for x in b)))
        unfaithful = []
        for j in sorted(used_laws):
            law = indexed[j]
            # A state from every complementary pair of nonconstant local states.
            anchored = law[0]
            for tail in product((0,1), repeat=len(law)-1):
                if not any(tail):
                    continue
                if not sat.solve(assumptions=[*selectors, -anchored,
                                               *(x if value else -x for x,value in zip(law[1:],tail))]):
                    unfaithful.append(j)
                    break
    return hits, unfaithful, dict(rejected), n_words


def count_sign(hits):
    """For one common block, disjoint unions of the other four blocks suffice."""
    by_block = defaultdict(list)
    pair_count = ordinary = share_two = 0
    for h in hits:
        t = [tuple(b) for b in h['blocks']]
        masks = [sum(1 << x for x in b) for b in t]
        for i,b in enumerate(t):
            others = [t[j] for j in range(3) if j!=i]
            rest = masks[(i+1)%3] | masks[(i+2)%3]
            by_block[b].append((rest, *others))
    sign_blocks = []
    for b, entries in by_block.items():
        found = 0
        for (u,a,c),(v,d,e) in combinations(entries,2):
            common = int(a==d or a==e) + int(c==d or c==e)
            if not common:
                ordinary += 1
                if not u&v: found += 1
            elif common==1:
                share_two += 1   # each such pair visited on its two common blocks
        if found:
            sign_blocks.append(b)
            pair_count += found
    return sorted(sign_blocks), pair_count, ordinary, share_two//2


def read_stage(stage, n_start):
    stage = tuple(tuple(sorted(k)) for k in stage)
    names = sorted({x for k in stage for x in k})
    eligible, rosters, obstructions, nodes = roster_candidates(stage, names)
    if rosters:
        hits, unfaithful, rejected, words = make_checks(stage, names, rosters)
    else:
        hits, unfaithful, rejected, words = [], [], {}, 0
    sign_blocks, sign_pairs, share_one, share_two = count_sign(hits)
    return dict(eligible=eligible, zero_excluded=len(rosters), six_words=words,
                rejection=rejected, hits=hits, unfaithful=unfaithful,
                sign_blocks=sign_blocks, sign_pairs=sign_pairs,
                pairs_sharing_one_block=share_one, pairs_sharing_two_blocks=share_two,
                prescription_supports=obstructions, search_nodes=nodes)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('feed', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--chunk', default='0/1', help='partition by first occurrence of a distinct ordered stage')
    ap.add_argument('--limit', type=int)
    ap.add_argument('--min-n', type=int, default=0)
    ap.add_argument('--max-n', type=int)
    ap.add_argument('--origin', choices=['read','time','unstarted'])
    args = ap.parse_args()
    chunk, total = map(int,args.chunk.split('/'))
    by_stage = defaultdict(list)
    with gzip.open(args.feed,'rt') as feed:
        for line in feed:
            r = json.loads(line)
            stage = tuple(tuple(sorted(k)) for k in r['stage'])
            size = len({x for k in stage for x in k})
            if (size < args.min_n or (args.max_n is not None and size > args.max_n)
                or (args.origin is not None and r['origin'] != args.origin)):
                continue
            metadata = {k:r[k] for k in ('form','start','round','origin','n_start')}
            by_stage[stage].append(metadata)
    started = perf_counter()
    rows = processed = 0
    with gzip.open(args.output, 'wt', compresslevel=3) as stream:
        for idx, (stage, group) in enumerate(by_stage.items()):
            if idx%total != chunk: continue
            if args.limit is not None and processed>=args.limit: break
            t0 = perf_counter()
            result = read_stage(stage,group[0]['n_start'])
            dt = perf_counter()-t0
            result['seconds'] = round(dt,5)
            for metadata in group:
                stream.write(json.dumps(metadata|result, separators=(',',':'))+'\n')
                rows+=1
            processed+=1
            if processed%500==0 or dt>10:
                print('stages',processed,'rows',rows,'latest',group[0],
                      'seconds',round(dt,2),'elapsed', round(perf_counter()-started,1), flush=True)
    print(json.dumps(dict(distinct_stages=processed, stage_rows=rows,
                          seconds=round(perf_counter()-started,4),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))


if __name__ == '__main__':
    main()
