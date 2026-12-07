"""Summarize the registered measurements from verified per-roster memberships."""
from collections import Counter, defaultdict
from statistics import fmean, median
from pathlib import Path
import gzip
import json

from bracket_run import B, CASES, CONTROL_WEIGHTS, HERE, SIZES, TAPES, WEIGHTS, digest, marks


def scale(vals):
    return [min(vals),fmean(vals),max(vals)] if vals else []


def volume(row,key,r):
    return row[key][r]


def certified(row,r):
    depth=row.get('step_to_selvage',row.get('distance_to_selvage'))
    if r<=1:
        return True
    if r==2:
        return depth>0
    return depth>(3*(r-1))//2+(3*(r-2))//2


def members(row,root,r):
    return {root}|{int(v) for v,w in row['witnesses'].items() if w['b']<=r}


def hierarchy(root,group,n):
    if group=='seed':
        return [0,1,2]
    if group=='early':
        return list(marks(root)[3:])
    return list(range(n))


def fmt(x):
    return f'{x:.1f}'


def main():
    idx=json.loads((B/'index.json').read_bytes()); cells={}
    evidence=defaultdict(dict); small=[]; sats=[]
    stats=Counter()
    distinct={n:set() for n in SIZES}
    # Each ordered root can occur in several ages of one tape. Save the first certified member roster.
    permanence={}; rechecked=Counter(); cert_start=Counter()
    for info in idx['cases']:
        if info.get('unread'):continue
        path=B/'cases'/info['file']
        raw=path.read_bytes();assert digest(raw)==info['sha256']
        doc=json.loads(gzip.decompress(raw))
        n,w,t=doc['names'],doc['weight_thousandths'],doc['tape']
        distinct[n].add(doc['prefix_sha256'])
        mc=doc['marked_reader_radius'];assert (w,t,n) in CASES
        controls=doc['controls']
        stats['enrollments']+=1
        if 'independent_pair_distances_compared' in controls:
            stats[f'independent_{n}_rosters']+=1
            stats[f'independent_{n}_distinct_pairs']+=controls['independent_pair_distances_compared']
        if 'all_assignments_examined' in controls:
            stats['literal_12_full_assignments']+=controls['all_assignments_examined']
        if 'seven_name_sat' in controls:
            sats.append(dict(w=w,t=t,**controls['seven_name_sat']))
        if n<=20:
            bd=bytes.fromhex(doc['full_pair_upper_hex'])
            small.append(dict(w=w,t=t,n=n,pairs=len(bd),unbonded=bd.count(255),
                largest_bond_distance=max(k for k in bd if k<255),
                largest_minimal_support=max(map(int,doc['all_support_counts']))))
        for root,row in doc['profiles'].items():
            root=int(root)
            assert len(row['steps'])==n
            for r in range(2,mc+1):
                m=members(row,root,r)
                step={i for i,d in enumerate(row['steps']) if d<=r}
                assert (len(m),len(step),len(m-step),len(step-m))==tuple(row[key][r] for key in ('bond','step','bond_outside_step','step_outside_bond'))
                key=(w,t,root,r)
                if key in permanence:
                    assert m==permanence[key]
                    rechecked[n,r]+=1
                if certified(row,r) and key not in permanence:
                    permanence[key]=m
                    cert_start[n,r]+=1
        groups=('all','seed') if n<64 else (('all','seed','early') if n==64 else ('seed','early'))
        for g in groups:
            roots=hierarchy(t,g,n)
            profiles=[doc['profiles'][str(x)] for x in roots]
            if n<=20:
                rows=[doc['full_profiles'][x] for x in roots]
                radii=range(n)
            else:
                rows=profiles
                radii=range(mc+1)
            result={}
            for r in radii:
                a={k:[v[k][r] for v in rows] for k in ('bond','step','bond_outside_step','step_outside_bond')}
                a['permanent']=[int(certified(v,r)) for v in rows]
                result[r]=a
            evidence[n,w,t][g]=result
        if n>=64:
            seedrow={}
            for r in range(mc+1):
                seeds=[doc['profiles'][str(v)] for v in range(3)]
                logical=set().union(*(members(row,v,r) for v,row in enumerate(seeds)))
                ordinary={y for y in range(n) if min(row['steps'][y] for row in seeds)<=r}
                seedrow[r]={'bond':[len(logical)],'step':[len(ordinary)],
                         'bond_outside_step':[len(logical-ordinary)],'step_outside_bond':[len(ordinary-logical)],
                         'permanent':[int(all(certified(row,r) for row in seeds))]}
            evidence[n,w,t]['seed_set']=seedrow
        stats['root_observations']+=len(doc['profiles'])
        if n>=64:
            for r in (5,6):
                if mc<r:continue
                far=[(x,int(y),row['steps'][int(y)],z['b']) for x,row in doc['profiles'].items()
                     for y,z in row['witnesses'].items() if z['b']<=r<row['steps'][int(y)]]
                stats[f'bond_beyond_steps_{n}_r{r}_directed']+=len(far)
                stats[f'bond_beyond_steps_{n}_r{r}_rosters']+=bool(far)
    out={}
    for n in SIZES:
        for w in WEIGHTS:
            cohorts=(('discovery',[0,1,2,3]),('validation',[16,17,18,19]),('both',list(TAPES)))
            for label,cohort in cohorts:
                found=[(t,evidence[n,w,t]) for t in cohort if (n,w,t) in evidence]
                groups=sorted(set(g for _,fs in found for g in fs))
                for g in groups:
                    radii=sorted(set(r for _,f in found for r in f[g]))
                    key=f'{n}/{w}/{g}/{label}'
                    entries=[]
                    for r in radii:
                        observed=[(t,fs[g][r]) for t,fs in found if r in fs[g]]
                        combined={k:[x for _,f in observed for x in f[k]] for k in observed[0][1]}
                        measures={}
                        for k,obs in combined.items():
                            means=[fmean(row[k]) for _,row in observed]
                            measures[k]={'mean':fmean(means),'tape_mean_range':[min(means),max(means)],
                                         'individual_range':[min(obs),max(obs)],'sum':sum(obs),
                                         'positive_roots':sum(z>0 for z in obs)}
                        entries.append(dict(radius=r,tapes=[t for t,_ in observed],roots=len(combined['bond']),**measures))
                    out[key]=entries
    paired={}
    for n in (64,256,1024):
        for g in ('seed','early','seed_set'):
            for r in (3,4,5,6):
                for start,end in ((3740,3750),(3750,3760),(3740,3760)):
                    for lab,ts in (('discovery',range(4)),('validation',range(16,20))):
                        ds={};count=0
                        for t in ts:
                            a=evidence.get((n,start,t),{}).get(g,{}).get(r)
                            b=evidence.get((n,end,t),{}).get(g,{}).get(r)
                            if a and b:
                                ds[t]=[fmean(b['bond'])-fmean(a['bond']),fmean(b['step'])-fmean(a['step'])]
                                count+=1
                        if count:
                            paired[f'{n}/{g}/{r}/{start}-{end}/{lab}']={k:scale([v[i] for v in ds.values()]) for i,k in enumerate(('bond','step'))}
    sums={'cells':out,'paired_end_minus_start':paired,'stats':dict(stats),'small_complete':small,'seven_name_projections':sats,
          'certified_first_at':{f'{n}/{r}':s for (n,r),s in sorted(cert_start.items())},
          'existing_certificates_rechecked':{f'{n}/{r}':s for (n,r),s in sorted(rechecked.items())},
          'unique_prefixes_by_size':{n:len(s) for n,s in distinct.items()},'completed_enrollments':len(idx['cases']),'capped_cases':sum(bool(c.get('capped')) for c in idx['cases']),
          'worker_kib':max((c.get('worker_kib',0) for c in idx['cases']),default=0),
          'child_kib':max((c.get('max_child_kib',0) for c in idx['cases']),default=0),
          'panel_wall_seconds':idx['seconds'],'not_run':idx['missing']}
    sfile=B/'summary.json.gz';sfile.write_bytes(gzip.compress(json.dumps(sums,separators=(',',':')).encode(),compresslevel=7,mtime=0))
    (HERE/'checks.json').write_text(json.dumps({k:v for k,v in sums.items() if k not in ('cells','small_complete','paired_end_minus_start')},indent=2)+'\n')
    write_tables(out)


