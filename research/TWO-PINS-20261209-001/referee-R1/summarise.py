"""Referee R1: summarise ref_native_*.json (run from the repository root)."""
import json, sys
from collections import Counter
for h in sys.argv[1:]:
    d=json.load(open(f'research/TWO-PINS-20261209-001/referee-R1/ref_native_{h}.json'))
    print('==',h,'kinds',d['kinds'],'class ok',d['kinds_class_ok'],'seeded list equal',d['seeded_list_equal'],d['seeded_count'])
    print(' rows', Counter((r['form'], r.get('allowed'), r.get('parts_free'), r.get('overlapping')) for r in d['in_a_row']))
    def form(r, x):
        pins = {r['P1'][0], r['P1'][1], r['P2'][0], r['P2'][1]}
        return f"{x['size']}n/{x['size']-len(pins)}free/exact{x.get('exact_form')}"
    for part in ('seeded','control'):
        rs=d[part]
        if not rs: continue
        nr=sum(r['new_rank']==r['labels']['new_rank_study'] for r in rs)
        lab=sum(r['labels']['n']==r['labels']['forced']==r['labels']['value_ok']==r['labels']['independent'] and r['labels']['n']+r['labels']['unlabelled_study']==r['new_rank'] for r in rs)
        unl=sum(r['labelable_rank']==r['labels']['n'] for r in rs)
        b=sum(r['b394_pair']==bool(r['study_b394']) for r in rs)
        bc=sum(r['b394_carrier_any']==bool(r['study_b394_carrier']) for r in rs)
        nb=sum(r['b394_pair'] for r in rs); nbs=sum(bool(r['study_b394']) for r in rs)
        forms=Counter(form(r,x) for r in rs for x in r['implied'])
        rr=sum(r['reread_ok'] for r in rs), sum(r['reread_n'] for r in rs)
        print(' ',part,len(rs),'| new_rank equal',nr,'| labels forced+values+independent+count',lab,'| no labelable dim left',unl,
              '| b394 equal',b,f'(mine {nb}, study {nbs})','carrier equal',bc,'| reread',rr,'|',dict(forms))
    if 'overlap' in d:
        forms=Counter(form(r,x) for r in d['overlap'] for x in r['implied'])
        print('  overlap pin pairs', len(d['overlap']), 'kinds', d.get('overlap_kinds'), dict(forms))
        for r in d['overlap']:
            for x in r['implied']:
                if x['size']>=6: print('   ', r['P1'], r['P2'], x['set'], x['allowed'], x.get('exact_form'), x['parities'][:2])
    for part in ('seeded','control'):
        for r in d[part]:
            for x in r['implied']:
                if x['size']>=6: print('   ',part, r['P1'], r['P2'], x['set'], x['allowed'], x.get('exact_form'), x['parities'][:2])
