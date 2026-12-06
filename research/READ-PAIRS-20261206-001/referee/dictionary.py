"""Verify the submitted rooted class dictionary once, using physical development instead of flag numbering."""

from collections import deque
from gzip import open as gzopen
from pathlib import Path
from struct import iter_unpack
from time import process_time
import json
import sys


SOURCE = Path(__file__).resolve().parents[2] / 'READ-PAIRS-20261206-001A/results'


def decoded(code):
    data = bytes.fromhex(code)
    return int.from_bytes(data[:2], 'big'), tuple(iter_unpack('>HHH', data[2:]))


def geometry(rows, payer, n):
    owners = {}
    for a, b, c in rows:
        for x, y, z in ((a, b, c), (a, c, b), (b, c, a)):
            key = x * n + y
            if key not in owners:
                owners[key] = [z]
            else:
                owners[key].append(z)
    p, q = payer
    assert p < q
    z, = owners[p * n + q]
    pos = {p:(0,0), q:(1,0), z:(0,1)}
    todo = deque([(p,q,z)])
    seen = set()
    while todo:
        a,b,c = todo.popleft()
        for x,y,w in ((a,b,c),(b,c,a),(c,a,b)):
            key = min(x,y)*n + max(x,y)
            if key in seen:
                continue
            seen.add(key)
            other = owners[key]
            if len(other)==2:
                d = other[0] if other[1]==w else other[1]
                dx = pos[x][0]+pos[y][0]-pos[w][0]
                dy = pos[x][1]+pos[y][1]-pos[w][1]
                if d in pos:
                    assert pos[d] == (dx,dy)
                else:
                    pos[d] = dx,dy
                todo.append((x,y,d))
            else:
                assert len(other)==1
    assert len(seen)==len(owners) and len(set(pos.values())) == len(pos)
    return pos


def signatures(rows, payer, name_limit):
    pos = geometry(rows,payer,name_limit)
    centroids = [(pos[a][0]+pos[b][0]+pos[c][0],pos[a][1]+pos[b][1]+pos[c][1]) for a,b,c in rows]
    assert len(set(centroids))==len(rows)
    # The third point of the root knot stays (0,1) on interchanging the endpoints (0,0),(1,0).
    def packed(cells):
        numbers=sorted(((y+128)<<8)+(x+128) for x,y in cells)
        assert all(0<=n<=65535 for n in numbers)
        return b''.join(i.to_bytes(2,'big') for i in numbers)
    direct=packed(centroids)
    swapped=packed((3-x-y,y) for x,y in centroids)
    return min(direct,swapped),direct==swapped,pos


def main(sample):
    with gzopen(SOURCE/'classes.json.gz','rt') as stream:
        keys = json.load(stream)['keys_hex']
    if sample:
        keys = keys[::max(1,len(keys)//sample)]
    started = process_time()
    signatures_seen = {}
    self_symmetric = faces = 0
    for index, code in enumerate(keys):
        n,rows = decoded(code)
        key, symmetry, pos=signatures(rows,(0,1),n)
        assert len(pos)==n and key not in signatures_seen,(index,signatures_seen.get(key))
        signatures_seen[key]=index
        self_symmetric+=symmetry
        faces+=len(rows)
    print(json.dumps({'subset_requested':sample,'independent_semantic_classes':len(keys),'triangles_decoded':faces,
                      'classes_with_a_root_swap':self_symmetric,'cpu_seconds':round(process_time()-started,3)},indent=2))


if __name__=='__main__':
    main(int(sys.argv[1]) if len(sys.argv)>1 else None)
