"""Verify reached conditional joins and the withheld law directly on the entire lower."""
from collections import Counter
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195
from ages import C, HERE, PREVIOUS, THREE, cnf, digest, physical, pin, read

sys.path.insert(0,str(PREVIOUS/'referee'))
from check import cover


def bits(v,axes):
    return ''.join(str(v>>j&1) for j in axes)


def units(axes,word):
    return [pin(v,b) for v,b in zip(axes,word,strict=True)]


def full_value(solver):
    return sum(1<<(lit-1) for lit in solver.get_model() if lit>0)


def allowed(rows,state):
    return all(len({state>>v&1 for v in r})==2 for r in rows)


def solver(rows):
    return Cadical195(bootstrap_with=cnf(rows))


@lru_cache(maxsize=1024)
def actual_cover(roster):
    return cover(roster)['direct_incident_or_open_triples']


def certificate(path):
    folder=path.parent.name
    original=read(path)
    if folder=='closing':
        out=original['actual']['winner']
        capture=out['proposal']
        return (139,20,original['third'],capture['tape'],capture['axes'],out,
                [r['output'] for r in capture['parents']],capture['parents'])
    if folder=='renewed':
        out=original['attempts'][-1][1];n=original['n'];tape=out['tape']
        p,z,_=tape[-1];o=out['axes'][-1];earned=[next(v for v in p if v!=o),z]
        return n,original['age'],original['third'],tape,out['axes'],out,earned,[]
    tape=original['changed_upper'];n=original['n'];delta=n-original.get('first_lower_source_names',n)
    earned=original.get('two_earned_outputs',[49+delta,52+delta])
    return n,original['age'],original['z'],tape,original['axes'],original,earned,original.get('true_parents',[])


def table(pre,post,axes,loss):
    with solver(pre) as before, solver(post) as after:
        for w in product('01',repeat=len(axes)):
            fixed=units(axes,w)
            assert before.solve(assumptions=fixed)
            assert after.solve(assumptions=fixed)==(''.join(w) not in loss)
    assert len(loss)==2 and loss[0]==''.join(str(1-int(a)) for a in loss[1])
    return [1<<len(axes),(1<<len(axes))-2]


def full_control(rows,axes,U,extra=()):
    with solver(rows) as s:
        pins=units(range(len(U)),U)+list(extra)
        return [''.join(w) for w in product('01',repeat=len(axes)) if s.solve(assumptions=pins+units(axes,w))]


def original_for_square(n,pre,post,output,op,sg,fixed=()):
    """Exactly four sign settings on one complete original, with both comparator arms."""
    count=1+max(v for row in post for v in row)-n
    demands=[(pre,bits) for bits in product(range(2),repeat=2)]
    demands.extend((post,bits) for bits in product(range(2),repeat=2) if bits!=(sg,sg))
    with Cadical195() as sat:
        for i,(rows,pair) in enumerate(demands):
            name=lambda v: v if v<n else v+i*count
            cs=cnf([tuple(name(v) for v in row) for row in rows])
            for c in cs:sat.add_clause(c)
            for v,b in [(output,sg),*zip(op,pair)]:sat.add_clause([pin(name(v),b)])
        if not sat.solve(assumptions=list(fixed)):return None
        u=full_value(sat)&((1<<n)-1)
    settings=[u>>v&1 for v in range(n)]
    prewords=full_control(pre,op,settings,[pin(output,sg)])
    postwords=full_control(post,op,settings,[pin(output,sg)])
    assert prewords==['00','01','10','11'] and set(prewords)-set(postwords)=={str(sg)*2}
    return hex(u)


