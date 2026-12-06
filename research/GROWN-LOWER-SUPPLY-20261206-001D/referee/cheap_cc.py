"""32 original public words, eight own releases, eight no-bypass clauses and one 4-to-3 input."""
from itertools import product
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Minisat22
from survivors import ARCH, inventory
from verify_physical import HERE, cnf, decoded, literals, read


def model(rows,fixed,clauses):
    with Minisat22(bootstrap_with=cnf(rows,None)+clauses) as b:
        if not b.solve(assumptions=literals(fixed)):
            return None
        mask=sum(1<<v for v in {n for row in rows for n in row})
        return hex(mask&sum(1<<(x-1) for x in b.get_model() if x>0))


def check(rows,ps):
    pins=dict(ps[0]['pins']+ps[1]['pins'])
    feeds=[[f for s in p['leaves_in_order'] for f in s['ordered_measured_hidden']] for p in ps]
    hidden=[[h for m,h in group] for group in feeds]; measured={m for group in feeds for m,h in group}
    assert all(pins[m]==1 for m in measured)
    public=sorted(set(pins)-measured)
    assert len(public)==5
    hidden_total=set(hidden[0]+hidden[1]); fixed=[(m,1) for m in sorted(measured)]
    blocked={}; free={}
    for w in product((0,1),repeat=len(public)):
        q=list(zip(public,w,strict=True))+fixed
        u=model(rows,q,[literals((h,0) for h in hidden_total)])
        if u is None:
            filled=model(rows,q,[]); assert filled is not None
            blocked[''.join(map(str,w))]=filled
        else:
            free[''.join(map(str,w))]=u
    target=''.join(str(pins[v]) for v in public)
    assert set(blocked)=={target}
    returned=[]
    for side,p in enumerate(ps):
        for i,d in enumerate(p['cuts0']):
            co=rows[:d]+rows[d+1:]; h=hidden[side][i]
            pres=[(v,int(v!=h)) for v in sorted(hidden_total)]
            own=model(co,[*pins.items(),*pres],[])
            bypass=model(co,list(pins.items()),[literals((v,0) for v in hidden[1-side])])
            returned.append({'side':side,'cut0':d,'designated_hidden':h,'own_changes_and_other_seven_held':own,
                             'possible_opposite_hidden_changes':bypass})
    left={n for f in ps[0]['leaves_in_order'][0]['ordered_measured_hidden'] for n in f}
    right={n for f in feeds[1] for n in f}; common,=set(dict(ps[0]['pins']))&set(dict(ps[1]['pins']))
    groups=[literals((n,v) for n in group) for group in (left,right) for v in (0,1)]
    mixed=model(rows,[(common,pins[common])],groups)
    return {'five_public_originals':public,'nominated_public_word':target,'intact_U_at_only_forced_word':blocked,
            'original_countermodel_at_each_other_public_word':free,'all_eight_cuts':returned,
            'all_eight_have_designated_return_and_no_crossed_bypass':all(z['own_changes_and_other_seven_held'] is not None and z['possible_opposite_hidden_changes'] is None for z in returned),
            'one_shared_public_mixed_original_for_4_to_3':mixed}


def run():
    found={}
    for hist,r,d,ids,rows,all_cases in inventory():
        for case in all_cases:
            f,h=read(Path(case['path']));assert h==case['sha256'];q,=f['passing_candidates']
            if q['family']!='CC':continue
            record=check(rows,decoded({'source_receipt':f['base_source']},q))
            found[Path(case['path']).name]=record
            print(Path(case['path']).name,record['nominated_public_word'],record['all_eight_have_designated_return_and_no_crossed_bypass'],record['one_shared_public_mixed_original_for_4_to_3'])
    return found


if __name__=='__main__':
    p=HERE/'cheap_cc.json';p.write_text(json.dumps(run(),indent=2)+'\n');print(sha256(p.read_bytes()).hexdigest())
