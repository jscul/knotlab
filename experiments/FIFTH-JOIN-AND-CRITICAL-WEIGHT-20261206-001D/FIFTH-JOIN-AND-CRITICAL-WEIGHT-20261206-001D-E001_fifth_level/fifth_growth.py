"""Bind the one native continuation through the exact first 640 and 1,280 names."""

from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from time import perf_counter

from fourth_archive import RESULTS, ROOT, file_sha, object_sha, save, saved_lower_input
from lower_frames import Growth, audit


A = 'ROUGH-CLOSING-WEIGHTS-20261206-001A'
CPP = ROOT / 'experiments' / A / f'{A}-E001_closing_weights' / 'accretion.cpp'
PROMPT = f'{A}|accretion|tape_00'
SEED = int.from_bytes(sha256(PROMPT.encode('ascii')).digest()[:8], 'big')
OUT = RESULTS / 'growth/w100-s00-through1280.json.gz'
MASK = (1 << 64) - 1


def stream_words(seed):
    while True:
        seed = (seed + 0x9E3779B97F4A7C15) & MASK
        mixed = (seed ^ (seed >> 30)) * 0xBF58476D1CE4E5B9 & MASK
        mixed = (mixed ^ (mixed >> 27)) * 0x94D049BB133111EB & MASK
        yield mixed ^ (mixed >> 31)


def raw_growth():
    with TemporaryDirectory(prefix='fifth-level-native-') as work:
        executable = Path(work) / 'weighted_accretion'
        compiler = ('c++', '-O3', '-std=c++20', str(CPP), '-o', str(executable))
        run(compiler, cwd=ROOT, check=True)
        binary = file_sha(executable)
        child = run((str(executable), '--weight', '1', '--seed', str(SEED), '--names', '1280',
                     '--prefix', '--replay-receipt'), check=True, capture_output=True)
    return json.loads(child.stdout), sha256(child.stdout).hexdigest(), binary


def exact_replay(raw):
    previous = Growth()
    assert raw['knots'][0] == list(previous.knots[0]) and raw['menus'][0] == [len(previous.fresh), len(previous.close)]
    draw = stream_words(SEED)
    visits, first = [], {}
    history_hash = 0xCBF29CE484222325
    for i, (row, next_menu) in enumerate(zip(raw['knots'], raw['menus'], strict=True)):
        row = tuple(row)
        for name in row:
            history_hash = (history_hash ^ name) * 0x100000001B3 & MASK
        if i == 0:
            continue
        fresh, old = len(previous.fresh), len(previous.close)
        limit = fresh + old
        threshold = (1 << 64) % limit
        words = []
        while not words or words[-1] < threshold:
            words.append(next(draw))
        slot = words[-1] % limit
        if slot < fresh:
            pair = previous.fresh.cards[slot]
            expected = (*pair, len(previous.incident))
            witnesses = [pair]
        else:
            expected = previous.close.cards[slot - fresh]
            # Each distinct closing is one lottery entry and can have multiple payers.
            presenters = [a for a in expected if previous.closing_at.get(a) == expected]
            witnesses = [p for p in combinations(expected, 2) if set(p) & set(presenters) and previous.holders.get(p) == 1]
            assert presenters and witnesses
        assert row == expected and expected in previous.offered_knots()
        previous.write(expected)
        assert next_menu == [len(previous.fresh), len(previous.close)]
        age, n = len(previous.knots), len(previous.incident)
        if n in (320, 640, 1280):
            first.setdefault(n, age)
        visits.append({'writing': age, 'menu': (fresh, old), 'chosen_rank': slot, 'raw_words_hex': [f'{v:016x}' for v in words],
                       'written_new_name': slot < fresh, 'authentic_paying_pairs': witnesses})
    assert len(previous.incident) == raw['names'] == 1280 and len(previous.knots) == raw['writes']
    assert history_hash == raw['write_hash'] and first[1280] == raw['writes']
    checkpoints = {}
    for n, age in first.items():
        base = previous.knots[:age]
        assert {v for r in base for v in r} == set(range(n))
        native = audit(base)
        native.pop('offered_knots')
        checkpoints[n] = {'names': n, 'first_age': age, 'base': base, 'base_sha256': object_sha(base), 'native_audit': native}
        if n <= 640:
            archived = saved_lower_input(100, n)
            assert tuple(archived.rows) == tuple(base)
            checkpoints[n]['identical_archived_hash'] = archived.source['base_sha256']
    return checkpoints, visits


def main():
    assert SEED == 13610407788679412779 and not OUT.exists()
    start = perf_counter()
    raw, digest, binary = raw_growth()
    checkpoints, visits = exact_replay(raw)
    save(OUT, {'seed': SEED, 'seed_spelling': PROMPT, 'weight': [1, 1], 'native_start': (0, 1, 2),
               'cpp_sha256': file_sha(CPP), 'executable_sha256': binary, 'raw_output_sha256': digest,
               'terminal_raw_write_hash': raw['write_hash'], 'checkpoints': checkpoints, 'raw_receipts': visits,
               'seconds': perf_counter()-start})
    print(OUT, file_sha(OUT), [(n, x['first_age'], x['base_sha256']) for n, x in checkpoints.items()], flush=True)


if __name__ == '__main__':
    main()
