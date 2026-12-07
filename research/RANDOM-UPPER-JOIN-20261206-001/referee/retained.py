"""Read the retained-alternative ledger without importing its grading code."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from time import perf_counter

from pysat.solvers import Cadical195
from check import C, HERE, fingerprint, read


def satisfies(rows, word):
    return all(((word >> a) ^ (word >> b) | (word >> a) ^ (word >> c)) & 1 for a, b, c in rows)


def board(rows):
    return Cadical195(bootstrap_with=[[sgn * (v+1) for v in tri] for tri in rows for sgn in (1,-1)])


def pins(names, bits):
    return [(v+1) * (2*int(bit)-1) for v, bit in zip(names,bits,strict=True)]


def word(state, axes):
    return ''.join(str(state >> i & 1) for i in axes)


def actual_tape(n, data, moves, axes):
    age = data['source_age']
    is_new = data['old_or_fresh'] == 'fresh'
    next_name = n + sum(f for _,_,f in moves[:age-1])
    def ren(v):
        return v + int(is_new and v >= next_name)
    changed = [([ren(v) for v in p], ren(z), f) for p,z,f in moves]
    changed.insert(age-1,(moves[age-1][0], data['extra_third'], is_new))
    assert json.dumps(changed) == json.dumps(data['changed_actual_tape'])
    return [tuple(sorted((*p,z))) for p,z,_ in changed], [ren(v) for v in axes]


def measured(n, base, seq, axes, result, counts, all_words=False):
    raw = result['raw']
    cut_lists = {}
    for label,(lo,up) in raw['interventions'].items():
        pos = lo if lo is not None else len(base)+up-1
        laws = base+seq
        cut_lists[label] = (laws[:pos]+laws[pos+1:], laws[pos], up)
    before, after = base+seq[:-1], base+seq
    expected = {r['word'] for r in raw['signs']}
    with board(after) as end:
        assert all(not end.solve(assumptions=pins(axes,w)) for w in expected)
        for rec in raw['signs']:
            def check(q, laws, w):
                s=int(q,16)
                assert satisfies(laws,s) and word(s,axes)==w
                counts['measured_physical_models']+=1
                return s & ((1<<n)-1)
            w = rec['word']
            u = check(rec['before'],before,w)
            assert check(rec['after_sibling'],after,rec['sibling_word']) == u == int(rec['original'],16)
            assert rec['sibling_word'][:-1] == w[:-1] and rec['sibling_word'][-1] != w[-1]
            for label,(laws, omitted, up) in cut_lists.items():
                r = rec['cuts'][label]
                ucut = check(r['crossed'],laws,w)
                assert not satisfies([omitted],int(r['crossed'],16))
                if up is not None:
                    assert ucut == int(r['same_original'],16)
            if n == 139:
                cert=rec['distinct_fixed_original_four_to_three']
                u0=int(cert['complete_original'],16)
                assert u0 != u
                last=seq[-1]; out_g=axes[-1]; ops=[z for z in last if z!=out_g]
                assert len(ops)==2
                held_value=next(k for k,v in cert['after'].items() if v is None)
                assert len(set(held_value))==1
                for key,laws,size in [('before',before,4),('after',after,3)]:
                    allowed = set()
                    for label,val in cert[key].items():
                        if val is None:continue
                        state=int(val,16)
                        assert satisfies(laws,state) and state&((1<<n)-1)==u0
                        assert word(state,ops)==label and word(state,[out_g])==held_value[0]
                        allowed.add(word(state,ops))
                        counts['same_original_pair_models']+=1
                    assert len(allowed)==size
        if all_words:
            with board(before) as initial:
                for bits in product('01',repeat=len(axes)):
                    w=''.join(bits)
                    assert initial.solve(assumptions=pins(axes,w))
                    assert end.solve(assumptions=pins(axes,w)) == (w not in expected)
                    counts['exhaustive_panel_words_before_and_after']+=1
    counts['signed_final_nonoccurrences']+=len(expected)


def advance(start, trace):
    rows=list(start)
    for step in trace:
        p=set(step['payer']); v=step['third']; tr=tuple(sorted((*p,v)))
        assert len(p)==2 and v not in p and list(tr)==step['knot'] and tr not in rows
        donors=[i for i,row in enumerate(rows) if p<=set(row)]
        assert donors==step['payer_indices'] and donors
        actual={x for r in rows for x in r}
        assert (v not in actual)==step['fresh']
        rows.append(tr)
    return rows


def all_forks(pilot, base, tape):
    result=pilot['complete_target']
    raw=result['raw']; paid=result['paid']
    literals={}; early={}; forks=total=0
    for label, info in paid['literal'].items():
        cut=raw['interventions'].get(label,[None,None])[0]
        b=[r for i,r in enumerate(base) if i!=cut]
        literals[label]=advance(b,info['trace'])
        assert literals[label]==list(map(tuple,info['stage']))
    for group in ['earlier_forks','final_forks','nested_forks']:
        for label,fork in paid[group].items():
            p,q=fork['private']; a,z=fork['lift_opposite_real_names']
            if group=='earlier_forks':
                lo, up=raw['interventions'][label]
                old=[r for i,r in enumerate(base) if i!=lo]
                if up is not None:old+=tape[:up-1]
            elif group=='final_forks':
                old=literals[label][:-1]
            else:
                old=early[label][:-1]
            start=advance(old,fork['sponsors'])
            assert len(start)==len(old)+2 and start[-2]==tuple(sorted((*fork['anchor'],p)))
            assert start[-1]==tuple(sorted((a,p,q))) and z not in {p,q}
            states={}
            for typ,arm in fork['arms'].items():
                laws=advance(start,arm['trace'])
                states[typ]=laws
                arm_row=laws[len(start)]
                if typ=='fresh': assert arm_row==tuple(sorted((p,q,z)))
                else: assert arm_row==tuple(sorted((*fork['reinstall_payer'],z)))
                assert all(p not in r and q not in r for r in laws[len(start)+1:])
                for fix in arm['lifted']:
                    v=int(fix['private_full_state'],16)
                    assert satisfies(laws,v)
                    assert (v>>p&1)!=(v>>a&1) and (v>>q&1)!=(v>>z&1)
                    assert word(v,fork['encoded_axes'])==fix['word']
                if group=='earlier_forks':early[f'{label}_{typ}']=laws
                total+=1
            assert states['true'][len(start)+1:]==states['fresh'][len(start)+1:]
            forks+=1
    assert (forks,total)==(41,82)
    return {'literal_paid_histories':len(literals),'binary_paid_forks':forks,'physically_decoded_arms':total}


def interleavings(base,tape):
    cert=read(HERE.parent/'prices/remaining.json')['all_interleavings']
    price=Fraction(0)
    for chosen in combinations(range(8),4):
        left=iter(tape[:4]);right=iter(tape[4:8])
        ordered=[next(left if i in chosen else right) for i in range(8)]+tape[8:]
        laws=list(base);v=47; numerator=Fraction(1)
        for payer,z,fresh in ordered:
            hs={p for row in laws for p in combinations(sorted(row),2)}
            tri=tuple(sorted((*payer,z)))
            assert [p for p in combinations(tri,2) if p in hs]==[tuple(payer)]
            numerator*=Fraction(1 if fresh else 9,10*len(hs)*(1 if fresh else v))
            v+=fresh;laws.append(tri)
        price+=numerator
    assert str(price)==cert['summed_disjoint_prices']['consecutive_raw']['exact']
    return str(price)


def main():
    source47=read(C/'module.json')['source_module']; group47=source47['physical_parent']
    source139=read(HERE.parents[1]/'ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz')
    group139=source139['three_complete_paid_receipts'][-1]['winner']['proposal']
    sources={47:(list(map(tuple,source47['base'])),group47['moves'],group47['axes']),
             139:(list(map(tuple,source139['lower'])),source139['physical_upper'],group139['axes'])}
    folder=HERE.parent/'alternatives'; path=folder/'comparisons.json.gz'
    reuse={(n,r['age'],r['third'],r['fresh']):r for n in [47,139] for r in read(HERE/f'reusable_{n}.json')}
    counts=Counter();primary_additions=Counter();by_stage={};seen=set();archive_differences=[]
    pilot=read(folder/'control_139_4_1_0.json.gz')
    supplement=read(folder/'interface.json.gz')
    sensitivities={tuple(x['case']):x['archived_logical_slice_sensitivity'] for x in supplement['concrete_alt_controls']
                   if 'archived_logical_slice_sensitivity' in x}
    for row in read(path):
        n=row['lower_distinctions'];age=row['source_age'];z=row['extra_third'];fresh=row['old_or_fresh']=='fresh'
        key=(n,age,z,fresh);assert key not in seen;seen.add(key)
        r=reuse[key];stat=by_stage.setdefault(f'{n}/{age}',Counter())
        stat[row['verdict']]+=1
        base, original, original_axes=sources[n]
        tape,axes=actual_tape(n,row,original,original_axes)
        if key in sensitivities:
            delta=sensitivities[key]
            assert row['first_stage']=='standalone_first_join_chronology_refused' and not fresh
            leaf=0 if age==8 else 1
            lo=4+10*leaf
            standalone={v for tr in tape[lo:age-1] for v in tr}
            assert z>=n and z not in standalone
            if delta['full_verdict']=='harmless':
                measured(n,base,tape,axes,delta['record'],primary_additions,all_words=True)
                assert r['root'][0] is True and r['root'][1] and r['affected_part'][0] is True and r['affected_part'][1]
                archive_differences.append([*key,'also_passes_registered_target_and_reuse'])
            else:
                part=group47 if n==47 else source139['three_complete_paid_receipts'][leaf]['proposal']
                leaf_axes=[v+7*leaf if v>=n else v for v in part['axes']]
                leaf_rows=base+tape[10*leaf:10*leaf+11]
                with board(leaf_rows) as solver:
                    absent={''.join(w) for w in product('01',repeat=7) if not solver.solve(assumptions=pins(leaf_axes,w))}
                assert absent=={'0010101','0010111','1101000','1101010'}
                archive_differences.append([*key,'still_loses_four_leaf_words'])
        if row['verdict']!='harmless': continue
        lhs=r['root'][0] is True and r['root'][1] is not None
        rhs=r['affected_part'][0]=='unchanged' or (r['affected_part'][0] is True and r['affected_part'][1] is not None)
        stat['reusable_test_pass' if lhs and rhs else 'reusable_test_fail']+=1
        all_words=key in [(47,10,0,False),(139,4,1,False),(139,22,0,False)]
        measured(n,base,tape,axes,row['complete_target'],counts,all_words)
        if key==(139,4,1,False):
            forks=all_forks(pilot,base,tape)
    assert seen==set(reuse) and sum(v['harmless'] for v in by_stage.values())==924
    assert len(archive_differences)==6
    strict=sum(v['harmless'] for v in by_stage.values())-10
    stricter_reuse=sum(v['reusable_test_pass'] for v in by_stage.values())-10
    addition=sum(row[-1]=='also_passes_registered_target_and_reuse' for row in archive_differences)
    old_count=len(seen)-10
    totals={}
    for grade,k in [('archived',addition),('additional_isolated_first_join',0)]:
        totals[grade]={'old_preserve':strict+k,'old_spoil':old_count-strict-k,'preserving_old_with_necessary_reuse':stricter_reuse+k,
                       'fresh_pass_both':sum(f and bool(reuse[n,age,z,f]['root'][1]) for n,age,z,f in seen)}
    print(json.dumps({'ledger_sha256':fingerprint(path),'two_grades':totals,'source_counts_strict_isolation':by_stage,'stricter_physical_witnesses':counts,
                      'registered_changed_cases':archive_differences,'registered_additional_witnesses':primary_additions,
                      'alternate_grade_source_sha256':fingerprint(folder/'interface.json.gz'),
                      'full_pilot_sha256':fingerprint(folder/'control_139_4_1_0.json.gz'),
                      'one_complete_paid_order':forks,'seventy_orders_consecutive_raw':interleavings(*sources[47][:2])},indent=2))


if __name__=='__main__':
    start=perf_counter()
    main()
    import sys
    print(f'{perf_counter()-start:.3f}s',file=sys.stderr)