def write_tables(out):
    view=['# Full finite logical and ordinary step readings','',
          'Each entry is the tape-weighted mean number of names, logical / ordinary. The companion compressed summary gives all root and per-tape ranges, both set differences, all low-order radii and both panels. A sample unit is one tape. Four tapes supply each panel mean. The seed-set row uses the union over the three original roots and matches the root convention of the larger ordinary-step study.','']
    for n,g,title in ((64,'all','All 64 names at first attainment of 64'),(256,'seed','Three original names at 256'),(256,'early','Five marked grown names at 256'),(1024,'seed','Three original names at 1,024'),(1024,'seed_set','Union of the three seed balls at 1,024'),(1024,'early','Five marked grown names at 1,024')):
        view.extend([f'## {title}','','| Closing weight | Radius 2 | Radius 3 | Radius 4 | Radius 5 | Radius 6 | Radius 6 discovery | Radius 6 validation |','| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |'])
        for w in WEIGHTS:
            def read(r,label):
                row=next((j for j in out.get(f'{n}/{w}/{g}/{label}',[]) if j['radius']==r),None)
                return f"{fmt(row['bond']['mean'])} / {fmt(row['step']['mean'])}" if row else 'unread'
            view.append(f'| {w/1000:.3f} | '+' | '.join([read(r,'both') for r in range(2,7)]+[read(6,'discovery'),read(6,'validation')])+' |')
        view.append('')
    (HERE/'weight_table.md').write_text('\n'.join(view)+'\n')


if __name__=='__main__':
    main()
