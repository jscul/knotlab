"""Independent exact payer reader on injectively developed patches, with the paid action checked literally."""

from collections import defaultdict, deque
from functools import cached_property
from gzip import open as gzopen
from itertools import combinations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
PRIOR = RESEARCH / 'READ-PAIRS-20261206-001/referee'
sys.path.insert(0, str(PRIOR))
from dictionary import decoded, signatures   # independent earlier all-class audit
from history import tape                    # independent chronological reconstruction


def side(x, y):
    return tuple(sorted((x, y)))


def tri(points):
    return tuple(sorted(points))


def opposite(a, b, c):
    return a[0]+b[0]-c[0], a[1]+b[1]-c[1]


class Language:
    def __init__(self, full=False):
        path = RESEARCH / 'READ-PAIRS-20261206-001A/results/classes.json.gz'
        with gzopen(path,'rt') as file:
            data = json.load(file)
        self.keys = {}
        actions = data['action_image_sets']
        for view_id, counts in data['scope_radius_class_variant_counts']['uniform_all']['10']:
            nonidle = [actions[mid] for mid, _ in counts if actions[mid] != [[]]]
            if not nonidle:
                continue
            assert len(nonidle)==1
            n, rows=decoded(data['keys_hex'][view_id]); key,_,_=signatures(rows,(0,1),n)
            assert key not in self.keys
            self.keys[key] = ('fresh' if nonidle==[[[-1]]] else 'old',view_id)
        self.archive_size=len(self.keys)
        if full:
            target=HERE.parent/'language/active_language.json.gz'
            with gzopen(target,'rt') as stream:
                all_views=json.load(stream)['allowed_third_images']
            for code,variants in all_views.items():
                assert len(variants)==1
                n,rows=decoded(code); key,_,_=signatures(rows,(0,1),n)
                kind='fresh' if variants==[-1] else 'old'
                if key in self.keys:
                    assert self.keys[key][0]==kind
                else:
                    self.keys[key]=(kind,{'later_rooted_code':code})
            assert len(self.keys)==len(all_views)


class Patch:
    def __init__(self, rows, labels=None):
        self.rows = frozenset(map(tri,rows))
        self.labels = labels
        self.owners = defaultdict(list)
        self.neighbors = defaultdict(set)
        self.counts = defaultdict(int)
        for row in self.rows:
            for v in row:
                self.counts[v]+=1
            for a,b in combinations(row,2):
                self.owners[a,b].append(next(v for v in row if v!=a and v!=b))
                self.neighbors[a].add(b); self.neighbors[b].add(a)
        assert all(len(ns)<=2 for ns in self.owners.values())

    @classmethod
    def reference(cls, written):
        positions = {}; rows,_=tape((0,1,2),written,positions)
        used = {v for row in rows[:written] for v in row}
        return cls([tuple(positions[v] for v in row) for row in rows[:written]],
                   {positions[v]:v for v in used})

    @cached_property
    def boundary(self):
        return frozenset(p for p,v in self.owners.items() if len(v)==1)

    def view(self, payer, radius=10):
        reached=set(payer); frontier=set(payer)
        for _ in range(radius):
            new=set().union(*(self.neighbors[v] for v in frontier))-reached
            if not new:
                break
            reached|=new; frontier=new
        present=[t for t in self.rows if all(v in reached for v in t)]
        return reached, present

    def key(self, payer):
        a,b=payer; c,=self.owners[payer]
        ex,ey=b[0]-a[0],b[1]-a[1]; fx,fy=c[0]-a[0],c[1]-a[1]
        det=ex*fy-ey*fx; assert abs(det)==1
        names, rows=self.view(payer)
        def coordinates(v):
            i,j=v[0]-a[0],v[1]-a[1]
            return (i*fy-j*fx)*det,(ex*j-ey*i)*det
        mapped={v:coordinates(v) for v in names}
        direct=[]; reflected=[]
        for t in rows:
            x=sum(mapped[v][0] for v in t); y=sum(mapped[v][1] for v in t)
            direct.append((y+128)*256+x+128); reflected.append((y+128)*256+3-x-y+128)
        return b''.join(i.to_bytes(2,'big') for i in min(sorted(direct),sorted(reflected)))

    def offer(self, payer, language):
        if payer not in self.boundary:
            return None
        action = language.keys.get(self.key(payer))
        if action is None:
            return None
        kind, view_id=action
        a,b=payer; old,=self.owners[payer]; z=opposite(a,b,old)
        fives=[v for v in payer if self.counts[v]==5]
        assert (kind=='old')==bool(fives)
        if fives:
            for v in fives:
                ends={x for x in self.neighbors[v] if side(v,x) in self.boundary}
                assert next(iter(ends - set(payer))) == z and z in self.counts
        return {'payer':payer,'kind':kind,'third_position':z,'row':tri((*payer,z)),
                'donor_class':view_id,'collision':kind=='fresh' and z in self.counts}

    def menu(self, language):
        return [f for p in sorted(self.boundary) if (f:=self.offer(p,language)) is not None]

    def add(self, write):
        assert write['row'] not in self.rows and not write['collision']
        names=None if self.labels is None else self.labels.copy()
        if names is not None and write['kind']=='fresh':
            names[write['third_position']]=len(names)
        return Patch(self.rows|{write['row']},names)
