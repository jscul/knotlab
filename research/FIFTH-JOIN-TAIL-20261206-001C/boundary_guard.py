"""Read literal rows for every paid boundary star, including private comparison rows."""
from collections import Counter
from pathlib import Path
import json

R=Path(__file__).resolve().parents[2]
T='FIFTH-JOIN-TAIL-20261206-001C'
OUT=R/'artifacts'/T/(T+'-E001_native_modules')

def star(qs,v):return {q for q in qs if v in q}
def fixed(*a):return tuple(sorted(a))


def main():
    record=json.loads((OUT/'module.json').read_text());base=set(map(tuple,record['source_module']['base']))
    ctrl=set(map(tuple,record['local_control_union']['union']))
    expected={45:{(4,41,45)},33:{(4,32,33),(32,33,42)},42:{(32,33,42)}}
    for v,s in expected.items():assert star(ctrl,v)==star(base,v)==s
    assert (4,32,42) not in ctrl
    source=record['source_module']['physical_parent'];assert all(4 not in (*p,v)for p,v,_ in source['moves'])
    checks={}
    for depth in (3,5):
        d=json.loads((OUT/f'depth{depth}.json').read_text());modules=d['modules']
        seams={j for s in d['separators']for j in s['rows']}
        Q={tuple(q) for j,q in enumerate(d['lower'])if j not in seams}
        rows=[fixed(*pair,third)for pair,third,_ in d['upper']]
        strengths=[]
        for i in range(len(rows)+1):
            if i:Q.add(rows[i-1])
            reset_sets=[]
            for j,seam in enumerate(d['separators']):
                l=modules[j]['original_map'];r=modules[j+1]['original_map'];x=d['shared_original']
                a,b,c,u,v=l[45],r[33],l[41],r[32],r[42]
                assert a==seam['exit'] and b==seam['entry']
                assert star(Q,a)=={fixed(x,c,a)}
                assert star(Q,b)=={fixed(x,u,b),fixed(u,b,v)}
                assert star(Q,v)=={fixed(u,b,v)} and fixed(x,u,v)not in Q
                for endpoint in (a,b):
                    pairs1={tuple(z for z in q if z!=x)for q in star(Q,x)}
                    pairs2={tuple(z for z in q if z!=endpoint)for q in star(Q,endpoint)}
                    assert not pairs1 & pairs2
                reset_sets.append({a,b,v})
            assert sum(map(len,reset_sets))==len(set.union(*reset_sets))
            strengths.append(len(reset_sets))
        for mod in modules:
            z=mod['original_map']
            assert not set([z[4],z[33],z[42],z[45]])&{a for pair,v,_ in d['upper']for a in (*pair,v)}
        for pair in ((35,44),(36,37)):
            assert not set(pair)&{4,33,42,45}
        checks[depth]={'physical_upper_prefixes_including_empty':len(strengths),
           'separator_checks_across_all_prefixes':sum(strengths),'tested_seams':len(d['separators']),
           'reset_sets_are_disjoint':True,'receiver_is_present_with_only_the_required_star':True}
    proof={'source_reference_union':len(ctrl),'local_star':{v:sorted(s)for v,s in expected.items()},
           'unwritten':(4,32,42),'source_local_fork_counts':record['local_control_union']['fork_counts'],
           'local_comparison_arms':2*sum(record['local_control_union']['fork_counts'].values()),'global_actual_prefixes':checks}
    (OUT/'boundary_guard.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,separators=(',',':')))


if __name__=='__main__':main()
