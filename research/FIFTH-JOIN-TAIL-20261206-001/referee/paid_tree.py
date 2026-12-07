"""Audit each physical payment on the complete lower, including both actual serialisations of the children."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import sys

from chain import C, HERE, ROOT, bit, clauses, pin, solve, test_state
from requalified import strengthened
from supplied import per_unit_controls
import literal_cover
import wide_paid as gates
from pysat.solvers import Cadical195

D=next((ROOT/'artifacts/FIFTH-JOIN-TAIL-20261206-001D').glob('*E001*'))


def read(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())


def raw_tape(x):return tuple(map(gates.canonical,x))


def model(code):return int(code,16)


def rows(base,tape,raw,paid,counters):
    stages={};names={v for t in base for v in t}
    for key,(lo,up) in {'intact':(None,None),**raw['interventions']}.items():
        start=base if lo is None else base[:lo]+base[lo+1:]
        route=tape if up is None else tape[:up-1]+tape[up:]
        branch=paid['literal'][key]
        end=gates.trace(start,route,branch['trace'],counters)
        assert end==tuple(map(tuple,branch['stage'])) and {v for t in start for v in t}==names
        stages[key]=end
    return stages


def forks(base,n,tape,axes,raw,paid,stages,counters):
    def check(start,mark,tail,axes,expected,f,earlier=()):
        assert f['anchor']==([36,37] if earlier else [35,44]);return gates.matched(n,start,mark,tail,axes,expected,f,counters,earlier)
    for label,stage in stages.items():
        check(stage[:-1],tape[-1],(),axes,{'true':stage,'fresh':stage[:-1]},paid['final_forks'][label])
    for label,(lo,up) in raw['interventions'].items():
        f=paid['earlier_forks'][label]
        if lo is None: start=base+gates.laws(tape[:up-1]);mark=tape[up-1];tail=tape[up:]
        else:
            start=base[:lo]+base[lo+1:];pay=tuple(f['reinstall_payer']);z,=set(base[lo])-set(pay);mark=(pay,z,False);tail=tape
        ends=check(start,mark,tail,axes,{'true':stages['intact'],'fresh':stages[label]},f)
        for tag,earlier in ends.items():
            pivot=f['private'][0]
            check(earlier[:-1],gates.replace(tape[-1],pivot),(),tuple(gates.shifts(i,pivot)for i in axes),
                  {'true':earlier,'fresh':earlier[:-1]},paid['nested_forks'][label+'_'+tag],(f,))
    assert counters['matched_arms']==paid['decoded_comparisons']==2+8*len(raw['interventions'])


def signed_rows(base,n,tape,p,raw,stages,join):
    axes=tuple(p['axes']);table=raw['table'];hs=sorted(p['losses']);assert sorted(table['after_missing'])==hs and not table['before_missing']
    after=stages['intact'];pre=after[:-1]
    if join:
        cert=table['projection_certificate'];assert cert['method']=='two_complete_existential_eliminations'
        assert sorted(gates.residual(after,axes,cert['proof']))==hs
    else:
        with Cadical195(bootstrap_with=clauses(after))as board:
            assert sorted(w for s in product('01',repeat=len(axes)) if not solve(board,axes,w:=''.join(s)))==hs
    assert table['before_count']==2**len(axes) and table['after_count']==2**len(axes)-2
    assert hs[1]==''.join(str(1-int(s))for s in hs[0]);mask=(1<<n)-1;checks=0
    for data in raw['signs']:
        w=data['word'];s=int(w[-1]);assert w in hs
        origin=model(data['original']);before=model(data['before']);sib=model(data['after_sibling']);assert before&mask==sib&mask==origin
        assert test_state(before,pre) and test_state(sib,after) and gates.output(before,axes)==w and gates.output(sib,axes)==w[:-1]+str(1-s)
        if join:
            outputs=p['outputs'];square=data['distinct_fixed_original_four_to_three'];other=model(square['complete_original']);assert origin!=other
            pins=gates.literals(range(n),[(other>>i)&1 for i in range(n)])
            for grade,world in (('before',pre),('after',after)):
                with Cadical195(bootstrap_with=clauses(world))as board:
                    for name in ('00','01','10','11'):
                        state=square[grade][name];found=board.solve(assumptions=pins+gates.literals([*outputs,axes[-1]],name+str(s)))
                        assert found==(state is not None)==(grade=='before' or name!=str(s)*2)
                        if found:assert model(state)&mask==other and test_state(model(state),world) and gates.output(model(state),(*outputs,axes[-1]))==name+str(s)
        for key,(lo,up)in raw['interventions'].items():
            arm=stages[key]; omitted=base[lo] if lo is not None else gates.laws(tape[up-1:up])[0];info=data['cuts'][key];state=model(info['crossed'])
            assert gates.output(state,axes)==w and test_state(state,arm) and not test_state(state,(omitted,));checks+=1
            if up is not None:assert state&mask==model(info['same_original'])
            if join:
                side=info['nominal_parent'];assert gates.output(state,outputs)==''.join(str(s^(j==side))for j in range(2))
                for j,parent in enumerate(p['parents']):
                    clauses_reinstall=[[-a for a in gates.literals(parent['axes'],f)]for f in parent['losses']]
                    with Cadical195(bootstrap_with=clauses(arm)+clauses_reinstall)as b:
                        assert solve(b,axes,w)==(j!=side)
                if up is not None:
                    orig=state&mask
                    with Cadical195(bootstrap_with=clauses(pre))as b:
                        assert b.solve(assumptions=gates.literals(range(n),[(orig>>j)&1 for j in range(n)])+gates.literals(axes,w)+gates.literals(outputs,[s,s]))
    return {'after_holes':hs,'width':len(axes),'before':table['before_count'],'after':table['after_count'],'signed_cuts':checks}


def paid_node(d,nd,raws,base,n,all_moves,indices_map,tree):
    z=raws[nd];r=z['receipt'];join='winner'in r;w=r['winner'] if join else r;prop=w['proposal'];raw=w['raw'];paid=w['paid'];node=z['node']
    selected=z['source_upper_indices'];trans={int(k):v for k,v in z['global_to_local_grown'].items()};tr=lambda x:trans.get(x,x)
    source=raw_tape([[tuple(sorted(tr(v)for v in all_moves[j][0])),tr(all_moves[j][1]),all_moves[j][2]]for j in selected]);tape=raw_tape(prop['tape' if join else 'moves']);assert source==tape
    assert node==tree[nd] and sorted(tr(v)for v in node['axes'])==sorted(prop['axes']) and set(prop['losses'])=={node['hole_x0'],''.join(str(1-int(s))for s in node['hole_x0'])}
    if join:
        cuts0=set().union(*(set(s['cuts'])for s in prop['parents']));marks={s['mark'] for s in prop['parents']}
        assert cuts0==set(node['cause_indices'])=={lo for lo,up in raw['interventions'].values() if lo is not None}
        assert marks=={up for lo,up in raw['interventions'].values()if up is not None}
    counts=Counter()
    with strengthened() as old:
        stages=rows(base,tape,raw,paid,counts)
        signed=signed_rows(base,n,tape,prop,raw,stages,join)
        prefix=gates.native_prefixes(base,tape,raw,stages)
        forks(base,n,tape,tuple(prop['axes']),raw,paid,stages,counts)
        if join:
            branch=[]
            for j in node['children']:
                cw=raws[j]['receipt'];ci=cw['winner']['proposal'] if 'winner'in cw else cw['proposal']
                branch.append((raw_tape(ci.get('tape',ci.get('moves'))),ci.get('third',ci.get('output'))))
            fixed=per_unit_controls(base,w,branch,n)
            for logged in w['literal_serial_orders']:
                order=logged['serial_order'];stage=base;used=0;moves=[];payers=[]
                for j in order:
                    prev=used;shift=lambda v:v if v<n else v+prev
                    component,out=branch[j]
                    sourcechild=raws[node['children'][j]];cmap={int(k):v for k,v in sourcechild['global_to_local_grown'].items()}
                    payer=(node['child_outputs'][j],tree[node['children'][j]]['companion'])
                    cp=tuple(shift(cmap.get(v,v)) for v in payer)
                    payers.append((j,cp))
                    moves.extend([(tuple(sorted(shift(v)for v in a)),shift(z),f)for a,z,f in component]);used+=sum(f for a,z,f in component)
                ph=dict(payers);a,pv=ph[0];b=ph[1][0];new=n+used
                moves.extend([(tuple(sorted((a,pv))),new,True),(tuple(sorted((a,new))),b,False)])
                saved=raw_tape(logged['tape']);assert tuple(moves)==saved
                rec=logged['whole_lower_replay'];serial=gates.trace(stage,saved,rec['trace'],counts)
                assert serial==tuple(map(tuple,rec['stage']))
            assert {tuple(q['serial_order'])for q in w['literal_serial_orders']}=={(0,1),(1,0)}
        else: fixed=0
    return {'node':nd,'level':z['level'],'literal_source_global_indices':selected,'upper_writes':len(tape),'whole_word_replay':signed,'intact_ternary':prefix,'signed_same_original_as_both_isolated_and_serial_parents':fixed,'matched_payments':dict(counts),'old_prefix_before_both_constant_words':old}


def main(k,root_only):
    folder=D/f'depth{k}';source=read(C/f'depth{k}.json');base=tuple(map(tuple,source['lower']));tree=source['tree'];paths=[folder/f'node{j:02d}.json.gz'for j in range(len(tree))]; raw=[read(p) for p in paths];by_age=[p for p in source['upper']];n=source['lower_names']
    active=[len(raw)-1] if root_only else list(range(len(raw)))
    out=[]
    for nd in active:
        a=paid_node(k,nd,raw,base,n,by_age,{},tree);a['physical_receipt_sha256']=sha256(paths[nd].read_bytes()).hexdigest();out.append(a)
    return out

if __name__=='__main__':
    p=ArgumentParser();p.add_argument('depth',type=int);p.add_argument('--root-only',action='store_true');args=p.parse_args();print(json.dumps(main(args.depth,args.root_only),indent=2))
