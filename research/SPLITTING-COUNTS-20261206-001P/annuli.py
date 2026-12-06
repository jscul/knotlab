"""Verify every observed split by its named routes and separating set, then refit both envelopes."""
from collections import Counter, defaultdict, deque
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
import argparse,gzip,json,sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
CC=next((ROOT/'experiments/SPLITTING-COUNTS-20261206-001C').iterdir());CA=next((ROOT/'artifacts/SPLITTING-COUNTS-20261206-001C').iterdir());sys.path.insert(0,str(CC));import patterns;from radial import switch
SOURCE='SPLITTING-COUNTS-20261206-001C'

def archive_rows():
    return gzip.open(CA/'receipts.jsonl.gz','rt')


def hash_obj(value):return sha256(patterns.canonical_bytes(value)).hexdigest()

def physical(p,rows):
    adj=[set() for _ in p.names]
    for row in rows:
        for u,v in combinations(row,2):adj[u].add(v);adj[v].add(u)
    return adj

def bfs(adj,root,cut=()):
    depth=[-1]*len(adj); forbidden=set(cut); work=deque([root]);depth[root]=0
    while work:
        v=work.popleft()
        for w in adj[v]:
            if depth[w]==-1 and w not in forbidden: depth[w]=1+depth[v];work.append(w)
    return depth

def special(adj,inn,out,h):
    if any(adj[v]&out for v in inn):return None
    lookup={v:i for i,v in enumerate(h)};n=len(h); hi=n+1; s=2*n;t=s+1; rr=[];cc=[];values=[]
    def add(i,j,k):rr.append(i);cc.append(j);values.append(k)
    for v,i in lookup.items():
        add(i,i+n,1)
        if adj[v]&inn:add(s,i,hi)
        if adj[v]&out:add(i+n,t,hi)
        for w in adj[v]&h:add(i+n,lookup[w],hi)
    data=coo_matrix((np.array(values,dtype=np.int64),(rr,cc)),shape=(t+1,t+1)).tocsr()
    return int(maximum_flow(data,s,t,method='edmonds_karp').flow_value)

def cutcheck(adj,depth,raw,root):
    r=raw['r']; cut=raw['witness'];paths=raw['paths']; w=raw['width']; sizes=Counter(depth)
    assert raw['sphere_counts']==[sizes[d] for d in range(r+1,2*r)] and min(raw['sphere_counts'])==raw['min_sphere'] and w+raw['gap']==raw['min_sphere']
    assert len(set(cut))==len(cut)==len(paths)==w and all(r<depth[v]<2*r for v in cut)
    seen=set()
    for path in paths:
        internal=path[1:-1];assert len(internal)>0 and seen.isdisjoint(internal) and len(set(internal))==len(internal)
        assert all(r<depth[v]<2*r for v in internal) and 0<=depth[path[0]]<=r and depth[path[-1]]>=2*r
        assert all(v in adj[u] for u,v in zip(path,path[1:]));seen.update(internal)
    reachable=bfs(adj,root,cut);assert all(reachable[v]<0 for v,d in enumerate(depth) if d>=2*r)

