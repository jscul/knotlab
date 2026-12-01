"""Look for a strict first layer when one birth at a time uses a parent's own loose and shared distinctions."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from random import Random
from fractions import Fraction
from time import perf_counter

from growth_replay import independent, CENSUS

HERE = Path(__file__).resolve().parent
BITS = [sum(1 << w for w in range(512) if w & (1 << j)) for j in range(9)]
FULL = (1 << 512) - 1
TRIPLES = list(combinations(range(9), 3))
MASK = {t: sum(1 << j for j in t) for t in TRIPLES}
MAJ = {t: (BITS[a] & BITS[b]) | (BITS[b] & BITS[c]) | (BITS[a] & BITS[c]) for t in TRIPLES for a,b,c in [t]}
NAE = {t: (BITS[a] ^ BITS[b]) | (BITS[a] ^ BITS[c]) for t in TRIPLES for a,b,c in [t]}


def successful_readings(supports):
    allowed = FULL
    for support in supports:
        allowed &= NAE[tuple(sorted(support))]
    masks = [sum(1 << d for d in s) for s in supports]
    blocks = [b for b in TRIPLES if all((MASK[b] & m).bit_count() <= 1 for m in masks)]
    results = []
    for a,b,c in combinations(blocks, 3):
        if (MASK[a] | MASK[b] | MASK[c]) != 511:
            continue
        counts = []
        for word in range(8):
            states = allowed
            for shift,block in enumerate((a,b,c)):
                v = MAJ[block]
                states &= v if word & (4 >> shift) else FULL ^ v
            counts.append(states.bit_count())
        if not (counts[0] == counts[7] == 0 and all(counts[1:7])):
            continue
        bound = (a,b,c)
        for block in bound:
            for s in supports:
                for assignment in range(8):
                    states = allowed
                    for k,d in enumerate(s):
                        states &= BITS[d] if assignment & (1 << k) else FULL ^ BITS[d]
                    if states & MAJ[block] and states & (FULL ^ MAJ[block]):
                        break
                else:
                    raise AssertionError('Single-knot reading')
        equal = (MAJ[a] & MAJ[b] & MAJ[c]) | (FULL ^ (MAJ[a] | MAJ[b] | MAJ[c]))
        deletion_counts = []
        for j in range(len(supports)):
            states = equal
            for i,s in enumerate(supports):
                if i != j:
                    states &= NAE[tuple(sorted(s))]
            deletion_counts.append(states.bit_count())
        results.append({'blocks':bound,'word_counts':counts,'equal_states_after_deletion':deletion_counts})
    return results


def serial(supports, n, mode, path=()):
    if n == 9:
        yield supports, path
        return
    ownership = Counter(d for s in supports for d in s)
    for index,s in enumerate(supports):
        for x,y in combinations(s,2):
            counts = tuple(ownership[d] for d in (x,y))
            if mode == 'loose and shared' and (min(counts) != 1 or max(counts) == 1):
                continue
            yield from serial((*supports,(x,y,n)), n+1, mode, (*path,(index,x,y,n)))


def prefix_faithfulness(knots):
    masks = [sum(1 << d for d in k) for k in knots]
    n = max(map(max, knots))+1
    states = [w for w in range(1<<n) if all(w & m not in (0,m) for m in masks)]
    checked = Counter()
    for size in (1,2,3):
        for places in combinations(range(n),size):
            m = sum(1<<d for d in places)
            values = {w & m for w in states}
            expected = (1<<size)-2 if m in masks else 1<<size
            assert len(values)==expected
            checked[size] += 1
    return {'states':len(states),'projections_checked':checked}


def consecutive_fresh_proposals(seed, start, births):
    rng = Random(20261115+seed)
    knots = list(start)
    for birth in births:
        pairs = sorted({p for k in knots for p in combinations(sorted(k),2)})
        pair = rng.choice(pairs)
        n = max(map(max, knots))+1
        new = rng.randrange(n) if rng.random()<0.3 and n>3 else n
        if tuple(sorted((*pair,new)))!=tuple(sorted(birth)):
            return False
        knots.append(birth)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    t0 = perf_counter()
    census = json.loads(CENSUS.read_text())
    comparisons = {}
    for mode in ('loose and shared','any pair of the parent','any pair, open start and every law needed'):
        counts = Counter()
        witness = None
        for index,row in enumerate(census):
            s = independent.supports_of(row)
            n = len({d for k in s for d in k})
            if any(len(k) != 3 for k in s) or n >= 9:
                continue
            if mode.startswith('any pair,') and min(Counter(d for knot in s for d in knot).values()) > 1:
                continue
            counts['eligible_starts_visited'] += 1
            for stage,path in serial(s, n, mode):
                counts['complete_serial_histories_checked'] += 1
                hits = successful_readings(stage)
                if mode.startswith('any pair,'):
                    hits = [hit for hit in hits if all(hit['equal_states_after_deletion'])]
                if hits:
                    witness = {'census_index':index,'start':s,'births_parent_old_old_fresh':path,'stage':stage,'strict_hits':hits}
                    break
            if witness or args.pilot:
                break
        comparisons[mode] = {'counts': counts, 'witness':witness}
    earlier = json.loads((HERE.parents[1] / 'TWO-STACK-20261130-001/referee-R1/growth_founder.json').read_text())['first_seed_in_prefix']
    stage = tuple(map(tuple, earlier['knots']))
    prefix_parents = [[j for j in range(i) if set(s) & set(stage[j]) == set(s[:-1])] for i,s in enumerate(stage) if i]
    assert all(prefix_parents) and consecutive_fresh_proposals(earlier['seed'],stage[:1],stage[1:])
    known_start = ((0,1,2),(0,3,4),(1,3,5),(2,4,6))
    births = ((0,1,7),(0,2,8))
    known_stage = known_start + births
    pairs = [len({p for knot in known_stage[:t] for p in combinations(knot,2)}) for t in (4,5)]
    witness_seed = next((s for s in range(20 if args.pilot else 10000) if consecutive_fresh_proposals(s,known_start,births)),None)
    if not args.pilot:
        assert witness_seed is not None
    proposal = {'bias_existing': '3/10','trial_seed':witness_seed,'first_two_proposals':births,'co_knotted_pairs_by_draw':pairs,
                'exact_probability_of_this_order':str(Fraction(7,10)**2/(pairs[0]*pairs[1])),
                'faithful_prefixes':[prefix_faithfulness(known_stage[:t]) for t in (4,5,6)], 'original_seed_80_history_reproduced':True}
    out = {'scope':'Earliest hit in census order among all-three-place starts of fewer than nine distinctions, each branch choosing one parent and two of its distinctions, either one loose and one shared or any pair as named. Pairs within the same parent are unordered. Each adds one fresh distinction. Stop at first hit or exhaustion. The earlier supplied serial history is checked separately.', 'serial_search':comparisons,'recorded_pair_proposals_from_four_knot_start':proposal, 'earlier_serial_pair_history':{'knots':stage,'eligible_parents_for_each_birth':prefix_parents,'strict_hits':successful_readings(stage)},'seconds':round(perf_counter()-t0,4)}
    print(json.dumps({k:v for k,v in out.items() if k != 'earlier_serial_pair_history'}))
    if not args.pilot:
        (HERE/'serial_counts.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
