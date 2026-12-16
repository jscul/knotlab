"""Wider fresh issues: q = 8 (languages to length 3 and the one-payment step on three names)
and q = 8, 10 (prescribed sequences on every table and question on three and four names)."""
import json, sys
import rlaw, check_lang, check_onestep, check_impl
out = dict(languages=[], one_step=[], prescribed=[])
r = check_lang.run(3, 8, 3); r.pop('examples_no_witness_within_depth'); out['languages'].append(r)
out['one_step'].append(check_onestep.run(3, 8, 'all'))
for N in (3, 4):
    t = rlaw.k2_tables(N)
    for q in (8, 10):
        r = check_impl.run(N, q, t, label='all'); r.pop('disagreements'); out['prescribed'].append(r)
print(json.dumps(out, indent=1))
