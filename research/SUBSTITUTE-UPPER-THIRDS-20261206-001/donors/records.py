"""Access or losslessly bundle the individually issued paid certificates by source and position."""

import argparse
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
GROUPS = ('cases','alternate','transported')
EXAMPLES = {
    'cases/47-08-022.json.gz', 'cases/139-04-020.json.gz',
    'alternate/47-04-022.json.gz', 'transported/139-14-129.json.gz',
}


def bundle_for(path):
    return HERE/'receipts'/f"{path.parent.name}-{'-'.join(path.name.split('-')[:2])}.jsonl.gz"


@lru_cache(maxsize=6)
def bundled(container):
    if not container.is_file():
        return {}
    with gzip.open(container,'rt') as stream:
        return {r['file']:r for r in map(json.loads,stream)}


def frame(path):
    return bundled(bundle_for(path)).get(path.name)


def exists(path):
    return path.is_file() or frame(path) is not None


def read(path):
    if path.is_file():
        with gzip.open(path,'rt') as stream:
            return json.load(stream)
    return frame(path)['receipt']


def paths(group):
    loc=HERE/group
    names={p.name for p in loc.glob('*.json.gz')}
    for receipt in sorted((HERE/'receipts').glob(f'{group}-*.jsonl.gz')):
        names.update(bundled(receipt))
    return [loc/name for name in sorted(names)]


def pack():
    totals={}
    for group in GROUPS:
        targets={}
        for p in sorted((HERE/group).glob('*.json.gz')):
            targets.setdefault(bundle_for(p),[]).append(p)
        for container,source in targets.items():
            if container.exists():
                previous=bundled(container)
                for p in source:
                    if sha256(p.read_bytes()).hexdigest()!=previous[p.name]['original_gzip_sha256']:
                        raise ValueError(f'Archive and working receipt differ for {p}')
                continue
            container.parent.mkdir(parents=True,exist_ok=True)
            lines=[]
            for p in source:
                encoded=p.read_bytes()
                raw=gzip.decompress(encoded)
                assert json.dumps(json.loads(raw),separators=(',',':')).encode()==raw
                assert gzip.compress(raw,compresslevel=4,mtime=0)==encoded
                prefix=json.dumps({'file':p.name,'original_gzip_sha256':sha256(encoded).hexdigest()},separators=(',',':')).encode()
                lines.append(prefix[:-1]+b',"receipt":'+raw+b'}\n')
            compressed=gzip.compress(b''.join(lines),compresslevel=7,mtime=0)
            assert len(compressed)<8*1024*1024
            container.write_bytes(compressed)
            # Verify every archived scientific file bit for bit before coalescing
            # the working copies, including original floating-point spellings.
            restored=bundled(container)
            assert len(restored)==len(source)
            for p in source:
                r=restored[p.name]
                raw=json.dumps(r['receipt'],separators=(',',':')).encode()
                regenerated=gzip.compress(raw,compresslevel=4,mtime=0)
                assert regenerated==p.read_bytes()
                assert sha256(regenerated).hexdigest()==r['original_gzip_sha256']
            totals[container.name]=(len(source),len(compressed),sha256(compressed).hexdigest())
            for p in source:
                if str(p.relative_to(HERE)) not in EXAMPLES:
                    p.unlink()
    print(json.dumps(totals,indent=2))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pack',action='store_true')
    ap.add_argument('--show',nargs=4,metavar=('GROUP','ORIGINALS','BIRTH','THIRD'))
    args=ap.parse_args()
    if args.pack:pack()
    elif args.show:
        g,n,age,t=args.show
        assert g in GROUPS
        p=HERE/g/f'{int(n)}-{int(age):02d}-{int(t):03d}.json.gz'
        print(json.dumps(read(p),indent=2))
    else:ap.error('choose --pack or --show')


if __name__=='__main__':main()
