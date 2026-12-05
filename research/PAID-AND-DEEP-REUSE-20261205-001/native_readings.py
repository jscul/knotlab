"""Run the canonical forgetting check on source and endpoint tables of the sealed studies."""
from itertools import product
from pathlib import Path
import gzip
import json
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'artifacts' / HERE.name / (HERE.name + '-E001_two_arms')
env = {**os.environ, 'PYTHONPATH': str(ROOT/'tools')}


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix=='.gz' else data)


def native(axes, words, contact):
    symbols = [f'v{i}' for i in range(4)]
    denied = [''.join(w) for w in product('01',repeat=4) if ''.join(w) not in words]
    cnf = ';'.join(' '.join(('~' if x=='1' else '')+v for x,v in zip(w,symbols,strict=True)) for w in denied)
    args = [sys.executable,'-B','-m','knotlab','check','--cnf',cnf,'--loops',
            *(v for i,v in enumerate(symbols) if i!=contact),'--contact',symbols[contact],'--erasure','forgetting','--json']
    audit=json.loads(subprocess.check_output(args,env=env,cwd=ROOT))
    perm=[audit['variables'].index(v) for v in symbols]
    assert sorted(''.join(w[i] for i in perm) for w in audit['allowed'])==sorted(words)
    assert audit['is_knot'] and audit['coexistence'] and audit['invisible_in_parts']
    return {'names':axes,'contact':axes[contact], 'missing':denied,'result':audit}


def main():
    result=[]
    for e in read(OUT/'enrollment-summary.json')['groups']:
        arm,i=e['arm'],e['group']
        if e['selected']:
            source=read(OUT/'source-control'/f'{arm}-{i}.json.gz')['source']
            result.append(dict(arm=arm,group=i,birth=source['source_birth'],role='source',
                               **native(source['quartet'],source['after_words'],3)))
    for file in sorted((OUT/'later-readings').glob('*.gz')):
        record=read(file)
        summary=record['summary']
        for birth in record['readings']:
            for loss in birth['candidates']:
                if loss['after_is_knot']:
                    result.append(dict(arm=summary['arm'],group=summary['group'],birth=birth['birth'],role='later',
                                       **native(loss['axes'],loss['after_words'],loss['replaced_slot'])))
    with (HERE/'native_readings.json').open('x') as stream:
        json.dump(result,stream,indent=2)
        stream.write('\n')
    print(len(result),'source and downstream relations checked')


if __name__=='__main__':
    main()
