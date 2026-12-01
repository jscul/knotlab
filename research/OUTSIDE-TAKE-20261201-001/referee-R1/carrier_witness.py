"""Truth-table certificate for a strict reading with alternative sufficient sets of laws."""
import argparse
import gzip
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLOCKS = ((1,3,8), (2,6,9), (0,7,10))


def mask(xs):
    return sum(1 << i for i in xs)


def check(row, blocks, state_limit=None):
    laws = row['stage']
    n = max(x for law in laws for x in law) + 1
    law_bits = [mask(k) for k in laws]
    block_bits = [mask(k) for k in blocks]
    assert all((k & b).bit_count() <= 1 for k in law_bits for b in block_bits)
    assert (block_bits[0] | block_bits[1] | block_bits[2]).bit_count() == 9
    distribution = Counter()
    images = [set() for _ in laws]
    for state in range(min(1 << n, state_limit or (1 << n))):
        fails = sum(1 << i for i, k in enumerate(law_bits) if state & k in (0, k))
        word = ''.join('1' if (state & b).bit_count() >= 2 else '0' for b in block_bits)
        distribution[fails, word] += 1
        if fails == 0:
            for i, k in enumerate(law_bits):
                images[i].add((state & k, word))
    counts = lambda subset: {word: sum(v for (bad,w),v in distribution.items() if w == word and not bad & subset)
                             for word in [format(i,'03b') for i in range(8)]}
    subsets = range(1 << len(laws))
    zeros = {s: sum(v for (bad,w),v in distribution.items() if w == '000' and not bad & s) for s in subsets}
    full = (1 << len(laws)) - 1
    needed = [i for i in range(len(laws)) if zeros[full ^ (1 << i)]]
    minimal = [s for s in subsets if not zeros[s] and all(zeros[s ^ (1 << i)] for i in range(len(laws)) if s >> i & 1)]
    ambiguous = sum(any((u & k) == (v & k) and a[j] != b[j] for u,a in im for v,b in im)
                    for j in range(3) for k,im in zip(law_bits,images))
    return {'law numbers start at zero':laws, 'start knots':row['n_start'], 'blocks':blocks,
            'full stage words':counts(full), 'ambiguous single-knot comparisons':ambiguous,
            'comparisons tried':3*len(laws), 'individually needed laws':needed, 'words under just these laws':counts(mask(needed)),
            '000 counts on deleting each law':[zeros[full ^ (1 << i)] for i in range(len(laws))],
            'inclusion-minimal sufficient sets':[[i for i in range(len(laws)) if s >> i & 1] for s in minimal]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    a=p.parse_args()
    path = HERE / 'stages.jsonl.gz'
    with gzip.open(path,'rt') as stream:
        row=next(r for line in stream if (r:=json.loads(line))['form']=='MO' and r['start']==2030 and r['round']==2)
    if a.pilot:
        print(check(row, BLOCKS, state_limit=128)['full stage words'])
        return
    result=check(row,BLOCKS)
    assert result['individually needed laws']==[0,1,3,7]
    assert result['ambiguous single-knot comparisons']==result['comparisons tried']
    assert result['full stage words']['000']==result['full stage words']['111']==0
    assert min(v for w,v in result['full stage words'].items() if w not in ('000','111'))>0
    assert result['words under just these laws']['000']>0
    (HERE/'carrier_witness.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
