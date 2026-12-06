"""Rebuild all recorded omission DAGs by signed literal evidence, assigning pure and source-qualified grades."""
from collections import Counter
from functools import lru_cache
from itertools import chain
from time import process_time
import argparse
import json

from pysat.solvers import Minisat22

from physical import HERE, ROOT, bits_for_pins, nae, pin_lits, read, recover, source_hash


TREE=ROOT/'research/LAST-TWENTY-TWO-20261206-001A/certificate'


def native_grades(raw,coarse,c,z,violation):
    E=set(c.measured); cuts=set(c.cuts); ids=set(range(1,len(raw)+1)); full=(1<<len(raw))-1
    bits=[0,*[sum(1<<n for n in row) for row in raw]]
    raw_payers={f.payer:tuple(i for i in ids if set(f.payer).issubset(raw[i-1])) for f in c.feeds}
    conditions={(f.payer,f.wrong,raw_payers[f.payer]) for f in c.feeds}
    def positions(xs):return sum(1<<(i-1) for i in xs)
    root={i for i in ids if E.issuperset(raw[i-1])}
    assert z['rank_in_50000']==c.rank and tuple(map(tuple,z['physical_role_ids']))==c.ids
    assert tuple(z['physical_original_measurements'])==c.measured and tuple(z['protected_raw_positions'])==c.cuts
    assert set(z['initial_wholly_measured_omissions'])==root
    supplied={(tuple(f['payer']),tuple(map(tuple,f['opposite'])),tuple(f['all_raw_donors'])) for f in z['physical_feeder_conditions']}
    assert conditions==supplied
    @lru_cache(None)
    def missing(support,word):
        with Minisat22(bootstrap_with=[k for i in support for k in nae(raw[i-1])]) as board:
            assert all(not board.solve(assumptions=pin_lits(word,flip)) for flip in (0,1))
        return True
    @lru_cache(None)
    def other(typed,pins):
        extra=bits_for_pins(coarse,c.feeds if typed else ())
        with Minisat22(bootstrap_with=extra+[cl for i in cuts for cl in nae(raw[i-1])]) as s:
            return all(not s.solve(assumptions=pin_lits(pins,k)) for k in (0,1))
    def obstruction(o,rm):
        support=tuple(sorted(o['support_positions']));assert set(support)<=ids and not positions(support)&rm
        if 'signed_pins' in o:
            pins=tuple(sorted(map(tuple,o['signed_pins'])))
            assert all(v in E for v,b in pins) and len(pins)==len(dict(pins))
            assert missing(support,pins)
            if 'hidden_physical' in o:
                h=o['hidden_physical']; assert h not in E and len(support)==2
                assert set(raw[support[0]-1])&set(raw[support[1]-1])=={h}
            return support
        raise ValueError(('unadjudicated split',o))
    nodes=z['nodes'];assert z['node_count']==len(nodes)
    m=[positions(n['omitted_physical_positions']) for n in nodes]
    assert len(set(m))==len(nodes) and m[z['root_node']]==positions(root)
    grades={}; stats=Counter(); anygap=False; accessed=set()
    for i in sorted(range(len(nodes)),key=lambda i:-m[i].bit_count()):
        n=nodes[i];rm=m[i];tag=n.get('terminal')
        if tag is None and 'children' in n:
            s=obstruction(n['obstruction'],rm)
            choices={v for v in s if v not in cuts}
            assert {child['omit_row'] for child in n['children']}==choices
            assert len(n['children'])==len(choices)
            verdict=[True,True]
            for child in n['children']:
                v=child['omit_row'];dest=child['node']
                if dest is None:
                    assert not child['proves_empty'];anygap=True
                    verdict=[False,False];continue
                accessed.add(dest)
                assert m[dest]==rm|(1<<(v-1))
                a,b=grades[dest];assert b==child['proves_empty']
                verdict=[verdict[0] and a,verdict[1] and b]
            grades[i]=tuple(verdict);stats[n['split_kind']]+=1
        elif tag:
            pure=False; stats[tag]+=1
            if tag=='inherited_coarse_binding_released' or tag=='released_frozen_feeder_implication':
                vals=list(map(lambda h:int(h,16),n['signed_states_hex']))
                assert len(vals)==2 and vals[0]^vals[1]==(1<<81)-1
                for state in vals: assert not violation(state)&(full^rm)
                if tag.startswith('inherited'):
                    k=n['coarse_row_zero_based']; g=coarse[k]
                    assert tuple(n['coarse_names'])==g
                    for flip,state in enumerate(vals):
                        assert all((((state>>(3*v))&7).bit_count()>=2)==bool(flip) for v in g)
                    pure=True
                else:
                    payer=tuple(n['payer']);wrong=tuple(map(tuple,n['signed_opposite_feeder_pins']))
                    assert (payer,wrong,raw_payers[payer]) in conditions
                    assert all(all((w>>v)&1==s^flip for v,s in wrong) for flip,w in enumerate(vals))
                    # Count an original-only contradiction too when the same physical witness already breaks a coarse requirement.
                    majority=[((vals[0]>>(3*g))&7).bit_count()>=2 for g in range(27)]
                    pure=any(majority[a]==majority[b]==majority[d] for a,b,d in coarse)
            elif tag=='actual_original_payer_disappears_in_literal_control':
                pay=tuple(n['payer']); keep={j for j in raw_payers[pay] if not rm&(1<<(j-1))}
                assert set(n['surviving_donor_positions'])==keep and (
                    not keep and n['right_after_cut'] is None or keep=={n['right_after_cut']} and keep<=cuts)
            elif tag=='original_measurement_no_longer_appears':
                name=n['name'];assert name in E and all(rm&(1<<(j-1)) for j in ids if name in raw[j-1]);pure=True
            elif tag=='required_physical_row_omitted':
                j=n['row'];assert j in cuts and rm&(1<<(j-1));pure=True
            elif tag=='no_permitted_omission_in_certified_support':
                assert set(obstruction(n['obstruction'],rm))<=cuts;pure=True
            elif tag in {'protected_fine_rows_and_mandatory_coarse_laws','protected_fine_rows_coarse_and_frozen_feeder_implications'}:
                query=tuple(map(tuple,n['signed_pins']))
                assert all(v in E for v,b in query)
                pure=other(False,query);assert pure or other(True,query)
                assert tag!='protected_fine_rows_and_mandatory_coarse_laws' or pure
                if 'physical_word_certificate' in n:obstruction(n['physical_word_certificate'],rm)
            else:raise ValueError(('unadjudicated terminal',tag))
            grades[i]=(pure,True)
        else:raise ValueError(('unadjudicated node',n))
        assert grades[i][1]==n['proves_empty']
    assert set(range(len(nodes)))-{z['root_node']}==accessed
    pure,qualified=grades[z['root_node']]
    assert z['closed']==qualified and z['counts']==stats
    return {'rank':c.rank,'nodes':len(nodes),'status_original':pure,'status_with_sources':qualified,'capped_tree':anygap,
            'terminal_and_split_counts':stats,'distinct_missing_word_proofs':missing.cache_info().currsize}


def run(first):
    start=process_time();raw,coarse,cases=recover()
    signed_masks=tuple((1<<i,sum(1<<v for v in r)) for i,r in enumerate(raw))
    @lru_cache(35000)
    def violation(s):
        return sum(k for k,m in signed_masks if s&m in (0,m))
    results=[]; digests={}
    for rank in list(cases)[:first]:
        p=TREE/f'case-{rank}.json.gz';digests[rank]=source_hash(p)
        results.append(native_grades(raw,coarse,cases[rank],read(p),violation))
    return dict(per_rank_digests=digests,rows=results,total_nodes=sum(v['nodes'] for v in results),
                complete_by_tree=sum(v['status_with_sources'] for v in results),original_by_tree=sum(v['status_original'] for v in results),
                cpu_seconds=round(process_time()-start,3))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--first',type=int,default=22);a=p.parse_args()
    report=run(a.first)
    if a.first==22:(HERE/'omissions.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:v for k,v in report.items() if k not in ('per_rank_digests','rows')})
