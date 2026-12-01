"""Select every saved stage from fresh, expanded lower inventories."""

import argparse
import gzip
import json
from pathlib import Path

from crossing_run import archive_metadata, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path, nargs='+')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    target = {key for key, metadata in archive_metadata().items() if metadata[7]}
    seen = set()
    with gzip.open(args.output,'wt',compresslevel=4) as out:
        for path in args.inputs:
            for row in records(path):
                refs = [tuple(r) for r in row['refs'] if tuple(r) in target]
                if not refs:
                    continue
                if seen & set(refs):
                    raise ValueError('Duplicated saved-stage reference.')
                seen.update(refs)
                row['refs'] = refs
                out.write(json.dumps(row,separators=(',',':'))+'\n')
    if seen != target:
        raise ValueError(f'{len(target - seen)} saved stages are missing.')
    print(f'{len(seen)} saved stage appearances')


if __name__ == '__main__':
    main()
