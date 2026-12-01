"""Check that a sufficient carrier on a positive start uses faithful raw laws."""
import argparse
from collections import defaultdict,Counter
import gzip
import json
from pathlib import Path
from time import monotonic
from pysat.solvers import Solver
from recount_view import results
from record_audit import OUT, HERE, archive


def faithful(solver,law):
    # By complementation it suffices to pin the first distinction to zero.
    # Every unequal local word must extend to a full raw state.
    names=[x+1 for x in law]
    for w in range(1,1<<(len(law)-1)):
        if not solver.solve(assumptions=[-names[0],*(v if w>>i&1 else -v for i,v in enumerate(names[1:]))]):
            return False
    return True


def witness(stage,inventory,start_knots):
    blocks,need,packed=inventory
    specs={}
    for a,b,c,j,flag in packed:
        if flag==3 and any(k>=start_knots for k in need[j]):
            specs.setdefault(j,[blocks[a],blocks[b],blocks[c]])
    cache={}
    clauses=[[s*(v+1) for v in law] for law in stage for s in (1,-1)]
    with Solver(bootstrap_with=clauses) as solver:
        for j,b in sorted(specs.items(),key=lambda it:len(need[it[0]])):
            for k in need[j]:
                if k not in cache: cache[k]=faithful(solver,stage[k])
                if not cache[k]: break
            else:
                return dict(blocks=b,needed=need[j]),len(cache)
    return None,len(cache)


def inventories(source):
    if source.is_dir():
        yield from results(source)
    else:
        with gzip.open(source,'rt') as stream:
            yield from map(json.loads,stream)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('runs',nargs='+',type=Path)
    p.add_argument('--limit',type=int)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    archives={x:[json.loads(s) for s in gzip.open(HERE/f'replay_stages_{x}.jsonl.gz','rt')]
              for x in ('stored','signs','other')}
    expected=defaultdict(set)
    for path in (OUT/'run').glob('*.gz'):
        for r in archive(path)[0]:
            if any(s.get('with a birth needed',0) for s in r.get('rounds',[])) and (r['mode']!='DEV' or r['deviation'] is not None):
                expected[r['mode']].add(r['start'])
    seen=set()
    counts=Counter()
    examples=defaultdict(dict)
    t=monotonic()
    done=0
    for run in args.runs:
        for row in inventories(run):
            if not row['full_sufficient_birth']:continue
            refs={(m,i):[m,i,h,r] for m,i,h,r in row['refs'] if (m,i) not in seen and (m!='DEV' or h!=0)}
            if not refs:continue
            stage=archives[row['archive']][row['index']]['stage']
            w,n=witness(stage,row['inv'],row['n_start'])
            counts['distinct_stages_tested']+=1
            counts['raw_law_projections_tested']+=n
            if w:
                for (m,i),ref in refs.items():
                    examples[m][i]=dict(ref=ref,**w)
                    seen.add((m,i))
            done+=1
            if args.limit and done>=args.limit:break
        if args.limit and done>=args.limit:break
    summary=dict(confirmed={m:len(v) for m,v in examples.items()},
                 observed_birth_needed_starts={m:len(v) for m,v in expected.items()},
                 awaiting_certificate={m: sorted(i for i in inds if (m,i) not in seen) for m,inds in expected.items()},
                 counts=counts,seconds=round(monotonic()-t,3))
    if args.output:
        args.output.write_text(json.dumps(dict(summary=summary,certificates=examples),separators=(',',':'))+'\n')
    print({k:v for k,v in summary.items() if k!='awaiting_certificate'})

if __name__=='__main__':
    main()
