"""Rebuild actual registered rational-weight prefixes and their independently selected metrics."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
import gzip
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research/ROUGH-CLOSING-WEIGHTS-20261206-001/referee'))
from weight_tapes import MASK, Replay, bfs, mix


def tape_seed(tape):
    key=f'FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A|accretion|tape_{tape:02d}'
    return int.from_bytes(sha256(key.encode()).digest()[:8],'big')


def curve(d,expected,clearance):
    shells=Counter(d)
    balls=list(accumulate(shells[i] for i in range(1+max(d))))
    assert max(d)==expected['eccentricity'] and clearance==expected['clearance']
    assert all(balls[int(r)]==value for r,value in expected['counts'].items())
    for a,r in zip((1,5,10,25,50,75,90,95,99,100),expected['radii_at_percent'],strict=True):
        assert 100*balls[r]>=a*len(d) and (r==0 or 100*balls[r-1]<a*len(d))


def metrics(board,seed,record):
    n=len(board.born)
    open_names={v for v in range(n) if board.single_neighbors[v]}
    assert len(open_names)==record['selvage']==len(board.singles.ordered)
    assert len(board.old_options.ordered)==record['old_offers']
    assert dict(Counter(board.incident[v] for v in open_names))=={int(k):v for k,v in record['selvage_incident'].items()}
    assert dict(Counter(board.incident[v] for v in range(n) if v not in open_names))=={int(k):v for k,v in record['closed_incident'].items()}
    assert sum(len(t) for t in board.neighbors.values())//2==record['pairs']
    depth=bfs(board.neighbors,open_names)
    curve(depth,record['depth_from_selvage'],0)
    curve(bfs(board.neighbors,(0,1,2)),record['seed_set'],min(depth[:3]))
    grown=sorted(range(3,n),key=lambda v:mix(seed^0xa4093822299f31d0^v))[:2]
    max_depth=max(depth)
    deepest=min((v for v in range(n) if depth[v]==max_depth),key=lambda v:mix(seed^0x082efa98ec4e6c89^v))
    assert grown==record['grown_names'] and deepest==record['deepest_name']
    for v in set((*grown,deepest)):
        curve(bfs(board.neighbors,(v,)),record['root_curves'][str(v)],depth[v])


def rebuild(weight,tape,stop,prefix=None,observed=None):
    p,q=Fraction(weight,1000).as_integer_ratio()
    seed=tape_seed(tape)
    rng=seed
    board=Replay()
    age=0
    next_row=(0,1,2)
    fingerprint=0xcbf29ce484222325
    peak=0
    first_peak=0
    old_steps=0
    expected_old=0.0
    routes=[0,0,0]
    while True:
        age+=1
        if prefix is not None and age<=len(prefix):
            assert list(next_row)==prefix[age-1]
        board.write(next_row,age)
        for v in next_row:
            fingerprint=((fingerprint^v)*0x100000001b3)&MASK
        n=len(board.born)
        fresh,closing=len(board.singles.ordered),len(board.old_options.ordered)
        assert age==2*n-fresh-2 and old_steps==n-fresh
        if fresh>peak:
            peak,first_peak=fresh,age
        if n==stop:
            break
        total=q*fresh+p*closing
        expected_old+=p*closing/total
        first_accepted=(1<<64)%total
        while True:
            rng=(rng+0x9e3779b97f4a7c15)&MASK
            u=mix(rng)
            if u>=first_accepted:
                break
        rank=u%total
        if rank<q*fresh:
            a,b=board.singles.ordered[rank//q]
            routes.append(1+min(routes[a],routes[b]))
            next_row=(a,b,n)
        else:
            next_row=board.old_options.ordered[(rank-q*fresh)//p]
            old_steps+=1
    if observed is not None:
        assert (n,age,fingerprint,peak,first_peak,max(routes))==tuple(observed[k] for k in (
            'names','knots','write_hash','peak_selvage','first_peak_write','parent_route_max'))
        assert math.isclose(expected_old,observed['expected_old_sum'],abs_tol=1e-9,rel_tol=1e-13)
        metrics(board,seed,observed)
    return {'weight_thousandths':weight,'tape':tape,'exact_closing_weight':[p,q],
            'originals':n,'writes':age,'old_closes':old_steps,'write_hash':fingerprint,
            'current_selvage':fresh,'all_write_peak':peak,'first_write_with_final_peak':first_peak}


def read(path):
    if path.suffix=='.gz':
        return json.loads(gzip.decompress(path.read_bytes()))
    return json.loads(path.read_bytes())


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('weight_thousandths',type=int)
    cli.add_argument('tape',type=int)
    cli.add_argument('terminal_names',type=int)
    cli.add_argument('--prefix',type=Path)
    cli.add_argument('--metric',type=Path)
    args=cli.parse_args()
    print(json.dumps(rebuild(args.weight_thousandths,args.tape,args.terminal_names,
                             read(args.prefix)['knots'] if args.prefix else None,
                             read(args.metric) if args.metric else None),indent=2))
