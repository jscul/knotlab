"""Independent exhaustive small negatives and restoration of authentic paid-record controls."""
from collections import Counter
from itertools import combinations, product
from time import perf_counter
from unittest.mock import patch
import json
import sys

from profile_w import faithful_replay,ROOT
from fast_ternary import HERE,exact_gate,pattern
from fourth_archive import PREVIOUS_CODE
sys.path.insert(0,str(PREVIOUS_CODE))
from calibrate_paid_adapter import one


def literal(stage):
    axes=sorted({v for t in stage for v in t}); full=1<<(max(axes,default=-1)+1)
    models=[s for s in range(full) if all(len({s>>v&1 for v in t})==2 for t in stage)]
    written=set(stage)
    for a,b,c in combinations(axes,3):
        classified={pattern(s,a,b,c) for s in models}
        if classified!=set(range((a,b,c) in written,4)):return False,models
    return True,models


def small_cases():
    all5=list(combinations(range(5),3));families=[]
    for i in range(1,16):
        four=tuple(t for j,t in enumerate(combinations(range(4),3)) if i>>j&1)
        families.append(four)
    for i in range(1,1024,13):
        families.append(tuple(t for j,t in enumerate(all5) if i>>j&1))
    eight=tuple(product((0,1),(2,3),(4,5)))
    fano=((0,1,2),(0,3,4),(0,5,6),(1,3,5),(1,4,6),(2,3,6),(2,4,5))
    families.extend((eight,eight[:-1],fano[:-1],fano))
    counts=Counter()
    for stage in families:
        want,models=literal(stage);old=faithful_replay.exact_gate(stage)[0];new=exact_gate(stage)[0]
        assert old['passes']==new['passes']==want
        if not want and new['failure']=='whole_stage_missing_word':
            t=new['triple'];w=new['word']
            assert not any(''.join(str(s>>v&1) for v in t)==w for s in models)
        counts[str(want)]+=1
    agreed={}
    for name,stage in [('all_eight',eight),('omit_one',eight[:-1]),('one_fano_line_omitted',fano[:-1]),('full_fano',fano)]:
        result=exact_gate(stage)[0];agreed[name]={k:v for k,v in result.items() if k not in ('full_states_hex','seconds')}
    # Check the omitted row directly. A faithful endpoint alone cannot certify this prefix.
    allowed,models=literal(eight[:-1]);omitted=eight[-1]
    words=sorted({''.join(str(s>>a&1) for a in omitted) for s in models})
    assert not allowed and '000' not in words and '111' not in words
    assert literal(eight)[0]
    return dict(exact_small_cases=len(families),grades=counts,fixtures=agreed,
                omitted_eighth_row=omitted,actual_omitted_row_words=words)


if __name__=='__main__':
    start=perf_counter()
    ans=small_cases()
    with patch.object(faithful_replay,'exact_gate',exact_gate):
        ans['earlier_physical_controls']=[one('rough-01-47','paid_top'),one('rough-00-80','no_paid_top_in_bound')]
    ans['seconds']=round(perf_counter()-start,6)
    (HERE/'controls.json').write_text(json.dumps(ans,indent=2)+'\n')
    print(ans['exact_small_cases'],ans['grades'],[(r['roster'],r['verdict']) for r in ans['earlier_physical_controls']],ans['seconds'])
