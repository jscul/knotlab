"""Bind the matched lower rosters to their original physical growth records."""

from dataclasses import dataclass
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROUGH = ROOT / 'research/ROUGH-WEAVE-20261206-001A'
SIZE_EPIC = 'GROWN-LOWER-SUPPLY-20261206-001'
B_FAMILY = f'{SIZE_EPIC}B-E001_size_and_supply'
D_FAMILY = f'{SIZE_EPIC}D-E001_older_words'
B_ART = ROOT / 'artifacts' / f'{SIZE_EPIC}B' / B_FAMILY
D_ART = ROOT / 'artifacts' / f'{SIZE_EPIC}D' / D_FAMILY

startup_path = sys.path[:]
try:
    sys.path.insert(0, str(ROUGH))
    from accretion import Growth, audit
finally:
    sys.path[:] = startup_path


def file_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def object_sha(obj):
    return sha256(json.dumps(obj, separators=(',', ':')).encode('ascii')).hexdigest()


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def save(path, document):
    path.parent.mkdir(parents=True, exist_ok=True)
    scratch = path.with_name(path.name + '.partial')
    if path.suffix == '.gz':
        with scratch.open('wb') as stream:
            with gzip.GzipFile(filename='', fileobj=stream, mode='wb', mtime=0) as file:
                for part in json.JSONEncoder(separators=(',', ':'), ensure_ascii=True).iterencode(document):
                    file.write(part.encode('ascii'))
    else:
        scratch.write_text(json.dumps(document, indent=2, ensure_ascii=True) + '\n', encoding='ascii')
    scratch.replace(path)


@dataclass(frozen=True, slots=True)
class Lower:
    name: str
    n: int
    rows: tuple
    physical_names: tuple
    source: dict

    def document(self):
        return {'roster_id': self.name, 'n': self.n, 'base': self.rows,
                'base_sha256': object_sha(self.rows), 'source_receipt': self.source}


def compact_lower(raw):
    physical = tuple(sorted({v for t in raw for v in t}))
    put = {old: i for i, old in enumerate(physical)}
    rows = tuple(tuple(put[v] for v in row) for row in raw)
    assert len(set(rows)) == len(rows) and all(tuple(sorted(set(row))) == row and len(row) == 3 for row in rows)
    return rows, physical


@lru_cache(maxsize=2)
def rough_tape(index):
    source = ROUGH / 'samples/index.json'
    entry = read(source)[index]
    path = source.parent / entry['file']
    assert entry['seed_id'] == index and path.name == f'seed_{index:02d}.json.gz'
    assert file_sha(path) == entry['compressed_sha256']
    tape = read(path)
    for key in ('seed_id', 'seed_input', 'seed_sha256', 'knots_sha256'):
        assert tape[key] == entry[key]
    assert object_sha(tape['knots']) == entry['knots_sha256']
    return tape, path, entry


def rough_lower(index, size):
    tape, path, entry = rough_tape(index)
    seen = set()
    first = None
    last = None
    for birth, knot in enumerate(tape['knots'], 1):
        seen.update(knot)
        if len(seen) == size:
            if first is None:
                first = birth
            last = birth
        if len(seen) > size:
            break
    assert first is not None and last is not None
    original, names = compact_lower(tape['knots'][:first])
    assert names == tuple(range(size))
    paid = Growth.replay(original)
    proof = audit(original)
    same_menu = proof.pop('offered_knots')
    assert same_menu == paid.offered_knots() and proof['names'] == size
    return Lower(f'rough-{index:02d}-{size}', size, original, names, {
        'path': str(path.relative_to(ROOT)), 'sha256': entry['compressed_sha256'],
        'seed_id': index, 'seed_sha256': entry['seed_sha256'], 'registered_births_from_seed_including_seed': first,
        'first_prefix_with_n': first, 'last_prefix_with_n': last, 'chosen': 'first_exact_name_count',
        'physical_name_for_original_index': names, 'lower_rule_replayed': True, 'terminal_lower_check': proof,
    })


def dense_lower(size, *, age=None):
    assert size in (47, 80, 81)
    stream = 2 if size == 80 else 0
    source = B_ART / f'growth-{stream}.json'
    record = read(source)
    if size == 47:
        keep = 140 if age is None else age
        rows, physical = compact_lower(record['all_retained_raw_knots'][:keep])
        first, last = 138, 142
        assert first <= keep <= last and len(physical) == 47
        status = 'paid_witness_prefix' if keep == 140 else 'chronological_control_within_47_names'
    else:
        assert age is None
        snap, = (s for s in record['snapshots'] if s['target_sizes'] == ['thinned'])
        rows = tuple(map(tuple, snap['roster']))
        physical = tuple(snap['physical_name_for_original_index'])
        keep = snap['birth_count']
        assert object_sha(rows) == snap['roster_sha256'] and len(physical) == size == snap['original_n']
        first = last = None
        status = 'sealed_thinned_lower'
    return Lower(f'dense-{size}' if age is None else f'dense-{size}-b{age}', size, rows, physical, {
        'path': str(source.relative_to(ROOT)), 'sha256': file_sha(source), 'stream': stream, 'seed': record['seed'],
        'birth_count': keep, 'chosen': status, 'first_prefix_with_n': first, 'last_prefix_with_n': last,
        'physical_name_for_original_index': physical,
    })
