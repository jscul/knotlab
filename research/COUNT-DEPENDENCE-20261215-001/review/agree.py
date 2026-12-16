"""Match the two complete receipts by full decompressed relation, preserving observations."""
from collections import Counter
from pathlib import Path

import json
import sys
import zlib
from verify import output,study,decode_relation,reading,canonical_relation,project,F


def review(n,p,q):
    assert n==q['rank']==p['rank']
    one={decode_relation(x):x for x in p['classes']}
    assert len(one)==len(p['classes'])==q['unnamed_relations']==len(q['states'])
    assert p['readings']==q['indexed_readings'] and p['paths']==q['named_histories']
    order={}
    for y in q['states']:
        d=y['relation_code']
        k=tuple(d['group_sizes']),zlib.decompress(bytes.fromhex(d['missing_table_zlib_hex']))
        assert k==canonical_relation(*project(10,F,y['history']))[0]
        x=one.pop(k)
        obs=y['reading_code']
        code=tuple(obs['group_sizes']),tuple(map(tuple,obs['true_role_entries']))
        assert code==reading(x)
        assert y['named_histories']==x['paths']
        assert x['totals']==[y['eligible_reversals'],y['overlap_I'],y['disjoint_I']]
        assert sum(x['totals'][1:])==y['total_I']
        order[y['id']]=p['classes'].index(x)
    assert not one
    for m in q.get("outgoing",[]):
        assert m['parent'] in order
    return order


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    ps=list(map(json.loads,(output/'levels.jsonl').read_text().splitlines()))
    qs=list(map(json.loads,(study/'independent'/'receipts.jsonl').read_text().splitlines()))
    end=4 if sys.argv[1:]==['--pilot'] else 5
    if end==5:
        assert len(ps)==len(qs)==6
    order=[review(i,ps[i],qs[i]) for i in range(end+1)]
    fields=[k for k in qs[0] if k not in ('states','first_distinguisher','ties_in_total','tie_histories_reprojected','named_histories','unnamed_relations','indexed_readings','rank','population')]
    assert len(fields)==1
    for i in range(end):
        assert sorted(x["parent"] for x in qs[i][fields[0]]) == list(range(len(order[i])))
        for x in qs[i][fields[0]]:
            u=ps[i]['classes'][order[i][x['parent']]]
            expected=Counter()
            for _,ways,j in u['steps']:
                expected[j]+=ways
            found=Counter()
            for _,ways,j in x['choices']:
                if j is not None:
                    found[order[i+1][j]]+=ways
            assert expected==found and sum(found.values())==u['offered']
    assert all(len(o)==len(ps[n]['classes']) for n,o in enumerate(order))
    print(json.dumps(dict(through=end,checked=sum(map(len,order)),independent_to_primary=order,
                          transfers_checked=sum(len(x['classes']) for x in ps[:end])),indent=2))
