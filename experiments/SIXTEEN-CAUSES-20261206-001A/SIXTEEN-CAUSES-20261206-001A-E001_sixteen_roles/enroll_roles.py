"""Enroll the two frozen batches of original-full eight-cause roles on one native lower."""

from argparse import ArgumentParser
from collections import Counter
from gzip import compress, decompress
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
from struct import Struct
import sys
from time import perf_counter

from original_projection import OriginalScreen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = 'SIXTEEN-CAUSES-20261206-001A'
DESIGN = 'edd8fecd9a'
ARTIFACTS = ROOT / 'artifacts' / TICKET / HERE.name
OLD = 'GROWN-LOWER-SUPPLY-20261206-001D'
OLD_FAMILY = OLD + '-E001_older_words'
OLD_CODE = ROOT / 'experiments' / OLD / OLD_FAMILY
OLD_ARTIFACTS = ROOT / 'artifacts' / OLD / OLD_FAMILY
OLD_FRAME = OLD_ARTIFACTS / 'sample_distance_stream-2-thinned-at-8000000.json.gz'
OLD_PAYMENT = OLD_ARTIFACTS / 'paid_native' / 'rollup.json.gz'
RAW_WRITES = 8_000_000
RNG_PACKING = Struct('<Q')

sys.path.insert(0, str(OLD_CODE))
try:
    import sample_distance as preceding
finally:
    sys.path.remove(str(OLD_CODE))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    raw = path.read_bytes()
    return json.loads(decompress(raw) if path.suffix == '.gz' else raw)


def write_once(path, value):
    raw = (json.dumps(value, separators=(',', ':'), allow_nan=False) + '\n').encode()
    blob = compress(raw, mtime=0) if path.suffix == '.gz' else raw
    scratch = path.with_name('.' + path.name + '.partial')
    with scratch.open('xb') as output:
        output.write(blob)
    try:
        # Linking an existing target fails, so the frozen study cannot overwrite a receipt.
        path.hardlink_to(scratch)
    finally:
        scratch.unlink()
    return sha256(blob).hexdigest()


def fingerprint(path):
    return {'path': str(path.relative_to(ROOT)), 'sha256': checksum(path)}


def verified_contract():
    contract_path = HERE / 'contract.json'
    expected = read(contract_path)
    require(expected['status'] == 'Frozen' and expected['ticket'] == TICKET, 'Experiment is not frozen')
    for path, sha in expected['input_sha256'].items():
        require(checksum(ROOT / path) == sha, 'Different bytes for frozen source ' + path)
    return fingerprint(contract_path)


def key(proof):
    return tuple(proof['physical_variant_indices'])


def closed_roles():
    frame, paid = read(OLD_FRAME), read(OLD_PAYMENT)
    old_roles = frame['native_paid_candidates']
    dispositions = {row['case_id']: row for row in paid['by_file'].values() if row['roster'] == frame['roster_id']}
    paid_rows = {row['case_id']: row for row in paid['wins'] if row['roster'] == frame['roster_id']}
    require(len(old_roles) == len(dispositions) == 796 and len(paid_rows) == 203, 'Invalid frozen old enrollments')
    require(len(set(map(key, old_roles))) == len(old_roles), 'Duplicate closed physical roles')
    old = []
    for proof in sorted(old_roles, key=key):
        identity = proof['case_id']
        disposition = dispositions[identity]
        role = {'origin': 'old', 'old_draw': proof['rank'], 'proof': proof,
                'old_paid_outcome': disposition['outcome'], 'old_paid_status': disposition['disposition']}
        if identity in paid_rows:
            joined = paid_rows[identity]
            role['known_paid'] = {k: joined[k] for k in ('receipt', 'receipt_sha256', 'case_id')}
        old.append(role)
    return frame, old


