"""Ordinary co-knotted steps between the two earlier hidden-name sets."""
from collections import Counter,defaultdict,deque
from functools import lru_cache
from itertools import combinations
from matched_panels import HERE,read,save,enrolled


def hidden(bank):
    result={}
    for row in (*bank['old_roles'],*bank['new_roles']):
        p=row['proof'];key=tuple(p['physical_variant_indices'])
        result[key]=tuple(sorted({feed['hidden'] for parent in p['parents'] for leaf in parent['first_joins'] for feed in leaf['feeds']}))
    return result


def read_steps(base,roles,rows):
    graph=[set() for _ in range(80)]
    for t in base:
        for u,v in combinations(t,2):graph[u].add(v);graph[v].add(u)
    @lru_cache(maxsize=None)
    def shortest(start,avoid):
        ds=[81]*80
        if start==avoid:return ds
        ds[start]=0;q=deque([start])
        while q:
            u=q.popleft()
            for v in graph[u]:
                if v!=avoid and ds[v]==81:ds[v]=ds[u]+1;q.append(v)
        return ds
    cnt=defaultdict(Counter);signed=defaultdict(Counter)
    def minimum(a,b,avoid=None):
        d=min((shortest(x,avoid)[y] for x in a for y in b),default=81)
        return 'unreachable' if d==81 else str(d)
    for raw in rows:
        a,b,name,cause=raw;left,right=roles[tuple(a)],roles[tuple(b)]
        d=minimum(left,right);avoid=minimum(left,right,name)
        cnt['all'][d]+=1;cnt['avoiding_common_original'][avoid]+=1;signed[d][cause]+=1
    return {'ordinary_steps':dict(cnt['all']),'without_shared_name':dict(cnt['avoiding_common_original']),
            'older_word_by_steps':{k:dict(v) for k,v in signed.items()}}


if __name__=='__main__':
    e,s=enrolled();panels=s['original_projections'];h=hidden(e)
    result={'dense':read_steps(e['base'],h,((r[2],r[3],r[4],panels[r[5]]['cause']) for r in s['eligible_pairs'])),'rough':[]}
    for i in range(4):
        bank=read(HERE/'native'/f'bank_{i:02d}.json.gz');out=read(HERE/'native'/f'pairs_{i:02d}.json.gz');panels=out['projection_results']
        result['rough'].append({'tape':i,**read_steps(bank['base'],hidden(bank),((r[2],r[3],r[4],panels[r[5]].get('cause',panels[r[5]]['status'])) for r in out['eligible_rows']))})
    save(HERE/'hidden_steps.json',result)
