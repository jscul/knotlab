"""Count funded cross-part old spellings at the enrolled preclosing rosters."""
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter
import hashlib

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import same_payer_replay as archive


def components(stage, n):
    nexts=defaultdict(set)
    for row in stage:
        grown=[v for v in row if v>=n]
        for v in grown: nexts[v].update(grown)
    parts=[]
    while nexts:
        group=set()
        todo={next(iter(nexts))}
        while todo:
            v=todo.pop()
            if v in group:continue
            group.add(v);todo.update(nexts.pop(v,set())-group)
        parts.append(tuple(sorted(group)))
    return sorted(parts)


def check(source,row):
    n=source.n;age=row['age'];prefix=source.tape[:age-1]
    stage=source.base+archive.menus.laws(prefix)
    V=1+max(map(max,stage))
    held=sorted(archive.faithful.held_pairs(stage))
    G=sum(archive.faithful.fresh_refusal(stage,p) is None for p in held)
    comp=components(stage,n)
    I=sorted({v for a in prefix for v in (*a[0],a[1]) if v<n})
    rec={'n':n,'age':age,'current_names':V,'held':len(held),'fresh_payers':G,'originals_incident_with_upper':I,
         'grown_components':comp,'same_payer_L':row['L'],'depth':2 if n==47 else 3}
    final=age==len(source.tape)
    if not final:return rec
    payer,y,_=source.tape[-1]
    A,= [set(c) for c in comp if payer[0] in c]
    B,= [set(c) for c in comp if y in c]
    assert A!=B and payer[1] in A and len(comp)==2
    allnames=sorted(set(I)|A|B)
    eligible=[]
    for triple in combinations(allnames,3):
        t=set(triple)
        if not (t&A and t&B) or triple in stage:continue
        for p in combinations(triple,2):
            if p in held:
                z,=t-set(p);eligible.append((p,z))
    last_y=[(p,z) for p,z in eligible if y in (*p,z)]
    marked=[(p,z) for p,z in last_y if p==payer]
    assert len(marked)==1 and marked[0]==(payer,y)
    # Independently exhaust every funded spelling involving both grown components.
    brute=set()
    for p in held:
        for z in range(V):
            if z in p:continue
            t=tuple(sorted((*p,z)))
            if t in stage or not (set(t)&A and set(t)&B):continue
            brute.add((p,z))
    assert brute==set(eligible)
    rec.update(cross_funded=eligible,holds_latest_right_output=last_y,nominated_still_possible=marked,
        cross_raw_upper=f'{9*len(eligible)}/{10*V*len(held)}',last_right_raw_upper=f'{9*len(last_y)}/{10*V*len(held)}')
    return rec


if __name__=='__main__':
    t=perf_counter();src=archive.sources()
    p=ROOT/'research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json'
    data=[check(src[r['lower_names']],r) for r in json.loads(p.read_text())['rows']]
    f=HERE/'counts.json';f.write_text(json.dumps({'source_menu_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':data,'seconds':perf_counter()-t},indent=2)+'\n')
    for r in data:print(r['n'],r['age'],r['fresh_payers'],len(r.get('cross_funded',())),len(r.get('holds_latest_right_output',())))
