"""List the recorded continuations of the two prospectively found joint births."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess

BASE = Path(__file__).resolve().parents[2]
EPIC = Path(__file__).resolve().parent.name
FAMILY = 'WEIGHTED-PASSING-20261205-001A'
SEAL = '0f709a270c4041c04c4294622c688d5f18342c05'

def inventory(ix, age):
    blob = subprocess.check_output(['git','show',f'{SEAL}:artifacts/{FAMILY}/{FAMILY}-E001_sampling/families/stratified/root-{ix}.json.gz'],cwd=BASE)
    old=json.loads(gzip.decompress(blob))
    evidence=next((BASE/'artifacts'/(EPIC+'C')).glob(f'*/archive/stratified-{ix:03d}.json.gz'))
    rows=json.loads(gzip.decompress(evidence.read_bytes()))['accepted_birth_reads']
    mark,= [entry for entry in rows.values() if entry['read']['status']=='qualified' and entry['birth']==age]
    first=mark['first_observed_path']
    branch={'root':None}
    stages={'root':tuple(map(tuple,old['real_start']))}
    matching_paths=[]
    seeds={}
    for item in old['ledger']:
        kind=item['kind']
        if kind=='stratify':
            for node in item['children']:
                branch[node['path']]=branch[item['path']]
                stages[node['path']]=stages[item['path']]
        elif kind=='resample':
            for node in item['children']:
                branch[node['child']]=branch[node['parent']]
                stages[node['child']]=stages[node['parent']]
        elif kind=='raw':
            path=item['path'];raw=item['raw']
            if raw[5]!='accepted':
                continue
            stages[path]+=(tuple(raw[4]),)
            if raw[1]==age and raw[2]==mark['read']['actual_offer']['held_pair']:
                stamp=sha256(json.dumps(stages[path],separators=(',',':')).encode()).hexdigest()
                if stamp==mark['stage_sha256']:
                    matching_paths.append(path)
                    branch[path]=()
            elif branch[path] is not None and raw[1]>age:
                branch[path]=branch[path]+(tuple(raw[4]),)
                key=branch[path];seeds.setdefault(key,(path,raw[1],raw[0],raw[2]))
    assert first in matching_paths
    # Upper operands are the two names that each lower omission releases.
    ops=set(mark['read']['certificate']['joined'])
    directly_used=sorted((seq,pr) for seq,pr in seeds.items() if ops.intersection(seq[-1]))
    return dict(source_family=ix,birth=age,raw=mark['read']['actual_offer']['raw_draw'],source_path=first,matching_paths=matching_paths,
              quartet=mark['read']['certificate']['axes'],lower_indices=mark['read']['certificate']['selected_lower_indices'],
              joining_operands=sorted(ops),donor_sha256=sha256(blob).hexdigest(),distinct_accepted_suffixes=len(seeds),
              longest_reached_birth=age+max(map(len,seeds),default=0),physical_uses=len(directly_used),
              earliest_use=min((dict(accepted=b,raw=raw,path=p,held=pair,knot=seq[-1]) for seq,(p,b,raw,pair) in directly_used),key=lambda row:row['accepted'],default=None))

if __name__=='__main__':
    data=dict(scope='Inventory of actual saved suffixes only. A physical use alone does not establish that the joint reading passed up.',new_growth_draws=0,cases=[inventory(6,24),inventory(4,32)])
    (BASE/'research'/EPIC/'saved_continuations.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data['cases'])
