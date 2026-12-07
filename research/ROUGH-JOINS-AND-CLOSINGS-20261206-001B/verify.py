"""Check the registered cohort histograms by counting each actual closing as it is written."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from statistics import mean

from doubled import HERE, EARLIER
from panel import SIZES, read_gz


def closing_events(knots):
    pairs=set()
    degree=Counter()
    born={}
    events=[]
    for k,t in enumerate(knots,1):
        sides=list(combinations(t,2))
        existing=[p for p in sides if p in pairs]
        if len(existing)==2:
            center,=set(existing[0])&set(existing[1])
            events.append((k,born[center],center,degree[center]+1))
        for v in t: born.setdefault(v,k)
        pairs.update(sides)
        degree.update(t)
    assert len({c for _,_,c,_ in events})==len(events)
    assert all(degree[v]==d for _,_,v,d in events)
    return events


def eligible(group,vertex,born,size):
    if group=='all':return True
    if group=='seed':return vertex<3
    if vertex<3:return False
    if group=='first_sixteenth':return born<=size/16
    if group=='first_256_knots':return born<=256
    part=int(group[-1])
    return (part-1)*size/4<born<=part*size/4


def main():
    records=read_gz(HERE/'receipts'/'degrees_and_menus.json.gz')
    ranked={arm:{s:{} for s in SIZES} for arm in ('equal','doubled')}
    checks=0
    for rec in records:
        seed=rec['seed']
        origins=[('equal',EARLIER/'samples'/f'seed_{seed:02d}.json.gz'),('doubled',HERE/'samples'/rec['doubled_rows']['file'])]
        for arm,file in origins:
            if arm=='doubled': assert sha256(file.read_bytes()).hexdigest()==rec['doubled_rows']['compressed_sha256']
            src=read_gz(file)
            assert src['knots_sha256']==sha256(json.dumps(src['knots'],separators=(',',':')).encode()).hexdigest()
            events=closing_events(src['knots'])
            for s in SIZES:
                for group,archive in rec[arm][str(s)]['cohorts'].items():
                    hist=Counter(d for when,birth,v,d in events if when<=s and eligible(group,v,birth,s))
                    assert dict(hist)=={int(d):n for d,n in archive['histogram'].items()}
                    if hist:
                        mad=sum(cnt*abs(d-6) for d,cnt in hist.items())/sum(hist.values())
                        assert abs(mad-archive['mean_abs_from_six'])<1e-12
                        ranked[arm][s].setdefault(group,[]).append((seed,mad))
                    checks+=1
    results=json.loads((HERE/'result.json').read_text())
    for s in SIZES:
        old=dict(ranked['equal'][s]['all'])
        new=dict(ranked['doubled'][s]['all'])
        diff=mean(new[k]-old[k] for k in old)
        assert abs(diff-results['comparison'][str(s)]['all']['matched_seeds']['mean_abs_from_six']['diff_mean'])<1e-12
    steps=json.loads((HERE/'steps.json').read_text())
    assert all(s['equal']['root_groups']['seed']['number_tapes']==s['doubled']['root_groups']['seed']['number_tapes']
               for s in steps.values())
    out={'exact_closed_degree_histograms_from_birth_events':checks,'original_and_new_tapes':2*len(records),
         'primary_mean_paired_differences_rebuilt_at_sizes':SIZES}
    (HERE/'verification.json').write_text(json.dumps(out,indent=1)+'\n')
    print(out)


if __name__=='__main__':main()
