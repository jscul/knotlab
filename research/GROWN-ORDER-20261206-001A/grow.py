"""Apply the supplied unlabelled positive language to actual written knots."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAIRS = ROOT/'research/READ-PAIRS-20261206-001A'
ARCHIVE = PAIRS/'results'
FRESH = -1
RADIUS = 10
SEED = (0,1,2)

original_path = sys.path[:]
try:
    sys.path.insert(0,str(PAIRS))
    from rooted import canonicalize, exact_key, flag_labels, pair
finally:
    sys.path[:] = original_path


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    opener = gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt',encoding='utf-8') as f:
        return json.load(f)


def row_hash(rows):
    return sha256(json.dumps(rows,separators=(',',':')).encode('ascii')).hexdigest()


def link_check(edges,count):
    """Connected open path or one closed link with exactly six knots."""
    link = defaultdict(set)
    for a,b in edges:
        if b in link[a]:
            return 'repeated_link_pair'
        link[a].add(b)
        link[b].add(a)
    if max(map(len,link.values())) > 2:
        return 'branching_link'
    starts = [v for v,other in link.items() if len(other)==1]
    visited = set()
    queue = [next(iter(link))]
    while queue:
        v = queue.pop()
        if v not in visited:
            visited.add(v)
            queue.extend(link[v]-visited)
    if len(visited)!=len(link):
        return 'split_link'
    if len(starts) not in (0,2):
        raise AssertionError('A connected written link is a path or a cycle')
    if count == 6 and starts:
        return 'open_six'
    if count != 6 and not starts:
        return 'closed_other_than_six'
    return tuple(sorted(starts))


class Roster:
    def __init__(self,rows):
        self.rows = rows
        self.n = max(v for t in rows for v in t)+1
        self.m = len(rows)
        self.used = set(rows)
        self.owners = defaultdict(list)
        self.count = [0]*self.n
        self.link_edges = [[] for _ in range(self.n)]
        self.graph = tuple(set() for _ in range(self.n))
        for i,t in enumerate(rows):
            for a,b in combinations(t,2):
                self.owners[a,b].append(i)
                self.graph[a].add(b)
                self.graph[b].add(a)
            for v in t:
                self.count[v] += 1
                self.link_edges[v].append(tuple(x for x in t if x!=v))
        self.boundary = tuple(sorted(p for p,owner in self.owners.items() if len(owner)==1))

    def local(self,payer):
        near = set(payer)
        active = near
        for _ in range(RADIUS):
            active = set().union(*(self.graph[v] for v in active))-near
            if not active:
                break
            near.update(active)
        return tuple(t for t in self.rows if all(v in near for v in t))

    def action_by_link(self,payer):
        acts = []
        for v in payer:
            if self.count[v]==5:
                ends = link_check(self.link_edges[v],self.count[v])
                assert not isinstance(ends,str) and len(ends)==2
                others, = set(ends)-(set(payer)-{v})
                acts.append(others)
        if not acts:
            return FRESH
        result, = set(acts)
        return result

    def legality(self,payer,t):
        if payer not in self.owners or len(self.owners[payer])!=1:
            return 'payer_not_singly_held'
        if len(t)!=3 or len(set(t))!=3 or not set(payer)<=set(t) or t in self.used:
            return 'wrong_or_repeated_write'
        if any(len(self.owners.get(p,()))==2 for p in combinations(t,2)):
            return 'twofold_pair'
        for v in t:
            count = self.count[v]+1 if v < self.n else 1
            if count>6:
                return 'above_six'
            old = self.link_edges[v] if v < self.n else []
            prospective = link_check([*old,tuple(x for x in t if x!=v)],count)
            if isinstance(prospective,str):
                return prospective
        return None

    def child(self,t):
        return tuple(sorted((*self.rows,t)))

    def whole_gate(self):
        assert self.n-len(self.owners)+self.m==1 and len(self.used)==self.m
        assert all(len(group) in (1,2) for group in self.owners.values())
        assert all(0<count<=6 for count in self.count)
        close = 0
        for v,edges in enumerate(self.link_edges):
            ends = link_check(edges,self.count[v])
            assert not isinstance(ends,str)
            close += not ends
        colours, point = self.develop()
        assert len(colours)==self.n
        cliques = 0
        for a,b in self.owners:
            for c in self.graph[a]&self.graph[b]:
                if c>b:
                    assert (a,b,c) in self.used
                    cliques += 1
        assert cliques == self.m
        # For each non-monochrome word on three distinct colours, assign one
        # bit per colour. For a mono unwritten triple of distinct colours,
        # flip its nonadjacent pair relative to the other same-colour names.
        # With fewer than three colours, make the repeated colour free and
        # fix the two other colours oppositely. These are full-state witnesses.
        return {'names':self.n,'knots':self.m,'old_cycles_at_six':close,'singly_held':len(self.boundary),
                'written_triples_exact_six':self.m,'unwritten_triples_exact_eight':comb(self.n,3)-self.m,
                'three_colour_names':tuple(colours[v] for v in range(self.n)),
                'development_collisions':coincident(point),'whole_gate_passes':True}

    def develop(self):
        """Two independent transports across held pairs, neither used in the proposer."""
        start = self.rows.index(SEED)
        colour = {0:0,1:1,2:2}
        point = {0:(0,0),1:(1,0),2:(1,1)}
        queue = deque([start])
        seen = {start}
        while queue:
            i = queue.popleft()
            t = self.rows[i]
            for a,b in combinations(t,2):
                z = sum(t)-a-b
                for j in self.owners[a,b]:
                    if j==i:
                        continue
                    w = sum(self.rows[j])-a-b
                    letter = 3-colour[a]-colour[b]
                    lifted = tuple(x+y-v for x,y,v in zip(point[a],point[b],point[z],strict=True))
                    assert colour.setdefault(w,letter)==letter
                    assert point.setdefault(w,lifted)==lifted
                    if j not in seen:
                        seen.add(j)
                        queue.append(j)
        assert len(seen)==self.m and len(point)==self.n and len(colour)==self.n
        assert all({colour[v] for v in t}=={0,1,2} for t in self.rows)
        assert all((point[a][0]-point[b][0],point[a][1]-point[b][1]) in {
            (0,1),(1,0),(1,1),(0,-1),(-1,0),(-1,-1)} for a,b in self.owners)
        return colour,point

    def anchored(self,common):
        first = self.rows.index(SEED)
        labels,complete = flag_labels(self.rows,self.owners,(0,1),first)
        assert complete
        ordered = sorted((v for v in labels if v>=common),key=labels.get)
        fixed = dict(enumerate(range(common)))
        fixed.update((v,i) for i,v in enumerate(ordered,common))
        return exact_key(self.rows,range(self.n),fixed),fixed

    def unrooted(self):
        boundary = defaultdict(list)
        for a,b in self.boundary:
            boundary[a].append(b)
            boundary[b].append(a)
        assert all(len(neighbors)==2 for neighbors in boundary.values())
        root = min(boundary)
        ring = [root,boundary[root][0]]
        while ring[-1]!=root:
            other, = (x for x in boundary[ring[-1]] if x!=ring[-2])
            ring.append(other)
            assert len(ring)<=len(boundary)+1
        assert len(ring)==len(boundary)+1
        ring.pop()
        best_word,flags = None,[]
        for cycle in (ring,ring[::-1]):
            order = tuple(self.count[v] for v in cycle)
            for i,v in enumerate(cycle):
                word = order[i:]+order[:i]
                if best_word is None or word<best_word:
                    best_word,flags = word,[]
                if word==best_word:
                    flags.append((v,cycle[(i+1)%len(cycle)]))
        best,map_ = None,None
        for p in flags:
            index, = self.owners[pair(*p)]
            labels,complete = flag_labels(self.rows,self.owners,p,index)
            assert complete
            word = exact_key(self.rows,range(self.n),labels)
            if best is None or word<best:
                best,map_ = word,labels
        return best,map_


def coincident(point):
    groups = defaultdict(list)
    for v,p in sorted(point.items()):
        groups[p].append(v)
    return [{'site':p,'distinct_names':names} for p,names in groups.items() if len(names)>1]


@dataclass(frozen=True,slots=True)
class Offer:
    payer: tuple
    third: int
    knot: tuple
    source: tuple


@cache
def archived_data():
    return read(ARCHIVE/'sources.json.gz')['frames']['uniform']


def archived_rosters(max_knots=None):
    roster = (SEED,)
    for stage in archived_data():
        assert len(roster)==stage['written']
        yield stage,roster
        if stage['written']==max_knots:
            break
        write = stage['next_reference_write']
        if write is not None:
            roster = tuple(sorted((*roster,tuple(write[1]))))


class Instrument:
    def __init__(self):
        self.positive = {}
        self.excluded = set()
        self.bindings = {}
        self.complete_language = False

    def add(self,key,third,source):
        assert key not in self.excluded
        old = self.positive.setdefault(key,(third,source))
        assert old[0]==third, 'Inconsistent active action on exactly the same rooted view'

    @classmethod
    def archive(cls,extra=()):
        coded = cls()
        classes = read(ARCHIVE/'classes.json.gz')
        views = {}
        for i,variants in classes['scope_radius_class_variant_counts']['uniform_all'][str(RADIUS)]:
            for j,amount in variants:
                images = classes['action_image_sets'][j]
                if images==[[]]:
                    continue
                assert len(images)==len(images[0])==1
                key = bytes.fromhex(classes['keys_hex'][i])
                views[key] = (images[0][0],i)
        for stage,rows in archived_rosters():
            board = Roster(rows)
            for payer,third,_,_ in stage['labelled_offers']:
                p = tuple(payer)
                local = canonicalize(board.local(p),p)
                wanted,class_id = views[local.key]
                assert local.action_images((third,))==((wanted,),)
                coded.add(local.key,wanted,('archived_uniform',stage['written'],p,class_id))
        assert set(views)==set(coded.positive)
        coded.bindings = {p.name:digest(p) for p in (ARCHIVE/'sources.json.gz',ARCHIVE/'classes.json.gz')}
        for p in extra:
            data = read(p)
            coded.bindings[str(p)] = digest(p)
            if 'allowed_third_images' in data:
                assert data['radius']==RADIUS and data['fresh']==FRESH
                published = {}
                for encoded,images in data['allowed_third_images'].items():
                    third, = images
                    published[bytes.fromhex(encoded)] = third
                assert all(published[key]==third for key,(third,_) in coded.positive.items())
                new = set(published)-set(coded.positive)
                assert {key.hex() for key in new}==set(data['added_key_hex'])
                for key in sorted(new):
                    coded.add(key,published[key],('all_depth_class',key.hex()))
                coded.complete_language = True
            for record in data.get('positives',[]):
                key = bytes.fromhex(record['key_hex'])
                coded.add(key,record['canonical_third'],('all_depth_receipt',record.get('evidence')))
            for record in data.get('proven_exclusions',[]):
                key = bytes.fromhex(record['key_hex'])
                assert key not in coded.positive
                coded.excluded.add(key)
        return coded

    def menu(self,board,*,details=False):
        legal = []
        reads = []
        statuses = Counter()
        for p in board.boundary:
            local = canonicalize(board.local(p),p)
            hit = self.positive.get(local.key)
            if hit is None:
                if self.complete_language:
                    status = 'absent_from_complete_active_language'
                elif local.key in self.excluded:
                    status = 'proved_excluded'
                else:
                    status = 'unseen_in_available_positives'
                statuses[status] += 1
                if details:
                    reads.append({'payer':p,'status':status,'view_key_hex':local.key.hex()})
                continue
            third,source = hit
            if third != FRESH:
                (third,) = {v for m in local.maps for v,image in m.items() if image==third}
            assert board.action_by_link(p)==third
            t = tuple(sorted((*p,board.n if third==FRESH else third)))
            refusal = board.legality(p,t)
            status = 'physical_refusal_'+refusal if refusal else 'legal'
            statuses[status] += 1
            if details:
                reads.append({'payer':p,'status':status,'view_key_hex':local.key.hex(),'source':source,'third':third,'knot':t})
            if refusal is None:
                legal.append(Offer(p,third,t,source))
        return legal,statuses,reads


def identity_map(left,right,left_label,right_label):
    inverse = {i:v for v,i in right_label.items()}
    mapping = {v:inverse[i] for v,i in left_label.items()}
    assert {tuple(sorted(mapping[v] for v in t)) for t in left}==set(right)
    return mapping
