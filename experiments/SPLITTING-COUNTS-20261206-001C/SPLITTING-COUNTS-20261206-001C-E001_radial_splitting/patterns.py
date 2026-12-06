"""The fixed written-knot bank shared by both splitting-count comparisons."""

from base64 import b64decode
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import sys
from zlib import decompress


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ART=ROOT/'artifacts'/HERE.parent.name/HERE.name
BANK=HERE/'patterns.json'
STUDY=HERE.parent.name
SHAPE=ROOT/'experiments/GROWTH-STATISTICS-20261121-001A/GROWTH-STATISTICS-20261121-001A-E001_blind/sources.py'
WEAVE=ROOT/'experiments/DOUBLE-MEET-20261118-001B/DOUBLE-MEET-20261118-001B-E001_patches/weavelib.py'
CLOSED=ROOT/'experiments/LONG-LOOP-20261111-001A/LONG-LOOP-20261111-001A-E001_long_loops/flat_worlds.py'
TUBE=ROOT/'experiments/GROW-CHOOSE-20261109-001A/GROW-CHOOSE-20261109-001A-E001_dynamics_chosen_growth/choose_lib.py'
BAND_ONE=ROOT/'artifacts/GROW-CHOOSE-20261109-001A/GROW-CHOOSE-20261109-001A-E001_dynamics_chosen_growth/run/result.json'
BAND_ALL=ROOT/'artifacts/GROW-ALL-20261109-001A/GROW-ALL-20261109-001A-E001_every_allowed_cut_at_once/run/result.json'
FREE=ROOT/'artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap/growth'
PAIR=ROOT/'artifacts/GROWN-LOWER-SUPPLY-20261206-001B/GROWN-LOWER-SUPPLY-20261206-001B-E001_size_and_supply'
ORDINARY=ROOT/'experiments/ORDINARY-DYNAMICS-20261120-001A/ORDINARY-DYNAMICS-20261120-001A-E001_ordinary/end_operator.py'
ORDINARY_DATA=ROOT/'artifacts/ORDINARY-DYNAMICS-20261120-001A/ORDINARY-DYNAMICS-20261120-001A-E001_ordinary/source_cert.json'
GROWTH_SOURCE=ROOT/'experiments/GROWTH-STATISTICS-20261121-001B/GROWTH-STATISTICS-20261121-001B-E001_search/source.py'
GROWTH_CALIBRATION=ROOT/'artifacts/GROWTH-STATISTICS-20261121-001B/GROWTH-STATISTICS-20261121-001B-E001_search/calibration.json'


