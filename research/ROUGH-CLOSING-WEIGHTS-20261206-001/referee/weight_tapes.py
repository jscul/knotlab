"""Regenerate weighted payments and selected reached metrics with the previous independent physical reader."""

import argparse
from collections import Counter, deque
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import accumulate
import json
from math import isclose
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = next((ROOT / 'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001A').glob('*E001*'))
sys.path.insert(0,str(ROOT/'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001/referee'))
from paired_census import Replay

MASK = (1 << 64) - 1


def mix(a):
    a = ((a ^ (a >> 30)) * 0xbf58476d1ce4e5b9) & MASK
    a = ((a ^ (a >> 27)) * 0x94d049bb133111eb) & MASK
    return a ^ (a >> 31)


def bfs(graph, roots):
    dist = [-1] * len(graph)
    queue = deque(roots)
    for v in roots:
        dist[v] = 0
    while queue:
        u = queue.popleft()
        for v in graph[u]:
            if dist[v] == -1:
                dist[v] = 1 + dist[u]
                queue.append(v)
    assert -1 not in dist
    return dist


def curve(d, observed, depth):
    c = Counter(d)
    balls = list(accumulate(c[i] for i in range(max(d)+1)))
    assert max(d) == observed['eccentricity'] and observed['minimum_steps_to_selvage'] == depth
    for r, mass in observed['ball_counts']:
        assert balls[r] == mass
    assert balls[-1] == len(d)


def compare(g, seed, age, hash_value, weight, expected, metrics, parent_route, last):
    n = len(g.born)
    raw = metrics[n]
    v = raw['scalar']
    assert raw['write_hash'] == hash_value and v['written_knots'] == age
    selvage = {v for v in g.born if g.single_neighbors[v]}
    assert len(selvage) == len(g.singles.ordered) == v['fresh_offers']
    assert len(g.old_options.ordered) == v['old_offers']
    assert isclose(v['old_offer_probability_at_attainment'], weight*len(g.old_options.ordered)/(len(g.singles.ordered)+weight*len(g.old_options.ordered)))
    assert v['closed_names'] == n-len(selvage)
    assert Counter(g.incident[x] for x in g.born if x not in selvage) == {int(k):d for k,d in raw['closed_incident'].items()}
    assert isclose(v['interval_expected_selvage_drift'], 1-2*(expected-last[1])/(age-last[0]),abs_tol=1e-10)
    assert v['route_height'] == max(parent_route)
    b = bfs(g.neighbors, selvage)
    seed_dist = bfs(g.neighbors, (0,1,2))
    assert max(seed_dist) == v['eccentricity'] and max(b) == v['maximum_depth_to_selvage']
    curves = raw['curves']
    curve(seed_dist, curves['seed_set'], min(b[:3]))
    groups = {'seed':[0,1,2]}
    for key, salt, enrolled in [('grown',0xa4093822299f31d0,range(3,n)),
                                ('closed',0x13198a2e03707344,(i for i in range(3,n) if not g.single_neighbors[i])),
                                ('selvage',0x243f6a8885a308d3,(i for i in range(3,n) if g.single_neighbors[i]))]:
        groups[key] = sorted(enrolled,key=lambda i:mix(seed ^ salt ^ i))[:2]
    largest = max(b)
    groups['deepest'] = [min((i for i in range(n) if b[i] == largest), key=lambda i:mix(seed ^ 0x082efa98ec4e6c89 ^ i))]
    assert groups == curves['root_groups']
    for name, obs in curves['roots'].items():
        i = int(name)
        curve(bfs(g.neighbors, (i,)), obs, b[i])


def replay(path, horizons, metrics):
    receipt = json.loads(gzip.decompress(path.read_bytes()))
    hundredths, tape = receipt['weight_hundredths'], receipt['seed_id']
    seed = int.from_bytes(sha256(f'ROUGH-CLOSING-WEIGHTS-20261206-001A|accretion|tape_{tape:02d}'.encode()).digest()[:8], 'big')
    assert seed == receipt['seed_integer']
    weight = Fraction(hundredths, 100)
    p,q = weight.as_integer_ratio()
    deposited = receipt['knots']
    assert sha256(json.dumps(deposited,separators=(',',':')).encode()).hexdigest() == receipt['knots_sha256']
    state = seed
    g = Replay()
    next_row = (0,1,2)
    hash_value = 0xcbf29ce484222325
    age = 0
    expected = 0.0
    parent_route = [0,0,0]
    old_rows = 0
    last = (1,0.0)
    checkpoints = []
    while True:
        age += 1
        if age <= len(deposited):
            assert list(next_row) == deposited[age-1]
        g.write(next_row, age)
        for v in next_row:
            hash_value = ((hash_value ^ v) * 0x100000001b3) & MASK
        now = len(g.born)
        if age == len(deposited):
            assert now == 640 and hash_value == receipt['write_hash']
        if now in horizons and (not checkpoints or checkpoints[-1] != now):
            compare(g, seed, age, hash_value, float(weight), expected, metrics, parent_route, last)
            checkpoints.append(now)
            last = (age, expected)
        if now >= max([640, *horizons]):
            break
        fresh,old = len(g.singles.ordered),len(g.old_options.ordered)
        total = q*fresh + p*old
        expected += (p*old)/total
        while True:
            state = (state + 0x9e3779b97f4a7c15) & MASK
            out = mix(state)
            if out >= (1 << 64) % total:
                break
        rank = out % total
        if rank < q*fresh:
            a,b = g.singles.ordered[rank//q]
            next_row = (a,b,now)
            parent_route.append(1+min(parent_route[a],parent_route[b]))
        else:
            next_row = g.old_options.ordered[(rank-q*fresh)//p]
            old_rows += 1
    return {'weight':hundredths,'tape':tape,'physical_writes':age,'old_closes':old_rows,
            'saved_640_rows':len(deposited),'first_attainment_metrics_rebuilt':checkpoints}


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--first-only',action='store_true')
    args=parser.parse_args()
    panel={}
    with gzip.open(OUT/'compact_tape_measurements.jsonl.gz','rt') as f:
        for line in f:
            r=json.loads(line)
            if r['tape']==0 and r['N']<=7813:
                panel.setdefault(r['weight'],{})[r['N']]=r
    paths=sorted((OUT/'prefixes').glob('*.json.gz'))
    if args.first_only:
        paths=paths[:1]
    results=[]
    for path in paths:
        w=int(path.stem[1:4]);t=int(path.stem[6:8]);horizons=[]
        if t==0:
            horizons=[1953,3906,7813] if w in (100,374,376,800) else [1953]
        results.append(replay(path,horizons,panel.get(w,{})))
    print(json.dumps(results,indent=2))