def check_forks(base,tape,raw,paid,full,chain=(),interface=()):
    """Read the actual payers and reconstruct each complete true and neutral row list."""
    literal={}; early={}; numbers=Counter()
    def trace(start,records):
        rows=list(start)
        active={i for tr in rows for i in tr}
        with solver(rows) as old:
            for step in records:
                pair,z=step['payer'],step['third'];tr=tuple(sorted((*pair,z)))
                assert set(pair)<=active and tuple(step['knot'])==tr and tr not in rows
                assert len(set(tr))==3 and (z not in active)==step['fresh']
                donors=[i for i,r in enumerate(rows) if set(pair)<=set(r)]
                assert donors and donors==step['payer_indices']
                if chain:
                    assert any(rows[i] not in chain for i in donors)
                    assert tr!=interface and not any(v in (set().union(*map(set,chain))-set(interface)) for v in tr)
                    numbers['payments_with_core_holder']+=1
                if not step['fresh']:
                    assert old.solve(assumptions=units(tr,'000'))
                    numbers['old_prebirth_words_and_complements']+=1
                for clause in cnf([tr]):old.add_clause(clause)
                active.add(z);rows.append(tr)
        return rows
    def end_check(laws):
        if full:
            actual_cover(tuple(sorted(laws)))
            numbers['verified_full_terminal_covers']+=1
    for label,rec in paid['literal'].items():
        lo,up=raw['interventions'].get(label,(None,None))
        original=[r for i,r in enumerate(base) if i!=lo]
        line=trace(original,rec['trace'])
        assert line==list(map(tuple,rec['stage']))
        assert line==original+[r for i,r in enumerate(tape,1) if i!=up]
        literal[label]=line
        end_check(line)
    for family in ['earlier_forks','final_forks','nested_forks']:
        for label,fork in paid[family].items():
            if family=='earlier_forks':
                lo,up=raw['interventions'][label]
                context=[r for i,r in enumerate(base) if i!=lo]
                if up is not None: context+=tape[:up-1]
            elif family=='final_forks':
                context=literal[label][:-1]
            else:
                context=early[label][:-1]
            a,z=fork['lift_opposite_real_names'];p,q=fork['private']
            held=trace(context,fork['sponsors'])
            assert held[-2:]==[tuple(sorted((*fork['anchor'],p))),tuple(sorted((a,p,q)))]
            blocks=[]
            for kind,arm in fork['arms'].items():
                laws=trace(held,arm['trace']);t=laws[len(held)]
                assert t==tuple(sorted((*fork['reinstall_payer'],z) if kind=='true' else (p,q,z)))
                tail=laws[len(held)+1:];assert all(not {p,q}&set(r) for r in tail)
                blocks.append(tail)
                for s in arm['lifted']:
                    val=int(s['private_full_state'],16)
                    assert allowed(laws,val) and bits(val,fork['encoded_axes'])==s['word']
                    assert (val>>p&1)!=(val>>a&1) and (val>>q&1)!=(val>>z&1)
                end_check(laws)
                if family=='earlier_forks':early[f'{label}_{kind}']=laws
                numbers['true_and_fresh_arms']+=1
            assert blocks[0]==blocks[1]
    assert numbers['true_and_fresh_arms']==paid['decoded_comparisons']
    return numbers


