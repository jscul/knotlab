"""Recreate two observed grown exceptions; use full BFS for every proposed sphere-preserving move."""
from collections import Counter,defaultdict
from itertools import combinations
from random import Random
from bisect import bisect_right
from hashlib import sha256
import json
from annuli import CA,HERE,physical,bfs,special,hash_obj,patterns,cutcheck,archive_rows

def independent_exchange(p,rng,root,baseline=None):
    rows=list(p.knots);used=set(map(frozenset,rows));ends=[];weights=[];w=0
    if baseline is not None:
        slots=defaultdict(list)
        for i,row in enumerate(rows):
            for k,x in enumerate(row): slots[baseline[x]].append((i,k))
        for _,group in sorted(slots.items()):
            if len(group)<2:continue
            ends.append(group);w+=len(group)*(len(group)-1)//2;weights.append(w)
    changed=0
    def two(n):x=rng.randrange(n);y=rng.randrange(n-1);return x,y+(y>=x)
    for step in range(2*len(rows)):
        if baseline is None:
            a,b=two(len(rows));x,y=rng.randrange(len(rows[a])),rng.randrange(len(rows[b]))
        else:
            strip=ends[bisect_right(weights,rng.randrange(w))];u,v=two(len(strip));(a,x),(b,y)=strip[u],strip[v];
            if a==b:continue
        old_a,old_b=rows[a],rows[b];A,B=list(old_a),list(old_b);A[x],B[y]=B[y],A[x]; new=frozenset(A),frozenset(B);previous=(frozenset(old_a),frozenset(old_b))
        if len(new[0])!=len(A) or len(new[1])!=len(B) or len(set(new))!=2 or set(new)==set(previous) or set(new)&(used-set(previous)):continue
        rows[a],rows[b]=tuple(A),tuple(B)
        if baseline is not None and bfs(physical(p,rows),root)!=baseline:rows[a],rows[b]=old_a,old_b;continue
        changed+=1;used.difference_update(previous);used.update(new)
    return rows,changed

def main():
    name='ordinary_named_1_nae_accumulated'; p,=patterns.load_patterns(keys={name}); original=None
    for line in archive_rows():
        row=json.loads(line)
        if row['case']==name:original=row['result'];break
    assert p.incidence_sha256==original['physical_roster_sha256'];g=physical(p,p.knots);out=[]
    for root in (60,62):
        item,=[u for u in original['roots'] if u['root']==root];a,=[t for t in item['annuli'] if t['r']==5];r=a['r'];d=bfs(g,root);cutcheck(g,d,a,root); summary={}
        for mode in ('unconditional','root_spheres'):
            receipts=original['unconditional_branch_receipts'] if mode=='unconditional' else item['sphere_branch_receipts']; gaps=[];fixed=Counter()
            for rep in range(32):
                seed=hash_obj(['SPLITTING-COUNTS-20261206-001C','exchange',mode,name]+([p.names[root]] if mode=='root_spheres' else [])+[rep]);receipt=receipts[rep];assert seed==receipt['seed'];rows,changed=independent_exchange(p,Random(int(seed,16)),root,d if mode=='root_spheres' else None)
                assert changed==receipt['accepted'] and hash_obj(sorted(tuple(sorted(k)) for k in rows))==receipt['roster_sha256']
                assert list(map(len,rows))==list(map(len,p.knots)) and Counter(v for k in rows for v in k)==Counter(v for k in p.knots for v in k)
                adj=physical(p,rows); depths=bfs(adj,root);entry=a[mode][rep]
                if max(depths)>=max(10,2*r):
                    counts=Counter(depths); cap=min(counts[k] for k in range(r+1,2*r));inn={i for i,k in enumerate(depths) if 0<=k<=r};out_names={i for i,k in enumerate(depths) if k>=2*r};middle={i for i,k in enumerate(depths) if r<k<2*r};w=special(adj,inn,out_names,middle)
                    assert (w,cap,cap-w)==(entry['width'],entry['min_sphere'],entry['gap']);gaps.append(cap-w)
                else:
                    assert mode=='unconditional'; inn={i for i,k in enumerate(d) if 0<=k<=r};out_names={i for i,k in enumerate(d) if k>=2*r};w=special(adj,inn,out_names,set(range(p.n))-inn-out_names)
                    assert w==entry['fixed_terms']['width'];fixed['infinite' if w is None else str(w)]+=1;gaps.append(None)
            obs=[v for v in gaps if v is not None];q=sorted(obs)[(95*len(obs)+99)//100-1];summary[mode]={'gaps':gaps,'eligible':len(obs),'distinct':len(set(obs)),'upper_q95':q,'fixed_only_counts':dict(fixed)}
        assert (a['width'],a['min_sphere'],a['gap'],summary['root_spheres']['upper_q95'])==(1,4,3,2)
        out.append({'physical_root':p.names[root],'r':r,'measured_width':1,'sphere_minimum':4,'gap':3,'direct_checks':summary})
    data={'case':name,'incidence_sha256':p.incidence_sha256,'source':'Named ordinary grown terminal, NAE law','audited':out}
    (HERE/'decisive_null.json').write_text(json.dumps(data,indent=2)+'\n');print([(x['physical_root'],{k:v['eligible'] for k,v in x['direct_checks'].items()}) for x in out])

if __name__=='__main__': main()
