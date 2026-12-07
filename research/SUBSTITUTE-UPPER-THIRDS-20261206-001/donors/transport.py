"""Lift the paid 47-name alternate remainders into each marked 139-name constituent."""

from dataclasses import asdict
from time import perf_counter
from unittest.mock import patch

import donors as d
import records as archive
from other_part import stricter
from verify_upper import mapped_source


def paid_level(source,actor,tape,side,case,siblings,loc,other,native,obs):
    for idx,(start,end,axes,loss,cuts) in enumerate(loc.leaf_checks):
        field=f'incoming_{idx}'
        fragment=loc.moves[start:end]
        cooked,issue=d.prior.independent_names(source.n,fragment)
        assert issue is None
        m=min(v for _,v,f in fragment if f)
        ren=lambda v:v if v<source.n else v-m+source.n
        alone=d.menus.Branch(cooked,ren(axes[-1]),tuple(map(ren,axes)),loss,cuts,len(cooked),(),(),None,'transported_incoming')
        local=d.menus.Branch(fragment,axes[-1],axes,loss,cuts,len(fragment),(),(),None,'transported_incoming')
        contextual=d.global_branch(source,local,tape,start+10*side,len(fragment))
        siblings[field]={}
        for tag,b in (('alone',alone),('actual',contextual)):
            if not native.replay(b.moves)['passes']:return 'incoming_chronology'
            found,why=d.pay(source,b,native)
            if not found:return 'incoming_'+why
            siblings[field][tag]=found
    parents={}
    actor_start=len(actor[0].moves) if side else 0
    for tag,part in (('alone',loc),('actual',d.global_branch(source,loc,tape,actor_start,len(loc.moves)))):
        if not native.replay(part.moves)['passes']:return 'parent_chronology'
        found,why=d.pay(source,part,native)
        if not found:return 'parent_'+why
        strong=stricter(source.base,source.n,part)
        if not strong:return 'parent_crossing'
        parents[tag]=found|{'literal_parent_reimposition':strong}
    if side==0:
        contextual=d.global_branch(source,other,tape,len(loc.moves),len(other.moves))
        op,why=d.pay(source,contextual,native)
        if not op:return 'contextual_sibling_'+why
        parents['unchanged_sibling_in_actual_history']=op
    top,why=d.changed_next(source,tape,actor,loc,case,native,obs)
    return {'parents':parents,'top':top,'top_status':why}


def main():
    sources,cases=d.manifest()
    lookup={(c.age,c.third):c for c in cases if c.n==139 and not c.intended}
    src=sources[139]; low=sources[47].base
    ambient=d.prior.read(d.prior.ARCHIVE_139)
    written=d.prior.read(d.prior.ROOT/ambient['source_input'])
    oldmap=ambient['target_original_to_ambient']
    maps=[[oldmap[str(v)] for v in m['original_map']] for m in written['modules']]
    for hist in archive.paths('alternate'):
        initial=archive.read(hist)
        if initial['status']!='alternate_paid_depth_two':continue
        for side in (0,1):
            mapping=maps[side]
            age=initial['case']['age']+side*10
            case=lookup[age,mapping[initial['case']['third']]]
            output=d.HERE/'transported'/f'{case.n}-{age:02d}-{case.third:03d}.json.gz'
            if archive.exists(output):continue
            started=perf_counter()
            loc=mapped_source(low,initial['role'],mapping,src.base,139)
            parts=list(src.leaves);parts[side]=loc;other=parts[1-side]
            order,infos=d.menus.together(parts,(0,1),139)
            h=139+sum(int(f) for _,_,f in order);left,right=tuple(b['output'] for b in infos)
            mate,=set(parts[0].moves[-1][0])-{parts[0].output}
            sequence=order+(d.menus.offer((mate,left),h,True),d.menus.offer((left,h),right,False))
            entered,withheld=d.fixed_tape(src,case)
            assert sequence[:case.age]==entered[:case.age] and withheld not in d.laws(sequence)
            obs=d.prior.EarlierWords(); data={'case':asdict(case),'supplied_47_source':hist.name,'actual_tape':sequence}
            with d.prior.exact_only(obs),d.prior.declared_anchors(src.anchors),patch.object(d.reads,'exact_table',d.prior.wide_reading.exact_table):
                native=d.prior.faithful.NativeReplay(src.base)
                incoming={}; details=paid_level(src,parts,sequence,side,case,incoming,loc,other,native,obs)
                if isinstance(details,str):
                    data.update(status=details,paid_depth=0)
                else:
                    data.update(status=details['top_status'],paid_depth=3 if details['top'] else 2,incoming=incoming,**details)
            data['seconds']=perf_counter()-started
            d.dump(output,data)
            print(age,case.third,data['paid_depth'],data['status'],round(data['seconds'],3),flush=True)


if __name__=='__main__':main()
