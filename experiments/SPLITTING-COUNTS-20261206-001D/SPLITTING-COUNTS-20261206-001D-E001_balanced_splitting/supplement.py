"""Separate post-registration exact certificates, preserving each registered comparison."""
import itertools
import json
import subprocess
from collections import Counter

import networkx as nx

from job import balanced,compiled,patterns


def band_certificate(pattern):
    names = pattern.names
    graph = balanced.adjacency(pattern.n,pattern.knots)
    where = {name:v for v,name in enumerate(names)}
    rows = pattern.metadata['parameters']['rows']
    def section(name):
        t,kind = name
        return kind[3] if kind[0]=='c' else kind[1][1]
    def shift(name,dy):
        t,kind = name
        if kind[0]=='c':
            return (t,(*kind[:3],(dy+kind[3]) % rows))
        return (t,('o',(kind[1][0],(dy+kind[1][1]) % rows),kind[2]))
    base = [v for v,name in enumerate(names) if section(name)==0]
    index = {v:i for i,v in enumerate(base)}
    width = len(base)
    local = [tuple(index[w] for w in graph[v] if w in index) for v in base]
    arcs = set()
    for u,nb in enumerate(graph):
        dy = section(names[u])
        i = index[where[shift(names[u],-dy)]]
        for v in nb:
            d = (section(names[v])-dy+1) % rows-1
            assert -1<=d<=1
            j = index[where[shift(names[v],-dy-d)]]
            if dy==0:
                arcs.add((i,j,d))
    # Validate every original physical pair against the certified one-section repetition.
    lift={(where[shift(names[base[i]],y)],where[shift(names[base[j]],y+d)])
          for i,j,d in arcs for y in range(rows)}
    assert lift == {(u,v) for u,nb in enumerate(graph) for v in nb}
    network=nx.DiGraph()
    for i in range(width):
        network.add_edge(i,i+width,weight=0,capacity=1)
    for i,j,d in sorted(arcs):
        if d>=0:
            network.add_edge(i+width,j,weight=-d,capacity=1,delta=d)
    cost,flow=nx.network_simplex(network)
    follows={i:(j,network[i+width][j]['delta']) for i in range(width)
             for j,used in flow[i+width].items() if used}
    starts=[j for i,(j,d) in follows.items() if d]
    channels=[]
    for start in starts:
        path=[start]
        while True:
            j,d=follows[path[-1]]
            if d: break
            path.append(j)
        channels.append(path)
    channels.sort()
    exits_per_channel=[{i for i,j,d in arcs if d==direction and j in path}
              for direction in (-1,1) for path in channels]
    assert len(channels)==-cost and len(set(itertools.chain.from_iterable(channels)))==sum(map(len,channels))
    # Independently check the printed paths and the boundary permutation using physical contacts.
    after=[]
    for seq in channels:
        assert all((a,b,0) in arcs for a,b in zip(seq,seq[1:]))
        next_start,fwd=follows[seq[-1]]
        assert fwd==1 and (seq[-1],next_start,1) in arcs
        after.append(next(i for i,s in enumerate(channels) if s[0]==next_start))
    assert sorted(after)==list(range(len(channels)))
    losses=[]
    for q in (0,1,2):
        reached,size=Counter(),Counter()
        for missing in itertools.combinations(range(width),q):
            survivors=set(balanced.parts(local,missing)[0])
            reached[sum(bool(contact&survivors) for contact in exits_per_channel)] += 1
            size[len(survivors)]+=1
        losses.append({'q':q,'sections_tested':sum(size.values()),'escaping_routes':dict(sorted(reached.items())),
                       'largest_surviving_size':dict(sorted(size.items()))})
    lower=2*len(channels)
    assert all(min(t['escaping_routes'])>=lower-t['q'] for t in losses)
    max_d=lower-1
    intact=rows-max_d
    light=rows-max_d//3
    minimum=min(min(t['largest_surviving_size']) for t in losses)
    assert intact>0 and light*minimum>2*pattern.n//3
    return {'physical_incidence_sha256':pattern.incidence_sha256,'n':pattern.n,'sections':rows,'names_per_section':width,
            'section_0_physical_ids':base,'channels_in_section_0':channels,'channel_successor':after,
            'local_checks':losses,'most_deletions_ruled_out':max_d,'untouched_sections_at_least':intact,
            'lightly_damaged_sections_at_least':light,'names_in_one_component_at_least':light*minimum,
            'cap':2*pattern.n//3,'certified_lower':lower}


def run():
    raw=balanced.ART/'observed/results.jsonl'
    records={d['result']['pattern']:d['result'] for d in map(json.loads,raw.read_text().splitlines())}
    th = 'ordinary_named_2_parity_accumulated'
    big = 'band_parallel_24_24'
    small = 'band_chosen_3_16'
    supplied = 'band_literal_3_64'
    out={}
    for p in patterns.load_patterns([th,big,small,supplied]):
        data=records[p.key]
        graph=balanced.adjacency(p.n,p.knots)
        groups=balanced.parts(graph)
        if p.key==supplied:
            item=band_certificate(p)
            [record]=data['observed']['components']
            item['deleted_physical_ids']=record['deleted']
            item['surviving_sizes']=balanced.checked(graph,record['deleted'])
            assert len(record['deleted'])==item['certified_lower']
            out[p.key]=item
        elif p.key==th:
            assert len(groups)==1
            pairs=[(u,v) for u,adj in enumerate(graph) for v in adj if u<v]
            payload=f'{p.n} {len(pairs)} 4 0\n'+''.join(f'{u} {v}\n' for u,v in pairs)
            exact=json.loads(subprocess.check_output([compiled()],input=payload,text=True))
            [record]=data['observed']['components']
            assert record['lower']==4 and record['upper']==5
            deleted=exact['witness'] or record['deleted']
            assert len(deleted)==exact['single_search_lower']
            out[p.key]={'n':p.n,'physical_incidence_sha256':p.incidence_sha256,
                        'last_deletion_scans':exact['trials'],'registered_bounds':[4,5],
                        'minimum':len(deleted),'deleted_physical_ids':deleted,
                        'remaining_sizes':balanced.checked(graph,deleted)}
        else:
            certs=[]
            for region in groups:
                lookup={v:i for i,v in enumerate(region)}
                local=[tuple(lookup[w] for w in graph[v]) for v in region]
                pairs=[(u,v) for u,nb in enumerate(local) for v in nb if u<v]
                payload=f'{len(region)} {len(pairs)} 2 0\n'+''.join(f'{u} {v}\n' for u,v in pairs)
                exact=json.loads(subprocess.check_output([compiled()],input=payload,text=True))
                cut=exact['witness']
                assert exact['single_search_lower']==2 and len(cut)==2
                certs.append({'component':region[0],'n':len(region),'minimum':2,
                              'deleted':[region[i] for i in cut],'remaining_sizes':balanced.checked(local,cut)})
            out[p.key]={'physical_incidence_sha256':p.incidence_sha256,'all_components':certs}
    (balanced.ART/'additional_certificates.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    run()
