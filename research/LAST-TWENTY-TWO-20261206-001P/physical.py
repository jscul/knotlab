"""Recover the 22 spelling identities, original names, donor rows and signed roles from their stored inputs."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json

from pysat.solvers import Cadical195


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/'research/ALTERNATE-THINNINGS-20261206-001'
PREV=ROOT/'research/ALTERNATE-THINNINGS-20261206-001P/referee'
GRECORD=ROOT/'artifacts/GROWN-LOWER-SUPPLY-20261206-001B/GROWN-LOWER-SUPPLY-20261206-001B-E001_size_and_supply/growth-2.json'
ERECORD=ROOT/'artifacts/SIXTEEN-CAUSES-20261206-001A/SIXTEEN-CAUSES-20261206-001A-E001_sixteen_roles/enrollment.json.gz'
QRECORD=ROOT/'artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json'


def read(p):
    return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())


def source_hash(p):
    return sha256(p.read_bytes()).hexdigest()


def digest(obj):
    return sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest()


@dataclass(frozen=True)
class Feed:
    public: tuple
    measured: int
    hidden: int
    cut: int

    @property
    def wrong(self):
        return tuple(sorted((*self.public,(self.measured,1),(self.hidden,0))))

    @property
    def payer(self):
        return tuple(sorted((self.measured,self.hidden)))


@dataclass(frozen=True)
class Case:
    rank: int
    ids: tuple
    sides: tuple
    measured: tuple
    cuts: tuple
    feeds: tuple
    oldword: str
    oldpins: tuple


def recover():
    g=read(GRECORD); u=read(QRECORD); e=read(ERECORD)
    coarse=tuple(map(tuple,u['base']))
    assert digest(coarse)==g['coarse_sha256']==u['base_sha256']
    raw=tuple(map(tuple,g['all_retained_raw_knots']))
    assert len(raw)==len(set(raw))==292 and len(coarse)==31
    rawid={row:i for i,row in enumerate(raw,1)}
    snap,=[s for s in g['snapshots'] if s['target_sizes']==['thinned']]
    phy=snap['physical_name_for_original_index']
    oldraw=tuple(rawid[tuple(phy[n] for n in row)] for row in snap['roster'])
    assert e['base']==snap['roster']
    sources={}
    for record in e['old_roles']+e['new_roles']:
        k=record['proof']
        ids=tuple(k['physical_variant_indices'])
        pool=[]
        for pare in k['parents']:
            for piece in pare['first_joins']:
                ctx=tuple((phy[n],int(b)) for n,b in zip(piece['public'],piece['word'],strict=True))
                for feed in piece['feeds']:
                    pool.append(Feed(ctx,phy[feed['measured']],phy[feed['hidden']],oldraw[feed['lower_index']]))
        assert len(set(f.cut for f in pool))==8 and ids not in sources
        sources[ids]=(tuple(sorted(phy[n] for n,bit in k['signed_original_pins'])),tuple(pool))
    roster=read(PREV/'systems.json.gz')
    a=read(OLD/'next/all.json.gz')['rows']
    spl={z['eligible_rank']:z for z in read(OLD/'next/two_knots.json.gz')['rows']}
    cases={}
    for r,x in zip(roster,a,strict=True):
        rank=r['eligible_rank1']; assert rank==x['eligible_rank']
        easy=bool(x['coarse'] or x['source_force'] or x['donor'] or r['coarse_missing_word'] is not None or
                  not r['coarse_and_sixteen_allow_earlier_full'] or r['actual_sources_with_all_antecedents_and_h_visible'])
        if easy: continue
        t=spl[rank]
        if t['original']['proved'] or t['same_sources']['proved']: continue
        i,j=(tuple(p) for p in r['physical_spelling_pair']); left,right=sources[i],sources[j]
        names=tuple(sorted(set(left[0])|set(right[0])))
        feeds=left[1]+right[1]
        cuts=tuple(sorted(f.cut for f in feeds))
        assert len(set(cuts))==16 and set(cuts)=={oldraw[n] for n in r['cause_indices0']}
        assert len(set(left[0])&set(right[0]))==1 and list(names)==r['measured_raw']
        cases[rank]=Case(rank,(i,j),(left[0],right[0]),names,cuts,feeds,r['earlier_full_word'],tuple(map(tuple,r['earlier_forbidden_subword'])))
    assert sorted(cases)==read(OLD/'next/coverage.json')['unresolved_fixed_source_ranks'] and len(cases)==22
    return raw,coarse,cases


def nae(row):
    return [tuple(s*(v+1) for v in row) for s in (-1,1)]


def pin_lits(pins,flip=0):
    return [(v+1)*(1 if b^flip else -1) for v,b in pins]


def phys_state(board):
    return sum(1<<(v-1) for v in board.get_model() if 0<v<=81)


def check_state(raw,enabled,state,pins=(),coarse=()):
    assert 0<=state<1<<81
    for flip in (0,1):
        w=state^(((1<<81)-1) if flip else 0)
        bit=lambda n:(w>>n)&1
        assert all(0<sum(bit(n) for n in raw[j-1])<3 for j in enabled)
        assert all(bit(v)==(b^flip) for v,b in pins)
        assert all((sum(bit(3*g+i) for i in range(3))>=2)==bool(b^flip) for g,b in coarse)


def selector_oracle(raw):
    board=Cadical195()
    for i,row in enumerate(raw,1):
        for clause in nae(row):
            board.add_clause([-200-i,*clause])
    return board


def query(rows,ids,pins):
    with Cadical195(bootstrap_with=[c for i in ids for c in nae(rows[i-1])]) as board:
        vals=[]
        for flip in (0,1):
            sat=board.solve(assumptions=pin_lits(pins,flip))
            if sat:check_state(rows,ids,phys_state(board),tuple((n,b^flip) for n,b in pins))
            vals.append(sat)
        assert vals[0]==vals[1]
        return vals[0]


def coarse_definition():
    result=[]
    for g in range(27):
        for x,y in combinations(range(3*g+1,3*g+4),2):
            result.extend([(-x,-y,82+g),(x,y,-82-g)])
    return result


def bits_for_pins(coarse,feeds):
    # All successful states obey each coarse NAE and each signed forbidden context.
    res=coarse_definition()
    for row in coarse:
        res.extend(tuple(s*(82+g) for g in row) for s in (-1,1))
    for f in feeds:
        for flip in (0,1):res.append(tuple(-x for x in pin_lits(f.wrong,flip)))
    return res
