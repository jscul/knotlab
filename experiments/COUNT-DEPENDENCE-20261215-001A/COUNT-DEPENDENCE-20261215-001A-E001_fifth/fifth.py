"""Frozen extension. No new rule. A total never removes an opening from the search."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import argparse
import json
from math import comb
from pathlib import Path
import resource
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRE = 'SAME-LAW-ODDS-20261215-001B'
OLD = ROOT/'experiments'/PRE/(PRE+'-E001_four_meetings')
RUN = ROOT/'artifacts'/PRE/OLD.name/'run'
sys.path.insert(0, str(OLD))
from census import census, controls, validate_sources
from compare import compare

F = (1,3,7,9)


def seal():
    c = json.loads((HERE/'contract.json').read_text())
    assert c['status'] == 'Frozen' and c['evidence_stage'] == 'confirmatory'
    assert c['experiment_id'] == HERE.name.split('_')[0]
    for path, expected in c['source_sha256'].items():
        assert sha256((ROOT/path).read_bytes()).hexdigest() == expected, path
    validate_sources()


def prefix(levels):
    prior = [x for x in map(json.loads,(RUN/'levels.jsonl').read_text().splitlines())
             if x['r']==10 and x['F']==list(F)]
    assert [len(k['classes']) for k in prior] == [1,1,2,6,12]
    for old,new in zip(prior,levels[:5],strict=True):
        # Earlier final level has no destinations. Keep its full codes and all other fields.
        if old['rank']==4:
            for x,y in zip(old['classes'],new['classes'],strict=True):
                assert not x['steps']
                x['steps'] = y['steps']
        assert old == new
    a = prior[4]['classes']
    assert sum(x['paths']*x['offered'] for x in a)==52292580480
    assert sorted(x['totals'] for x in a if x['totals'][:2]==[84,504])==[[84,504,0],[84,504,210]]


def comparison(level):
    cases = level['classes']
    def freeze(x): return (tuple(x[0]),x[1])
    def total(x): return sum(x['totals'][1:])
    assert len(set(freeze(x['relation']) for x in cases))==len(cases)
    maps = {tuple(m['openings']):m['permutation'] for m in level['matches']}
    counts = Counter()
    tied = []
    for i,j in combinations(range(len(cases)),2):
        x,y = cases[i],cases[j]
        same = x['reading']==y['reading']
        assert same == ((i,j) in maps)
        if total(x)!=total(y):
            assert not same
            counts['total']+=1
            continue
        row = {'ids':[i,j],'total':total(x),'histories':[x['history'],y['history']],
               'overlap_disjoint':[u['totals'][1:] for u in (x,y)],
               'S_counts':[u['totals'][0] for u in (x,y)],
               'reading_class_sizes':[u['reading'][0] for u in (x,y)]}
        if x['totals'][1:]!=y['totals'][1:]:
            assert not same
            first = 'components'
        elif not same:
            first = 'indexed'
            if x['totals'][0]!=y['totals'][0]:
                row['certificate']='number of S successes'
            elif x['reading'][0]!=y['reading'][0]:
                row['certificate']='sizes of interchangeable classes in the joint reading'
            else:
                row['certificate']='distinct complete joint Boolean tables after all class permutations'
        else:
            first = 'full_match'
            row['permutation']=maps[i,j]
        row['first_separation']=first
        tied.append(row)
        counts[first]+=1
    assert sum(counts.values())==comb(len(cases),2) and counts['full_match']==len(maps)
    return dict(comparisons=sum(counts.values()),first=dict(counts),ties=tied,
                distinct_totals=len(set(map(total,cases))),
                distinct_component_pairs=len(set(tuple(x['totals'][1:]) for x in cases)),
                distinct_readings=level['readings'],named_histories=level['paths'],
                relations=len(cases),stopped=sum(not x['offered'] for x in cases))


def invoke(folder=None):
    seal()
    start = perf_counter()
    checks = controls()
    # Known stop control: both two-payment probabilities vanish but records differ.
    assert compare(8,(0,2,6,8),[[1,2],[3,4]],[[1,2],[3,9]])['separation']=='three'
    depth=4 if folder is None else 5
    if folder is not None:
        folder.mkdir(exist_ok=False)
    levels=json.loads(json.dumps(list(census(10,F,depth))))
    prefix(levels)
    summary=comparison(levels[-1])
    if depth==5:
        assert summary['named_histories']==52292580480
        for x in levels[-1]['classes']:
            assert sum(x['reading'][0])==sum(x['relation'][0])==40
            assert len(x['reading'][1])<=378
        with (folder/'levels.jsonl').open('x') as out:
            for row in levels:
                print(json.dumps(row,separators=(',',':')),file=out)
        for name,data in [('comparison',summary),('controls',checks)]:
            (folder/(name+'.json')).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    cost=dict(seconds=round(perf_counter()-start,6),
              peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps({k:v for k,v in summary.items() if k!='ties'}),cost)


def prices(folder):
    seal()
    levels=list(map(json.loads,(folder/'levels.jsonl').read_text().splitlines()))
    summary=json.loads((folder/'comparison.json').read_text())
    assert len(levels)==6 and comparison(levels[-1])==summary
    matches=[x for x in summary['ties'] if x['first_separation']=='full_match']
    odds=[]
    for row in matches:
        odds.append(dict(ids=row['ids'],**compare(10,F,*row['histories'])))
    with (folder/'prices.json').open('x') as out:
        print(json.dumps(odds,indent=2),file=out)
    print(len(odds),'pairs priced')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--pilot',action='store_true')
    group.add_argument('--new',type=Path)
    group.add_argument('--prices',type=Path)
    args=parser.parse_args()
    if args.prices:
        prices(args.prices)
    else:
        invoke(args.new)
