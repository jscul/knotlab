"""Check all source and full 16-to-14 target relations through the canonical KnotLab CLI."""
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PRIOR='PAID-AND-DEEP-REUSE-20261205-001'
p=ROOT/'research'/PRIOR/'native_readings.py'
spec=spec_from_file_location('_direct_canonical_reference',p)
check=module_from_spec(spec);spec.loader.exec_module(check)
OUT=ROOT/'artifacts'/HERE.name/(HERE.name+'-E001_direct')


@cache
def verified(words,slot):
    return check.native((0,1,2,3),words,slot)['result']


def main():
    rows=[]
    for group in check.read(OUT/'enrollment-summary.json')['groups']:
        i=group['group']
        if not group['selected']:
            continue
        s=check.read(OUT/'source-control'/f'group-{i}.json.gz')['source']
        rows.append({'role':'source','group':i,'birth':s['source_birth'],'axes':s['quartet'],'contact':s['quartet'][-1],
                     'missing':s['old_excluded'],'native':verified(tuple(s['after_words']),3)})
        later=OUT/'later-readings'/f'group-{i}.json.gz'
        if not later.exists():
            continue
        for phase in check.read(later)['readings']:
            for loss in phase['losses']:
                if loss['exact_16_to_14']:
                    rows.append({'role':'target','group':i,'birth':phase['birth'],'axes':loss['axes'],
                                 'contact':loss['holder'],'direct':loss['offer_contains_holder'],
                                 'missing':loss['lost_by_bin'],'native':verified(tuple(loss['after_words']),loss['replaced_slot'])})
    assert all(v['native']['is_knot'] for v in rows)
    with (HERE/'native_readings.json').open('x') as out:
        json.dump(rows,out,indent=2);out.write('\n')
    print(len(rows),'canonical finite readings verified')


if __name__=='__main__':
    main()
