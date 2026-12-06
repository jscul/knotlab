"""Rebuild the finite pair order and independently evaluate every saved old-word refusal."""

from argparse import ArgumentParser
from collections import Counter
from gzip import decompress
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import struct
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = ROOT/'artifacts'/HERE.parent.name/HERE.name


def read(path):
    return json.loads(decompress(path.read_bytes()))


def blob_id(path):
    return sha256(path.read_bytes()).hexdigest()


def decode(role):
    proof = role['proof']
    identity = tuple(proof['physical_variant_indices'])
    measured = frozenset(v for v,_ in proof['signed_original_pins'])
    cuts = frozenset(d['lower_index'] for d in proof['cut_originals_hex'])
    verify(len(cuts)==8 and len(measured)==len(proof['signed_original_pins']), 'Non-distinct enrolled cause or name')
    return identity, measured, cuts


def verify(ok, message):
    if not ok:
        raise ValueError(message)


def scanned_pairs(enrolled, scanned):
    old = enrolled['old_roles']
    groups = [tuple(decode(r) for r in old if 'known_paid' in r),
              tuple(decode(r) for r in old if 'known_paid' not in r),
              tuple(decode(r) for r in enrolled['new_roles'])]
    paid, other, fresh = (tuple(sorted(g)) for g in groups)
    expected = [('paid_old_new',product(paid,fresh)),('other_old_new',product(other,fresh)),('new_new',combinations(fresh,2))]
    seen = 0
    archived = iter(scanned['eligible_pairs'])
    stop = scanned['counts']['physical_pairs_reached']
    end_of_scanned_prefix = False
    causes = Counter()
    distinct_measured = set()
    multiplicity = Counter()
    for label, group in expected:
        for (left, x, d), (right, y, e) in group:
            seen += 1
            if len(x&y)==1 and not (d&e):
                row = next(archived)
                num, kind, r_left,r_right,shared,i = row[:6]
                projection = scanned['original_projections'][i]
                measured = tuple(sorted(x|y))
                verify((num,kind,tuple(r_left),tuple(r_right),shared)==(seen,label,left,right,next(iter(x&y))),
                       'The reached eligible list or order changed')
                verify(tuple(projection['axes'])==measured, 'The saved union has incorrect identities')
                distinct_measured.add(measured)
                causes[projection.get('cause',projection['status'])]+=1
                multiplicity[i] += 1
            if seen==stop:
                end_of_scanned_prefix = True
                break
        if end_of_scanned_prefix:
            break
    verify(next(archived,None) is None and seen==stop, 'The recorded structural pair prefix is incomplete')
    verify(len(distinct_measured)==len(multiplicity)==scanned['distinct_measured_unions'], 'Missing distinct union')
    for i, multiplicity_found in multiplicity.items():
        verify(multiplicity_found == scanned['original_projections'][i]['eligible_physical_pair_multiplicity'], 'Incorrect saved alias multiplicity')
    for cause, count in causes.items():
        verify(count == scanned['counts'][cause], 'Unequal physical and original-word counts')
    return {'reached_pairs':seen,'physical_by_cause':dict(causes),'distinct_measured_unions':len(distinct_measured)}


def verify_panel(lower, row, solver):
    if row['status'] != 'missing':
        return 0
    axes = tuple(row['axes'])
    measured = set(axes)
    signed = dict(map(tuple,row['forbidden_pins']))
    whole = dict(zip(axes,map(int,row['full_missing_word']),strict=True))
    verify(signed and signed.keys() <= measured and all(whole[v] == bit for v,bit in signed.items()),
           'The whole old word does not extend the reported forbidden subword')
    visible = [i for i,k in enumerate(lower) if measured.issuperset(k)]
    touched = {}
    two_knot = False
    for i,k in enumerate(lower):
        hidden = set(k)-measured
        if len(hidden) != 1:
            continue
        h = next(iter(hidden))
        visible_pair = set(k)-hidden
        found = touched.setdefault(h, [])
        two_knot |= any(not(v&visible_pair) for _, v in found)
        found.append((i,visible_pair))
    expected = ('contained_original_knot' if visible else 'opposite_demands_on_hidden_original' if two_knot else
                'other_implied_original_loss')
    verify(row['cause']==expected, 'A simpler old-word cause was missed')
    if expected == 'contained_original_knot':
        original, = row['lower_indices']
        verify(set(lower[original])==signed.keys() and len(set(signed.values()))==1, 'The written law does not forbid the subword')
    if expected == 'opposite_demands_on_hidden_original':
        h = row['hidden_original']
        a,b = row['lower_indices']
        x,y = set(lower[a])-{h},set(lower[b])-{h}
        verify(h not in measured and (x|y)==signed.keys() and not (x&y), 'Incorrect two-law certificate identities')
        verify({signed[v] for v in x}=={0} and {signed[v] for v in y}=={1} or
               {signed[v] for v in x}=={1} and {signed[v] for v in y}=={0}, 'The two old laws do not give opposite demands')
    for pins in (signed,whole):
        for flip in (0,1):
            verify(not solver.solve(assumptions=[i+1 if bit^flip else -i-1 for i,bit in pins.items()]),
                   'Glucose3 reopened a missing original word')
    return 4


def rank_digest(row, N):
    seed_bytes = sha256(row['seed_domain'].encode('ascii')).digest()
    verify(seed_bytes.hex()==row['seed_sha256_hex'], 'Seed digest changed')
    random = Random(int.from_bytes(seed_bytes, 'big'))
    digest = sha256()
    for _ in range(row['nominal_draws']):
        digest.update(struct.pack('<Q', random.randrange(N)))
    verify(digest.hexdigest()==row['nominal_rank_sha256_le_u64'], 'A raw nominal rank has changed')
    return row['nominal_draws']


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--enrollment',type=Path,default=ART/'enrollment.json.gz')
    p.add_argument('--scan',type=Path,default=ART/'scan.json.gz')
    args=p.parse_args()
    running=perf_counter()
    sample, scan=read(args.enrollment),read(args.scan)
    verify(blob_id(args.enrollment)==scan['authoritative_enrollment']['sha256'], 'Wrong enrollment archive')
    verify(all(r['nominal_draws']==8_000_000 for r in sample['streams']), 'The nominal stream budget changed')
    verify(len(sample['streams'])==2 and sum(r['nominal_draws'] for r in sample['streams'])==16_000_000, 'The study did not spend its two budgets')
    checked = scanned_pairs(sample,scan)
    lower = sample['base']
    with Glucose3(bootstrap_with=[[sign*(i+1) for i in knot] for knot in lower for sign in (1,-1)]) as solver:
        queries = sum(verify_panel(lower,row,solver) for row in scan['original_projections'])
    draws = sum(rank_digest(row,sample['nominal_frame']) for row in sample['streams'])
    print(json.dumps({'enrollment_sha256':blob_id(args.enrollment),'scan_sha256':blob_id(args.scan),'solver':'Glucose3',
                      'independent_full_and_forbidden_subword_signed_queries':queries,'nominal_rng_draws_reconstructed':draws,
                      'elapsed_seconds':perf_counter()-running,**checked},indent=2))


if __name__=='__main__':
    main()
