"""Registered fine rational weight, matched-root logical-ball readings."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
from multiprocessing import TimeoutError as PoolTimeout, get_context
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import gzip
import json
import os
import resource
import subprocess
import sys

from measure import HERE, ROOT, Roster, costs, distances, marks, first_names, profiles, rooted
import panel
from logical import small_bonds
from pysat.solvers import Solver

STUDY='FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001'
WEIGHTS=(1000,2000,*range(3740,3761),8000)
TAPES=(0,16,1,17,2,18,3,19)
SIZES=(12,20,64,256,1024)
CASES=[(w,t,n) for n in SIZES for t in TAPES for w in WEIGHTS]
CONTROL_WEIGHTS=(1000,3740,3750,3760,8000)
A=ROOT/'artifacts'/(STUDY+'A')/(STUDY+'A-E001_fine_weights')/'prefixes'
B=ROOT/'artifacts'/(STUDY+'B')/(STUDY+'B-E001_bracket_bonds')
EXE=None


def packed(doc):
    return json.dumps(doc,separators=(',',':')).encode()


def digest(body):
    return sha256(body).hexdigest()


def write_json(path,doc):
    body=packed(doc)
    if path.suffix=='.gz':
        body=gzip.compress(body,compresslevel=3,mtime=0)
    temp=path.with_suffix(path.suffix+'.tmp')
    temp.write_bytes(body)
    temp.replace(path)
    return digest(body)


@lru_cache(maxsize=1)
def manifest():
    rows=json.loads((A/'index.json').read_text())
    if isinstance(rows,dict):
        rows=rows['prefixes']
    return {item['file']:item for item in rows}


def load_source(w,t):
    name=f'w{w:04d}_s{t:02d}.json.gz'
    item=manifest()[name]
    raw=(A/name).read_bytes()
    assert digest(raw)==item['compressed_sha256']
    data=json.loads(gzip.decompress(raw))
    assert data['weight_thousandths']==w and data['seed_id']==t and data['names']==1024
    expected=int.from_bytes(sha256(f'{STUDY}A|accretion|tape_{t:02d}'.encode()).digest()[:8],'big')
    assert int(data['seed_integer'])==expected
    assert digest(packed(data['knots']))==data['knots_sha256']==item['knots_sha256']
    return data['knots'],dict(file=name,knots_sha256=data['knots_sha256'],
                  compressed_sha256=item['compressed_sha256'],seed_integer=expected)


def assert_distances(marked,matrix,ceiling):
    n=len(matrix)
    for x,targets in marked.items():
        expected={v:matrix[x][v] for v in range(n) if v!=x and matrix[x][v] is not None and matrix[x][v]<=ceiling}
        assert {v:rec['b'] for v,rec in targets.items() if rec['b']<=ceiling}==expected


def projected_seven(roster,marked):
    choices=[(x,y,w) for x,targets in sorted(marked.items()) for y,w in sorted(targets.items()) if w['b']==6]
    if not choices:
        return {'eligible':False}
    steps={x:distances(roster.graph,(x,)) for x in marked}
    x,y,chosen=next((p for p in choices if steps[p[0]][p[1]]>=6),choices[0])
    supp=chosen['cyclic_witness']
    clauses=[clause for triple in roster.knots for clause in
             ([v+1 for v in triple],[-v-1 for v in triple])]
    words=list(product((0,1),repeat=7))
    with Solver(name='g4',bootstrap_with=clauses) as solver:
        allowed={word for word in words if solver.solve(assumptions=[v+1 if b else -v-1 for v,b in zip(supp,word)])}
    assert 0<len(allowed)<128
    for i in range(7):
        assert len({w[:i]+w[i+1:] for w in allowed})==64
    labels='ABCDEFG'
    absent=[w for w in words if w not in allowed]
    projected=';'.join(' '.join(('~' if b else '')+name for b,name in zip(word,labels)) for word in absent)
    args=[sys.executable,'-B','-m','knotlab','check','--cnf',projected,'--loops',*labels[:-1],'--contact',labels[-1],'--json']
    result=json.loads(subprocess.check_output(args,env={**os.environ,'PYTHONPATH':str(ROOT/'tools')},cwd=ROOT,text=True,timeout=45))
    assert result['is_knot'] and len(result['allowed'])==len(allowed)
    return dict(eligible=True,pair=[x,y],steps=steps[x][y],bond=6,support_order=supp,
                projected_missing=[''.join(map(str,w)) for w in absent],whole_assignments_projected=128,
                allowed=len(allowed),all_deletions=64,knotlab_is_knot=result['is_knot'])


def measure_case(case):
    start=monotonic()
    w,t,n=case
    source,source_info=load_source(w,t)
    rows=first_names(source,n)
    roster=Roster(rows)
    assert len(roster.graph)==n and roster.attachments[3]==0
    roots=tuple(range(n)) if n<=64 else marks(t)
    matrix_cost=costs(roster)
    radius=6
    controls={}
    try:
        reached=rooted(EXE,matrix_cost,roots,7,45)
    except subprocess.TimeoutExpired:
        radius=5
        reached=rooted(EXE,matrix_cost,roots,6,45)
    data=profiles(roster,reached,radius+1)
    doc=dict(weight_thousandths=w,tape=t,names=n,roots=list(roots),knots=len(rows),
             prefix_sha256=digest(packed(rows)),source=source_info,profiles=data,
             marked_reader_radius=radius,all_supports_complete=n<=20,controls=controls)
    if n<=20 or (n==64 and w in CONTROL_WEIGHTS and t in (0,16)):
        supports=panel.bond_supports(roster,0 if n<=20 else 6,45)
        all_profiles,bd=panel.paired(roster,supports,0 if n<=20 else 6)
        assert_distances(reached,bd,min(radius,n-1 if n<=20 else 5))
        controls['independent_pair_distances_compared']=n*(n-1)//2
        if n<=20:
            doc['all_support_counts']=dict(sorted(Counter(map(len,supports)).items()))
            doc['full_pair_upper_hex']=bytes(255 if bd[i][j] is None else bd[i][j] for i in range(n) for j in range(i+1,n)).hex()
            # Exact full b/s/disagreement volume at every radius supplements the marked witness reader.
            doc['full_profiles']=all_profiles
        if n==12:
            literal=small_bonds(roster.knots,n)
            assert set(supports)=={tuple(s) for s in literal['minimal_supports']} and bd==literal['bond_distance']
            controls['all_assignments_examined']=1<<n
            controls['allowed_states']=literal['allowed']
        if n==64:
            controls['seven_name_sat']=projected_seven(roster,reached) if radius==6 else {'unread':True}
    name=f'w{w}_s{t:02d}_n{n}.json.gz'
    sign=write_json(B/'cases'/name,doc)
    return dict(file=name,weight_thousandths=w,tape=t,names=n,roots=len(roots),marked_radius=radius,
                full=n<=20,capped=radius<6,sha256=sign,seconds=round(monotonic()-start,5),
                worker_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                max_child_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)


def run_one(case):
    try:
        return measure_case(case)
    except (subprocess.TimeoutExpired,MemoryError) as err:
        w,t,n=case
        return dict(weight_thousandths=w,tape=t,names=n,unread=True,why=type(err).__name__)


def cap_worker():
    resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))


def main():
    global EXE
    started=monotonic()
    (B/'cases').mkdir(exist_ok=True)
    all_cases=[]
    cutoff=False
    with TemporaryDirectory(prefix='fifth-marked-balls-') as temp:
        EXE=Path(temp)/'marked';panel.BINARY=Path(temp)/'all'
        for binp,src in [(EXE,HERE/'marked_balls.cpp'),(panel.BINARY,panel.HERE/'cyclic_bonds.cpp')]:
            subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror','-o',str(binp),str(src)],check=True)
        with get_context('fork').Pool(2,initializer=cap_worker) as pool:
            it=pool.imap_unordered(run_one,CASES,chunksize=1)
            for _ in CASES:
                remaining=900-(monotonic()-started)
                if remaining<=0:
                    cutoff=True;break
                try:
                    all_cases.append(it.next(timeout=remaining))
                except PoolTimeout:
                    cutoff=True;break
                if len(all_cases)%96==0:
                    print(f'{len(all_cases)}/{len(CASES)} in {monotonic()-started:.1f} seconds',flush=True)
    measured={(a['weight_thousandths'],a['tape'],a['names']) for a in all_cases}
    write_json(B/'index.json',dict(cases=sorted(all_cases,key=lambda a:(a['names'],a['weight_thousandths'],a['tape'])),
         missing=[k for k in CASES if k not in measured],expected=len(CASES),two_workers=True,wall_cap=cutoff,
         seconds=round(monotonic()-started,4),source_index_sha256=digest((A/'index.json').read_bytes()),
         worker_memory_mib=512,per_cyclic_call_seconds=45,
         sampler='matched fine-weight A prefixes; see their content checksums in each case'))


if __name__=='__main__':
    main()