def canonical_bytes(x):
    return json.dumps(x,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')


def sha_file(path):
    return sha256(path.read_bytes()).hexdigest()


def require(p,message):
    if not p:
        raise ValueError(message)


def binding(path):
    return {'path':str(path.relative_to(ROOT)),'sha256':sha_file(path)}


@cache
def open_json(path):
    return json.loads(path.read_bytes())


@cache
def module(path):
    name='splitting_source_'+path.stem
    spec=spec_from_file_location(name,path)
    source=module_from_spec(spec)
    sys.modules[name]=source
    spec.loader.exec_module(source)
    return source


@dataclass(frozen=True)
class Pattern:
    key: str
    names: tuple
    knots: tuple
    metadata: dict
    landmarks: tuple

    @property
    def degree(self):
        counts=Counter(n for row in self.knots for n in row)
        return tuple(counts[n] for n in range(len(self.names)))

    @property
    def incidence_sha256(self):
        return sha256(canonical_bytes([self.names,self.knots])).hexdigest()

    @property
    def n(self):
        return len(self.names)

    @property
    def m(self):
        return len(self.knots)

    def record(self):
        return {'key':self.key,'names':self.names,'knots':self.knots,'metadata':self.metadata,'landmarks':self.landmarks,
                'incidence_sha256':self.incidence_sha256,'degree':self.degree}


def compact(key,rows,info,landmarks=(),name_order=None):
    raw=tuple(tuple(row) for row in rows)
    used={v for row in raw for v in row}
    names=tuple(sorted(used,key=canonical_bytes) if name_order is None else name_order)
    require(used==set(names) and len(names)==len(used) and all(len(set(r))==len(r) and len(r)>=3 for r in raw),
            'Written roster has missing identities or repeated names in a knot')
    require(len({frozenset(r) for r in raw})==len(raw),'The roster contains duplicate unordered knots')
    lookup={v:i for i,v in enumerate(names)}
    return Pattern(key,names,tuple(tuple(lookup[v] for v in row) for row in raw),info,tuple(lookup[v] for v in landmarks if v in lookup))


def weave_patch(item):
    w=module(WEAVE)
    a,b=item['args']
    raw=tuple(tuple(w.verts(t)) for t in sorted(w.parallelogram(a,b)))
    return compact(item['key'],raw,item | {'law':'not-all-equal on each written knot','reach':'fixed open patch',
                   'bindings':[binding(WEAVE)],'parameters':{'open_widths':[a,b]}},((a//2,b//2),(0,0)),
                   tuple(sorted({x for t in raw for x in t})))


def closed_weave(item):
    f=module(CLOSED)
    a,b,c=item['args']
    n,raw,edge_width=f.torus(f.Lattice(a,b,c))
    names=tuple((x,y) for x in range(a) for y in range(c))
    rows=tuple(tuple(names[v] for v in t) for t in raw)
    require(len(names)==n and len(rows)==2*n,'The exact periodic family changed')
    return compact(item['key'],rows,item | {'law':'not-all-equal on each written knot','reach':'fixed closed weave',
                   'bindings':[binding(CLOSED)],'parameters':{'period_vectors':[[a,b],[0,c]],'published_edge_width':edge_width}},
                   ((0,0),),names)


def rule_rows(item):
    sys.path.insert(0,str(ROOT/'tools'))
    try:
        from knotlab import worlds
    finally:
        sys.path.remove(str(ROOT/'tools'))
    parameter,=item['args']
    rules,leaves=(worlds.thread(parameter) if item['kind']=='chain' else worlds.knot_tree(parameter))
    rows=tuple((*sorted(rule.premises),rule.result) for rule in rules)
    return compact(item['key'],rows,item | {'law':'the authored two-premise atom with its result','reach':'deterministic authored rule pattern',
                   'bindings':[binding(Path(worlds.__file__))]},(leaves[0],leaves[len(leaves)//2],rules[-1].result))


def expansion_certificate(n,edges):
    counts={s:None for s in range(1,n//2+1)}
    for sign in range(1,(1<<n)-1):
        size=sign.bit_count()
        if size not in counts:
            continue
        crossing=sum(((sign>>a)^(sign>>b))&1 for a,b in edges)
        if counts[size] is None or crossing<counts[size]:
            counts[size]=crossing
    return counts


def expander_cycle(item):
    sys.path.insert(0,str(ROOT/'tools'))
    try:
        from knotlab import depth
    finally:
        sys.path.remove(str(ROOT/'tools'))
    copies,=item['args']
    size,constructor=depth.cubic('petersen')
    base=set(tuple(sorted(t)) for t in constructor)
    left,right=(0,1),(2,3)
    require({left,right}<=base and copies>=3,'The declared closed joining ports changed')
    src=sorted(base-{left,right})
    edges=[]
    for i in range(copies):
        edges.extend(((i,u),(i,v)) for u,v in src)
        nxt=(i+1)%copies
        edges.extend(tuple(sorted(((i,u),(nxt,v)))) for u,v in zip(right,left,strict=True))
    edges=tuple(sorted(edges))
    positions=[(i,u) for i in range(copies) for u in range(size)]
    held={p:[] for p in positions}
    for e in edges:
        for p in e:
            held[p].append(e)
    require(set(map(len,held.values()))=={3},'A joined patch lost its cubic contact count')
    rows=tuple(tuple(held[p]) for p in positions)
    return compact(item['key'],rows,item | {'law':'even parity on the three contact identities held at each position',
                   'reach':'supplied closed control constructed from archived copies','bindings':[binding(Path(depth.__file__))],
                   'parameters':{'copies':copies,'block':'Petersen','removed_position_pairs':[left,right],
                                 'uncut_block_minimum_boundary_by_subset_size':expansion_certificate(size,base)}},
                   (edges[0],),edges)


@cache
def ordinary_frames(cohort,ordinal,law):
    operator=module(ORDINARY)
    if cohort=='named':
        cases=sorted(open_json(ORDINARY_DATA)['source_cases'].items())
        name,entry=cases[ordinal]
        founder=tuple(map(tuple,entry['literal_stars']))
        field='parity' if law=='parity' else 'NAE'
        totals=entry[f'{field}_birth_counts_including_source']
        require(totals[0]==len(founder),'Ordinary reference founder count changed')
        counts=totals[1:]
        provenance=[binding(ORDINARY_DATA)]
        weight='one per fixed author-supplied source, first four sorted archived case IDs'
    else:
        entry=open_json(GROWTH_CALIBRATION)['admitted'][ordinal]
        before=sys.path[:]
        try:
            sys.path.insert(0,str(ROOT/'tools'))
            painter=module(GROWTH_SOURCE)
        finally:
            sys.path[:]=before
        start=painter.decode(painter.Proposal.from_record(entry['proposal']))
        require(start is not None and painter.founder_code(start)==entry['founder'],'Weighted ordinary source identity changed')
        founder=tuple(map(tuple,start.stars))
        counts=[x['births'] for x in entry['growth'][law]['rounds']]
        name=f"admitted {ordinal}, proposal {entry['index']}"
        provenance=[binding(GROWTH_CALIBRATION),binding(GROWTH_SOURCE)]
        weight='first four lawful development reference starts: size 4/5/6 uniformly, uniform labelled tree, probability 1/2 of one extra meeting, per-founder 1/2 spare distinction; conditioned by the recorded reference enrollment'
    all_rows=founder
    n=max(x for row in founder for x in row)+1
    for expected in counts:
        end=operator.from_stars(all_rows)
        turn=operator.step(end,law)
        require(turn.status=='extend' and len(turn.parents)==expected,'Archived ordinary birth count did not replay')
        owner=defaultdict(list)
        for k,row in enumerate(all_rows):
            for value in row:
                owner[value].append(k)
        loose=defaultdict(list)
        for value,ks in sorted(owner.items()):
            if len(ks)==1:
                loose[ks[0]].append(value)
        available={k:iter(row) for k,row in loose.items()}
        births=[]
        for parents,fresh in zip(turn.parents,turn.fresh,strict=True):
            births.append((*[next(available[k]) for k in parents],*range(n,n+fresh)))
            n+=fresh
        require(all(next(row,None) is None for row in available.values()),'An ordinary complete round failed to spend old loose distinctions')
        all_rows+=tuple(births)
    end=operator.from_stars(all_rows)
    active=tuple(all_rows[k] for k in end.opens)
    return founder,all_rows,active,{'source':name,'sampling':weight,'complete_archived_rounds':len(counts),
                                     'birth_counts':counts,'bindings':[binding(ORDINARY),*provenance]}


def ordinary(item):
    cohort,ordinal,law,view=item['args']
    founder,accumulated,active,info=ordinary_frames(cohort,ordinal,law)
    selected={'founder':founder,'accumulated':accumulated,'active':active}[view]
    reach={'founder':'supplied or drawn founder alone','accumulated':'literal founder and all knots written through the archived endpoint',
           'active':'only the literal knots holding loose distinctions at the archived endpoint'}[view]
    return compact(item['key'],selected,item | info | {'law':f'complete ordinary end operator under {law}',
                   'reach':reach,'view':view,'available':bool(selected),
                   'nearest_source_stop':'there are no active knots left at the last archived complete round' if not selected else None},
                   (0,),tuple(sorted({n for row in selected for n in row})))


def w_pair(item):
    i,horizon=item['args']
    summary=FREE/'eligibility.json'
    node=FREE/'histories'/f'h{i:04d}.json'
    receipt=open_json(node)
    parent=open_json(summary)
    packed=decompress(b64decode(receipt['births_zlib'],validate=True))
    require(sha256(packed).hexdigest()==receipt['births_sha256'],'A held-pair archived birth tape changed')
    base=tuple(map(tuple,parent['base']))
    trajectory=tuple(map(tuple,json.loads(packed)))
    require(receipt['seed']==202612040500000+i and receipt['accepted_births']==len(trajectory)==600
            and parent['old_probability']==0.9 and receipt['cadence']==1 and horizon<=600,'Different held-pair weight or prefix')
    rows=base+trajectory[:horizon]
    return compact(item['key'],rows,item | {'law':'uniform held-pair chooser, 0.9 old third, every-birth whole gate',
                   'reach':'observed held-pair seeded growth on an independently grown archived 32-knot lower',
                   'sampling':'first four preregistered upper seeds, each truncated at the same accepted count',
                   'parameters':{'seed':receipt['seed'],'accepted_horizon':horizon,'starting_knots':len(base)},
                   'bindings':[binding(summary),binding(node)]},(0,27),tuple(sorted({n for row in rows for n in row})))


def pairgrow(item):
    i,selector=item['args']
    path=PAIR/f'growth-{i}.json'
    d=open_json(path)
    if selector=='raw':
        rows=tuple(map(tuple,d['all_retained_raw_knots']))
        require(len(rows)==d['retained_count'] and d['outcome']=='complete','Raw prior native tape did not land')
    else:
        saved,=(s for s in d['snapshots'] if s['target_sizes']==['thinned'])
        map_=saved['physical_name_for_original_index']
        rows=tuple(tuple(map_[n] for n in t) for t in saved['roster'])
        require(sha256(canonical_bytes(rows)).hexdigest()==saved['physical_roster_sha256'],'Thinned physical row binding changed')
    return compact(item['key'],rows,item | {'law':'native PAIR-GROW pair/s/k0, 20 tries, height three',
                   'reach':'archived height-three group growth from the same earlier grown layer' if selector=='raw' else 'recorded native deletion endpoint',
                   'sampling':'both previously completed stream indices 0 and 2, with uncensored thinner match',
                   'parameters':{'seed':d['seed'],'selector':selector},'bindings':[binding(path)]},(0,),
                   tuple(sorted({n for row in rows for n in row})))


def cubic(item):
    rounds,=item['args']
    data,_=module(SHAPE).cubic_pattern(rounds)
    rows=tuple(data.knots)
    require([len(row) for row in rows[:1]]==[3] and all(4<=len(row)<=6 for row in rows[1:]),'The cubic law was changed to a ternary presentation')
    return compact(item['key'],rows,item | {'law':'even parity, one seed then simultaneous native loose-distinction policy',
                   'reach':'deterministic native serializable construction, original arities preserved',
                   'parameters':{'complete_rounds':rounds},'bindings':[binding(SHAPE)]},(0,),tuple(range(len(data.owners))))


def tube_labels(item):
    a,b,g,which,_=item['args']
    if which=='supplied':
        return list(range(a)),list(range(b)),g,[]
    path,index,tape=(BAND_ONE,1,'inserted') if which=='chosen' else (BAND_ALL,3,'allowed')
    record=open_json(path)['runs'][index]
    cols,rows=list(range(3)),list(range(3))
    def unravel(n):
        if isinstance(n,int):
            return n
        t,k=n[1:].split('.')
        return ('b',int(t),int(k))
    for age,epoch in enumerate(record['lags']):
        if len(cols)==a and len(rows)==b:
            break
        previous=[('row',x) for x in rows]+[('col',x) for x in cols]
        for kind,site in epoch[tape]:
            chosen=unravel(site)
            k=previous.index((kind,chosen))
            seq=rows if kind=='row' else cols
            seq.insert(seq.index(chosen)+1,('b',age,k))
    require((len(cols),len(rows))==(a,b),'The authentic band insertion row labels changed')
    return cols,rows,g,[binding(path)]


def literal_bits(word):
    while word:
        x=word&-word
        word^=x
        yield x.bit_length()-1


def band_tube(item):
    cols,rows,g,sources=tube_labels(item)
    law=module(TUBE).Tube2(cols,rows,g).build()
    equivalents=tuple(tuple(literal_bits(row)) for row in law.M)
    require(all(len(p)==2 for p in equivalents),'A native update ceased to be a three-place parity relation')
    turns=item['args'][-1]
    literal=tuple(((t,law.keys[old[0]]),(t,law.keys[old[1]]),(t+1,law.keys[new]))
                  for t in range(turns) for new,old in enumerate(equivalents))
    enrolled=item['args'][-2]!='supplied'
    return compact(item['key'],literal,item | {'law':'actual rule-60 (12,12) update, even parity of output and its two true inputs',
                   'reach':'literal update relations from a recorded reached band stage' if enrolled else 'supplied larger band using the same authored update',
                   'bindings':[binding(TUBE),*sources],'parameters':{'columns':len(cols),'rows':len(rows),'g':g,'update_steps':turns}})


BUILDERS={'weave_patch':weave_patch,'closed_weave':closed_weave,'chain':rule_rows,'knot_tree':rule_rows,
          'expander_cycle':expander_cycle,'ordinary':ordinary,'w_pair':w_pair,'pairgrow':pairgrow,'cubic':cubic,'band_tube':band_tube}


def load_patterns(keys=None, path=BANK):
    """Yield Patterns in manifest order, validating any explicitly requested IDs."""
    bank=open_json(path)
    rows=bank['patterns']
    known={p['key'] for p in rows}
    require(len(known)==len(rows),'Duplicate pattern identity')
    chosen=known if keys is None else set(keys)
    require(chosen<=known,'Invalid requested pattern ID')
    for item in rows:
        if item['key'] in chosen:
            yield BUILDERS[item['kind']](item)


def domain_seed(*labels):
    return int.from_bytes(sha256(canonical_bytes([STUDY,*labels])).digest(),'big')


def planned_roots(pattern):
    ranked=sorted(range(pattern.n),key=lambda v:(domain_seed('root',pattern.key,pattern.names[v]),v))[:8]
    return tuple(dict.fromkeys([*ranked,*pattern.landmarks]))


def null_seed(pattern,mode,rep,root=None):
    if mode=='unconditional' and root is None:
        return domain_seed('exchange',mode,pattern.key,rep)
    if mode=='root_spheres' and root is not None:
        return domain_seed('exchange',mode,pattern.key,pattern.names[root],rep)
    raise ValueError('Specify a physical root only for a root-conditioned exchange')
