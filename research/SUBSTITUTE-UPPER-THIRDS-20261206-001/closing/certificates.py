"""Reproduce the already identified positive rows and store all their paid arms."""

from argparse import ArgumentParser
from collections import Counter
import gzip
import json
from time import perf_counter

from pysat.solvers import Minisat22

from elementary import audit
from immediate import HERE, PREVIOUS, prior, readout, save


def read(path):
    data=path.read_bytes()
    if path.suffix=='.gz':
        data=gzip.decompress(data)
    return json.loads(data)


def certify(source,meta):
    n,age=source.n,meta['age']
    enrolled=read(HERE/f'two-cause-{n}-{age}.json.gz')['rows']
    secondary=HERE/f'earlier-constituent-{n}-{age}.json'
    if secondary.is_file():
        extra=read(secondary)
        assert extra['candidates'] and extra['z']==145
        found=next(r for r in enrolled if r['z']==145)
        assert not found['candidates']
        enrolled[enrolled.index(found)]=extra
    inside=Counter()
    unresolved=[]
    start=perf_counter()
    path=HERE/f'paid-{n}-{age}.jsonl.gz'
    with open(path,'wb') as file, gzip.GzipFile(fileobj=file,mode='wb',filename='',mtime=0,compresslevel=4) as out, Minisat22(bootstrap_with=readout.cnf(source.base)) as original:
        for row in enrolled:
            z=row['z']
            side='reference' if z==meta['intended_old_third'] else 'original' if z<n else 'upper_born'
            inside[side+'_enrolled']+=1
            signed=tuple(readout.lit(v,bit) for v,bit in (*row['left_original_literals'],*row['right_original_literals']))
            feasible=original.solve(assumptions=signed)
            if not row['candidates']:
                if not feasible:
                    inside[side+'_fixed_original_incompatible']+=1
                else:
                    inside[side+'_no_known_receipt']+=1
                unresolved.append({'third':z,'class':side,'two_physical_operands_can_both_be_held':feasible})
                continue
            assert feasible
            hit,=row['candidates']
            ids=hit['axes'][:-1]
            pins=tuple(zip(ids,map(int,hit['words'][0][:-1]),strict=True))
            left,right=hit['cuts']
            a,b=hit['released_names']
            repeated,all_arms=audit(source,age,z,prescribed=[(len(pins),pins,left,right,a,b)])
            assert all_arms and repeated['candidates'][0]['axes']==tuple(hit['axes'])
            assert tuple(all_arms['cuts'])==tuple(hit['cuts'])
            assert all_arms['raw']['table']['before_full']
            assert all_arms['raw']['table']['after_count']==(1<<len(hit['axes']))-2
            assert all_arms['paid']['passes'] and all_arms['paid']['decoded_comparisons']==hit['decoded_comparisons']==18
            square=all(r['passes'] for r in all_arms['complete_original_four_to_three'].values())
            assert square==hit['four_to_three_both_signs']
            if side=='original':
                assert not square
            else:
                assert square
            inside[side+'_paid_two_lower']+=1
            inside[side+'_paid_square']+=int(square)
            out.write(json.dumps(all_arms,separators=(',',':'),sort_keys=True).encode()+b'\n')
    return {'n':n,'age':age,'counts':dict(inside),'unresolved_or_original_incompatible':unresolved,
            'all_paid_arms':path.name,'sha256':prior.file_sha(path),'seconds':round(perf_counter()-start,3)}


if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('originals',type=int,choices=(47,139))
    args=cli.parse_args()
    source=prior.sources()[args.originals]
    ledger=[]
    for row in read(PREVIOUS/'prices/alternative_menu.json')['rows']:
        if row['lower_names']==source.n and row['age'] in ((4,8) if source.n==47 else (4,8,14,18)):
            result=certify(source,row)
            ledger.append(result)
            print(source.n,row['age'],result['counts'],result['seconds'],flush=True)
    save(f'elementary-certificate-index-{source.n}.json',ledger)
