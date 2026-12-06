"""Try two prescribed strips in both orders; every attempted half must have an actual positive payer."""

from itertools import combinations
import json
import sys

from physical import Language, Patch, side, tri


def square(x, y):
    a,b,c,d=(x,y),(x+1,y),(x+1,y+1),(x,y+1)
    return tri((a,b,c)),tri((a,c,d))


def fill_square(patch, item, language):
    halves=square(*item)
    remaining=[t for t in halves if t not in patch.rows]
    for order in (remaining,remaining[::-1]):
        trial=patch; paid=[]
        for half in order:
            choices=[]
            for p in combinations(half,2):
                offer=trial.offer(p,language)
                if offer is not None and not offer['collision'] and offer['row']==half:
                    third=offer['third_position']
                    if (third not in trial.counts)==(offer['kind']=='fresh'):
                        choices.append(offer)
            if not choices:
                break
            action=choices[0]; trial=trial.add(action); paid.append(action)
        else:
            return trial,paid
    return None


def prescribed(origin, fork, reverse_second, language):
    x_low=min(x for x,y in origin.counts); x_high=max(x for x,y in origin.counts)
    y_low=min(y for x,y in origin.counts); y_high=max(y for x,y in origin.counts)
    assert (x_high-x_low,y_high-y_low)==(12,11)
    top=[(x,y_high) for x in reversed(range(x_low,x_high))]
    right=[(x_high,y) for y in reversed(range(y_low,y_high))]
    corner=(x_high,y_high)
    first,second=(top,[corner,*right]) if fork=='top' else (right,[corner,*top])
    if reverse_second:
        second.reverse()
    payer=side((x_high,y_high),(x_high-1,y_high) if fork=='top' else (x_high,y_high-1))
    initial=origin.offer(payer,language)
    assert initial and initial['kind']=='fresh' and not initial['collision']
    current=origin.add(initial); log=[initial]
    for item in [*first,*second]:
        possible=fill_square(current,item,language)
        if possible is None:
            rest=current.menu(language)
            return current,{'fork':fork,'reverse_second':reverse_second,'stalled_on_prescribed_square':item,
                           'complete_positive_menu':rest,'written':len(current.rows),'transcript':log}
        current,paid=possible; log.extend(paid)
    return current,{'fork':fork,'reverse_second':reverse_second,'stalled_on_prescribed_square':None,
                    'written':len(current.rows),'transcript':log}


def main():
    language=Language(full='--complete' in sys.argv); origin=Patch.reference(264)
    finals={}; logs=[]
    for fork in ('top','right'):
        for reverse_second in (False,True):
            end,log=prescribed(origin,fork,reverse_second,language)
            logs.append(log)
            if log['stalled_on_prescribed_square'] is None:
                finals[fork]=end
    meeting=None
    if set(finals)=={'top','right'}:
        a,b=finals['top'],finals['right']
        assert a.rows==b.rows and all(a.labels[p]==b.labels[p] for p in origin.counts)
        mapping={v:b.labels[p] for p,v in a.labels.items()}
        archived=Patch.reference(len(a.rows)); following=Patch.reference(len(a.rows)+1)
        translation=(min(x for x,y in a.counts)-min(x for x,y in archived.counts),
                     min(y for x,y in a.counts)-min(y for x,y in archived.counts))
        def move(v):
            return v[0]+translation[0],v[1]+translation[1]
        assert {tri(move(v) for v in t) for t in archived.rows}==a.rows
        ref_next,=following.rows-archived.rows
        actual_next=tri(move(v) for v in ref_next)
        matching=[o for o in a.menu(language) if o['row']==actual_next and not o['collision']]
        assert matching
        assert any(o==matching[0] for o in b.menu(language))
        meeting={'written':len(a.rows),'names':len(a.counts),'permutation':mapping,
                 'reference_translation':translation,'old_originals_fixed':sum(mapping[v]==v for v in origin.labels.values()),
                 'same_extra_reference_write':matching[0], 'common_next_knot_count':len(a.add(matching[0]).rows)}
    print(json.dumps({'source_positive_classes':len(language.keys),'meeting':meeting,'trials':logs},indent=2))


if __name__=='__main__':
    main()
