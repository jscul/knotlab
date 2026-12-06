"""Test the fixed-value component decomposition on already adjudicated controls."""

from dataclasses import asdict
import json
from pathlib import Path
import sys
from time import perf_counter

from incidence import FLAGS, Lower, Part, compare, conditional_projection, mask


ROOT = Path(__file__).resolve().parents[2]
PRIOR = 'ALTERNATE-THINNINGS-20261206-001B'
sys.path.insert(0,str(ROOT/'experiments'/PRIOR/(PRIOR+'-E001_collision_prediction')))
import archive as previous
from collision import part_from_proof, require


def verdict(label, lower, a, b, *, known):
    r,values,x,y = compare(lower,a,b)
    flags = dict(zip(FLAGS,values,strict=True))
    read = conditional_projection(lower,a,b)
    observed = (flags['required_knots_separated'],flags['retained_measurements_separated'],
                all(row['factorizes'] for row in read),all(row['joint_words']==row['total_joint_words'] for row in read))
    require(observed==known,('wrong archived control disposition',label,observed,known))
    return {'label':label,'fixed_shared_original':r,'flags':flags,'conditional':read,
            'part_components':[asdict(p) for p in (x,y)]}


def supplied(archive):
    path = Path('artifacts')/(previous.OLD+'B')/previous.B_E/'screen-seek-paired-positive-fixture-first-signed-CC.json.gz'
    known = archive.read(path)
    source = previous.Source(known['base'],range(known['n']))
    case, = known['passing_candidates']
    sides = [Part.archived(part_from_proof({'parents':[p],'signed_original_pins':p['original_pins'],'physical_variant_indices':[i]},source))
             for i,p in zip(case['physical_variant_indices'],case['parents'],strict=True)]
    baseline = verdict('supplied copies',Lower(source.base,source.n),*sides,known=(True,True,True,True))
    bridge_path = Path('research')/(previous.OLD+'Q')/'paid_check'/'bridge.json'
    bridge = archive.read(bridge_path)
    require(tuple(bridge['bridge'])==(11,21,47) and bridge['passes'], 'incorrect registered paid bridge original')
    bridged = verdict('one archived paid knot (11,21,47)',Lower((*source.base,tuple(bridge['bridge'])),source.n),*sides,
                      known=(False,False,True,True))
    return [baseline,bridged]


def native(archive):
    source,compiled,_ = previous.old_draws(archive,0,'51')
    case, = [row for row in compiled['native_paid_candidates'] if row['case_id']=='stream-0-51-eight-05550731']
    sides = [Part.archived(part_from_proof({'parents':[p],'signed_original_pins':p['original_pins'],'physical_variant_indices':[i]},source))
             for i,p in zip(case['physical_variant_indices'],case['parents'],strict=True)]
    return verdict('known native paid reading, 51 originals',Lower(source.base,source.n),*sides,known=(False,False,True,True))


def small():
    r,a,b,c,d,e,f = range(7)
    first = Part(0,mask((r,a)),mask((r,a)),mask((c,)),mask((1,)),mask((r,a,c,d)))
    second = Part(1,mask((r,b)),mask((r,b)),mask((e,)),mask((2,)),mask((r,b,e,f)))
    keep = verdict('keep the knot that mentions the fixed original',Lower(((r,a,b),(a,c,d),(b,e,f)),7),first,second,
                   known=(False,False,False,False))
    first = Part(0,mask((r,a)),mask((r,a)),mask((b,)),mask((0,)),mask((r,a,b)))
    second = Part(1,mask((r,b,c)),mask((r,b,c)),mask((d,)),mask((1,)),mask((r,b,c,d)))
    set_mismatch = verdict('a measured name occupies the other required component',Lower(((r,a,b),(r,c,d)),5),first,second,
                           known=(True,False,False,False))
    return [keep,set_mismatch]


def bench():
    start = perf_counter()
    rows = tuple((i,(i+1)%81,(i+2)%81) for i in range(81))
    lower = Lower(rows,81)
    for removed in range(81):
        lower.fix(removed)
    masks_time = perf_counter()-start
    first,second = (Part(i,mask((0,2+20*i,3+20*i)),mask((0,2+20*i,3+20*i,4+20*i)),mask((5+20*i,6+20*i)),
                         mask(range(i*4,(i+1)*4)),mask((0,*range(2+20*i,9+20*i)))) for i in range(2))
    start = perf_counter()
    checks = 200000
    for _ in range(checks):
        compare(lower,first,second)
    return {'all_fixed_component_tables':81,'component_seconds':masks_time,'cached_pair_checks':checks,
            'cached_pair_seconds':perf_counter()-start}


if __name__=='__main__':
    started = perf_counter()
    archive = previous.Archive(ROOT,'6ece53070d')
    results = small()+supplied(archive)+[native(archive)]
    print(json.dumps({'controls':results,'fixture_elapsed_seconds':perf_counter()-started,
                      'bench':bench(),'archive_sha256':archive.reads},sort_keys=True))