def envelope(gap,values,allow_constant=False):
    measured=sorted(v for v in values if v is not None);n=len(measured);q=measured[(95*n+99)//100-1] if n else None
    typ='insufficient' if n<24 else 'degenerate' if len(set(measured))==1 else 'informative'
    return typ,q,(gap<=q if typ=='informative' or (allow_constant and typ=='degenerate') else None)

def agreement(gap,labels):
    if gap==0:return 'exact_equality'
    useful=set(labels)-{None};return {frozenset():'unresolved',frozenset([True]):'within',frozenset([False]):'exception',frozenset([False,True]):'exchange_rule_dependent'}[frozenset(useful)]

def null_check(adj,p,pattern_result,root_record,depth,mode,rep):
    root=root_record['root']; sphere=mode=='root_spheres';seed_parts=[SOURCE,'exchange',mode,p.key]+([p.names[root]] if sphere else [])+[rep]
    seed=hash_obj(seed_parts);meta=(root_record['sphere_branch_receipts'] if sphere else pattern_result['unconditional_branch_receipts'])[rep]; assert meta['seed']==seed and meta['branch']==rep
    rows,ops=switch(p.knots,2*p.m,Random(int(seed,16)),depth=depth if sphere else None)
    assert Counter(map(frozenset,rows)).most_common(1)[0][1]==1 and hash_obj(sorted(tuple(sorted(row)) for row in rows))==meta['roster_sha256'] and all(meta[k]==v for k,v in ops.items())
    assert tuple(map(len,rows))==tuple(map(len,p.knots)) and Counter(v for row in rows for v in row)==Counter(v for row in p.knots for v in row)
    revised=physical(p,rows); fresh=bfs(revised,root); ecc=max(fresh)
    if sphere:assert fresh==depth
    records=root_record['annuli'];selected=[records[0],records[-1]] if len(records)>1 else records;counts=Counter()
    for a in selected:
        r=a['r']; info=a[mode][rep];assert info['branch']==rep
        if ecc>=max(10,2*r):
            shr=Counter(fresh);h={i for i,d in enumerate(fresh) if r<d<2*r};sz=min(shr[d] for d in range(r+1,2*r));inn={i for i,d in enumerate(fresh) if 0<=d<=r};out={i for i,d in enumerate(fresh) if d>=2*r}
            value=special(revised,inn,out,h); assert (value,sz,sz-value)==(info['width'],info['min_sphere'],info['gap']);counts['radial']+=1
        else:
            assert not sphere;inn={i for i,d in enumerate(depth) if 0<=d<=r};out={i for i,d in enumerate(depth) if d>=2*r};val=special(revised,inn,out,set(range(p.n))-inn-out);assert info['fixed_terms']['width']==val;counts['protected_terminal']+=1
    return counts

def study(p,r):
    adj=physical(p,p.knots); seeds={}
    for i,label in enumerate(p.names):seeds[i]=hash_obj([SOURCE,'root',p.key,label])
    ranked=sorted(range(len(p.names)),key=lambda i:(seeds[i],patterns.canonical_bytes(p.names[i])))[:8]
    roots=list(dict.fromkeys([*ranked,*p.landmarks])); assert roots==[z['root'] for z in r['roots']] and r['physical_roster_sha256']==p.incidence_sha256
    counts=Counter(); sensitivities=Counter(); classes=Counter(); branches=Counter(); measures=Counter();selected=None;exceptions=[]
    for item in r['roots']:
        root=item['root']; depth=bfs(adj,root);ecc=max(depth);sizes=Counter(depth); assert item['eccentricity']==ecc and item['radii_counts']==[sizes[d] for d in range(ecc+1)]; assert [v['r'] for v in item['annuli']]==(list(range(2,1+min(11,ecc//2))) if ecc>=10 else [])
        if item['annuli'] and selected is None:selected=(item,depth)
        for a in item['annuli']:
            gap=a['gap'];cutcheck(adj,depth,a,root); stat=[];alternate=[]
            for mode,meta in [('unconditional','unconditional_envelope'),('root_spheres','sphere_envelope')]:
                entries=a[mode]; assert [e['branch'] for e in entries]==list(range(32));vals=[e.get('gap') for e in entries]
                for entry,v in zip(entries,vals):
                    if mode=='unconditional':assert (v is not None)==(entry['eccentricity']>=max(10,2*a['r']))
                    if mode=='root_spheres':assert entry['min_sphere']==a['min_sphere']
                    if v is not None:assert entry['min_sphere']-entry['width']==v>=0
                z,q,inc=envelope(gap,vals); official=a[meta]; assert (z,q,inc,sum(n is not None for n in vals))==(official['status'],official['upper_q95'],official['includes'],official['observed'])
                branches[mode+'_comparable']+=official['observed'];classes[mode+'_'+z]+=1;stat.append(inc);alternate.append(envelope(gap,vals,True)[2]);
            label=agreement(gap,stat);other=agreement(gap,alternate);assert label==a['assessment'];counts[label]+=1;sensitivities[other]+=1
            if label!=other: classes['changed_by_allowing_constant']+=1
            if label in ('exception','exchange_rule_dependent','unresolved') and len(exceptions)<4:exceptions.append([root,a['r'],a['min_sphere'],a['width'],gap,*stat,other])
    assert dict(counts)==r['comparison_counts'];
    if selected:
        row,dep=selected
        for mode,rep in [('unconditional',0),('root_spheres',0),('root_spheres',31)]:measures.update(null_check(adj,p,r,row,dep,mode,rep))
    return {'kind':p.metadata['kind'],'cohort':p.metadata['cohort'],'roots':len(roots),'eligible_roots':sum(x['enrolled'] for x in r['roots']),'ten_annuli_roots':sum(x['ten_usable_annuli'] for x in r['roots']),'units':sum(counts.values()),'registered':counts,'allowing_constant':sensitivities,'envelopes':classes,'null_branch_units':branches,'independent_null_cut_checks':measures,'examples':exceptions}

def main(pilot):
    data=CA/'receipts.jsonl.gz'; entries={}
    physical_bank=CA/'physical_sources.json.gz'; physical_archive={s['key']:s for s in json.loads(gzip.decompress(physical_bank.read_bytes()))}
    for line in archive_rows():
        row=json.loads(line);assert row['status']=='ok';entries[row['case']]=row['result']
    if not pilot:assert len(entries)==63
    output={};mark=perf_counter()
    for p in patterns.load_patterns(keys=pilot):
        frozen=physical_archive[p.key]
        assert hash_obj([frozen['names'],frozen['knots']])==frozen['incidence_sha256']==p.incidence_sha256 and tuple(frozen['degree'])==p.degree
        output[p.key]=study(p,entries[p.key]);
    if pilot:print([(k,r['units']) for k,r in output.items()],round(perf_counter()-mark,3));return
    result={'source_sha256':sha256(gzip.decompress(data.read_bytes())).hexdigest(),'compressed_receipts_sha256':sha256(data.read_bytes()).hexdigest(),'physical_bank_sha256':sha256(physical_bank.read_bytes()).hexdigest(),'manifest_sha256':sha256(patterns.BANK.read_bytes()).hexdigest(),'all_named_observed_separators_and_disjoint_paths_checked':True,'views':output,'seconds':perf_counter()-mark}
    (HERE/'annuli.json').write_text(json.dumps(result,indent=2)+'\n');print(len(output),sum(x['units'] for x in output.values()),round(result['seconds'],2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',nargs='+');args=parser.parse_args();main(args.pilot)
