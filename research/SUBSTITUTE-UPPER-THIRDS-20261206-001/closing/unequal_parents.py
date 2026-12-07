"""Coordinate a previous whole constituent with a subsequently paid elementary part."""

from dataclasses import asdict, replace
from time import perf_counter

from elementary import audit, forced_originals, original_two_cut_panels
from immediate import (PaidFourth, disjoint_reading, elementary_payment, local_parent,
                       menus, prior, save, sign_word)


def initial_panel(branch, bit):
    word,= [w for w in branch.losses if int(w[-1])!=bit]
    return dict(zip(branch.axes[:-1],map(int,word[:-1]), strict=True))


def one_lower_on_raw(base, pair, bit):
    """Expose one original payer endpoint directly and force the other through one definite knot."""
    for a in pair:
        other,=(v for v in pair if v!=a)
        for i,k in enumerate(base):
            if a not in k or other in k:
                continue
            pins={v:bit for v in k if v!=a}
            pins[other]=1-bit
            yield i,a,pins


def lower_vs_paid(source,age):
    prior_parent=source.leaves[0]
    first,_=source.tape[age-1][0]
    donor,= [p for p,z,f in source.tape[:age-1] if f and z==first]
    right=initial_panel(prior_parent,1)
    rows=[]
    for i,a,left in one_lower_on_raw(source.base,donor,1):
        if any(k in right and right[k]!=v for k,v in left.items()):
            continue
        union=tuple(sorted((left|right).items()))
        for j in prior_parent.cuts:
            rows.append((len(union),union,i,j,a,prior_parent.output))
    result,full=audit(source,age,prior_parent.output,prescribed=sorted(rows))
    if full:
        save(f'elementary-{source.n}-{age}-{prior_parent.output}-earlier-reading.json.gz',full)
    return result


def unequal(source):
    start=perf_counter()
    age=20
    root=source.leaves[0]
    target_side=PaidFourth(root,(141,145))
    right={'output':root.output,'axes':root.axes,'losses':root.losses,
           'cuts':root.cuts,'ancestors':root.ancestors,'mark':10}
    left,physical=local_parent(source,14)
    t=source.tape
    u,h=t[13][0]
    right_operand=t[13][1]
    requires=forced_originals(source)
    options=original_two_cut_panels(source.base,requires(u,1),requires(right_operand,1))
    tried=[]
    for _,rows,i,j,old1,old2 in options:
        # Two different paid readings of the two parts may use different original sections.
        # Keep the fresh output's physical name in the actual and independent histories.
        sideaxes=tuple(x for x,_ in rows)+(left.branch.output,)
        lost=''.join(str(b) for _,b in rows)+'1'
        words=(lost,lost.translate(menus.FLIP))
        old=replace(left.branch,axes=sideaxes,losses=words,cuts=(i,j))
        side=PaidFourth(old,left.retained_pair)
        current=physical|{'axes':sideaxes[:-1]+(physical['output'],),'losses':words,'cuts':(i,j)}
        aligned=sign_word((current,right),source.n)
        if not aligned:
            continue
        pins,sign=aligned
        records=(current,right)
        pair,intended,_=t[age-1]
        tape=t[:age-1]+((pair,root.output,False),)
        output=tape[-2][1]
        axes=tuple(sorted(pins))+(output,)
        word=''.join(str(pins[v]) for v in axes[:-1])+str(sign)
        prop={'tape':tape,'parents':records,'outputs':(physical['output'],root.output),'axes':axes,
              'losses':(word,word.translate(menus.FLIP)),'third':output,'sign':sign,'serial_order':(1,0),'mode':'fresh_output'}
        observers=prior.EarlierWords()
        if set(old.axes).intersection(set(sum(source.anchors,()))):
            continue
        with prior.exact_only(observers),prior.declared_anchors(source.anchors):
            try:
                first_receipt=elementary_payment(source,side)
            except AssertionError as e:
                tried.append({'left_axes':old.axes,'stage':'left_standalone_failed','detail':str(e)})
                continue
            result,record=disjoint_reading(source,(side,target_side),prop,pins,observers)
        tried.append({'left_axes':old.axes,'stage':record['stage']})
        if result:
            return {'passes':True,'third':root.output,'tape':tape,'left_parent':first_receipt,
                    'right_parent':asdict(root),'right_payment':'three_complete_paid_receipts[0] in the sealed 139 source, 50 matched comparisons',
                    'actual':record, 'steps':tried,'n':source.n,'age':age,'seconds':round(perf_counter()-start,3),
                    'distinct_prebirth_checks':list(observers.rows.values())}
    return {'passes':False,'steps':tried,'seconds':round(perf_counter()-start,3)}


if __name__=='__main__':
    source=prior.sources()[139]
    for age in (14,18):
        result=lower_vs_paid(source,age)
        print(age,result['counts'],bool(result['candidates']),flush=True)
        save(f'earlier-constituent-139-{age}.json',result)
    result=unequal(source)
    save('139-20-145.json.gz',result)
    print('age20 unequal inputs',result['passes'],len(result['steps']),result['seconds'],flush=True)
