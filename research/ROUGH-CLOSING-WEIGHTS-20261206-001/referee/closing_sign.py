"""Recover the physical outputs and adjudicate the twelve existing 320-name offers."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json

from pysat.solvers import Cadical195

from paid_outcomes import OUT, admitted, canonical, cnf, drop_at, laws, literals, payer_refusal, read, two_copy


def eliminate(stage, axes):
    measured={a+1 for a in axes}
    rows=set(map(frozenset,cnf(stage)))
    remaining={abs(p) for row in rows for p in row}-measured
    peak=len(rows)
    while remaining:
        occurrence=Counter(p for row in rows for p in row)
        v=min(remaining,key=lambda p:(occurrence[p]*occurrence[-p],occurrence[p]+occurrence[-p],p))
        left=[s for s in rows if v in s]
        right=[s for s in rows if -v in s]
        assert len(left)*len(right)<100000
        rows.difference_update(left,right)
        implied=set()
        for a in left:
            for b in right:
                c=(a|b)-{v,-v}
                if all(-t not in c for t in c):
                    implied.add(c)
        for new in sorted(implied,key=len):
            if not any(old<=new for old in rows):
                rows={old for old in rows if not new<old}
                rows.add(new)
        remaining.remove(v)
        peak=max(peak,len(rows))
    assert all(len(row)==len(axes) for row in rows),sorted({len(row) for row in rows})
    holes={''.join('0' if v+1 in row else '1' for v in axes) for row in rows}
    return holes,peak


def products(board, pins, outputs):
    return [''.join(map(str,word)) for word in product((0,1),repeat=len(outputs))
            if board.solve(assumptions=pins+literals(outputs,word))]


def common_product(n,before,after,shared,public_bit,outputs,new,held):
    stride=1+max(v for row in before for v in row)
    triples=[]
    claims=[]
    pairs=tuple(product((0,1),repeat=2))
    for i,w in enumerate(pairs):
        transform=lambda v:v if v<n else v+i*stride
        triples.extend(tuple(map(transform,row)) for row in before)
        claims.extend(literals(tuple(map(transform,(*outputs,new))),(*w,held)))
    with Cadical195(bootstrap_with=cnf(triples)) as simultaneous:
        assert simultaneous.solve(assumptions=claims+list(literals((shared,),(public_bit,))))
        original=sum(1<<(abs(v)-1) for v in simultaneous.get_model() if 0<v<=n)
    fixed=literals(range(n),[(original>>v)&1 for v in range(n)])+literals((new,),(held,))
    with Cadical195(bootstrap_with=cnf(before)) as early,Cadical195(bootstrap_with=cnf(after)) as late:
        a=products(early,fixed,outputs)
        b=products(late,fixed,outputs)
        assert len(a)==4 and set(b)==set(a)-{str(held)*2}
    return {'original':hex(original),'before':a,'after':b}


def main():
    receipt=OUT/'paid/w100-n320/0009.json.gz'
    bank=OUT/'sources/w100-n320-bank.json.gz'
    original=read(receipt)
    lower=read(bank)
    bank_hash=sha256(bank.read_bytes()).hexdigest()
    assert original['bindings']['bank_sha256']==bank_hash
    n,base=lower['n'],tuple(map(tuple,lower['base']))
    source=original['conditional_route_row']
    panel=dict(source['signed']['nominated_original_pins'])
    axes=tuple(sorted(panel))
    targets=[''.join(str(panel[v]^i) for v in axes) for i in (0,1)]
    parents=[]
    for branch in original['elected_parent_tapes']:
        local=tuple(v for v in branch['axes'] if v<n)
        projection=''.join(str(panel[v]) for v in local)
        output=branch['output']
        one,=[w for w in branch['losses']
              if ''.join(w[branch['axes'].index(a)] for a in local)==projection]
        held=1-int(one[branch['axes'].index(output)])
        board_rows=base+laws(tuple(map(canonical,branch['moves'])))
        with Cadical195(bootstrap_with=cnf(board_rows)) as sat:
            live=[products(sat,literals(axes,w),(output,)) for w in targets]
            own=[products(sat,literals(local,''.join(str(panel[v]^i) for v in local)),(output,)) for i in (0,1)]
        assert live==own==[[str(held)],[str(1-held)]]
        parents.append({'physical_original_axes':local,'held_on_original_and_complement':live,'old_missing_on_own_axes':one})
    assert parents[0]['held_on_original_and_complement']==parents[1]['held_on_original_and_complement']
    held=int(parents[0]['held_on_original_and_complement'][0][0])
    outcomes=[]
    projection={}
    for attempt in original['raw_attempts']:
        prop=attempt['proposal']
        assert prop['sign']==0 and held==1
        moves=tuple(map(canonical,prop['tape']))
        axes_top=tuple(prop['axes'])
        outputs=tuple(prop['outputs'])
        new=prop['third']
        assert axes_top==axes+(new,)
        full=base+laws(moves)
        prefix=full[:-1]
        plus=targets[0]+str(held)
        minus=targets[1]+str(1-held)
        words=(plus,minus)
        paid='first_refusal' not in attempt
        if not paid:
            assert payer_refusal(n,base,prop,attempt['first_refusal'])
        with Cadical195(bootstrap_with=cnf(prefix[:-1])) as together,Cadical195(bootstrap_with=cnf(prefix)) as early,Cadical195(bootstrap_with=cnf(full)) as late:
            products_pre_prep=[products(together,literals(axes,w),outputs) for w in targets]
            products_post_prep=[products(early,literals(axes,w),outputs) for w in targets]
            assert products_pre_prep==products_post_prep==[[str(held)*2],[str(1-held)*2]]
            phase=[[admitted(l,axes_top,word) for word in words] for l in (early,late)]
            assert all(len(set(z))==1 for z in phase)
        entry={'order':prop['serial_order'],'preparation_payer':moves[-2][0],'paid_in_unchanged_initial_gate':paid,
               'specific_unavailable_payer':attempt.get('first_refusal'),'combined_outputs_before_and_after_prep':products_pre_prep,
               'recovered_words_before_and_after':phase}
        if paid and phase==[[True,True],[False,False]]:
            restored=0
            cohorts=[]
            for i,word in enumerate(words):
                s=held^i
                fixed=literals(axes_top,word)
                pre=fixed+literals(outputs,(s,s))
                sibling=word[:-1]+str(1-s)
                assert two_copy(n,prefix,pre,full,literals(axes_top,sibling))
                shared=source['shared']
                cohort=common_product(n,prefix,full,shared,panel[shared]^i,outputs,new,s)
                cohort_original=int(cohort['original'],16)
                assert any((cohort_original>>v)&1 != int(bit) for v,bit in zip(axes,word))
                cohorts.append(cohort)
                for j,p in enumerate(prop['parents']):
                    roles=['lower_'+str(c) for c in p['cuts']]+['birth_'+str(p['mark'])]
                    for role in roles:
                        cut,gone=drop_at(base,moves,role)
                        crossed=fixed+literals(outputs,tuple(s^int(k==j) for k in range(2)))
                        with Cadical195(bootstrap_with=cnf(cut)) as cut_sat:
                            assert cut_sat.solve(assumptions=crossed)
                            model={abs(t):int(t>0) for t in cut_sat.get_model()}
                            assert len({model[v+1] for v in gone})==1
                        if role.startswith('birth_'):
                            assert two_copy(n,prefix,pre,cut,crossed)
                        reimposed=[tuple(-t for t in literals(p['axes'],bad)) for bad in p['losses']]
                        with Cadical195(bootstrap_with=cnf(cut)+reimposed) as repaired:
                            assert not repaired.solve(assumptions=fixed)
                        restored+=1
            entry['crossed_signed_deletions_and_source_only_reinstatements']=restored
            entry['surviving_same_original_sibling_both_signs']=True
            entry['distinct_complete_original_four_to_three']=cohorts
            # Switching the chronology may change the physical integers, so the
            # cache is keyed by the complete physical clauses, not role spellings.
            key=tuple(sorted(full))
            if key not in projection:
                holes,peak=eliminate(full,axes_top)
                with Cadical195(bootstrap_with=cnf(prefix)) as before:
                    before_holes={w for w in holes if not admitted(before,axes_top,w)}
                projection[key]={'terminal_missing':sorted(holes),'preclosing_missing':sorted(before_holes),
                                 'proper_projection_free':all(w[:i]+str(1-int(w[i]))+w[i+1:] not in holes
                                                              for w in holes for i in range(len(w))),
                                 'peak_retained_clauses':peak}
            entry['full_21_name_projection']=projection[key]
            own=[row for row in full if new in row]
            companion,=set.intersection(*map(set,own))-{new}
            assert own==list(laws(moves[-2:])) and companion in outputs
            assert all(companion in row for row in own)
            entry['new_output_and_common_companion']=[new,companion]
        outcomes.append(entry)
    return {'initial_physical_offer_list_sha256':sha256(receipt.read_bytes()).hexdigest(),'bank_sha256':bank_hash,
            'original_context':list(zip(axes,targets[0])),'parents':parents,
            'same_six_physical_offers_in_each_of_two_orders':outcomes}


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
