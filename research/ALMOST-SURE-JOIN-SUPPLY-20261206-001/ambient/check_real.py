"""Repeat the finite depth-three payment with the whole 47-name exterior in every gate."""
from pathlib import Path
from time import perf_counter
from resource import getrusage,RUSAGE_SELF
from itertools import combinations
from collections import Counter
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(next((ROOT/'experiments/FIFTH-JOIN-TAIL-20261206-001D').glob('*'))))
from pay_history import (PUB,original,read,frozen,file_sha,object_sha,menus,faithful,declared_anchors,EarlierWords,
                         exact_only,paid_base,paid_join,physical_induction,renumber,mapped_source,Node,Growth,dump)


def arrays():
    outside,old=original()
    source=PUB/'depth3.json'
    assert file_sha(source)=='04a430ba0fef10279a18dc044d1e791f6b57cfd5dd793860973ad415cb6d3ce3'
    d=read(source);h=frozen(d['lower']);n0=d['lower_names']
    assert len(outside)==54 and n0==94 and len(h)==110 and h[:54]==outside
    growth=Growth.replay(outside)
    assert (4,33) in growth.fresh.index
    rename={4:4,33:33}
    remap_lower={};next_name=len(growth.incident)
    for i in (*d['rooted_source_order'],*range(54,len(h))):
        raw=h[i];fresh=[v for v in raw if v not in rename];assert len(fresh)<=1
        if fresh:rename[fresh[0]]=next_name;next_name+=1
        row=tuple(sorted(rename[v] for v in raw))
        assert row in growth.offered_knots()
        remap_lower[i]=len(growth.knots);growth.write(row)
    base=tuple(growth.knots);n=len(growth.incident)
    assert n==139 and len(base)==164 and set(rename)==set(range(94))
    for move in d['upper']:
        if move[2]:rename[move[1]]=n+move[1]-n0
    tape=menus.translate(frozen(d['upper']),rename.__getitem__)
    nodes=[]
    for item in d['tree']:
        r=dict(item)
        for k in ('axes','child_outputs'):
            if k in r:r[k]=[rename[v] for v in r[k]]
        for k in ('output','companion','paying_companion'):
            if k in r:r[k]=rename[r[k]]
        r['cause_indices']=[remap_lower[v] for v in r['cause_indices']]
        nodes.append(r)
    return outside,old,base,n,d,rename,tape,nodes,remap_lower


