"""Independently replay the 28-round cubic root-2471 comparison and literal balance cuts."""
from collections import Counter,defaultdict
from bisect import bisect_right
from pathlib import Path
from random import Random
from time import perf_counter
import argparse,json
from annuli import CA,HERE,ROOT,physical,bfs,special,hash_obj,patterns,cutcheck,archive_rows


def shuffle(p,rng,depth):
    rows=list(p.knots);used=set(map(frozenset,rows));accepted=0;groups=[];thresholds=[]
    if depth is not None:
        slots=defaultdict(list);previous=[0]*p.n; at_slot=[]
        for i,row in enumerate(rows):
            weight=[]
            for j,v in enumerate(row):
                d=depth[v]; slots[d].append((i,j));w=sum(depth[x]==d-1 for x in row) if d>0 else 0;previous[v]+=w;weight.append(w)
            at_slot.append(weight)
        assert all(count>0 for v,count in enumerate(previous) if depth[v]>0)
        weight=0
        for _,options in sorted(slots.items()):
            if len(options)<2:continue
            groups.append(options);weight+=len(options)*(len(options)-1)//2;thresholds.append(weight)
    def distinct(n):x=rng.randrange(n);y=rng.randrange(n-1);return x,y+(y>=x)
    for _ in range(2*len(rows)):
        if depth is None:
            a,b=distinct(len(rows));i,j=rng.randrange(len(rows[a])),rng.randrange(len(rows[b]))
        else:
            options=groups[bisect_right(thresholds,rng.randrange(weight))];l,r=distinct(len(options));(a,i),(b,j)=options[l],options[r]
            if a==b:continue
        one,two=rows[a],rows[b];x,y=one[i],two[j]
        if x==y or y in one or x in two:continue
        replaced=(one[:i]+(y,)+one[i+1:],two[:j]+(x,)+two[j+1:]);new=tuple(map(frozenset,replaced));old=(frozenset(one),frozenset(two))
        if new[0]==new[1] or set(new)==set(old) or any(k in used and k not in old for k in new):continue
        if depth is not None and depth[x]>0:
            delta=at_slot[b][j]-at_slot[a][i];assert depth[x]==depth[y]
            if previous[x]+delta<=0 or previous[y]-delta<=0:continue
            previous[x]+=delta;previous[y]-=delta
        used.difference_update(old);used.update(new);rows[a],rows[b]=replaced;accepted+=1
    assert list(map(len,rows))==list(map(len,p.knots)) and Counter(v for k in rows for v in k)==Counter(v for k in p.knots for v in k) and len(used)==len(p.knots)
    return rows,accepted


def main(pilot):
    name='cubic_28';p,=patterns.load_patterns(keys={name});
    for l in archive_rows():
        rr=json.loads(l)
        if rr['case']==name:original=rr['result'];break
    item,=[r for r in original['roots'] if r['physical_root_name']==2471];a,=[c for c in item['annuli'] if c['r']==8];root=item['root']; base=physical(p,p.knots);d=bfs(base,root);cutcheck(base,d,a,root)
    inner={v for v,t in enumerate(d) if 0<=t<=8};outer={v for v,t in enumerate(d) if t>=16};hidden={v for v,t in enumerate(d) if 8<t<16};assert (a['width'],a['min_sphere'],a['gap'])==(464,754,290);assert special(base,inner,outer,hidden)==464
    readings={};start=perf_counter()
    for mode in ('unconditional','root_spheres'):
        out=[];sphere=mode=='root_spheres'; records=item['sphere_branch_receipts'] if sphere else original['unconditional_branch_receipts']
        for rep in range(pilot or 32):
            seed=hash_obj(['SPLITTING-COUNTS-20261206-001C','exchange',mode,name]+([p.names[root]] if sphere else [])+[rep]);assert seed==records[rep]['seed']; rows,accepted=shuffle(p,Random(int(seed,16)),d if sphere else None)
            assert accepted==records[rep]['accepted'] and hash_obj(sorted(tuple(sorted(row)) for row in rows))==records[rep]['roster_sha256']
            adj=physical(p,rows);fresh=bfs(adj,root); ecc=max(fresh);entry=a[mode][rep]
            if sphere:
                assert fresh==d; width=special(adj,inner,outer,hidden); assert (width,754-width)==(entry['width'],entry['gap']);out.append({'rep':rep,'accepted':accepted,'roster_sha256':records[rep]['roster_sha256'],'width':width,'gap':754-width})
            else:
                assert ecc==entry['eccentricity'] and ecc<16
                # On these draws there is a co-knot connecting two protected terminals.
                w=special(adj,inner,outer,set(range(p.n))-inner-outer); assert w==entry['fixed_terms']['width'];out.append({'rep':rep,'accepted':accepted,'roster_sha256':records[rep]['roster_sha256'],'eccentricity':ecc,'fixed_terminal_width':w})
        readings[mode]=out
    if pilot:print('per two-mode preliminary',pilot,round(perf_counter()-start,3));return
    gaps=sorted(r['gap'] for r in readings['root_spheres']);assert (gaps[0],gaps[30],gaps[-1])==(151,167,169)
    holds=json.loads((ROOT/'research/SPLITTING-COUNTS-20261206-001D/cubic_certificate/witnesses.json').read_bytes());upper=[]
    for record in holds:
        cp,=patterns.load_patterns(keys={f"cubic_{record['rounds']}"});assert cp.incidence_sha256==record['incidence_sha256']; lookup={x:i for i,x in enumerate(cp.names)}; graph=physical(cp,cp.knots); cut={lookup[x] for x in record['deleted_physical_names']}; unseen=set(range(cp.n))-cut; sizes=[]
        while unseen:
            root=min(unseen); ds=bfs(graph,root,cut);group={i for i,t in enumerate(ds) if t>=0};sizes.append(len(group));assert unseen>=group;unseen-=group
        assert len(cut)==record['upper'] and sorted(sizes,reverse=True)==record['remaining_component_sizes'] and max(sizes)<=2*cp.n//3
        upper.append({'depth':record['rounds'],'width_upper':len(cut),'sizes':sizes})
    result={'case':name,'incidence_sha256':p.incidence_sha256,'physical_root':2471,'radius':8,'width':464,'smallest_sphere':754,'gap':290,'audited_original_paths':len(a['paths']),'root_sphere_min_q95_max':[gaps[0],gaps[30],gaps[-1]],'independent_exchanges':readings,'physically_rechecked_balance_supplement':upper,'seconds':perf_counter()-start}
    (HERE/'cubic_null.json').write_text(json.dumps(result,indent=2)+'\n');print(len(a['paths']),result['root_sphere_min_q95_max'],round(result['seconds'],3))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',type=int);main(parser.parse_args().pilot)
