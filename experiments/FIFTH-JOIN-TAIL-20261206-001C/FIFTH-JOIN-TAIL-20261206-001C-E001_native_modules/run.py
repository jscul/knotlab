from datetime import datetime,timezone
from hashlib import sha256
from itertools import combinations
import json
import resource
from time import perf_counter

from module import ROOT,OUT,J,BANK,SOURCE,RAW,X,ENTRY,EXIT,check_source,j_obstruction,seam_guard,lower,add_upper,digest


def save(path,value):
    path.write_text(json.dumps(value,indent=1)+'\n')
    return sha256(path.read_bytes()).hexdigest()


def main():
    start=perf_counter();base,parent=check_source()
    t=parent['physical_parent'];r=j_obstruction();guard=seam_guard(base,parent)
    assert len(base)==54 and t['losses']==['0010111','1101000'] and t['cuts']==[5,2,15,14]
    assert all(X not in [*p,v] and ENTRY not in [*p,v] and EXIT not in [*p,v] for p,v,_ in t['moves'])
    out=t['output'];held={tuple(sorted((*p,v)))for p,v,_ in t['moves']if out in (*p,v)}
    assert len(held)==2 and set.intersection(*map(set,held))=={49,53}
    OUT.mkdir(exist_ok=True,parents=True)
    material={'inputs':{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()for p in (J,BANK,SOURCE,RAW)},
              'J':r,'source_module':{'base':base,'physical_parent':t,'x':X,'entry':ENTRY,'exit':EXIT,
              'companion':49,'output':53,'every_actual_upper_row_avoids_shared_and_ports':True,
              'incident_originals':{str(v):[i for i,q in enumerate(base)if v in q]for v in (X,ENTRY,EXIT)},
              'source_output_rows':sorted(held),'recommended_sponsor_pairs_module_zero':[[35,44],[36,37]]},
              'local_control_union':guard}
    h=save(OUT/'module.json',material)
    summary={}
    for depth in (3,5):
        m=2**(depth-2);result=add_upper(lower(base,m),parent)
        assert result['lower_names']==47*m and result['lower_knots']==56*m-2
        assert result['shared_incident_knots']==14*m-2 and result['shared_neighbors']==14*m-1
        assert result['selvage']==38*m and len(result['separators'])==m-1
        assert all(result['shared_original'] not in [*payer,third]for payer,third,_ in result['upper'])
        assert all(v not in {i for p,z,_ in result['upper']for i in (*p,z)}for e in result['separators']for v in (e['separator'],e['exit'],e['entry']))
        for mod in result['modules']:
            assert len(mod['cause_indices'])==4 and mod['output']!=result['shared_original']
        name=f'depth{depth}.json';sig=save(OUT/name,result)
        summary[depth]={'file':name,'sha256':sig,'lower_sha256':result['lower_sha256'],'upper_sha256':result['upper_sha256'],
             'copies':m,'lower_names':result['lower_names'],'lower_knots':result['lower_knots'],'lower_selvage':result['selvage'],
             'shared_incident_knots':result['shared_incident_knots'],'shared_neighbors':result['shared_neighbors'],
             'native_old_lower_births':sum(q['kind']=='old'for q in result['lower_steps']),
             'native_fresh_lower_births':sum(q['kind']=='fresh'for q in result['lower_steps']),
             'offered_upper_rows':len(result['upper']),'candidate_causes':len(result['cause_indices']),
             'candidate_width':len(result['axes']),'candidate_holes':result['lost_words']}
    summary={'utc':datetime.now(timezone.utc).isoformat(),'module_sha256':h,'depths':summary,
             'worker_wall_seconds':perf_counter()-start,'worker_peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    save(OUT/'result.json',summary);print(json.dumps(summary,separators=(',',':')))


if __name__=='__main__':main()
