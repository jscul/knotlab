"""Run the frozen nine-cell original and route inventory in the shared runner."""

from hashlib import sha256
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from earlier import ARTIFACTS, ROOT, Lower, file_sha, object_sha, read, save
from directed_cost import DirectedCosts
from local_sources import inventory
from pair_bank import score_pairs
from role_bank import read_bank


TAPE = 0
WEIGHTS = (100, 374, 800)
SIZES = (160, 320, 640)
A = 'ROUGH-CLOSING-WEIGHTS-20261206-001A'
PREFIXES = ROOT / 'artifacts' / A / f'{A}-E001_closing_weights' / 'prefixes'
INDEX = PREFIXES / 'index.json'
SEED_SPELLING = f'{A}|accretion|tape_{TAPE:02d}'
SEED = int.from_bytes(sha256(SEED_SPELLING.encode('ascii')).digest()[:8], 'big')


def paths(case_id):
    target = ARTIFACTS / 'sources'
    return target / f'{case_id}-bank.json.gz', target / f'{case_id}-pairs.json.gz'


def lower_input(weight, size):
    from lower_frames import Growth, audit

    expected_weight = {100: (1, 1), 374: (187, 50), 800: (8, 1)}[weight]
    path = PREFIXES / f'w{weight:03d}_s{TAPE:02d}.json.gz'
    binding = read(INDEX)
    row, = [x for x in binding if x['file'] == path.name]
    digest = file_sha(path)
    assert row['compressed_sha256'] == digest
    assert (row['weight'], row['tape'], row['seed'], row['names']) == (weight, TAPE, SEED, 640)
    tape = read(path)
    births = tuple(map(tuple, tape['knots']))
    assert (tape['weight_hundredths'], tape['seed_id'], tape['seed_integer'], tape['names']) == (weight, TAPE, SEED, 640)
    assert row['knots_sha256'] == tape['knots_sha256'] == object_sha(births)
    assert births[0] == (0, 1, 2) and births[-1][-1] == 639 and row['knots'] == len(births)
    first = next(age for age, row in enumerate(births, 1) if row[-1] == size - 1)
    rows = births[:first]
    assert {x for row in rows for x in row} == set(range(size))
    source = {
        'path': str(path.relative_to(ROOT)), 'sha256': digest,
        'index': str(INDEX.relative_to(ROOT)), 'index_sha256': file_sha(INDEX),
        'weight': expected_weight, 'tape': TAPE, 'seed': SEED, 'seed_spelling': SEED_SPELLING,
        'first_appearing_name_count_age': first, 'exact_lower_knot_count': len(rows),
        'base_sha256': object_sha(rows),
    }
    checked = audit(rows)
    offers = checked.pop('offered_knots')
    assert checked['names'] == size and offers == Growth.replay(rows).offered_knots()
    source['native_lower_physical_replay'] = checked
    return Lower(f'w{weight:03d}-n{size}', size, rows, tuple(range(size)), source)


def cases():
    for weight in WEIGHTS:
        for size in SIZES:
            yield f'w{weight:03d}-n{size}', (weight, size)


def setup(params):
    assert params.get('phase', 'source') == 'source'


def run(case_id, payload):
    began = perf_counter()
    roster = lower_input(*payload)
    assert roster.name == case_id
    banks_path, pairs_path = paths(case_id)
    if banks_path.exists():
        saved = read(banks_path)
        assert saved['base_sha256'] == roster.source['base_sha256'] and saved['source_receipt']['sha256'] == roster.source['sha256']
        census, bank, roles = saved['inventory'], saved['bank'], saved['roles']
        geometry = DirectedCosts(roster.rows)
    else:
        assert not pairs_path.exists()
        geometry, _, parents, variants, census = inventory(roster.rows)
        bank, roles = read_bank(roster, parents, variants)
        del parents, variants
        save(banks_path, roster.document() | {'inventory': census, 'bank': bank, 'roles': roles})
    bank_sha = file_sha(banks_path)
    if pairs_path.exists():
        pair_result = read(pairs_path)
        assert pair_result['bank_artifact_sha256'] == bank_sha
    else:
        pair_result = score_pairs(geometry, roster, roles)
        save(pairs_path, roster.document() | {'bank_artifact_sha256': bank_sha, **pair_result})
    return {'first_lower_age': roster.source['first_appearing_name_count_age'],
            'source_receipt': roster.source, 'inventory': census, 'inner_counts': bank['counters'],
            'within_bank_pairs': pair_result['exact_within_bank_structural_count'],
            'outer_outcomes': pair_result['outcomes'], 'fixed_upper_search_positions': pair_result['fixed_upper_search_positions'],
            'bank_sha256': bank_sha, 'pairs_sha256': file_sha(pairs_path),
            'peak_rss_kib': getrusage(RUSAGE_SELF).ru_maxrss, 'seconds': perf_counter() - began}
