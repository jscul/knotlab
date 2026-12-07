"""Independent wide projection, signed interventions and physical matched-fork authentication."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import gzip
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/GROWN-LOWER-SUPPLY-20261206-001D/referee'))
from paid_winner import canonical, digest, laws, lifted, output, replace, shifts, trace, valid


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def cnf(stage):
    return [tuple(s*(v+1) for v in row) for row in stage for s in (-1,1)]


def literals(names, word):
    return tuple((x+1)*(2*int(b)-1) for x,b in zip(names,word,strict=True))


def residual(stage, axes, proof):
    """Resolve on the supplied variable ordering, with full subsumption after each pivot."""
    signed = tuple(x+1 for x in axes)
    rows = set(map(frozenset,cnf(stage)))
    pivots = [p[0] for p in proof['pivots']]
    assert set(pivots) == {abs(v) for r in rows for v in r} - set(signed)
    for v in pivots:
        positive = [r for r in rows if v in r]
        negative = [r for r in rows if -v in r]
        rows.difference_update(positive,negative)
        additions = set()
        for p in positive:
            for q in negative:
                z = (p|q)-{v,-v}
                if all(-w not in z for w in z):
                    additions.add(z)
        for z in sorted(additions,key=len):
            if not any(r <= z for r in rows):
                rows = {r for r in rows if not z < r}
                rows.add(z)
    assert all({abs(v) for v in r}==set(signed) for r in rows)
    # A full-width clause prohibits one word. Any shorter residual would
    # prohibit neighboring words and invalidate this positive K2 reading.
    return {''.join('0' if x in r else '1' for x in signed) for r in rows}


def admitted(board, names, word):
    return board.solve(assumptions=literals(names,word))


def honest_state(stage, axes, word, value):
    state = int(value,16)
    assert valid(state,stage) and output(state,axes)==word
    return state


def audit_words(base, n, tape, proposal, raw, stages, expected_cuts):
    axes = tuple(proposal['axes'])
    after = stages['intact']
    before = after[:-1]
    signed = raw['signs']
    parents = proposal['parents']
    outs = tuple(proposal['outputs'])
    g = proposal['third']
    assert {g} <= set(axes) and not set(outs)&set(axes)
    assert set(after[-1])==set((*outs,g))
    assert len(axes)>max(len(p['axes']) for p in parents)
    omits=raw['interventions']
    assert len(omits)==expected_cuts+2 and len([v for v,b in omits.values() if b is None])==expected_cuts
    assert {b for a,b in omits.values() if a is None}=={p['mark'] for p in parents}
    assert {v for v,b in omits.values() if b is None}==set(parents[0]['cuts'])|set(parents[1]['cuts'])
    table=raw['table']
    lost=set(table['after_missing'])
    assert set(proposal['losses'])=={s['word'] for s in signed} <= lost
    assert all(w.translate(str.maketrans('01','10')) in lost for w in lost)
    assert all(w[:j]+str(1-int(w[j]))+w[j+1:] not in lost for w in lost for j in range(len(axes)))
    cert=table.get('projection_certificate',{})
    if cert.get('method')=='two_complete_existential_eliminations':
        assert residual(after,axes,cert['proof'])==lost
    else:
        with Cadical195(bootstrap_with=cnf(after)) as board:
            for w in product('01',repeat=len(axes)-1):
                word='0'+''.join(w)
                assert admitted(board,axes,word)==(word not in lost)
    with Cadical195(bootstrap_with=cnf(before)) as early, Cadical195(bootstrap_with=cnf(after)) as late:
        assert {w for w in lost if not admitted(early,axes,w)}==set(table['before_missing'])
        assert all(not admitted(late,axes,w) for w in lost)
        assert (1<<len(axes))-len(lost)==table['after_count']
        assert (1<<len(axes))-len(table['before_missing'])==table['before_count']
        mask=(1<<n)-1
        total=0
        for sign in signed:
            w=sign['word']
            force=int(w[axes.index(g)])
            old_pins=tuple((v+1)*(1 if bit=='1' else -1) for v,bit in zip(axes,w,strict=True) if v<n)
            ages=sorted(p['mark'] for p in parents)
            with Cadical195(bootstrap_with=cnf(base+laws(tape[:ages[-1]]))) as joined:
                assert joined.solve(assumptions=(*old_pins,*literals(outs,str(force)*2)))
                assert all(not joined.solve(assumptions=(*old_pins,*literals((v,),(1-force,)))) for v in outs)
            for p in parents:
                lo=0 if p['mark']==ages[0] else ages[0]
                with Cadical195(bootstrap_with=cnf(base+laws(tape[lo:p['mark']]))) as isolated:
                    assert isolated.solve(assumptions=(*old_pins,*literals((p['output'],),(force,))))
                    assert not isolated.solve(assumptions=(*old_pins,*literals((p['output'],),(1-force,))))
            u=int(sign['original'],16)
            pre=honest_state(before,axes,w,sign['before'])
            sib=honest_state(after,axes,sign['sibling_word'],sign['after_sibling'])
            assert (pre&mask)==(sib&mask)==u
            assert [a for a,b,c in zip(axes,w,sign['sibling_word'],strict=True) if b!=c]==[g]
            assert admitted(early,axes,w) and not admitted(late,axes,w)
            other=sign['distinct_fixed_original_four_to_three']
            cohort=int(other['complete_original'],16)
            assert cohort!=u
            bind=literals(range(n),((cohort>>j)&1 for j in range(n)))
            for phase,system,board in (('before',before,early),('after',after,late)):
                assert set(other[phase])=={'00','01','10','11'}
                for pair,model in other[phase].items():
                    value=pair+str(force)
                    possible=board.solve(assumptions=(*bind,*literals((*outs,g),value)))
                    assert possible==(model is not None)==(phase=='before' or pair!=str(force)*2)
                    if possible:
                        assert honest_state(system,(*outs,g),value,model)&mask==cohort
            for label,(lo,up) in omits.items():
                arm=stages[label]
                old=base[lo] if lo is not None else laws((tape[up-1],))[0]
                info=sign['cuts'][label]
                assert old==tuple(info['removed'])
                code=honest_state(arm,axes,w,info['crossed'])
                assert not valid(code,(old,))
                k=info['nominal_parent']
                assert output(code,outs)==''.join(str(force^int(i==k)) for i in range(2))
                target=parents[k]
                block=[[-p for p in literals(target['axes'],loss)] for loss in target['losses']]
                with Cadical195(bootstrap_with=cnf(arm)+block) as repaired:
                    assert not admitted(repaired,axes,w)
                if up is not None:
                    assert (code&mask)==int(info['same_original'],16)
                    fixed=literals(range(n),((code>>j)&1 for j in range(n)))
                    assert early.solve(assumptions=(*fixed,*literals(axes,w),*literals(outs,str(force)*2)))
                total+=1
    return {'width':len(axes),'allowed_before_and_after':[table['before_count'],table['after_count']],
            'two_ancestral_widths':[len(p['axes']) for p in parents],'signed_original_and_parent_interventions':total,
            'after_missing':sorted(lost),'new_losses':table['newly_excluded'],'two_separate_fixed_original_products_4_to_3':True,
            'both_parent_outputs_held_jointly_and_in_their_isolated_histories_on_both_signed_original_contexts':True}


def terminal_ternaries(stage, states):
    """Cover each allowed triple by an actual full state, reusing its complement."""
    names=sorted({v for row in stage for v in row})
    universe=sum(1<<v for v in names)
    exempt={}
    for a,b,c in stage:
        exempt[a,b]=exempt.get((a,b),0)|(1<<c)
    pool=list({w for w in states if valid(w,stage)})
    checks=solves=0
    with Cadical195(bootstrap_with=cnf(stage)) as sat:
        for j,a in enumerate(names[:-2]):
            # Canonicalize each state at a. For fixed a,b this simultaneously
            # tests every possible third name using its physical bit position.
            oriented=[(universe^w) if (w>>a)&1 else w for w in pool]
            for b in names[j+1:-1]:
                future=universe & (-2 << b)
                yes=[0,0]
                no=[0,0]
                for w in oriented:
                    q=(w>>b)&1
                    yes[q]|=w
                    no[q]|=universe^w
                for q in (0,1):
                    for bit,covered in ((0,no),(1,yes)):
                        target=future & ~exempt.get((a,b),0) if q==bit==0 else future
                        checks+=target.bit_count()
                        while outstanding:=target & ~covered[q]:
                            c=(outstanding & -outstanding).bit_length()-1
                            assert admitted(sat,(a,b,c),(0,q,bit)),(a,b,c,q,bit)
                            w=sum(1<<(v-1) for v in sat.get_model() if v>0)&universe
                            assert valid(w,stage)
                            pool.append(w)
                            oriented.append(w)
                            yes[q]|=w
                            no[q]|=universe^w
                            solves+=1
    return {'terminal_names':len(names),'allowed_complement_representatives':checks,
            'physical_models':len(pool),'new_CaDiCaL_solutions':solves}


def native_prefixes(base,tape,raw,stages):
    late=stages['intact']
    seed=[int(s['after_sibling'],16) for s in raw['signs']]
    for s in raw['signs']:
        seed.extend(int(v,16) for v in s['distinct_fixed_original_four_to_three']['after'].values() if v)
    cover=terminal_ternaries(late,seed)
    old=0
    stage=base
    for m, written in zip(tape,laws(tape),strict=True):
        if not m[2]:
            with Cadical195(bootstrap_with=cnf(stage)) as board:
                assert admitted(board,written,'000') and admitted(board,written,'111')
            old+=1
        stage+=(written,)
    assert stage==late
    # At any prefix every not-yet-written old triple has its two constant
    # words from that triple's latest prewrite stage. All six nonconstant
    # words and all words on triples never written restrict from the terminal
    # world. A freshly written triple has no earlier stage with its name.
    # Removing one row restores its constant pair throughout every affected
    # prefix, using the two terminal cut witnesses already checked directly.
    return cover|{'old_thirds_prewrite_both_constants_SAT':old,
                  'intact_prefixes_covered':len(tape)+1,'literal_omission_histories':len(stages)-1}


def check_private(real,a,b,p,q,z):
    # A putative repeated outside pair would force both sponsor names alike.
    pin_a = {frozenset(row)-{a} for row in real if a in row}
    pin_b = {frozenset(row)-{b} for row in real if b in row}
    assert not pin_a & pin_b
    if z is not None:
        assert a!=z and b!=z and all(not {a,z}<=set(row) for row in real)


def matched(n,start,mark,tail,axes,expected,fork,count,previous=()):
    p,q=fork['private']
    a,b=fork['anchor']
    assert p==1+max(v for t in start for v in t) and q==p+1
    assert {a,b}.isdisjoint(set(axes)|set(mark[0])|{mark[1]}) and max(a,b)<n
    assert tuple(fork['reinstall_payer'])==mark[0]
    z=mark[1]
    assert fork['lift_opposite_real_names']==[a,z]
    check_private(start,a,b,p,q,None)
    stage=trace(start,(((a,b),p,True),((a,p),q,True)),fork['sponsors'],count)
    real_axes=tuple(shifts(v,p) for v in axes)
    for aa,bb,zz in product((0,1), repeat=3):
        pp,qq=1-aa,1-zz
        assert all(len(set(r))>1 for r in ((aa,bb,pp),(aa,pp,qq),(pp,qq,zz)))
    ends={}
    for label, first in (('true',mark),('fresh',((p,q),z,False))):
        arm=fork['arms'][label]
        actual=stage
        decoded=start
        for j,(m,line) in enumerate(zip((first,*(replace(t,p) for t in tail)),arm['trace'],strict=True)):
            actual=trace(actual,(m,),(line,),count)
            if j or label=='true':
                decoded+=laws((tail[j-1] if j else mark,))
            check_private(decoded,a,b,p,q,z if label=='fresh' else None)
            assert set(row for row in actual if p not in row and q not in row)=={tuple(shifts(v,p) for v in t) for t in decoded}
        assert set(decoded)==set(expected[label])
        assert tuple(arm['decoded_axes'])==axes and tuple(fork['encoded_axes'])==real_axes
        for proof in arm['lifted']:
            word=proof['word']
            original=int(proof['state'],16)
            physical=original
            for level in (*previous,fork):
                physical=lifted(physical,level)
            assert honest_state(actual,real_axes,word,proof['private_full_state'])==physical
            assert (original&((1<<n)-1))==(physical&((1<<n)-1))==int(proof['same_origins'],16)
            count['signed_lifts']+=1
        count['matched_arms']+=1
        ends[label]=actual
    return ends


def check(base,n,winner,expected_cuts=16):
    proposal,raw,paid=winner['proposal'],winner['raw'],winner['paid']
    tape=tuple(map(canonical,proposal['tape']))
    axes=tuple(proposal['axes'])
    count=Counter()
    stages={}
    for label,(lo,up) in {'intact':(None,None),**raw['interventions']}.items():
        start=base if lo is None else base[:lo]+base[lo+1:]
        kept=tape if up is None else tape[:up-1]+tape[up:]
        info=paid['literal'][label]
        stage=trace(start,kept,info['trace'],count)
        assert stage==tuple(map(tuple,info['stage']))
        stages[label]=stage
    signed=audit_words(base,n,tape,proposal,raw,stages,expected_cuts)
    ternary=native_prefixes(base,tape,raw,stages)
    for label,stage in stages.items():
        matched(n,stage[:-1],tape[-1],(),axes,{'true':stage,'fresh':stage[:-1]},paid['final_forks'][label],count)
    for label,(lo,up) in raw['interventions'].items():
        f=paid['earlier_forks'][label]
        if lo is None:
            start=base+laws(tape[:up-1])
            mark=tape[up-1]
            tail=tape[up:]
        else:
            start=base[:lo]+base[lo+1:]
            payer=tuple(f['reinstall_payer'])
            (z,)=set(base[lo])-set(payer)
            mark=(payer,z,False)
            tail=tape
        ends=matched(n,start,mark,tail,axes,{'true':stages['intact'],'fresh':stages[label]},f,count)
        for name,stage in ends.items():
            p=f['private'][0]
            newer=paid['nested_forks'][label+'_'+name]
            matched(n,stage[:-1],replace(tape[-1],p),(),tuple(shifts(i,p) for i in axes),
                    {'true':stage,'fresh':stage[:-1]},newer,count,(f,))
    assert count['matched_arms']==paid['decoded_comparisons']==8*len(raw['interventions'])+2
    return {'source_sha256':digest(base),'original_names':n,'original_knots':len(base),'upper_writes':len(tape),
            'signed':signed,'intact_all_prefix_ternary_proof':ternary,'physical_and_matched':dict(count)}


def four_supplied_copies(supplied):
    j='GROWN-RECURSION-20261205-001J'
    donor=ROOT/'artifacts'/j/(j+'-E001_unselected')/'donors/group-0.json'
    archived=ROOT/'research/DEEPER-GROWN-JOINS-20261206-001/recursive/two_copies.json'
    raw=donor.read_bytes()
    assert sha256(raw).hexdigest()=='95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b'
    original=json.loads(raw)['base']
    two=json.loads(archived.read_bytes())
    base=supplied['base']
    for k in range(4):
        block=base[k*31:k*31+31]
        private=sorted({v for t in block for v in t}-{11})
        assert len(private)==26
        rename={11:11}|dict(zip([v for v in range(27) if v!=11],private,strict=True))
        assert [sorted(rename[i] for i in t) for t in original]==block
    tape=supplied['proposal']['tape']
    for k in range(2):
        lower=base[k*62:k*62+62]
        private=sorted({v for t in lower for v in t}-{11})
        rename={11:11}|dict(zip([v for v in range(53) if v!=11],private,strict=True))
        rename.update({v:105+15*k+v-53 for v in range(53,68)})
        expected=[[sorted(rename[v] for v in payer),rename[z],fresh] for payer,z,fresh in two['tape']]
        assert tape[k*22:k*22+22]==expected
    return {'four_31_knot_copies_of_source_sha256':sha256(raw).hexdigest(),
            'two_22_write_histories_of_source_sha256':sha256(archived.read_bytes()).hexdigest(),
            'only_shared_original':11}


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('receipt',type=Path)
    parser.add_argument('--bank',type=Path)
    parser.add_argument('--parent-index',type=int,choices=(0,1))
    args=parser.parse_args()
    data=read(args.receipt)
    if args.bank:
        roster=read(args.bank)
        base=tuple(map(tuple,roster['base']))
        assert data['bindings']['bank_sha256']==sha256(args.bank.read_bytes()).hexdigest()
        if args.parent_index is None:
            result=check(base,roster['n'],data['verified'])
            result['two_eight_cause_histories']=[]
            for parent in data['parent_checks']:
                assert parent['paid_top'] and parent['base_sha256']==digest(base)
                subs=parent['results'][0]['top']['winner']
                result['two_eight_cause_histories'].append(check(base,roster['n'],subs,8))
        else:
            parent=data['parent_checks'][args.parent_index]
            assert parent['paid_top'] and parent['base_sha256']==digest(base)
            result=check(base,roster['n'],parent['results'][0]['top']['winner'],8)
            result['parent_index']=args.parent_index
            result['enclosing_attempt']=data['status']
    else:
        supplied=data['supplied']
        result=check(tuple(map(tuple,supplied['base'])),supplied['real_original_count'],supplied)
        result['archived_supply']=four_supplied_copies(supplied)
    result['receipt_sha256']=sha256(args.receipt.read_bytes()).hexdigest()
    print(json.dumps(result,indent=2))
