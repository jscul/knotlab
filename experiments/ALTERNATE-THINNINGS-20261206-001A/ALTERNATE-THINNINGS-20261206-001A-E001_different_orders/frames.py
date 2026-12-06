"""Bind the frozen residual spelling IDs to actual retained physical birth positions."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from gzip import decompress
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json


def root_path():
    here = Path(__file__).resolve()
    if here.parents[2].name == 'experiments':
        return here.parents[3]
    return Path('/home/jscul/p-vs-np-contact-first')


ROOT = root_path()
OLD = 'SIXTEEN-CAUSES-20261206-001A'
ARCH = ROOT/'artifacts'/OLD/(OLD+'-E001_sixteen_roles')
PREVIOUS = ROOT/'research'/'SIXTEEN-CAUSES-20261206-001'/'thinning'/'required_causes.json'
GROWTH = ROOT/'artifacts'/'GROWN-LOWER-SUPPLY-20261206-001B'/'GROWN-LOWER-SUPPLY-20261206-001B-E001_size_and_supply'/'growth-2.json'
PREVIOUS_SHA = 'e2106bb90f6669f220db94dc8ce1e62d71989a813d0fcd7d56c01f0a6389cd69'
GROWTH_SHA = '0360fec0a8966d7670780b22b4aa8315705e39c4c339524c7753f4329df44092'
ENROLLMENT_SHA = '0d4d2d785a33ed0bc03d42d40b1f0b36810a637b2b334343009018d80e4b1956'
SCAN_SHA = '48a9f4812ed5095642706b3f83347e7421b89420ff578a239165f0faacc8e92d'
NO_SHORT = 'no one- or two-row certificate in the required sixteen'


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def compact(o):
    return json.dumps(o,separators=(',',':'),allow_nan=False).encode('ascii')


def digest(o):
    return sha256(compact(o)).hexdigest()


def read(path, expected):
    blob = path.read_bytes()
    require(sha256(blob).hexdigest()==expected,'Changed archived source: '+str(path))
    return json.loads(decompress(blob) if path.suffix=='.gz' else blob)


def old_certificate(axes, cuts, rows):
    for i in cuts:
        if rows[i]<=axes:
            return 'one retained cause', [i]
    by_hidden = defaultdict(list)
    for i in cuts:
        t = rows[i]-axes
        if len(t)!=1:
            continue
        h, = t
        pair = rows[i]&axes
        for j,previous in by_hidden[h]:
            if pair.isdisjoint(previous):
                return 'two retained causes', [j,i]
        by_hidden[h].append((i,pair))
    return NO_SHORT, []


def map_pins(pins, physical):
    return tuple((physical[v],b) for v,b in pins)


@dataclass(frozen=True)
class Feed:
    measured: int
    hidden: int
    position: int

    @property
    def payer(self):
        return tuple(sorted((self.measured,self.hidden)))


@dataclass(frozen=True)
class Leaf:
    public: tuple
    signed_public: tuple
    feeds: tuple


@dataclass(frozen=True)
class EarlierParent:
    family: str
    replaced: int|None
    physical_pins: tuple
    previous_pins: tuple
    leaves: tuple


@dataclass(frozen=True)
class Role:
    role_id: tuple
    physical_pins: tuple
    old_cuts: tuple
    past_parents: tuple
    origin: str
    archive: dict

    @property
    def measured(self):
        return frozenset(v for v,_ in self.physical_pins)

    @property
    def all_feeds(self):
        return tuple(f for p in self.past_parents for leaf in p.leaves for f in leaf.feeds)


@dataclass(frozen=True)
class Case:
    structural_rank: int
    pair_rank: int
    block: str
    left: Role
    right: Role
    required_raw_positions: tuple
    physical_axes: tuple
    old_lower_certificate: dict

    @property
    def identity(self):
        return self.left.role_id, self.right.role_id

    @property
    def required_old_positions(self):
        return tuple(sorted(self.left.old_cuts+self.right.old_cuts))


@dataclass(frozen=True)
class Frame:
    raw: tuple
    raw_hash: str
    thinned: tuple
    original_index_to_physical: tuple
    thinned_index_to_raw_position: tuple
    residual: tuple
    predecessor: dict
    archive_source: dict


def make_role(role, physical, positions):
    p = role['proof']
    old_cuts = tuple(r['lower_index'] for r in p['cut_originals_hex'])
    sides = []
    for part in p['parents']:
        replacement = part['replaced_original']
        leaves = []
        for first in part['first_joins']:
            public = tuple(physical[n] for n in first['public'])
            signed_public = tuple(zip(public,map(int,first['word']),strict=True))
            feeds = tuple(Feed(physical[f['measured']],physical[f['hidden']],positions[f['lower_index']]) for f in first['feeds'])
            leaves.append(Leaf(public,signed_public,feeds))
        sides.append(EarlierParent(part['family'],None if replacement is None else physical[replacement],
                                  map_pins(part['original_pins'],physical),map_pins(part['old_original_pins'],physical),tuple(leaves)))
    row=Role(tuple(p['physical_variant_indices']), map_pins(p['signed_original_pins'],physical),old_cuts,tuple(sides),role['origin'],role)
    require(tuple(f.position for f in row.all_feeds)==tuple(positions[x] for x in old_cuts),'The identity order of original cuts changed')
    return row


def prior_frame():
    receipt = read(PREVIOUS, PREVIOUS_SHA)
    enrolled = read(ARCH/'enrollment.json.gz', ENROLLMENT_SHA)
    scan = read(ARCH/'scan.json.gz', SCAN_SHA)
    growth = read(GROWTH, GROWTH_SHA)
    require(receipt['enrollment_sha256'] == scan['authoritative_enrollment']['sha256'] == ENROLLMENT_SHA,
            'The frozen prefix and complete pair scan refer to different enrolled roles')
    raw = tuple(tuple(t) for t in growth['all_retained_raw_knots'])
    physical = tuple(enrolled['source']['physical_name_for_original_index'])
    thinned = tuple(tuple(physical[v] for v in row) for row in enrolled['base'])
    expected, = (s for s in growth['snapshots'] if s['target_sizes']==['thinned'])
    require(len(physical)==80 and len(set(v for row in raw for v in row))==81 and len(thinned)==165
            and len(set(raw))==len(raw)==292 and growth['outcome']=='complete', 'The frozen native frame changed')
    require(enrolled['source']['sha256']==GROWTH_SHA and digest(thinned)==expected['physical_roster_sha256']
            and enrolled['base_sha256']==expected['roster_sha256'] and physical==tuple(expected['physical_name_for_original_index']),
            'Thinned physical encoding differs from the archive')
    # Positive physical positions are the 1-based retained raw birth order throughout this study.
    raw_id = {row:i for i,row in enumerate(raw,1)}
    positions = tuple(raw_id[row] for row in thinned)
    require(tuple(sorted(positions))==positions,'This archive changed the order of its retained writes')
    roles = dict((v.role_id,v) for v in (make_role(r,physical,positions) for r in enrolled['old_roles']+enrolled['new_roles']))
    require(len(roles)==2401,'The comparison frame has different physical variant identities')
    rows = tuple(frozenset(r) for r in enrolled['base'])
    prior_prefix = receipt['new_eligible_prefix']
    size = prior_prefix['eligible_pairs_checked']
    data = scan['eligible_pairs'][:size]
    signature = sha256()
    counters = Counter()
    cases = []
    for prefix_rank, row in enumerate(data,1):
        rank,block,l,r,shared,p = row[:6]
        left,right = roles[tuple(l)],roles[tuple(r)]
        union = tuple(sorted(left.measured|right.measured))
        require(len(left.measured&right.measured)==1 and physical[shared] in left.measured&right.measured,'Invalid inherited shared original')
        axes = frozenset(scan['original_projections'][p]['axes'])
        require(tuple(physical[i] for i in sorted(axes)) == union,'Invalid inherited axes')
        cuts = tuple(sorted(left.old_cuts+right.old_cuts))
        require(len(set(cuts))==16,'An inherited pair does not have sixteen distinct designated original rows')
        label,because = old_certificate(axes,cuts,rows)
        signature.update(compact([[l,r],label,because])+b'\n')
        counters[label] += 1
        if label==NO_SHORT:
            previous_obstruction=scan['original_projections'][p]
            cases.append(Case(prefix_rank,rank,block,left,right,tuple(positions[c] for c in cuts),union,previous_obstruction))
    require(size==50_000 and len(data)==size and len(cases)==1414,'Different residual frame')
    require(dict(counters)==prior_prefix['counts'] and signature.hexdigest()==prior_prefix['ordered_digest'],
            'Independent residual reconstruction does not match the earlier ordered digest')
    return Frame(raw,digest(raw),thinned,physical,positions,tuple(cases),prior_prefix,
                 {'growth_sha256':GROWTH_SHA,'enrollment_sha256':ENROLLMENT_SHA,'scan_sha256':SCAN_SHA,
                  'required_causes_sha256':PREVIOUS_SHA,'coarse_sha256':growth['coarse_sha256']})


def payer_inventory(raw):
    pairs = defaultdict(list)
    for i,knot in enumerate(raw,1):
        for pair in combinations(knot,2):
            pairs[pair].append(i)
    return dict(pairs)


if __name__=='__main__':
    frame=prior_frame()
    print(json.dumps({'raw_sha256':frame.raw_hash,'mapped_earlier_thinned_rows':len(frame.thinned),
                      'required_causes_prefix_sha256':frame.predecessor['ordered_digest'],
                      'residual_count':len(frame.residual),'first_residual':frame.residual[0].identity},indent=2))
