"""The fixed finite bank of individually free eight-cause original readings."""

from collections import Counter
from hashlib import sha256
from math import comb
from random import Random
from struct import Struct
from time import perf_counter

from earlier import (
    Cohorts, Limits, OriginalScreen, RankFrame, Section, TICKET, certificate, signed_context, signed_lower,
)


NOMINAL = 2_000_000
PER_BIN = 2_048


def seed_for(token):
    return int.from_bytes(sha256(token.encode('ascii')).digest(), 'big')


def draw_banks(frame, cell, *, nominal=NOMINAL, per_bin=PER_BIN):
    rng = Random(seed_for(f'{TICKET}|eight-roles|{cell}|nominal'))
    if frame.total:
        for slot in range(nominal):
            yield ('nominal', None, slot, rng.randrange(frame.total))
    cursor = 0
    for key, members, end in zip(frame.keys, frame.members, frame.ends, strict=True):
        count = comb(len(members), 2)
        rng = Random(seed_for(f'{TICKET}|eight-roles|{cell}|public|{key[0]},{key[1]}'))
        ranks = range(count) if count <= per_bin else (rng.randrange(count) for _ in range(per_bin))
        for slot, local in enumerate(ranks):
            yield ('public', key, slot, cursor + local)
        cursor = end


def read_bank(lower, parents, variants, *, nominal=NOMINAL, per_bin=PER_BIN):
    start = perf_counter()
    frame = RankFrame(parents, variants)
    counts, per_public = {'nominal': Counter(), 'public': Counter()}, {}
    participants = {}
    stream_digest = sha256()
    uint64 = Struct('<Q')
    assert frame.total < 1 << 64
    entries = bytearray()
    limits = Limits(first_words=32, resolution_pairs=30_000, resolution_clauses=15_000, exact_words=4_096)
    with Section(lower.rows) as board, OriginalScreen(lower.rows, limits) as projection:
        cohort = Cohorts(board)
        for order, (arm, public, local, rank) in enumerate(draw_banks(frame, lower.name, nominal=nominal, per_bin=per_bin), 1):
            tally = counts[arm]
            tally['slots'] += 1
            audit = per_public.setdefault(public, Counter()) if public is not None else None
            if audit is not None:
                audit['slots'] += 1
            entries.extend(uint64.pack(rank))
            if len(entries) >= 65536:
                stream_digest.update(entries)
                entries.clear()
            root, i, j = frame.unrank(rank)
            assert public is None or root == public
            m1, z1, o1 = frame.shape_masks[frame.shape_ids[i]]
            m2, z2, o2 = frame.shape_masks[frame.shape_ids[j]]
            if m1 & m2 != 1 << root[0]:
                tally['not_exactly_one_common_measured_public'] += 1
                continue
            p, q = frame.parent_ids[i], frame.parent_ids[j]
            if frame.cuts[p] & frame.cuts[q]:
                tally['repeated_cause'] += 1
                continue
            tally['structural'] += 1
            z, o = z1 | z2, o1 | o2
            sides = ((variants[i], parents[p], frame.hidden[p]), (variants[j], parents[q], frame.hidden[q]))
            status = signed_lower(cohort, sides, z, o)
            tally[status] += 1
            if status != 'signed_eight':
                continue
            if audit is not None:
                audit['signed_eight'] += 1
            assert (m1 | m2).bit_count() <= 13
            reading = projection.check(m1 | m2)
            grade = reading['status']
            tally[f'individual_original_{grade}'] += 1
            if grade != 'full':
                continue
            if audit is not None:
                audit['individual_original_full'] += 1
            if (i, j) in participants:
                tally['duplicate_physical_individual'] += 1
                continue
            kind = ''.join(sorted((variants[i].family, variants[j].family)))
            proof = certificate(order, kind, root, i, j, z, o, variants, parents, cohort, lower.name, lower.n)
            proof['original_projection'] = reading
            proof['A_old_context_both_signs_live'] = signed_context(cohort, sides, z, o)
            participants[i, j] = {'proof': proof, 'first_observed_in': [arm, public, local, rank]}
    stream_digest.update(entries)
    for count in counts.values():
        assert count['slots'] == count['structural'] + count['not_exactly_one_common_measured_public'] + count['repeated_cause']
        assert count['signed_eight'] == sum(v for k, v in count.items() if k.startswith('individual_original_'))
    banks = {
        'nominal_policy': 'iid uniform with replacement over the inherited nominal rank frame',
        'per_public_policy': 'exhaust short bins, iid uniform within longer bins',
        'nominal_seed_spelling': f'{TICKET}|eight-roles|{lower.name}|nominal',
        'public_seed_spelling': f'{TICKET}|eight-roles|{lower.name}|public|name,sign',
        'rank_digest_little_endian_uint64_each_draw': stream_digest.hexdigest(),
        'full_nominal_size': frame.total,
        'per_public': [{'public': key, 'frame_size': comb(len(mem), 2), 'slots_and_admissions': dict(per_public[key])}
                       for key, mem in zip(frame.keys, frame.members, strict=True)],
        'counters': counts,
        'unique_physical_original_full': len(participants),
        'distinct_original_full_measurements': len({tuple(r['proof']['original_projection']['axes']) for r in participants.values()}),
        'seconds': perf_counter() - start,
    }
    return banks, [participants[key] for key in sorted(participants)]
