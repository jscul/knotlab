"""Read each published case tree as a proof. Check its actual alternatives and every literal leaf."""
from collections import Counter
from hashlib import sha256
import json

from docket import COARSE, GROWTH, HERE, UPSTREAM, parts, read


def verify():
    family=HERE.parent.parent/'ALTERNATE-THINNINGS-20261206-001/next'
    source=family/'two_knots.json.gz'
    receipt=read(source); larg=read(family/'all.json.gz')['rows']; systems=read(HERE/'systems.json.gz')
    growth=read(GROWTH); coarse=read(COARSE)['base']
    snap,=[s for s in growth['snapshots'] if s['target_sizes']==['thinned']]
    raw={i:tuple(r) for i,r in enumerate(growth['all_retained_raw_knots'],1)}
    bits={i:sum(1<<a for a in r) for i,r in raw.items()}
    idx={r:i for i,r in raw.items()}
    active=frozenset(raw)
    physical=snap['physical_name_for_original_index']
    old={j:idx[tuple(physical[i] for i in r)] for j,r in enumerate(snap['roster'])}
    en=read(UPSTREAM/'enrollment.json.gz')
    roles={}
    for r in en['old_roles']+en['new_roles']:
        key,measured,cuts,feeds=parts(r,physical)
        roles[key]=feeds
    base_classes={}; mask=(1<<81)-1
    for panel,maximum in zip(systems,larg,strict=True):
        rank=panel['eligible_rank1']; assert rank==maximum['eligible_rank']
        pure=bool(maximum['coarse'] or panel['coarse_missing_word'] is not None or not panel['coarse_and_sixteen_allow_earlier_full'])
        role=bool(pure or maximum['source_force'] or maximum['donor'] or panel['actual_sources_with_all_antecedents_and_h_visible'])
        base_classes[rank]=(pure,role,panel)
    assert [row['eligible_rank'] for row in receipt['rows']]==[rank for rank,(pure,_,_) in base_classes.items() if not pure]
    counts=Counter();leaves=Counter();stats=Counter()
    for row in receipt['rows']:
        pure,role,panel=base_classes[row['eligible_rank']]
        assert not pure and role==row['already_excluded_with_its_sources']
        E=set(panel['measured_raw'])
        cuts={old[i] for i in panel['cause_indices0']}
        mandatory_gone={j for j,r in raw.items() if set(r)<=E}
        assert not cuts&mandatory_gone
        feeds=sum((roles[tuple(sp)] for sp in panel['physical_spelling_pair']),())
        eligible_payers={frozenset((m,h)) for _,_,_,_,m,h,_ in feeds}
        wrong_pins={frozenset((*zip(public,map(int,word)),(m,1),(h,0))) for _,_,public,word,m,h,_ in feeds}
        def visit(node,survived,required,mode):
            measured_word=lambda q,t: all((q>>v)&1==b for v,b in t)
            def states(word):
                q=int(word,16); assert 0<=q<=mask
                for w in (q,q^mask):
                    assert all(w&bits[k] not in (0,bits[k]) for k in survived)
                    yield w
            if 'required' in node:
                assert node['required']==required and required in cuts
                leaves[(mode,'required_lower_cut')]+=1
                return True
            assert required is None or required not in cuts
            if 'coarse' in node:
                case=node['coarse']; t=coarse[case['previous_knot_index']]
                assert t==case['coarse_names']
                for flip,w in enumerate(states(case['physical_state_hex'])):
                    assert all((sum((w>>(g*3+i))&1 for i in range(3))>=2)==bool(flip) for g in t)
                leaves[(mode,'coarse')]+=1
                return True
            if 'wrong_source' in node:
                assert mode=='source'
                pins=frozenset(map(tuple,node['wrong_source']));assert pins in wrong_pins
                for flip,w in enumerate(states(node['state'])):
                    assert measured_word(w,((v,b^flip) for v,b in pins))
                leaves[(mode,'wrong_source')]+=1
                return True
            if 'unpayable_pair' in node:
                assert mode=='source'
                pair=frozenset(node['unpayable_pair']);assert pair in eligible_payers
                donors={j for j in survived if pair.issubset(raw[j])}
                if node['absolute']:
                    assert not donors and node['after_cut'] is None
                else:
                    assert donors=={node['after_cut']} and donors<=cuts
                leaves[(mode,'missing_original_donor')]+=1
                return True
            if 'stop' in node:
                assert node['stop'] in {'node_budget','no_remaining_two_knot_certificate'}
                leaves[(mode,node['stop'])]+=1
                return False
            i,j,h=node['conflict']
            assert i!=j and {i,j}<=survived and h not in E
            left,right=set(raw[i])-{h},set(raw[j])-{h}
            assert h in raw[i] and h in raw[j] and len(left)==len(right)==2
            assert not left&right and left|right<=E
            # Both retained rows would force h=1 from left=00 and h=0 from right=11.
            # Each full-panel subroster must therefore omit i or j, possibly both.
            assert 1<=len(node['branches'])<=2
            closed=[]
            for gone,child in zip((i,j),node['branches']):
                closed.append(visit(child,survived-{gone},gone,mode))
            return len(closed)==2 and all(closed)
        def passed(arm,mode):
            actual=visit(arm['tree'],active-mandatory_gone,None,mode)
            assert bool(arm['proved'])==actual
            return actual
        pass_pure=passed(row['original'],'original')
        if row['same_sources'] is None:
            assert role or pass_pure
            pass_fixed=False
        else:
            assert not role and not pass_pure
            pass_fixed=passed(row['same_sources'],'source')
        counts['examined']+=1
        counts['new_original_exclusions']+=pass_pure
        counts['new_fixed_source_exclusions_including_originals']+=not role and (pass_pure or pass_fixed)
        stats[pass_pure,role,pass_fixed]+=1
    assert counts==receipt['counts']
    original=sum(pure for pure,role,panel in base_classes.values())+counts['new_original_exclusions']
    fixed=sum(role for pure,role,panel in base_classes.values())+counts['new_fixed_source_exclusions_including_originals']
    return dict(source_sha256=sha256(source.read_bytes()).hexdigest(),total=1414,
                diagnostics=counts,final_original_exclusions=original,final_fixed_source_exclusions=fixed,
                unclassified_original=1414-original,unclassified_fixed_source=1414-fixed,
                exercised_proof_leaves=[[a,b,n] for (a,b),n in sorted(leaves.items())],
                split_status_by_baseline=[[p,b,r,n] for (p,b,r),n in sorted(stats.items())])


if __name__=='__main__':
    report=verify()
    (HERE/'splits.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['diagnostics'],report['unclassified_original'],report['unclassified_fixed_source'])
