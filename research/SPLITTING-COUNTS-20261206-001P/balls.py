"""Independent all-centre distances by Floyd–Warshall on the literal co-knot pairs."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter
import argparse, gzip, json
import numpy as np
from scipy.sparse.csgraph import floyd_warshall

HERE=Path(__file__).resolve().parent
A=next((HERE.parents[1]/'artifacts/SPLITTING-COUNTS-20261206-001A').iterdir())

def digest(value):return sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()

def load(filename):
    b=(A/filename).read_bytes();return json.loads(gzip.decompress(b) if filename.endswith('.gz') else b)

def main(pilot=None):
    raw=load('archive.json.gz'); present=load('balls.json.gz'); summary=load('summary.json');start=perf_counter()
    ordered=raw['ordered_rosters'];aliases=raw['aliases'];states=present['rosters'];profiles=present['profiles'];checked=set();distinct_centres=physical_centres=0
    by_group=defaultdict(Counter);tested_states=set()
    for u,old in ordered.items(): assert digest(old)==u
    seen_group=set(); included=0
    for alias,ref in aliases.items():
        key=ref['state_sha256']; state=states[key]; ordered_rows=ordered[ref['physical_ordered_knots_sha256']]; names=sorted({x for row in ordered_rows for x in row}); omitted=state['omitted_from_routes']; available=sorted(set(names)-set(omitted)); rows=sorted(ordered_rows)
        assert digest((rows,names,omitted))==key and len(names)==state['original_names'] and len(rows)==state['knots']
        pairs=sorted(set(pair for row in rows for pair in combinations(sorted(v for v in row if v not in omitted),2)))
        pid=digest((available,pairs)); assert pid==state['profile_sha256'] and len(pairs)==state['held_pairs']
        profile=profiles[pid]; included+=1
        if pid not in checked:
            checked.add(pid);mapping={x:i for i,x in enumerate(available)};array=np.zeros((len(available),len(available)),np.int8)
            for a,b in pairs:array[mapping[a],mapping[b]]=array[mapping[b],mapping[a]]=1
            ds=floyd_warshall(array,directed=False,unweighted=True); finite=np.isfinite(ds); span=int(ds[finite].max());counts=np.stack([(ds<=d).sum(axis=1) for d in range(span+1)],axis=1)
            diam=np.where(finite,ds,0).max(axis=1).astype(int).tolist()
            assert profile['largest_finite_steps_apart']==span and profile['connected_whole']==finite.all() and profile['whole_diameter']==(span if finite.all() else None)
            assert [r['physical_name'] for r in profile['centres']]==available and [r['balls_by_radius'] for r in profile['centres']]==counts.tolist()
            assert [r['component_first_fill'] for r in profile['centres']]==diam and [r['whole_first_fill'] for r in profile['centres']]==[v if finite.all() else None for v in diam]
            for i,c in enumerate(profile['components']):
                inds=[mapping[x] for x in c['names']]; assert all(tuple(np.flatnonzero(finite[j]))==tuple(inds) for j in inds)
                assert c['diameter_in_steps']==max(diam[j] for j in inds) and len(inds)==c['size'] and all(profile['centres'][j]['component']==i for j in inds)
            for r,stats in enumerate(profile['radii']): assert stats=={'minimum':int(counts[:,r].min()),'median':float(np.median(counts[:,r])),'maximum':int(counts[:,r].max())}
            distinct_centres+=len(available)
        if key not in tested_states:physical_centres+=len(available);tested_states.add(key)
        if (ref['group'],key) not in seen_group:
            seen_group.add((ref['group'],key));by_group[ref['group']][profile['whole_diameter']]+=1
        if pilot and len(checked)==pilot:break
    if pilot: print(len(checked),round(perf_counter()-start,3));return
    assert set(profiles)==checked and set(states)==tested_states
    for group,hist in by_group.items():
        g=summary['group_summaries'][group];assert g['disconnected_states']==hist[None] and g['connected_whole_diameter_histogram']==[[k,hist[k]] for k in sorted(j for j in hist if j is not None)]
    assert summary['replay']['unique_profile_centres_replayed']==distinct_centres and summary['replay']['physical_roster_centres_in_csv']==physical_centres
    weave_key=aliases['closed-one-pair-weave/9-by-9']['physical_ordered_knots_sha256']; weave=ordered[weave_key]; adj={tuple(sorted(pair)) for row in weave for pair in combinations(row,2)}
    mod={tuple(sorted((a,9*((a//9+dy)%9)+(a%9+dx)%9))) for a in range(81) for dx,dy in [(1,0),(0,1),(-1,1)]}
    assert adj==mod and len(adj)==243
    output={'physical_states':len(states),'ordered_aliases':included,'co_knot_graphs':len(checked),'profile_centres':distinct_centres,'physical_centres':physical_centres,'sha256':{p.name:sha256(p.read_bytes()).hexdigest() for p in A.glob('*') if p.is_file()},'group_whole_diameters':{g:{str(k):n for k,n in sorted(v.items(),key=lambda r:str(r[0]))} for g,v in by_group.items()},'modular_weave':summary['closed_weave'],'seconds_from_loaded_records':perf_counter()-start}
    (HERE/'balls.json').write_text(json.dumps(output,indent=2)+'\n')
    print({k:v for k,v in output.items() if k not in ('sha256','group_whole_diameters','modular_weave')})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',type=int);main(parser.parse_args().pilot)
