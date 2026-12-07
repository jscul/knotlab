"""Physical identities and exact local refusals for the inherited paid grammar."""
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import os
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PREV='FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001'
PREVD=PREV+'D'
D=ROOT/'experiments'/PREVD/(PREVD+'-E001_fifth_level')
OLD=ROOT/'research'/PREV/'paid_cost'
sys.path.insert(0,str(D))
from fourth_archive import RESULTS, faithful_replay as faithful, matched_width, paid_search, object_sha, read, file_sha
from fifth_fast_paid_job import exact_only,EarlierWords
from fifth_payment import actual_fourth

BANK=next((ROOT/'artifacts'/(PREV+'C')).glob('*/sources/w100-s00-n640-bank.json.gz'))
PLAN=RESULTS/'w100-s00-n640-C-topology_paid.json'
TAIL='FIFTH-JOIN-TAIL-20261206-001A'
SIGNED=ROOT/'artifacts'/TAIL/(TAIL+'-E001_remaining_pairs')/'signed.json.gz'
THIRD=HERE/'thirds'
FOURTH=HERE/'parents'


def dump(path,doc):
    path.parent.mkdir(parents=True,exist_ok=True)
    data=json.dumps(doc,separators=(',',':'),ensure_ascii=True).encode()
    if path.suffix=='.gz':data=gzip.compress(data,compresslevel=3,mtime=0)
    temp=path.with_name(path.name+f'.{os.getpid()}.tmp')
    temp.write_bytes(data);os.replace(temp,path)


def canon(doc):
    return sha256(json.dumps(doc,separators=(',',':'),sort_keys=True).encode()).hexdigest()


def frozen(doc):
    if isinstance(doc,list):return tuple(frozen(v) for v in doc)
    if isinstance(doc,dict):return {k:frozen(v) for k,v in doc.items()}
    return doc


@lru_cache(None)
def grammar():
    sources={Path(sys.modules[m].__file__).resolve() for m in (
        'paid_join','paid_order','paid_prefix','search','role_menu','readout','paid_top','paid',
        'faithful_replay','matched_width','paid_search','parent_polarity','wide_reading','measured_projection',
        'fifth_fast_paid_job','fifth_payment')}
    sources.update(OLD/x for x in ('fast_ternary.py','ternary_cover.cpp'))
    return {'physical_grammar_sources':{str(p.relative_to(ROOT)):file_sha(p) for p in sorted(sources)},
            'third_caps':dict(faithful.search.BOUNDS),'fourth_top_paid_cap':8,'prebirth_observer':'literal both equal words'}


def third_key(base,proof):
    return canon({'base':base,'role':canon(proof),'grammar':canon(grammar()),'level':3})


def fourth_key(base,row,proofs):
    # The identity keeps the full actual signed precursor context. A pair of
    # role integers, a shared name, or failure of a different spelling cannot match.
    return canon({'base':base,'row':canon(row),'thirds':[third_key(base,p) for p in proofs],
                  'grammar':canon(grammar()),'level':4})


def literal_denial(base,tape):
    # If (u,v,x) and (u,v,y) are both written, a real write (x,y,z)
    # forbids 001 on (u,v,z). Check its physical absence on this literal stage.
    rows=base+faithful.menus.laws(tape)
    last=rows[-1]
    if tape[-1][2]:return None
    written=set(rows)
    for x,y in combinations(last,2):
        z=next(v for v in last if v!=x and v!=y)
        def pairs(at):
            return {tuple(v for v in q if v!=at) for q in rows[:-1] if at in q}
        for u,v in sorted(pairs(x)&pairs(y)):
            if len({u,v,x,y,z})!=5 or tuple(sorted((u,v,z))) in written:continue
            core=(tuple(sorted((u,v,x))),tuple(sorted((u,v,y))),last)
            return {'kind':'three_written_knots','missing_ternary':[u,v,z],'missing_words':['001','110'],
                    'three_literal_writes':core,'indices':[rows.index(q) for q in core],
                    'prefix_ended_at':len(tape),'physical_prefix_sha256':object_sha(rows)}
    return None


def physical_control_inputs():
    plan=read(PLAN);spec=plan['future_paid_cases'][0];bank=read(BANK)
    assert file_sha(BANK)==spec['bank']['sha256'] and object_sha(tuple(map(tuple,bank['base'])))==bank['base_sha256']
    previous=ROOT/spec['source']['file'];assert file_sha(previous)==spec['source']['sha256']
    signed=read(previous)
    return plan,bank,signed
