"""Reproduce all registered measurements with the archived input tapes."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
from itertools import combinations
import resource
from time import perf_counter

from balls import Roster, controls, step_panel
from logical import first_prefix, small_bonds, sampled_words, clipped_bonds, knotlab_receipt, pressure_control

HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / 'ROUGH-WEAVE-20261206-001A' / 'samples'
SIZES = (256, 1024, 4096, 16384, 65536)


def compact(value):
    return json.dumps(value, separators=(',', ':'), allow_nan=False).encode()


def outfile(path, result):
    payload = compact(result)
    path.write_bytes(gzip.compress(payload, compresslevel=6, mtime=0))
    return {'file':path.name, 'json_sha256':sha256(payload).hexdigest(),
            'compressed_sha256':sha256(path.read_bytes()).hexdigest()}


def tape(data, tid):
    rows = data['knots']
    assert data['knots_sha256'] == sha256(compact(rows)).hexdigest()
    small = {}
    if tid < 8:
        for n in (8,10,12):
            prefix = first_prefix(rows, n)
            if prefix is not None:
                small[n] = small_bonds(prefix, n, tid == 0 and n == 8)
            else:
                small[n] = {'not_reached':True}
    panels = {}
    sizes = [size for size in SIZES if size <= len(rows)]
    if len(rows)<SIZES[-1] and len(rows) not in sizes:
        sizes.append(len(rows))
    for size in sizes:
        s = Roster(rows[:size])
        row = {'structural':s.structural()}
        if size <= 16384 or tid < 4:
            row['steps'] = step_panel(s, tid)
        if tid < 4:
            # Three individually identifiable seed names and the first four
            # uniformly hash-ranked grown names. Their total populations differ.
            row['bond3_by_root'] = {}
            for root in [0,1,2,*row['steps']['root_ids']['grown'][:4]]:
                row['bond3_by_root'][root] = clipped_bonds(s,root)
            if size<=16384 and len(rows)>=size and size in SIZES:
                row['independent_sat'] = sampled_words(s,tid,size)
        panels[size] = row
    return {'seed_id': tid, 'source':data['knots_sha256'], 'stop':data['stop'],
            'sizes':panels, 'small_complete_rosters':small}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=HERE/'receipts')
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    indexed = json.loads((INPUT/'index.json').read_text())
    assert [rec['seed_id'] for rec in indexed] == list(range(16))
    hashes = []
    times = []
    for rec in indexed:
        start = perf_counter()
        buf = (INPUT/rec['file']).read_bytes()
        assert sha256(buf).hexdigest() == rec['compressed_sha256']
        data = json.loads(gzip.decompress(buf))
        assert data['schema']=='time-ordered-ternary-knots-v1' and data['seed_id']==rec['seed_id']
        if rec['seed_id'] == 0:
            first_eight = first_prefix(data['knots'], 8)
        result = tape(data,rec['seed_id'])
        hashed = outfile(args.out/f"tape_{rec['seed_id']:02d}.json.gz",result)
        hashes.append(hashed)
        elapsed = perf_counter()-start
        times.append(elapsed)
        print(f"{rec['seed_id']:02d} {elapsed:.3f}s {hashed['json_sha256'][:12]}",flush=True)
    unwritten = next(t for t in combinations(range(8), 3) if list(t) not in first_eight)
    check = {'known_controls':controls(), 'four_closed_knots_control':pressure_control(),
             'canonical_six_word_check':knotlab_receipt(),
             'whole_eight_name_written_check':knotlab_receipt(first_eight),
             'whole_eight_name_unwritten_check':knotlab_receipt(first_eight, unwritten)}
    hashes.append(outfile(args.out/'controls.json.gz',check))
    record = {'sources_index_sha256':sha256((INPUT/'index.json').read_bytes()).hexdigest(),'receipts':hashes,
              'seconds_by_tape':times,'max_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (args.out/'index.json').write_text(json.dumps(record,indent=2)+'\n')


if __name__ == '__main__':
    main()
