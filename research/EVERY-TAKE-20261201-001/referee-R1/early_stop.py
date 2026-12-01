"""Read final raw laws for histories that stopped before their first scheduled read."""
from argparse import ArgumentParser
from collections import Counter
import json
import time
from record_audit import OUT, HERE, archive
from replay_growth import replay


def choose():
    found = {}
    for arm in ('DEV','W1','ROUTES'):
        for path in sorted((OUT/'run').glob(arm+'_*.gz')):
            for r in archive(path)[0]:
                if r['outcome']!='stopped' or any('triples' in s for s in r['rounds']):
                    continue
                s=r['rounds'][-1]
                key=s['stage hash']
                if key not in found:
                    found[key]=(r,[])
                found[key][1].append((arm,r['start'],r['history']))
    assert all(len({i for _,i,_ in refs})==1 for _,refs in found.values())
    return found


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--plan',action='store_true')
    ap.add_argument('--cross',action='store_true')
    ap.add_argument('--per-arm',type=int)
    ap.add_argument('--output')
    args=ap.parse_args()
    found=choose()
    sizes=Counter()
    for r,refs in found.values(): sizes[(r['mode'],r['rounds'][-1]['distinctions'])]+=1
    if args.plan:
        print('distinct hashes',len(found),'distinct by first arm and size', sorted(sizes.items()))
        return
    from lower import read_stage
    from crossing import stage_crossings
    counts={a:Counter() for a in ('W1','ROUTES','DEV')}
    starts={a:set() for a in counts}
    timed=Counter()
    by_arm=Counter()
    examples={}
    begin=time.monotonic()
    for h,(r,refs) in found.items():
        arm=r['mode']
        if args.per_arm and by_arm[arm]>=args.per_arm: continue
        start=time.monotonic()
        data=replay(r)
        st=data.stages[max(data.stages)]
        read=read_stage(st.rows,st.n_start)
        has_birth=any(any(j>=st.n_start for j in needed) for needed in read['needed'])
        sign=read['sign_pairs']
        upper=stage_crossings(read['triples']) if sign and args.cross else None
        for a,i,n in refs:
            counts[a]['final_appearances']+=1
            counts[a]['any_triple']+=bool(read['triples'])
            counts[a]['birth_needed']+=has_birth
            counts[a]['sign']+=bool(sign)
            if upper:
                counts[a]['max_'+str(upper['max_through_sign'])]+=1
                counts[a]['with_binding']+=bool(upper['binding_sets'])
                counts[a]['disjoint_sign_blocks']+=bool(read['disjoint_sign_blocks'])
            if has_birth: starts[a].add(i)
            if sign or has_birth:
                examples.setdefault(a,(i,n,len(read['triples']),sign))
        by_arm[arm]+=1
        timed[arm]+=time.monotonic()-start
    res=dict(distinct_total=len(found), checked_distinct=by_arm, seconds_by_arm=timed,occurrences=counts,
             starts_with_birth_needed={k: sorted(v) for k,v in starts.items()}, first_examples=examples,
             elapsed_seconds=round(time.monotonic()-begin,3))
    if args.output: (HERE/args.output).write_text(json.dumps(res,indent=2)+'\n')
    print(json.dumps({k:v for k,v in res.items() if k!='starts_with_birth_needed'}))

if __name__=='__main__':
    main()
