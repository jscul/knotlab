"""Frozen four-write family, covering each original-list spelling independently."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter
import gzip
import json
import traceback

from relay import HERE, ROOT, old, R, grade_bare, local_target, stored
from enclosing import grade


def strategy(src, age):
    if src.root and age==22:
        focus=(src.root['axes'],src.root['losses'])
        left=src.leaves[0].axes[:-1]
    else:
        leaf=src.leaves[(age-1)//10] if src.root else src.leaves[0]
        relage=(age-1)%10+1
        focus=local_target(leaf,relage)
        left=leaf.leaf_checks[0][2][:-1] if relage==10 else focus[0][:-1]
    xs,ws=focus
    onset=src.base+old.menus.laws(src.tape[:age-1])
    (x,h),y,_=src.tape[age-1]
    present={w for row in onset if x in row for w in row}
    bit=int(ws[0][-1])
    w=min(v for v in left if v not in present and int(ws[0][xs.index(v)])==1-bit)
    return w,tuple(xs[:-1])


def run(sources, menu, pilot):
    total_start=perf_counter()
    out=HERE/('pilot' if pilot else 'paid_panel')
    out.mkdir(exist_ok=True)
    ledger=[]
    grades=Counter()
    def emit(record):
        ledger.append(record)
        with (out/'ledger.jsonl').open('a') as g:
            g.write(json.dumps(record,separators=(',',':'))+'\n')
    assert not (out/'ledger.jsonl').exists(), f'new output only: {out}'
    for row in menu:
        n,age=row['lower_names'],row['age']
        src=sources[n]
        w,scope=strategy(src,age)
        opts=tuple(row['other_legal_old_thirds'])
        if pilot:
            opts=tuple(dict.fromkeys((opts[0],opts[len(opts)//2],opts[-1])))
        begin=perf_counter()
        for z in opts:
            prior=None
            for wide in (False,True):
                if wide and z in scope:
                    emit({'n':n,'age':age,'z':z,'w':w,'wide':wide,'status':prior['status'],'identical_to':'narrow'})
                    continue
                started=perf_counter()
                try:
                    result=(grade_bare if n==47 else grade)(src,age,z,w,wide=wide)
                except (AssertionError, KeyError, IndexError, TypeError, ValueError, StopIteration):
                    result={'status':'implementation_exception','exception':traceback.format_exc()}
                status=result['status']
                tag=f'n{n}_t{age}_z{z}_w{w}_'+('wide' if wide else 'narrow')
                case={'n':n,'age':age,'z':z,'w':w,'wide':wide,'status':status,
                      'elapsed':round(perf_counter()-started,4)}
                if status=='paid' or status=='implementation_exception':
                    path=out/(tag+'.json.gz')
                    stored(path,result)
                    case['receipt']=path.name
                    if status=='paid':
                        case.update(width=len(result['axes']),arms=result['paid']['decoded_comparisons'])
                elif isinstance(result.get('first'),str):
                    case['first']=result['first']
                elif isinstance(result.get('raw'),dict) and 'failed_cut' in result['raw']:
                    case['failed_cut']=result['raw']['failed_cut']
                if not wide:
                    prior=case
                grades[(n,age,int(wide),status)]+=1
                emit(case)
        print(n,age,w,'done',len(opts),'spellings',round(perf_counter()-begin,2),flush=True)
    result={'phase':'timing' if pilot else 'full','elapsed':round(perf_counter()-total_start,3),'graded_or_identical':len(ledger),
            'counts':[list(k)+[v] for k,v in sorted(grades.items())]}
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['elapsed'],len(ledger),flush=True)


if __name__=='__main__':
    p=ArgumentParser()
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--all',action='store_true');group.add_argument('--pilot',action='store_true')
    args=p.parse_args()
    menu_path=ROOT/'research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json'
    assert old.file_sha(menu_path)=='5ed5ec435c0ea1ae54624ba6b1fa7d08498c82603999301138a31f99530c5858'
    run(old.sources(),old.read(menu_path)['rows'],args.pilot)
