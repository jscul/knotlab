"""Recheck the two sampled joint births with each private measurement restricted to grown names."""
from pathlib import Path
import json,gzip
from subprocess import check_output
import sys
ROOT=Path(__file__).resolve().parents[2]
EPIC=Path(__file__).resolve().parent.name[:-1]
sys.path.insert(0,str(ROOT/'research'/(EPIC+'C')/'observed_replay'))
from ancestry import replay
sys.path.insert(0,str(ROOT/'experiments'/(EPIC+'B')/(EPIC+'B-E001_separate_parts')))
from observer import evaluate
def stricter(i):
    p=next((ROOT/'artifacts'/(EPIC+'C')).glob(f'*/archive/stratified-{i:03d}.json.gz'))
    a=json.loads(gzip.decompress(p.read_bytes()))
    ref=a['lower'];hdr=json.loads(gzip.decompress(check_output(['git','show',ref['seal']+':'+ref['path']],cwd=ROOT)))
    mark,=[x for x in a['accepted_birth_reads'].values() if x['read']['status']=='qualified']
    r=replay(hdr,mark['first_observed_path'],mark['read']['actual_offer']['raw_draw'])
    result=evaluate(hdr['real_start'],r['events'][:-1],r['events'][-1],limits=dict(original_private_measurement=False,colorings_per_pair=16384,distinct_quartets=400000,conflicts_per_query=1000000,backgrounds_per_comparison=4096))
    return dict(family=i,birth=mark['birth'],stage=mark['stage_sha256'],status=result['status'],reads=result.get('distinct_read_tables',0),pairs=result['pair_searches'],unresolved=result.get('unresolved_reasons',[]),certificate=result.get('certificate'))
if __name__=='__main__':
    out=dict(scope='Secondary comparison on the same two historical positives, both private measured names grown before the close.',cases=[stricter(i) for i in (4,6)])
    (ROOT/'research'/(EPIC+'C')/'grown_measurements.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(i['family'],i['birth'],i['status'],i['reads']) for i in out['cases']])
