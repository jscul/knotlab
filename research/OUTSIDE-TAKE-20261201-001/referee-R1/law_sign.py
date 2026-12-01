"""Find the sign-positive held-distinction control and save its complete strict rosters."""
import argparse
from itertools import combinations
import json
import random
import resource
import time
from law_replay import CENSUS, HERE, SEED, write_json
from law_matched import arms, histories
from first_layer import read_stage


def find_sign(count):
    raw=json.loads(CENSUS.read_text())
    selected=sorted(random.Random(SEED).sample(range(len(raw)),1000))[:count]
    config=arms('MC')['hold']
    result=[]
    stages=large=0
    t0=time.monotonic()
    for i in selected:
        for t,stage,n,rec in histories(raw[i],config,False):
            stages+=1
            if rec['distinctions']<15:
                continue
            large+=1
            seen=read_stage(stage,n)
            if not seen['sign_pairs']:
                continue
            hits=seen['hits']
            pairs=[]
            for a,b in combinations(range(len(hits)),2):
                left={tuple(k) for k in hits[a]['blocks']}
                right={tuple(k) for k in hits[b]['blocks']}
                blocks=left|right
                if len(blocks)==5 and len(set().union(*map(set,blocks)))==15:
                    pairs.append([a,b])
            assert len(pairs)==seen['sign_pairs']
            result.append(dict(form='MC',release='HOLD',start=i,round=t,n_start=n,stage=[list(row) for row in stage],
                               distinctions=rec['distinctions'],pair_indices=pairs, hits=hits,
                               two_block_pairs=seen['pairs_sharing_two_blocks']))
    return dict(starts=len(selected),stages=stages,at_least_fifteen=large,cases=result,
                elapsed_seconds=round(time.monotonic()-t0,3),
                peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--starts',type=int,default=1000)
    args=parser.parse_args()
    out=find_sign(args.starts)
    write_json(HERE/('law_sign.json' if args.starts==1000 else 'law_sign_pilot.json'),out)
    print({k:v for k,v in out.items() if k!='cases'})
    print([(c['start'],c['round'],c['distinctions'],len(c['hits']),len(c['pair_indices'])) for c in out['cases']])
