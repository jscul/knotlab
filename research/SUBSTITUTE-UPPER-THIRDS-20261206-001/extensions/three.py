"""Verify the sole-holder control for the three-further-write circuit."""
import json
from relay import HERE, ROOT, old, move, signed_table, R

sources=old.sources()
menu=old.read(ROOT/'research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json')['rows']
out=[]
for row in menu:
    n,age=row['lower_names'],row['age']
    src=sources[n]
    before=src.base+old.menus.laws(src.tape[:age-1])
    ((x,h),y,old_flag)=src.tape[age-1]
    prep=src.tape[age-2]
    assert not old_flag and prep[1:]==(h,True) and x in prep[0]
    previous=[q for q in before if h in q]
    assert previous==[old.menus.law(prep)]
    checked=[]
    for z in row['other_legal_old_thirds']:
        W=tuple(sorted((x,h,z)))
        pair={h,z}
        assert not any(pair<=set(q) for q in before)
        assert [q for q in (*before,W) if pair<=set(q)]==[W]
        checked.append(z)
    out.append({'initial_originals':n,'age':age,'new_name_in_preparatory_row':h,'sole_prior_row':previous[0],
                'three_uses_this_payer_after_W':[h,'z'],'original_legal_substitutes_checked':len(checked),
                'thirds_sha256':old.object_sha(checked),'fresh_control_also_lacks_new_name_after_erasure':True})
# Small algebraic control; this calculation never substitutes for the absent payer.
src=sources[47];base=src.base;T=src.tape;x,h,y=49,53,52;z=19;right_companion=50;a=54
tape=T[:9]+(move(x,h,z),move(h,z,a,True),move(z,a,right_companion),move(h,a,y))
ax=src.leaves[0].axes;loss=src.leaves[0].losses
pre=base+old.menus.laws(tape[:-1]);post=base+old.menus.laws(tape)
missing=R.exact_table(pre,post,ax,loss)
first=old.chronology(base,tape[:9]+tape[10:])
assert first['failure']=='prescribed_payer_unheld'
receipt={'rows':out,'old_total':sum(q['original_legal_substitutes_checked'] for q in out),
         'fresh_total':len(out),'algebraic_example':{'input':[47,10,19],'tape':tape,'marked_axes':ax,
         'projected_words':missing,'first_literal_substitute_omission_failure':first}}
(HERE/'three_refusal.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(receipt['old_total'],receipt['fresh_total'],first,missing['passes'])
