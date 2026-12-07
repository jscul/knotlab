"""Literal signed evidence for W at the exact larger lower checkpoints."""

from time import perf_counter

from pysat.solvers import Minisat22

from fifth_growth import OUT as TAPE
from fifth_port import transfer
from fifth_source import OLD_W
from fourth_archive import RESULTS, faithful_replay, file_sha, read, save


def encoded(roster):
    return tuple(tuple(sign*(v+1) for v in knot) for knot in roster for sign in (1,-1))


def measures(axes, names):
    return tuple(v+1 if b=='1' else -v-1 for v,b in zip(axes,names,strict=True))


def literal(cnf, pins, upper):
    with Minisat22(bootstrap_with=cnf) as sat:
        if not sat.solve(assumptions=pins):
            return None
        return hex(sum(1<<(x-1) for x in sat.get_model() if 0<x<=upper))


def same_original(before, after, old_pins, changed_pins, original_count, offset):
    def shifted(c):
        return tuple(a+offset if a>0 else a-offset for a in c)

    constraints = encoded(before)+tuple(map(shifted,encoded(after)))
    constraints += tuple(row for i in range(1,original_count+1) for row in ((i,-i-offset),(-i,i+offset)))
    with Minisat22(bootstrap_with=constraints) as b:
        if not b.solve(assumptions=old_pins+shifted(changed_pins)):
            return None
        support = sum(1<<(x-1) for x in b.get_model() if x>0)
    first, second = support % (1<<offset), support >> offset
    assert first % (1<<original_count)==second % (1<<original_count)
    assert faithful_replay.realizes(before,first) and faithful_replay.realizes(after,second)
    return {'before':hex(first), 'after':hex(second),'same_original':hex(first % (1<<original_count))}


def literal_check(n, base, old, cuts):
    move=transfer(old,n)
    real=faithful_replay.menus.laws(move['tape'])
    before, after=base+real[:-1],base+real
    endpoint=max(v for row in after for v in row)+1
    output=[]
    for complement, word in enumerate(move['losses']):
        sign = move['sign'] ^ complement
        pins = measures(move['axes'],word)
        ordinary = int(sign) * 2-1
        before_bits = pins+tuple(ordinary*(v+1) for v in move['outputs'])
        alive=literal(encoded(before),before_bits,endpoint)
        excluded=literal(encoded(after),pins,endpoint)
        sibling=word[:-1]+str(1-int(word[-1]))
        at_same_input=same_original(before,after,before_bits,measures(move['axes'],sibling),n,endpoint)
        per=[]
        for label,(i,age,side) in cuts.items():
            kept=((base[:i]+base[i+1:]) if i is not None else base)+((real[:age-1]+real[age:]) if age is not None else real)
            gone=base[i] if i is not None else real[age-1]
            cross=pins+tuple((int(side!=j)*2-1)*ordinary*(v+1) for j,v in enumerate(move['outputs']))
            own=move['parents'][side]
            checked=literal(encoded(kept),cross,endpoint)
            if checked is not None:
                assert faithful_replay.realizes(kept,int(checked,16)) and not faithful_replay.realizes((gone,),int(checked,16))
            same = same_original(before,kept,before_bits,cross,n,endpoint) if age is not None else None
            reimpose = tuple(tuple(-a for a in measures(own['axes'],w)) for w in own['losses'])
            bypass=literal(encoded(kept)+reimpose,pins,endpoint)
            per.append({'label':label,'crossed_full_state':checked,'source_only_bypass':bypass,'same_original_if_upper':same})
        output.append({'lost_word':word,'before':alive,'after':excluded,'same_original_sibling':at_same_input,'cuts':per})
    return {'width':len(move['axes']),'raw_signed_rows':output,
            'same_fixed_original_sibling_per_sign':sum(row['same_original_sibling'] is not None for row in output),
            'crossed_return_and_no_bypass':sum(i['crossed_full_state'] is not None and i['source_only_bypass'] is None for q in output for i in q['cuts'])}


def main():
    start=perf_counter()
    source=read(TAPE)
    pre=read(OLD_W)['verified']
    p=pre['proposal']
    cuts={}
    for side,data in enumerate(p['parents']):
        cuts.update((f'lower_{i}',(i,None,side)) for i in data['cuts'])
        cuts[f'birth_{data["mark"]}']=(None,data['mark'],side)
    assert len(cuts)==18
    grades={n:literal_check(n,tuple(map(tuple,source['checkpoints'][str(n)]['base'])),p,cuts) for n in (320,640,1280)}
    assert grades[320]['crossed_return_and_no_bypass']==36 and grades[320]['same_fixed_original_sibling_per_sign']==2
    output=RESULTS/'sources/W-literal-at-three-sizes.json.gz'
    save(output,{'growth_sha256':file_sha(TAPE),'old_W_sha256':file_sha(OLD_W),'signed_results':grades,
                 'whole_stage_and_matched_fork_grade_given_separately': True,'seconds':perf_counter()-start})
    print(output,file_sha(output),[(n,r['crossed_return_and_no_bypass'],r['same_fixed_original_sibling_per_sign']) for n,r in grades.items()],flush=True)


if __name__=='__main__':
    main()
