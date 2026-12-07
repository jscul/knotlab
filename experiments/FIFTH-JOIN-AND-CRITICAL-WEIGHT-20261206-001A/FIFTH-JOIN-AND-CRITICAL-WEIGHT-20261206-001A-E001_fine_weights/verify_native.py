"""Verify rational slots, full history peaks and compressed ball readings on excluded tapes."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

from job import HERE, TICKET, WEIGHTS, invoke, validate

ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research/ROUGH-WEAVE-20261206-001A'))
sys.path.insert(0,str(ROOT/'research/ROUGH-WEAVE-20261206-001M'))
from accretion import Growth
from balls import Roster, distances
MASK=2**64-1


def words(seed):
    while True:
        seed=(seed+0x9e3779b97f4a7c15)&MASK
        w=(seed^(seed>>30))*0xbf58476d1ce4e5b9&MASK
        w=(w^(w>>27))*0x94d049bb133111eb&MASK
        yield w^(w>>31)


def bounded(stream,limit):
    return next(x for x in stream if x>=2**64%limit)%limit


def check_curve(curve, ds, clearance):
    assert curve['eccentricity']==max(ds) and curve['clearance']==clearance
    for r,count in curve['counts'].items():
        assert count==sum(d<=int(r) for d in ds)
    ordered=sorted(ds)
    expect=[ordered[(len(ds)*p+99)//100-1] for p in (1,5,10,25,50,75,90,95,99,100)]
    assert curve['radii_at_percent']==expect


def check(w,seed):
    ns=(16,32,64,128)
    receipts=json.loads(invoke(w,seed,[ns[-1]],'replay'))
    snapshots={v['names']:v for v in map(json.loads,invoke(w,seed,ns).splitlines())}
    g=Growth()
    raw=words(seed)
    ratio=Fraction(w,1000)
    k=0
    peak=3
    first=1
    previous=None
    curves=0
    for count,(knot,menu) in enumerate(zip(receipts['knots'],receipts['menus'],strict=True),1):
        if count>1:
            fw=ratio.denominator*len(g.fresh)
            x=bounded(raw,fw+ratio.numerator*len(g.close))
            if x<fw:
                chosen=(*g.fresh.cards[x//ratio.denominator],len(g.incident))
            else:
                chosen=g.close.cards[(x-fw)//ratio.numerator]
            assert list(chosen)==knot
            g.write(chosen)
        assert [len(g.fresh),len(g.close)]==menu
        if len(g.fresh)>peak:
            peak,first=len(g.fresh),count
        n=len(g.incident)
        if n not in snapshots:continue
        s=snapshots.pop(n)
        validate(s,n,previous)
        previous=s
        assert (s['peak_selvage'],s['first_peak_write'])==(peak,first)
        assert s['knots']==count
        roster=Roster(g.knots)
        depths=distances(roster.graph,roster.boundary)
        check_curve(s['depth_from_selvage'],depths,0)
        check_curve(s['seed_set'],distances(roster.graph,[0,1,2]),min(depths[:3]))
        for root,curve in s['root_curves'].items():
            check_curve(curve,distances(roster.graph,[int(root)]),depths[int(root)])
        curves+=len(s['root_curves'])+2
        assert s['closed_incident']==dict(Counter(str(d) for i,d in enumerate(g.incident) if i not in roster.boundary))
        k+=1
    assert k==len(ns) and not snapshots
    return len(receipts['knots']),curves,receipts['write_hash']


def main():
    rows={}
    for w in WEIGHTS:
        seed=int.from_bytes(sha256(f'{TICKET}|timing|physical_reference'.encode()).digest()[:8],'big')
        rows[w]=check(w,seed)
    assert rows[3741][2]!=rows[3740][2]!=rows[3742][2]
    record={'excluded_seed':seed,'weights':list(WEIGHTS),'prefix_writes_checked':sum(v[0] for v in rows.values()),
            'fully_checked_curves':sum(v[1] for v in rows.values()),'snapshots':4*len(rows),
            'first_attaining_name_sizes':[16,32,64,128],'write_hashes_at_128':{w:v[2] for w,v in rows.items()}}
    (HERE/'literal_audit.json').write_text(json.dumps(record,indent=2)+'\n')
    print(record['prefix_writes_checked'],record['snapshots'],record['fully_checked_curves'])


if __name__=='__main__': main()