def signed_epoch(number, parents, variants, frame, cohorts, panel, already):
    counts = Counter()
    digest = sha256()
    domain = f'{TICKET}|new-eight-role-pairs|80|{number}'
    seed = sha256(domain.encode('ascii')).hexdigest()
    rng = Random(int(seed, 16))
    signed, enrolled = [], []
    rank_bytes = bytearray()
    new_keys = set()
    unsigned_axes, signed_axes = set(), set()
    start = perf_counter()
    for draw in range(1, RAW_WRITES + 1):
        ordinal = rng.randrange(frame.total)
        rank_bytes.extend(RNG_PACKING.pack(ordinal))
        if draw % 8192 == 0:
            digest.update(rank_bytes)
            rank_bytes.clear()
        shared, i, j = frame.unrank(ordinal)
        a, z, o = frame.shape_masks[frame.shape_ids[i]]
        b, w, p = frame.shape_masks[frame.shape_ids[j]]
        l, r = frame.parent_ids[i], frame.parent_ids[j]
        if a & b != 1 << shared[0]:
            counts['wrong_measured_overlap'] += 1
            continue
        if frame.cuts[l] & frame.cuts[r]:
            counts['repeated_lower_cut'] += 1
            continue
        counts['eight_distinct'] += 1
        left, right = variants[i], variants[j]
        sides = ((left, parents[l], frame.hidden[l]), (right, parents[r], frame.hidden[r]))
        zero, one = z | w, o | p
        status = preceding.signed_lower(cohorts, sides, zero, one)
        counts[status] += 1
        if status != 'signed_eight':
            continue
        observed = a | b
        verdict = panel.check(observed)
        if verdict['status'] == 'unresolved':
            raise RuntimeError(f'Cannot call the role sample complete: {number=} {draw=} {ordinal=} {i=} {j=} {verdict=}')
        counts['old_panel_' + verdict['status']] += 1
        counts['original_' + verdict.get('cause', 'full')] += 1
        origin = 'role_has_old_missing_word'
        if verdict['status'] == 'full':
            ident = (i, j)
            unsigned_axes.add(observed)
            signed_axes.add((observed, one))
            if ident in already:
                origin = 'repeat_' + already[ident]
            else:
                origin = 'first_new_spelling'
                kind = ''.join(sorted((left.family, right.family)))
                proof = preceding.certificate(draw, kind, shared, i, j, zero, one, variants, parents, cohorts,
                                              f'stream-2-thinned-sixteen-new-{number}', 80)
                preceding.check_positive({'base': cohorts.ref.base, 'n': 80, 'roster_id': 'stream-2-thinned'}, proof)
                enrolled.append({'origin': 'new', 'rank_stream': number, 'draw': draw, 'nominal_rank': ordinal, 'proof': proof})
                new_keys.add(ident)
                counts['new_A_context_live' + str(proof['older_A_closing_intact_sensitivity']['compatible'])] += 1
                already[ident] = f'new_{number}'
            counts[origin] += 1
        signed.append((draw, ordinal, i, j, origin))
    digest.update(rank_bytes)
    require(counts['wrong_measured_overlap'] + counts['repeated_lower_cut'] + counts['eight_distinct'] == RAW_WRITES,
            'Nominal role positions failed to partition')
    require(sum(counts[k] for k in ('no_intact_original', 'some_cut_failed', 'signed_eight')) == counts['eight_distinct'],
            'Signed eight-cause tests failed to partition')
    require(counts['old_panel_full'] + counts['old_panel_missing'] == counts['signed_eight'], 'Original-word tests failed to partition')
    return {'number': number, 'seed_domain': domain, 'seed_sha256_hex': seed, 'nominal_draws': RAW_WRITES,
            'nominal_rank_sha256_le_u64': digest.hexdigest(), 'counts': dict(counts), 'signed_draws': signed,
            'unique_signed_physical_pairs': len({(r[2], r[3]) for r in signed}), 'new_physical_pairs': len(new_keys),
            'distinct_full_unsigned_axes': len(unsigned_axes), 'distinct_full_signed_axes': len(signed_axes),
            'elapsed_seconds': perf_counter()-start}, enrolled


