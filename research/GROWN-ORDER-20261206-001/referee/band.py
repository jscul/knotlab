"""One full two-ended period from the joined patch, with source transport at every paid half."""

from collections import Counter
from gzip import open as gzopen
from hashlib import sha256
import json

from physical import HERE, Language, Patch, decoded, side, tri
from strips import prescribed
from terminal import reading


def dimensions(patch):
    xs=[x for x,y in patch.counts]; ys=[y for x,y in patch.counts]
    return min(xs),max(xs),min(ys),max(ys)


def full_rectangle(patch):
    lo,hi,bottom,top=dimensions(patch)
    assert set(patch.counts)=={(x,y) for x in range(lo,hi+1) for y in range(bottom,top+1)}
    assert len(patch.rows)==2*(hi-lo)*(top-bottom)
    corners={k:patch.counts[v] for k,v in {'SW':(lo,bottom),'NE':(hi,top),'SE':(hi,bottom),'NW':(lo,top)}.items()}
    assert corners=={'SW':2,'NE':2,'SE':1,'NW':1}
    return {'width':hi-lo,'height':top-bottom,'corner_counts':corners,'coordinates':(lo,hi,bottom,top)}


def action_repr(patch, action):
    new=action['kind']=='fresh'
    donors=action['donor_class']
    return {'paying_names':sorted(patch.labels[v] for v in action['payer']),
            'third_name':len(patch.labels) if new else patch.labels[action['third_position']],
            'payer':action['payer'],'third_position':action['third_position'],'kind':action['kind'],
            'donor':donors,'original_rooted_view_sha256':sha256(patch.key(action['payer'])).hexdigest()}


def seed_strip(language):
    initial=Patch.reference(264)
    joined,record=prescribed(initial,'top',False,language)
    assert record['stalled_on_prescribed_square'] is None
    cells=initial
    for raw in record['transcript'][:24]:
        cells=cells.add(raw)
    assert full_rectangle(cells)['width']==12 and full_rectangle(cells)['height']==12
    donor=cells
    routine=[]
    for raw in record['transcript'][24:]:
        assert cells.offer(raw['payer'],language)==raw
        reached,rows=cells.view(raw['payer'])
        assert min(x for x,y in raw['payer'])>=7
        routine.append((raw,set(reached),set(rows)))
        cells=cells.add(raw)
    assert cells.rows==joined.rows and len(routine)==24
    return donor,joined,routine


def extend(current, direction, routine, language):
    lo,hi,bottom,top=dimensions(current); assert top-bottom==12
    info=full_rectangle(current)
    if direction=='east':
        def move(v):
            return hi+v[0]-7,v[1]
    else:
        def move(v):
            return lo+7-v[0],bottom+top-v[1]
    steps=[]
    for expected,base_names,base_rows in routine:
        payer=side(*map(move,expected['payer']))
        actual=current.offer(payer,language)
        assert actual and not actual['collision'] and actual['kind']==expected['kind']
        assert actual['third_position']==move(expected['third_position'])
        assert actual['row']==tri(map(move,expected['row']))
        assert actual['donor_class']==expected['donor_class']
        names,rows=current.view(payer)
        assert names=={move(v) for v in base_names}
        assert set(rows)=={tri(move(v) for v in row) for row in base_rows}
        steps.append(action_repr(current,actual) | {'view_names':len(names),'view_knots':len(rows)})
        current=current.add(actual)
        reading(current)
    done=full_rectangle(current)
    assert (done['width'],done['height'])==(info['width']+1,12)
    return current,{'end':direction,'before':info,'after':done,'writes':steps}


def main():
    language=Language(full=True); donor,current,routine=seed_strip(language)
    start=full_rectangle(current); periods=[]
    for end in ('east','west'):
        current,record=extend(current,end,routine,language); periods.append(record)
    assert len(current.rows)==360 and len(current.rows)-265==95
    source=HERE.parent/'language/active_language.json.gz'
    with gzopen(source,'rt') as stream:
        active=json.load(stream)['allowed_third_images']
    degrees=Counter()
    for code,value in active.items():
        _,rows=decoded(code); a,b=sorted(sum(v in t for t in rows) for v in (0,1))
        degrees[a,b,'fresh' if value==[-1] else 'old']+=1
    assert not any(a==b==3 for a,b,k in degrees)
    print(json.dumps({'dictionary_sha256':sha256(source.read_bytes()).hexdigest(),
                      'paid_template_rectangle':full_rectangle(donor), 'common_rectangle':start,
                      'directions_in_period':periods,'final_knots':len(current.rows),'final_names':len(current.counts),
                      'additional_writes_from_each_265_child':95,
                      'active_types_by_root_counts':[[a,b,k,n] for (a,b,k),n in sorted(degrees.items())]},indent=2))


if __name__=='__main__':
    main()
