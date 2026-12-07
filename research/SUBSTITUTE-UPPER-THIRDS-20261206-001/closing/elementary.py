"""Find direct two-original causes beyond a one-name exchange."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import nullcontext
from itertools import product
from time import perf_counter
from unittest.mock import patch
import json

from pysat.solvers import Minisat22

from immediate import HERE, PREVIOUS, menus, prior, readout, save


def forced_originals(source):
    """For a complete original assignment, each named output is forced iff these literals hold."""
    n = source.n
    tokens = {i: ((i, 0),) for i in range(n)}

    def requires(v, bit):
        return tuple((a,b^bit) for a,b in tokens[v])

    for p,v,new in source.tape:
        if new:
            if p[1]<n:
                tokens[v]=tuple((a,1) for a in p)
            continue
        u,h=p
        assert h not in tokens
        both = (*requires(u,1), *requires(v,1))
        table=dict(both)
        assert all(table[a]==b for a,b in both)
        tokens[h]=tuple(sorted(table.items()))
    return requires


def original_two_cut_panels(base, first, second):
    """Replace one owned signed original on each input by a distinct literal forcing lower knot."""
    together=(*first,*second)
    union=dict(together)
    if any(union[a]!=b for a,b in together):
        return []
    incident=defaultdict(list)
    for i,k in enumerate(base):
        for x in k:
            incident[x].append((i,k))
    found=set()
    for a,bita in first:
        if a in dict(second):
            continue
        for b,bitb in second:
            if b in dict(first):
                continue
            for (i,k),(j,l) in product(incident[a],incident[b]):
                if i==j or b in k or a in l:
                    continue
                active={v:sign for v,sign in union.items() if v not in (a,b)}
                additions=tuple((v,1-bita) for v in k if v!=a)+tuple((v,1-bitb) for v in l if v!=b)
                if any(v in active and active[v]!=bit for v,bit in additions):
                    continue
                active.update(additions)
                if any(active[v]!=bit for v,bit in additions):
                    continue
                if any(set(row)<=active.keys() for row in base):
                    continue
                found.add((len(active),tuple(sorted(active.items())),i,j,a,b))
    return sorted(found)


def audit(source, age, z, *, prescribed=None, all_panels=False):
    n,base=source.n,source.base
    original_payer,intended,fresh=source.tape[age-1]
    assert not fresh
    u,h=original_payer
    tape=source.tape[:age-1]+((original_payer,z,False),)
    pre=base+menus.laws(tape[:-1])
    post=base+menus.laws(tape)
    requires=forced_originals(source)
    left,right=requires(u,1),requires(z,1)
    panels=original_two_cut_panels(base,left,right) if prescribed is None else prescribed
    counts=Counter()
    out={'n':n,'age':age,'z':z,'u':u,'h':h,'left_original_literals':left,'right_original_literals':right,
         'candidate_panels_and_two_role_choices':len(panels),'counts':counts,'candidates':[]}
    observers=prior.EarlierWords()
    with prior.exact_only(observers), Minisat22(bootstrap_with=readout.cnf(base)) as original:
        for _,pins,i,j,a,b in panels:
            counts['tested']+=1
            measured=tuple(v for v,_ in pins)
            literals=tuple(readout.lit(v,bit) for v,bit in pins)
            if not original.solve(assumptions=literals):
                counts['unsupported_original']+=1
                continue
            axes=measured+(h,)
            word=''.join(str(bit) for _,bit in pins)+'1'
            words=(word,word.translate(menus.FLIP))
            # The two selected omissions must release opposite respective sides.
            cuts=(i,j)
            restore={}
            for k,(index,role) in enumerate(zip(cuts,(u,z),strict=True)):
                weak=readout.literal_stage(base,tape,lower=index)
                side_lits=(readout.lit(u,int(k==1)),readout.lit(z,int(k==0)))
                with readout.Exact(weak) as board:
                    crossed=board.model(literals+(readout.lit(h,1),)+side_lits)
                if crossed is None:
                    break
                restore[str(index)]=crossed
            if len(restore)!=2:
                counts['missing_distinct_lower_side_crossing']+=1
                continue
            raw_table=prior.wide_reading.exact_table(pre,post,axes,words)
            if not raw_table['passes'] or not raw_table['before_full'] or not raw_table['newly_excluded_exactly_signed_pair']:
                counts['exact_projection_failed']+=1
                continue
            branch=menus.Branch(tape,h,axes,words,cuts,age,(),(),None,'two_distinct_lower_roles')
            with patch.object(readout,'exact_table',lambda *args:raw_table):
                raw=readout.parent_raw(n,base,branch)
            assert raw['passes']
            # Keep crossed states in the actual matched controls, for both signs.
            for index,state in restore.items():
                raw['signs'][0]['cuts']['lower_'+index]['crossed']=state
                complement=(1<<(max(v for row in post for v in row)+1))-1
                raw['signs'][1]['cuts']['lower_'+index]['crossed']=hex(complement^int(state,16))
            native=prior.faithful.NativeReplay(base)
            with (prior.declared_anchors(source.anchors) if n==139 and not set(axes).intersection(set(sum(source.anchors,()))) else nullcontext()):
                paid=prior.matched_width.paid_controls(native,n,base,tape,axes,raw['signs'],raw['interventions'])
            if not paid['passes']:
                counts['physical_or_comparison_'+paid['stage']]+=1
                continue
            counts['paid_two_lower']+=1
            direct={}
            if z>=n:
                for q,sgn in enumerate((1,0)):
                    square=readout.four_to_three(n,pre,post,(u,z),h,sgn,{})
                    direct[str(q)]=square
                    assert not square['passes'] or square['complete_original']!=raw['signs'][q]['original']
            else:
                # A direct (u,z) square is impossible because z is an original.
                # The two distinct payer participants may still form a square.
                for q,sgn in enumerate((1,0)):
                    direct[str(q)]=readout.four_to_three(n,pre,post,(u,h),z,sgn,{})
            assert paid['decoded_comparisons']==18
            details={'n':n,'age':age,'third':z,'tape':tape,'cuts':cuts,'separately_released_originals':(a,b),
                     'part_roles':(u,z),'payer':original_payer,'axes':axes,'words':words,'raw':raw,'paid':paid,
                     'complete_original_four_to_three':direct,'tested_outputs':(u,z) if z>=n else (u,h),
                     'prebirth_witnesses':list(observers.rows.values())}
            out['candidates'].append({'width':len(axes),'axes':axes,'words':words,'cuts':cuts,
                 'released_names':(a,b),'tested_outputs':details['tested_outputs'],
                 'four_to_three_both_signs':all(r['passes'] for r in direct.values()),
                 'decoded_comparisons':paid['decoded_comparisons'],
                 'fixed_originals':[(s['original'],s['before'],s['after_sibling']) for s in raw['signs']],
                 'crossed':[[s['cuts']['lower_'+str(c)]['crossed'] for c in cuts] for s in raw['signs']]})
            if not all_panels:
                return out,details
    return out,None


def main():
    arguments=ArgumentParser()
    arguments.add_argument('--one',nargs=3,type=int)
    arguments.add_argument('--sources',nargs='+',type=int,default=[47,139])
    options=arguments.parse_args()
    sources=prior.sources()
    common=json.loads((PREVIOUS/'prices/alternative_menu.json').read_bytes())['rows']
    eligible={47:{4,8},139:{4,8,14,18}}
    examples=set()
    for meta in common:
        n,age=meta['lower_names'],meta['age']
        if n not in options.sources or age not in eligible[n] or options.one and [n,age]!=options.one[:2]:
            continue
        start=perf_counter()
        rows=[]
        for z in (meta['intended_old_third'],*meta['other_legal_old_thirds']):
            if options.one and z!=options.one[2]:
                continue
            item,full=audit(sources[n],age,z)
            rows.append(item)
            if full:
                category=(n,age,'intended' if z==meta['intended_old_third'] else 'grown' if z>=n else 'original')
                if options.one or category not in examples:
                    save('elementary-'+str(n)+'-'+str(age)+'-'+str(z)+'.json.gz',full)
                    examples.add(category)
        print(n,age,len(rows),sum(bool(x['candidates']) for x in rows),
              sum(x['counts']['tested'] for x in rows),round(perf_counter()-start,3),flush=True)
        if not options.one:
            save(f'two-cause-{n}-{age}.json.gz',{'source_sha':meta['stage_sha256'],'rows':rows})


if __name__=='__main__':
    main()