def main():
    start=perf_counter()
    ext,source,base,n,d,ren,tape,tree,cutmap=arrays();x,u=4,33
    realH=set(ren[v] for v in range(94));outside_only=set(range(47))-{x,u}
    anchors=tuple(tuple(sorted((ren[a],ren[b]))) for a,b in ((35,44),(36,37)))
    assert set.intersection(set(range(47)),realH)=={x,u}
    exterior=frozenset(ext); entry=frozenset(row for row in base if x in row and u in row)
    assert len(entry)==2 and len(entry&exterior)==1
    seen=set();trace_count=0;full=[]
    def audit_stage(stage):
        laws=frozenset(stage)
        if laws in seen:return
        seen.add(laws)
        assert exterior<=laws
        assert {row for row in laws if x in row and u in row}==entry
        assert all(not outside_only.intersection(row) for row in laws-exterior)
        def opposite(v):
            return {tuple(z for z in r if z!=v) for r in laws if v in r}
        assert opposite(x).isdisjoint(opposite(u))
    def trace(stage,rows):
        nonlocal trace_count
        audit_stage(stage)
        for row in rows:
            triple=tuple(row['knot']);payer=set(row['payer'])
            assert len(payer)==2 and payer<=set(triple) and any(payer<=set(q) for q in stage)
            assert triple not in stage
            stage+=(triple,);audit_stage(stage);trace_count+=1
        return stage
    def fork(prefix,replay,nested):
        assert tuple(replay['anchor'])==anchors[int(nested)]
        start=trace(prefix,replay['sponsors'])
        ends={}
        for name,arm in replay['arms'].items():
            ends[name]=trace(start,arm['trace'])
            for signed in arm['lifted']:
                state=int(signed['private_full_state'],16)
                assert faithful.realizes(ends[name],state)
                assert state%(1<<n)==int(signed['same_origins'],16)
        return ends
    def audit_controls(branch,paid,interventions):
        for label,row in paid['literal'].items():
            l,b=interventions.get(label,(None,None));pre=base if l is None else base[:l]+base[l+1:]
            stage=trace(pre,row['trace']);assert stage==row['stage']
            fork(stage[:-1],paid['final_forks'][label],False)
        for label,(l,b) in interventions.items():
            pre=base[:l]+base[l+1:] if l is not None else base+menus.laws(branch.moves[:b-1])
            for which,s in fork(pre,paid['earlier_forks'][label],False).items():
                fork(s[:-1],paid['nested_forks'][label+'_'+which],True)
    done={};units=[];observer=EarlierWords()
    with exact_only(observer) as gate,declared_anchors(anchors):
        for info in tree:
            idx=info['node']
            if 'module' in info:
                m=d['modules'][info['module']]
                ind=tuple(info['upper_indices']);names,M=renumber(tape,ind,n)
                omap=[ren[v] for v in m['original_map']]
                leaf=mapped_source(ext,source['both_paid_parents'][0]['physical_parent'],omap,base,n)
                assert leaf.moves==M and leaf.cuts==tuple(info['cause_indices'])
                got,record=paid_base(n,base,leaf)
                result=record
            else:
                ind,names,sp,subs=physical_induction(n,base,tape,done,info,x)
                got,record=paid_join(n,base,tuple(q.status for q in subs),x,sp,observer)
                assert got,record['stage']
                result=record['winner']
                for serial in result['literal_serial_orders']:
                    assert trace(base,serial['whole_lower_replay']['trace'])==serial['whole_lower_replay']['stage']
            assert got and result['paid']['passes']
            done[idx]=Node(ind,names,got)
            audit_controls(got.branch,result['paid'],result['raw']['interventions'])
            full.append(record)
            units.append(result['paid']['decoded_comparisons'])
    assert units==[50,50,82] and done[2].status.branch.moves==tape
    final=full[-1]['winner'];target=final['raw'];mask=(1<<47)-1
    assert target['table']['before_count']==4096 and target['table']['after_count']==4094
    assert set(target['table']['after_missing'])==set(d['lost_words']) and len(target['interventions'])==10
    original_witness=[]
    for data in target['signs']:
        original_bits=int(data['original'],16)
        alt=int(data['distinct_fixed_original_four_to_three']['complete_original'],16)
        assert any(((original_bits^alt)>>v)&1 for v in realH)
        assert faithful.realizes(ext,original_bits) and faithful.realizes(ext,alt)
        assert all(int(data[k],16)%(1<<n)==original_bits for k in ('before','after_sibling'))
        for rr in data['cuts'].values():
            assert faithful.realizes(ext,int(rr['crossed'],16))
        original_witness.append({'lost':data['word'],'same_139_originals':hex(original_bits),
                                 'fixed_exterior_part':hex(original_bits&mask),'separate_four_to_three_complete_original':hex(alt),
                                 'separate_four_to_three_exterior':hex(alt&mask)})
    fallback_count=len(gate.TRACE)
    terminal=base+menus.laws(tape)
    direct,cover=gate.exact_gate(terminal)
    reference,_=faithful.exact_gate(terminal,cover)
    assert direct['passes'] and reference['passes'] and reference['literal_sat_queries']==0
    dump(HERE/'actual_three_full.json.gz',{'exterior':ext,'lower':base,'source_input':str((PUB/'depth3.json').relative_to(ROOT)),
        'target_original_to_ambient':{v:ren[v] for v in range(94)},'target_lower_indices_to_ambient':cutmap,
        'physical_upper':tape,'three_complete_paid_receipts':full,'old_prebirth_words':list(observer.rows.values()),
        'terminal_direct_cover':direct,'terminal_reference_reader':reference})
    all_stars=read(PUB/'module.json')['local_control_union']['union']
    assert set(tuple(q) for q in all_stars if 33 in q)=={(4,32,33),(32,33,42)}
    assert [4,32,42] not in all_stars
    report={'exterior_names':47,'exterior_knots':len(ext),'ambient_originals':n,'ambient_lower_knots':len(base),
       'target_originals':94,'allowed_before':4096,'allowed_after':4094,'axes':tree[-1]['axes'],'lost_words':d['lost_words'],
       'physical_upper_writes':len(tape),'compiled_complete_native_gate_fallbacks':fallback_count,'root_erasures':len(target['interventions']),
       'signed_returns':sum(len(r['cuts']) for r in target['signs']),'matched_arms_per_node':units,
       'paired_forks_at_top':units[-1]//2,'first_true_fresh_anchor':anchors[0],'nested_anchor':anchors[1],
       'two_interface_knots_throughout':sorted(entry),'union_of_source_law_rows':len(all_stars),'distinct_whole_prefix_rosters_audited_for_interface':len(seen),
       'physical_write_occurrences_including_controls_replayed':trace_count,'distinct_dual_old_prebirth_witness_pairs':len(observer.rows),
       'direct_terminal_triples':direct['total_ternary_projections'],'direct_terminal_full_models':len(cover),
       'fixed_complete_original_witnesses':original_witness,'full_sha256':file_sha(HERE/'actual_three_full.json.gz'),
       'seconds':perf_counter()-start,'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}
    dump(HERE/'actual_three.json',report);print(report)

if __name__=='__main__':main()
