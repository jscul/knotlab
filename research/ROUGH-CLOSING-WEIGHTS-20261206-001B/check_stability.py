"""Use the recorded pair identities for the supplementary fixed-radius certificate."""

from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from hashlib import sha256
import gzip
import json

from panel import HERE, ROOT


OUT=ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001B/ROUGH-CLOSING-WEIGHTS-20261206-001B-E001_bond_balls'


@lru_cache(maxsize=2)
def case(info_as_tuple):
    name,h=info_as_tuple
    raw=(OUT/'cases'/name).read_bytes()
    assert sha256(raw).hexdigest()==h
    d=json.loads(gzip.decompress(raw))
    n=d['names']; data=bytes.fromhex(d['pair_table_hex'])
    table=[bytearray([255])*n for _ in range(n)]
    position=0
    for i in range(n):
        table[i][i]=0
        for j in range(i+1,n):
            table[i][j]=table[j][i]=data[position]; position+=1
    return table,[r['distance_to_selvage'] for r in d['root_profiles']]


def main():
    ids=json.loads((OUT/'index.json').read_text())
    columns=defaultdict(dict)
    for x in ids['cases']:
        columns[x['weight_hundredths'],x['tape']][x['names']]=x
    detail=[]
    totals=defaultdict(lambda:[0,0,0,0])
    for (w,t),by_size in sorted(columns.items()):
        ordering=sorted(by_size)
        for n,m in zip(ordering,ordering[1:]):
            a,b=by_size[n],by_size[m]
            left,depths=case((a['file'],a['sha256']))
            right,_=case((b['file'],b['sha256']))
            for r in range(2,min(a['radius'],b['radius'],5)+1):
                # Radius two only requires a closed root. Use the proved sufficient margin otherwise.
                threshold=0 if r==2 else 3*(r-1)//2 + (0 if r-1<2 else 3*(r-2)//2)
                certified=changed_uncertified=0
                for root in range(n):
                    cert=depths[root]>threshold
                    changed=(any((x<=r)!=(y<=r) for x,y in zip(left[root],right[root][:n]))
                             or any(x<=r for x in right[root][n:]))
                    if cert:
                        assert not changed, (w,t,n,m,root,r)
                        certified+=1
                    else:
                        changed_uncertified+=changed
                row={'weight_hundredths':w,'tape':t,'from_names':n,'to_names':m,'radius':r,
                     'required_strict_depth_above':threshold,'root_observations':n,
                     'certified':certified,'certified_changes':0,
                     'uncertified_changed_by_next_prefix':changed_uncertified}
                detail.append(row)
                total=totals[n,m,r];total[0]+=n;total[1]+=certified
                total[2]+=changed_uncertified;total[3]+=1
    summary=[{'from_names':n,'to_names':m,'radius':r,'root_observations':d[0],
              'certified':d[1],'certified_changes':0,'uncertified_changed_by_next_prefix':d[2],
              'tapes_times_weights':d[3]} for (n,m,r),d in sorted(totals.items())]
    (HERE/'stability.json').write_text(json.dumps({'supplementary':True,'pooled':summary,
              'by_weight_and_tape':detail},separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
