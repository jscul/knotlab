"""Count every source-valid choice of original pins using the sealed whole-input tables."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'artifacts' / HERE.parent.name / HERE.name
UPPER = ROOT / 'artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses/context.json'
SOURCE_REVISION = '22e55d0150f347ca06f7a7d7a5a1461477e73ae0'
UPPER_REVISION = '6026234f43b1290701cfedabf5855bef6f6b1bc6'
ORIGINALS = (1 << 27) - 1


def sealed_json(path, revision):
    raw = subprocess.check_output(['git', 'show', f'{revision}:{path.relative_to(ROOT)}'], cwd=ROOT)
    if path.suffix == '.gz':
        raw = gzip.decompress(raw)
    return json.loads(raw)


def collect_subsets(flags, width):
    """After bit k, every entry includes all subchoices on the first k+1 names."""
    for bit in range(width):
        half = 1 << bit
        blocks = flags.reshape(-1, 2 * half)
        blocks[:, half:] |= blocks[:, :half]


def pack(value, names):
    return sum(((value >> name) & 1) << i for i, name in enumerate(names))


def reverse_mask(mask, size):
    return sum(((mask >> i) & 1) << (size - 1 - i) for i in range(size))


def count():
    roster = sealed_json(OUT / 'actual/source_roster.json', SOURCE_REVISION)
    source = sealed_json(OUT / 'actual/source_states.json.gz', SOURCE_REVISION)
    upper = sealed_json(UPPER, UPPER_REVISION)
    assert upper['triple_order'] == [157, 75, 156]
    anchor, other = roster['anchors']
    assert anchor ^ other == ORIGINALS and roster['licensed_signs'] == [1, 0]
    source_masks = dict(source['stages'][1]['original_masks'])
    assert source['stages'][1]['age'] == 397
    before = {w: old for w, old, new in upper['all_original_rows_before_and_after_3bit_masks']}
    for w, old, new in upper['all_original_rows_before_and_after_3bit_masks']:
        assert old & 0x7e == new and before[w ^ ORIGINALS] == reverse_mask(old, 8)
    for w, mask in source_masks.items():
        assert source_masks[w ^ ORIGINALS] == reverse_mask(mask, 2)

    mandatory = ORIGINALS
    for row in roster['ranked_minima']:
        mandatory &= row['mask']
    fixed = [i for i in range(27) if mandatory >> i & 1]
    optional = [i for i in range(27) if not mandatory >> i & 1]
    # A one-name counterexample makes that pin necessary even without the list of minima.
    for name in fixed:
        assert source_masks[anchor ^ (1 << name)] & 1

    # Index by which optional coordinates have been freed. Bits 0..3 mark
    # partner pairs in the 157=1 bin. Bit 4 marks an opposite source value.
    flags = np.zeros(1 << len(optional), dtype=np.uint8)
    for word, source_mask in source_masks.items():
        difference = anchor ^ word
        if difference & mandatory:
            continue
        partner_mask = before.get(word, 0) >> 4
        flags[pack(difference, optional)] |= partner_mask | (16 if source_mask & 1 else 0)
    collect_subsets(flags, len(optional))
    counts = [0] * 32
    for start in range(0, len(flags), 1 << 18):
        chunk = np.bincount(flags[start:start + (1 << 18)], minlength=32)
        counts = [a + int(b) for a, b in zip(counts, chunk, strict=True)]
    assert sum(counts[:16]) == roster['all_source_valid_supports']
    eligible_ranks = [row['rank'] for row in roster['ranked_minima']
                      if flags[pack(ORIGINALS ^ row['mask'], optional)] == 15]
    # The previous study independently identified the word differing only at
    # original 14. It realizes all four partner pairs on the same holder sign.
    neighbor = anchor ^ (1 << 14)
    assert source_masks[neighbor] == 2 and before[neighbor] >> 4 == 15
    half = 1 << optional.index(14)
    by_14 = flags.reshape(-1, 2 * half)
    split = {}
    for label, group in [('pinned', by_14[:, :half]), ('free', by_14[:, half:])]:
        split[label] = {'source_valid': int(np.count_nonzero(group < 16)),
                        'eligible': int(np.count_nonzero(group == 15))}
    assert split['free']['source_valid'] == split['free']['eligible']
    assert sum(item['eligible'] for item in split.values()) == counts[15]
    return {
        'source_revision': SOURCE_REVISION, 'upper_revision': UPPER_REVISION,
        'source_roster_sha256': sha256((OUT / 'actual/source_roster.json').read_bytes()).hexdigest(),
        'upper_input_table_sha256': sha256(UPPER.read_bytes()).hexdigest(),
        'mandatory_pins': fixed, 'optional_pins': optional, 'total_pin_choices': 1 << 27,
        'source_valid_pin_choices': sum(counts[:16]), 'eligible_pin_choices': counts[15],
        'eligible_minimal_ranks': eligible_ranks,
        'pin_14_comparison': split, 'opportunity_witness_original': hex(neighbor),
        'partner_pairs_before_446_on_the_157_equals_1_bin': [
            {'pairs': [format(i, '02b') for i in range(4) if mask >> i & 1], 'source_valid_pin_choices': n}
            for mask, n in enumerate(counts[:16]) if n],
        'method': 'Subset unions of complete original words, reversed literally on the complementary bin. All source-valid choices must retain the two single-name counterexamples. Eligibility counts choices of pins on this one history.',
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    if parser.parse_args().pilot:
        from time import perf_counter
        started = perf_counter()
        collect_subsets(np.zeros(1 << 20, dtype=np.uint8), 20)
        print(f'20 optional names in {perf_counter() - started:.4f} s; full pass has 25 optional names.')
    else:
        result = count()
        path = OUT / 'pin_choices.json'
        data = json.dumps(result, indent=2) + '\n'
        if path.exists() and path.read_text() != data:
            raise ValueError(f'Replay disagrees with {path}')
        path.write_text(data)
        print({k: result[k] for k in ('mandatory_pins', 'source_valid_pin_choices', 'eligible_pin_choices',
                                       'partner_pairs_before_446_on_the_157_equals_1_bin')})