def enroll(output):
    start = perf_counter()
    contract = verified_contract()
    old_frame, old = closed_roles()
    base, n, source_binding, prior_counts = preceding.from_old(2, 'thinned')
    require(n == 80 and len(base) == 165 and preceding.digest(base) == old_frame['base_sha256'],
            'Different original lower')
    donors = preceding.pair_donors(base)
    seen = {key(role['proof']): 'old' for role in old}
    with preceding.Section(base) as board, OriginalScreen(base) as panel:
        sources, source_counts = preceding.first_source_rows(board, donors, tuple(donors), preceding.FirstJoin, preceding.holds_pair)
        parents, parent_counts = preceding.parents_on(preceding.ParentFeasibility(board), sources)
        variants = preceding.variants_on(parents)
        frame = preceding.RankFrame(parents, variants)
        require(frame.total == prior_counts['nominal'] == 413_599_721_228 and len(variants) == old_frame['physical_variants'],
                'The archived physical role order was not reproduced')
        # Verify ID binding for every old role before opening the new rank streams.
        for row in old:
            proof = row['proof']
            for i, side in zip(key(proof), proof['parents'], strict=True):
                variant = variants[i]
                parent = parents[variant.parent]
                require(variant.family == side['family'] and variant.replaced == side['replaced_original']
                        and variant.pins == tuple(map(tuple, side['original_pins']))
                        and parent.cuts == tuple(feed['lower_index'] for leaf in side['first_joins'] for feed in leaf['feeds']),
                        'The listed old role does not match its frozen physical rank')
        constructed = perf_counter()
        print(json.dumps({'phase':'frame_constructed','elapsed_seconds':constructed-start,'nominal_frame':frame.total,
                          'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}), flush=True)
        cohorts = preceding.Cohorts(board)
        epochs, new = [], []
        for epoch in (1, 2):
            ledgers, rows = signed_epoch(epoch, parents, variants, frame, cohorts, panel, seen)
            epochs.append(ledgers)
            new.extend(rows)
            print(json.dumps({'phase':'role_stream_complete','stream':epoch,'counts':ledgers['counts'],
                              'seconds':ledgers['elapsed_seconds']}), flush=True)
        projections = list(panel.panels.values())
    code = (HERE / f for f in ('enroll_roles.py', 'original_projection.py'))
    previous = (OLD_CODE / f for f in ('sample_distance.py','sample_distance_frame.py','sample_distance_panel.py'))
    new.sort(key=lambda row: key(row['proof']))
    data = {'kind':'enrolled_80_name_sixteen_cause_pairs', 'design_revision':DESIGN, 'contract':contract,
            'source': source_binding, 'prior_frame':fingerprint(OLD_FRAME), 'prior_paid':fingerprint(OLD_PAYMENT),
            'inherited_structural_frame':prior_counts, 'implementation': [fingerprint(p) for p in (*code, *previous)],
            'n':n,'base':base,'base_sha256':old_frame['base_sha256'],'lower_held_pairs':len(donors),
            'source_counts':source_counts,'parent_counts':parent_counts,'role_variants':len(variants),'nominal_frame':frame.total,
            'old_roles':old,'new_roles':new,'streams':epochs,'eight_role_original_projections':projections,
            'new_growth_draws':0,'elapsed_seconds':perf_counter()-start,'frame_seconds':constructed-start,
            'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}
    out = write_once(output, data)
    print(json.dumps({'phase':'enrollment_sealed','sha256':out,'old':len(old),'new':len(new),'path':str(output),
                      'elapsed_seconds':data['elapsed_seconds'],'peak_rss_kib':data['peak_rss_kib']}), flush=True)


def main():
    args = ArgumentParser(description=__doc__)
    args.add_argument('--output', type=Path, default=ARTIFACTS/'enrollment.json.gz')
    enroll(args.parse_args().output)


if __name__ == '__main__':
    main()
