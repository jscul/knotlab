"""Audit additional whole-component balance certificates on actual written supports."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from time import perf_counter
import json
import networkx as nx
from balance import HERE,ROOT,D,patterns,graph,intact_components,exhaustive


def all_four(g,binary):
    edges=list(g.edges);n=len(g);assert set(g)==set(range(n));input=f'{n} {len(edges)}\n'+''.join(f'{u} {v}\n' for u,v in edges)
    value=int(run([binary],input=input,text=True,check=True,capture_output=True).stdout);assert value==comb(n,4);return value


def supplied(p,g,receipt):
    rows=receipt['sections']; loc={name:i for i,name in enumerate(p.names)};base=receipt['section_0_physical_ids'];routes=receipt['channels_in_section_0']; perm=receipt['channel_successor'];assert len(routes)==24 and sorted(perm)==list(range(24))
    def move(name,dy):
        time,t=name
        if t[0]=='c':return (time,(*t[:3],(t[3]+dy)%rows))
        return (time,('o',(t[1][0],(t[1][1]+dy)%rows),t[2]))
    sections=[[loc[move(p.names[v],d)] for v in base] for d in range(rows)];assert sum(map(len,sections))==len(set.union(*map(set,sections)))==p.n
    # These actual within-section walks and the next-section boundary permutation give 24 disjoint continuations each way.
    flat=[i for path in routes for i in path];assert len(flat)==len(set(flat)) and all(routes)
    for d,sec in enumerate(sections):
        for j,path in enumerate(routes):
            assert all(g.has_edge(sec[u],sec[v]) for u,v in zip(path,path[1:]));nextfirst=routes[perm[j]][0];assert g.has_edge(sec[path[-1]],sections[(d+1)%rows][nextfirst])
    # Check every repeated pair, then all local one- and two-name omission witnesses.
    edges={tuple(sorted((move(p.names[u],1),move(p.names[v],1)))) for u,v in g.edges};assert edges=={tuple(sorted((p.names[u],p.names[v]))) for u,v in g.edges}
    touch=[]
    for neighbor in (sections[-1],sections[1]):
        for path in routes:
            path_names={neighbor[i] for i in path};touch.append({u for u in base if set(g[u])&path_names})
    local=g.subgraph(base).copy(); least=90; covered=[]
    for k,row in enumerate(receipt['local_checks']):
        sides=Counter();escapes=Counter()
        for cut in combinations(base,k):
            largest=max(intact_components(local,cut),key=len); reached=sum(bool(largest&s) for s in touch);escapes[reached]+=1;sides[len(largest)]+=1
        assert {str(a):b for a,b in sides.items()}==row['largest_surviving_size'] and {str(a):b for a,b in escapes.items()}==row['escaping_routes']
        assert min(escapes)>=48-k;least=min(least,min(sides));covered.append(sum(sides.values()))
    intact=rows-47;light=rows-47//3;assert intact>0 and light*least>2*p.n//3
    cut=receipt['deleted_physical_ids'];groups=sorted(map(len,intact_components(g,cut)),reverse=True);assert len(set(cut))==48 and max(groups)<=2*p.n//3
    return {'cases_of_0_1_2_local_deletions':covered,'minimum_in_large_local_part':least,'in_connected_part_after_at_most47':light*least,'sizes_after48':groups,'verified_exact':48}


def main():
    extra=D/'additional_certificates.json';data=json.loads(extra.read_bytes());out={};started=perf_counter()
    with TemporaryDirectory() as tmp:
        binary=Path(tmp)/'four';run(['g++','-O2','-std=c++17',str(HERE/'four_deletions.cpp'),'-o',binary],check=True)
        for p in patterns.load_patterns(keys=set(data)):
            g=graph(p.n,p.knots);receipt=data[p.key];assert p.incidence_sha256==receipt['physical_incidence_sha256']
            if p.key.startswith('ordinary'):
                cut=receipt['deleted_physical_ids'];assert len(set(cut))==5 and sorted(map(len,intact_components(g,cut)),reverse=True)==[65,29];out[p.key]={'all_four_name_deletions':all_four(g,binary),'minimum':5}
            elif p.key=='band_literal_3_64':out[p.key]=supplied(p,g,receipt)
            else:
                regions={min(v):v for v in intact_components(g)};assert len(regions)==len(receipt['all_components']);counter=0
                for r in receipt['all_components']:
                    sub=g.subgraph(regions[r['component']]);assert len(sub)==r['n'];exhaustive(sub,1);cut=r['deleted'];assert len(set(cut))==2 and set(cut)<=set(sub);sizes=sorted(map(len,intact_components(sub,cut)),reverse=True);assert sizes==r['remaining_sizes'] and max(sizes)<=2*len(sub)//3;counter+=1
                out[p.key]={'components_individually_checked':counter,'all_minimum':2}
    (HERE/'additions.json').write_text(json.dumps({'source_sha256':sha256(extra.read_bytes()).hexdigest(),'checks':out,'seconds':perf_counter()-started},indent=2)+'\n');print(out)

if __name__=='__main__':main()
