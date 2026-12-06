"""One row per registered physical pattern; common bank and roots inherited from C."""
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory, gettempdir

HERE = Path(__file__).resolve().parent
BANK = next((HERE.parents[2]/'experiments/SPLITTING-COUNTS-20261206-001C').glob('*'))
sys.path[:0] = [str(HERE),str(BANK)]
import balanced
import patterns
import radial

MODE = 'observed'


def compiled():
    source=HERE/'integer_checks.cpp'
    digest=sha256(source.read_bytes()).hexdigest()[:16]
    binary=Path(gettempdir())/f'splitting-balanced-{digest}'
    if not binary.exists():
        with TemporaryDirectory(dir=binary.parent,prefix='splitting-balanced-build-') as tmp:
            temporary=Path(tmp)/'integer-checks'
            subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra','-pedantic',str(source),'-o',str(temporary)],check=True)
            os.replace(temporary,binary)
    return str(binary)


def setup(params):
    global MODE
    MODE=params.get('mode','observed')
    assert MODE in ('observed','null')
    compiled()


def cases():
    for item in patterns.open_json(patterns.BANK)['patterns']:
        yield item['key'],{'mode':MODE,'key':item['key']}


def enrollment(graph,roots):
    groups=balanced.parts(graph)
    membership={v:group[0] for group in groups for v in group}
    rows=[]
    for root in roots:
        depths=radial.distances(graph,root)
        rows.append({'root':root,'component':membership[root],'eccentricity':max(depths)})
    summary=[{'component':g[0],'n':len(g),
              'enrolled_roots':[r['root'] for r in rows if r['component']==g[0] and r['eccentricity']>=10]}
             for g in groups]
    return {g[0]:g for g in groups},rows,summary


def draw(p,knots,roots,binary,is_null):
    graph=balanced.adjacency(p.n,knots)
    groups,rows,summary=enrollment(graph,roots)
    for rec in summary:
        if not rec['enrolled_roots']:
            rec['status']='not_enrolled'
            continue
        region=groups[rec['component']]
        local={v:i for i,v in enumerate(region)}
        supports=[tuple(local[v] for v in row) for row in knots if row[0] in local]
        compressed=balanced.adjacency(len(region),supports)
        result=balanced.measure(compressed,supports,[p.names[i] for i in region],p.metadata,binary,is_null)
        result['deleted']=[region[i] for i in result['deleted']]
        rec.update(result)
    return {'incidence_sha256':sha256(patterns.canonical_bytes([p.names,knots])).hexdigest(),
            'roots':rows,'components':summary}


def run(case_id,case):
    p,=patterns.load_patterns([case_id])
    mode=case['mode']
    roots=patterns.planned_roots(p)
    raw={'pattern':case_id,'kind':p.metadata['kind'],'cohort':p.metadata['cohort'],
         'names':p.n,'knots':p.m,'source_incidence_sha256':p.incidence_sha256}
    if mode=='observed':
        return raw|{'observed':draw(p,p.knots,roots,compiled(),False)}
    original=balanced.adjacency(p.n,p.knots)
    _,rows,_=enrollment(original,roots)
    selected=[r['root'] for r in rows if r['eccentricity']>=10]
    nulls=[]
    if selected:
        for replicate in range(2):
            seed=patterns.null_seed(p,'unconditional',replicate)
            new,switch=radial.switch(p.knots,2*p.m,random.Random(seed))
            nulls.append({'replicate':replicate,'seed':seed,'switch':switch,
                          **draw(p,new,selected,compiled(),True)})
    return raw|{'qualifying_observed_roots':selected,'unconditional':nulls}