def certify(path,full_physical=True):
    n,age,z,moves,axes,cand,learned,parents=certificate(path)
    core_n=cand.get('first_lower_source_names',n)
    if core_n==47:
        source=read(C/'module.json')['source_module']; base,baseline=source['base'],source['physical_parent']['moves']
    else:
        source=read(THREE);base,baseline=source['lower'],source['physical_upper']
    base=list(map(tuple,base));tape=[physical(row) for row in moves];chain=[];interface=()
    if core_n!=n:
        chain=list(map(tuple,cand['actual_added_original_knots']))
        interface=tuple(sorted((4,45,z)))
        pair=[4,45]
        for i,row in enumerate(chain,core_n):
            assert len([q for q in base if set(pair)<=set(q)])==1
            assert row==tuple(sorted((*pair,i)))
            base.append(row);pair=[pair[1],i]
        def ren(v):return v+n-core_n if v>=core_n else v
        baseline=[([ren(i) for i in p],ren(y),fresh) for p,y,fresh in baseline]
        assert interface not in base
    displaced=physical(baseline[age-1]);replacement=tape[age-1]
    assert list(map(physical,moves[:age-1]))==list(map(physical,baseline[:age-1])) and list(baseline[age-1][0])==list(moves[age-1][0])
    assert z==moves[age-1][1] and replacement!=displaced and displaced not in base+tape
    pre,post=base+tape[:-1],base+tape
    raw=cand['raw'];paid=cand['paid'];loss=[w['word'] for w in raw['signs']]
    counts=table(pre,post,axes,loss); checks=Counter(); specific=[];pair_squares=[]
    with solver(pre) as before, solver(post) as after:
        assert all(after.solve(assumptions=units(displaced,v)) for v in product('01',repeat=3))
        for i,row in enumerate(raw['signs']):
            u=int(row['original'],16); U=[u>>v&1 for v in range(n)]
            w=row['word'];signed=units(axes,w);oo=axes[-1];s=int(w[-1])
            assert row['sibling_word']==w[:-1]+str(1-s)
            assert before.solve(assumptions=units(range(n),U)+signed)
            assert after.solve(assumptions=units(range(n),U)+units(axes,row['sibling_word']))
            ms=bool(path.parent.name=='extensions')
            physical_payer=next(v for v in moves[-1][0] if v!=oo);op_phys=(physical_payer,moves[-1][1])
            fixes=[] if not ms else [pin(z,s),pin(cand['w'],1-s)]
            for op in {tuple(learned),op_phys}:
                square=original_for_square(n,pre,post,oo,op,s,fixes)
                assert square is not None and int(square,16)!=u
                pair_squares.append({'sign':s,'ports':op,'original':square})
            un=raw['interventions']
            for label,(lo,up) in un.items():
                pos=lo if lo is not None else len(base)+up-1
                omitted=post[pos]; laws=post[:pos]+post[pos+1:]
                model=int(row['cuts'][label]['crossed'],16)
                assert allowed(laws,model) and not allowed([omitted],model) and bits(model,axes)==w
                if up is not None:
                    ucut=int(row['cuts'][label]['same_original'],16)
                    assert model&((1<<n)-1)==ucut
                    assert before.solve(assumptions=units(range(n),[ucut>>v&1 for v in range(n)])+signed)
                if up==age:
                    specific.append({'signed_word':w,'upper_omission_original':hex(ucut),
                                     'withdrawn_substitute':omitted,'return':hex(model)})
                checks['signed_physical_returns']+=1
            for own in parents:
                if 'losses' not in own:continue
                sc,ww=own['axes'],own['losses']
                extra=[[-lit for lit in units(sc,word)] for word in ww]
                for label,(lo,up) in un.items():
                    if not (lo in own['cuts'] or up==own['mark']):continue
                    pos=lo if lo is not None else len(base)+up-1
                    laws=post[:pos]+post[pos+1:]
                    with Cadical195(bootstrap_with=cnf(laws)+extra) as bound:
                        assert not bound.solve(assumptions=signed)
                        checks['reimposed_own_reading_blocks']+=1
    if path.parent.name=='extensions':
        assert len(specific)==2 and len(moves)==age+4
        for w,label,sc,ww,expect in cand.get('source_only_reimposition',[]):
            lo,up=raw['interventions'][label]; pos=lo if lo is not None else len(base)+up-1
            extra=[[-lit for lit in units(sc,word)] for word in ww]
            with Cadical195(bootstrap_with=cnf(post[:pos]+post[pos+1:])+extra) as bound:
                assert expect is None and not bound.solve(assumptions=units(axes,w))
                checks['reimposed_own_reading_blocks']+=1
    if path.parent.name=='renewed':
        assert not specific
        for w in loss:
            pre_cut=pre[:len(base)+age-1]+pre[len(base)+age:]
            post_cut=pre_cut+[tape[-1]]
            with solver(pre_cut) as a, solver(post_cut) as b:
                assert a.solve(assumptions=units(axes,w)) and not b.solve(assumptions=units(axes,w))
        checks['both_losses_persist_without_substitution']=2
    forks=check_forks(base,tape,raw,paid,full_physical,chain,interface)
    return {'file':path.name,'sha256':digest(path),'initial_names':n,'actual_upper_length':len(moves),'width':len(axes),
            'prime_counts_before_after':counts,'lost_pair':loss,'lower_cuts':[v[0] for v in raw['interventions'].values() if v[0] is not None],
            'parent_and_upper_cuts':[v[1] for v in raw['interventions'].values() if v[1] is not None],
            'displaced_still_eight_words':displaced,'common_input_squares':pair_squares,
            'causal_substitute_witnesses':specific,'other_physical_checks':checks,'paid_controls':forks}


if __name__=='__main__':
    start=perf_counter()
    folder=HERE.parent
    paths=[folder/x for x in sys.argv[1:] if x!='--without-arm-covers']
    if not paths:
        paths=[folder/x for x in ['extensions/bare_a10_z19_w3.json.gz','extensions/whole_a22_z52_w57.json.gz',
                                  'closing/139-20-141.json.gz','closing/139-20-144.json.gz',
                                  'renewed/47-4-0.json.gz','renewed/139-22-1.json.gz',
                                  'extensions/spectators_47add6_a10_z49_w3.json.gz','extensions/spectators_139add6_a22_z141_w57.json.gz']]
    print(json.dumps([certify(p,'--without-arm-covers' not in sys.argv) for p in paths],indent=2))
    print(f'{perf_counter()-start:.3f}s',file=sys.stderr)
