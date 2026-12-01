"""Compare the pre-freeze newest-choice control with earlier raw laws and certified counts."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
import gzip
import hashlib
import json
from pathlib import Path
from record_audit import HERE, OUT, archive

def main():
    p=ArgumentParser(description=__doc__);p.add_argument('--limit',type=int);p.add_argument('--out',type=Path);a=p.parse_args()
    earlier=HERE.parents[1]/'ONE-BLOCK-20261201-001'
    old={tuple(r['key']):r for r in json.loads((earlier/'referee-R1/crossing_counts.json').read_text())['rows']}
    original=archive(OUT/'check_newest.jsonl.gz')[0][:a.limit]
    new={('MN',rec['start'],s['round']):s for rec in original for s in rec['rounds'] if 'triples' in s}
    counts=defaultdict(Counter)
    checked=0
    with gzip.open(earlier/'out/later_stages.jsonl.gz','rt') as inp:
        for line in inp:
            r=json.loads(line); key=(r['form'],r['start'],r['round'])
            if key not in new:continue
            s=new[key]; ref=old[key]
            digest=hashlib.sha1(json.dumps(sorted(sorted(k) for k in r['stage'])).encode()).hexdigest()[:16]
            assert digest==s['stage hash'],key
            assert (s['triples'],s['sign pairs'],s['most compatible'],s['binding sets'])==(
                ref['triples'],ref['sign_pairs'],ref['max_with_sign'],sum(ref['binding_families_by_size'].values())),key
            counts[r['round']][s['sign pairs']]+=1;checked+=1
    assert checked==len(new)
    res=dict(control_histories=len(original),matched_stages=checked,sign_pairs_per_round=counts)
    print(json.dumps(res))
    if a.out:a.out.write_text(json.dumps(res,indent=2)+'\n')
if __name__=='__main__':
    main()
