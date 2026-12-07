"""Index every enrolled alternative and each scientifically credited donor route."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json

import donors as d
import records as archive
from substitution import menus_record


def available(n,age,third,group):
    path=d.HERE/group/f'{n}-{age:02d}-{third:03d}.json.gz'
    if not archive.exists(path):return None
    r=archive.read(path)
    if group=='cases':
        k=r['highest_fully_paid_depth']; p=r['best']
        levels=[p[str(j)]['actual'] if j<3 else p['3'] for j in range(1,k+1)]
    elif group=='alternate' and r['status']=='alternate_paid_depth_two':
        levels=[r['four_incoming_checks']['changed_actual'],r['paid_top']]
    elif group=='transported' and r['paid_depth']>=2:
        changed,=(v['actual'] for v in r['incoming'].values() if v['actual']['role']['mark']==age)
        levels=[changed,r['parents']['actual']]
        if r['paid_depth']==3:levels.append(r['top'])
    else:return None
    return (path,levels) if levels else None


def main():
    sources,cases=d.manifest()
    checks=archive.read(d.HERE/'checks.json.gz')
    checked={(r['n'],r['age'],r['third'],r['route']):r for r in checks}
    rows=[];stages={}
    for c in cases:
        if c.intended:continue
        n,age,t=c.n,c.age,c.third; required=2 if n==47 else 3
        stages.setdefault((n,age),Counter())
        dd={'n':n,'age':age,'third':t,'requested_depth':required,
            'physical_menu_key':f'{n}/{age}/{t}','tested_original_donor':(age in d.SLICE and t<n),
            'highest_paid_depth':0,'at_requested_depth':False,'routes':[]}
        for g in archive.GROUPS:
            opt=available(n,age,t,g)
            if not opt:continue
            path,levels=opt; height=len(levels);audit=checked[n,age,t,g]
            assert height==audit['depth']
            assert height<2 or audit['strict_own_parent_and_unaffected_sibling_at_two']
            route={'route':g,'bundle':str(archive.bundle_for(path).relative_to(d.HERE)),
                   'receipt_key':path.name,'highest_paid_depth':height,'readings':[]}
            if str(path.relative_to(d.HERE)) in archive.EXAMPLES:route['individual_example']=str(path.relative_to(d.HERE))
            for depth,result in enumerate(levels,1):
                role=result.get('role',result.get('proposal')); raw=result['raw']; table=raw['table']
                assert len(table['after_missing'])==2 and table['before_full']
                lower=[x for x,b in raw['interventions'].values() if x is not None]
                born=[b for x,b in raw['interventions'].values() if b is not None]
                assert len(set(lower))==2**depth
                assert (depth==1 or age in born)
                item={'depth':depth,'closing_birth':role.get('mark',len(role.get('tape',[]))),
                      'width':len(role['axes']),'axes':role['axes'],'lost_words':role['losses'],
                      'lower_indices_zero_based':lower,'lower_knots':[sources[n].base[i] for i in lower],
                      'individually_returning_upper_births':born,'paid_true_fresh_comparisons':result['paid']['comparisons']}
                if depth==3:item['common_original_between_paid_parents']=audit['shared_139_top_inputs']
                route['readings'].append(item)
            dd['routes'].append(route);dd['highest_paid_depth']=max(height,dd['highest_paid_depth'])
        dd['at_requested_depth']=dd['highest_paid_depth']>=required
        stages[n,age][dd['highest_paid_depth']]+=1;rows.append(dd)
    spectrum=Counter(r['highest_paid_depth'] for r in rows)
    meta=[]
    marks,_=menus_record.inputs()
    for s in marks:
        n,a=s['lower_names'],s['age']; spec=stages[n,a]; k=2 if n==47 else 3
        count=sum(v for h,v in spec.items() if h>=k); pop=s['current_names']
        meta.append({'n':n,'age':a,'other_legal_old':s['L'],'present_old':pop,'tested_donor_originals':sum(r['tested_original_donor'] for r in rows if r['n']==n and r['age']==a),
                     'same_depth':count,'same_depth_over_legal':str(Fraction(count,s['L'])),
                     'same_depth_over_current':str(Fraction(count,pop)),
                     'same_depth_raw_mass_for_this_payer':str(Fraction(9*count,10*s['held_pairs']*pop)),
                     'highest_paid_depth_counts':dict(sorted(spec.items()))})
    result={'case_key':['n','age','third'],'meaning_of_zero':'No credited reading in these fixed donor and alternate families. See tested_original_donor for scope.',
            'other_legal_old':len(rows),'tested_original_donor_cases':sum(r['tested_original_donor'] for r in rows),
            'at_requested_depth':sum(r['at_requested_depth'] for r in rows),
            'distinct_offers_with_at_least_depth':{i:sum(v for h,v in spectrum.items() if h>=i) for i in (1,2,3)},
            'stages':meta,'rows':rows}
    path=d.HERE/'credits.json';data=json.dumps(result,separators=(',',':')).encode()+b'\n'
    assert len(data)<8*1024*1024
    path.write_bytes(data);print(result['at_requested_depth'],result['distinct_offers_with_at_least_depth'],len(data),sha256(data).hexdigest())


if __name__=='__main__':main()
