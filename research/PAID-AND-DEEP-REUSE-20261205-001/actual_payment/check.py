"""Known-history J comparison with every used payer preserved, and one fixed two-write replacement."""
from contextlib import ExitStack
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ID = HERE.parent.name
FAMILY = ROOT / 'experiments' / ID / (ID+'-E001_two_arms')
spec = spec_from_file_location('_known_b101_comparison', FAMILY/'job.py')
job = module_from_spec(spec)
spec.loader.exec_module(job)
read, comparator = job.deep.read, job.deep.paid
PLAN = '98b64742b660784ed13616b48f6e4d5eef20f885'
DATA = 'c2b08e02c07b3114dd287c3e85d60734d93c67c6'


def renamed(names, g):
    return tuple(v + (v >= g) for v in names)


def table(stage, names, filters=()):
    with ExitStack() as stack:
        view=read.Projection(stack,stage,job.deep.names_mask(stage),filters)
        return read.listed(read.table_mask(view.table(names)))


def blocks(q, excluded):
    return [tuple(-x for x in read.literals(q,word)) for word in excluded]


def compare(real, paid, J, g, q, excluded, target):
    result={}
    mapped_q=renamed(q,g)
    for role, names in [('source',q),('target',target)]:
        mapped = renamed(names,g)
        output={}
        pairs=[('J_omitted', real,paid,(),()), ('J_reinstated', real+(J,),paid+(renamed(J,g),),(),()),
               ('Q_exclusions_reinstated',real,paid,blocks(q,excluded),blocks(mapped_q,excluded))]
        for label,native,control,old_filter,new_filter in pairs:
            raw,private=table(native,names,old_filter),table(control,mapped,new_filter)
            assert raw==private
            output[label]=private
        result[role]=output
    return result


def lifts_for_witness(real_state, real_stage, private_stage, J, axes, q):
    a,b,g=J
    low=(1<<g)-1
    moved=(real_state & low) | ((real_state >> g)<<(g+1))
    possible=[moved | (letter<<g) for letter in (0,1)]
    good=[v for v in possible if job.deep.law_holds(v,private_stage)]
    reimposed=[v for v in good if job.deep.law_holds(v,(renamed(J,g),))]
    constructive=moved | ((1-((real_state>>a)&1))<<g)
    assert job.deep.law_holds(real_state,real_stage) and constructive in good and not reimposed
    return {'physical':hex(real_state),'both_private_extensions':[hex(v) for v in possible],
            'allowed':[hex(v) for v in good],'with_J':[],'constructive':hex(constructive),
            'source_word':read.bits(real_state,q),'target_word':read.bits(real_state,axes)}


def measure():
    started=perf_counter()
    job.original.check_seal(PLAN,(HERE/'plan.md',))
    dossier=[job.path('donors','deep',7),job.path('later','deep',7),job.path('later-readings','deep',7,True)]
    job.original.check_seal(DATA,dossier)
    donor,physical,reading=map(job.original.read,dossier)
    chosen=reading['summary']['selected']
    founder=chosen['founder']
    D=chosen['source']['starting_index']
    j,m,n=founder['founder_birth'],chosen['source']['source_birth'],101
    J=tuple(founder['founder_knot'])
    a,b,g=J
    assert (j,m,n,J)==(12,26,101,(10,20,28))
    q=tuple(chosen['source']['quartet'])
    old=chosen['source']['old_excluded']
    target,signs=(1,8,9,35),('0101','1010')
    base=tuple(map(tuple,donor['base']))
    laws=tuple(map(tuple,physical['births']))
    offers=physical['accepted_events']
    paid_stage=base
    steps, snapshots=[],{}
    book=comparator.GateBook()
    assert book.check(base)['passes']
    result={'design':PLAN,'physical':DATA,'source':chosen,'birth':n,'target':target,'signs':signs,
            'checks':steps,'snapshots':snapshots,'gate_proofs':book.proofs}
    for i,(law,event) in enumerate(zip(laws[:n],offers[:n],strict=True),1):
        real_pair=tuple(event['held_pair'])
        if i==j:
            additions=[((a,b,g),(a,b)),((a,g,g+1),(a,g))]
        elif i<j:
            additions=[(law,real_pair)]
        else:
            additions=[(renamed(law,g),renamed(real_pair,g))]
        for item,payer in additions:
            width=1+max(map(max,paid_stage))
            step=job.deep.paid_step(book,paid_stage,item,width,payer,'J_replacement' if i==j else 'physical')
            steps.append({'birth':i,'physical_knot':law,'physical_payer':real_pair,**step})
            if step['funding']['chosen']!=payer or not step['passes']:
                result.update(passes=False,first_failure=steps[-1],seconds=perf_counter()-started)
                return result
            paid_stage+=(item,)
        if i==m or i in (n-1,n):
            native=base+laws[:j-1]+laws[j:i]
            # The target holder need not exist yet at the formation birth.
            panel=q if i==m else target
            snapshots[i]=compare(native,paid_stage,J,g,q,old,panel)
            if i==m:
                assert all(w in snapshots[i]['source']['J_omitted'] and w not in snapshots[i]['source']['J_reinstated'] for w in old)
                founder_record=reading['J']['source']['founder']
                result['formation_signed_extensions']=[lifts_for_witness(int(x['witness']['actual_state_hex'],16),native,paid_stage,J,q,q)
                                                     for x in founder_record['raw_source_signs']]
    final=snapshots[n]['target']
    assert all(w in final['J_omitted'] and w not in final['J_reinstated'] and w not in final['Q_exclusions_reinstated'] for w in signs)
    tested,=(u for u in reading['J']['uses'] if u['birth']==n and tuple(u['axes'])==target and u['word']==signs[0])
    paid,=(u for u in reading['paid']['uses'] if u['birth']==n and tuple(u['axes'])==target)
    assert tested['raw_passes'] and paid['baseline']['passes'] and paid['common_payer']==offers[n-1]['held_pair']
    assert not any(x in paid_stage for x in [renamed(J,g)]) and set(final['J_reinstated'])==set(read.WORDS)-set(signs)
    prev,after=base+laws[:n-1],base+laws[:n]
    counts=[read.support_counts(prev,after,job.deep.names_mask(prev),target,sign,3) for sign in signs]
    assert all(s['after_sibling_on_same_original']==s['before_lost']==5 for s in counts)
    result.update(passes=True,first_failure=None,common_actual_payer=offers[n-1]['held_pair'],
            unchanged_controls={'M':m,'D':base[D],'passes':paid['baseline']['passes'],'common_payer':paid['common_payer']},
            signed_J_extensions=[lifts_for_witness(int(row['restored']['actual_state_hex'],16),native,paid_stage,J,target,q)
                                 for row in tested['J_raw_signs']],intact_complete_originals=counts,
            equality_of_all_real_states='For every omitted-J state, set private r opposite a. Both inserted knots then pass for either g. Forget r for the reverse inclusion. All suffix knots involve only remapped real names.',
            seconds=perf_counter()-started)
    return result


if __name__=='__main__':
    result=measure()
    job.write(HERE/'receipt.json.gz',result)
    print(result['passes'],len(result['checks']),result.get('first_failure') and result['first_failure']['birth'])
