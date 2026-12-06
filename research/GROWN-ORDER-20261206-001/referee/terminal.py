"""Independent full-language replay of selected terminal orders, including every boundary payer."""

from collections import Counter, defaultdict
from gzip import open as gzopen
from hashlib import sha256
from itertools import combinations
import json

from physical import HERE, Language, Patch, decoded, side, signatures, tri


def reading(patch):
    links=defaultdict(lambda:defaultdict(set))
    for t in patch.rows:
        assert len({(x+y)%3 for x,y in t})==3
        for v in t:
            a,b=(u for u in t if u!=v)
            links[v][a].add(b); links[v][b].add(a)
    cycles=0
    for v,adj in links.items():
        reached=set(); work=[next(iter(adj))]
        while work:
            u=work.pop()
            if u not in reached:
                reached.add(u);work.extend(adj[u]-reached)
        degrees=Counter(len(s) for s in adj.values())
        assert reached==set(adj) and set(degrees)<={1,2}
        if degrees[1]:
            assert degrees[1]==2 and patch.counts[v]<6
        else:
            assert patch.counts[v]==6
            cycles+=1
    for (a,b),thirds in patch.owners.items():
        assert set(thirds)==patch.neighbors[a].intersection(patch.neighbors[b])
    assert len(links)-len(patch.owners)+len(patch.rows)==1
    assert len(set(patch.labels.values()))==len(patch.counts)
    return len(links),len(patch.rows),len(patch.boundary),cycles


def audit(initial, receipt, language):
    stage=initial; support=[]; previous={}; future=receipt['visit_order']
    for i,action in enumerate(receipt['history']):
        p=tuple(action['payer']); want=(p,action['third'])
        accepted=stage.menu(language)
        lookup={}
        for offer in accepted:
            q=tuple(sorted(stage.labels[v] for v in offer['payer']))
            z=-1 if offer['kind']=='fresh' else stage.labels[offer['third_position']]
            lookup[q,z]=offer
        assert want in lookup and len(lookup)==len(accepted)==action['accepted_actions_before']
        if i:
            previous={key:previous.get(key,len(stage.rows)) for key in lookup}
            selected=min(lookup,key=lambda k:(previous[k],k))
            assert selected==want
            assert previous[want]==future[i-1]['continuously_enabled_since_written_count']
        write=lookup[want]; assert not write['collision']
        next_name=len(stage.labels) if action['third']==-1 else action['third']
        assert list(sorted((*p,next_name)))==action['written_knot']
        stage=stage.add(write)
        support.append(reading(stage))
    before=set(stage.boundary)
    all_positions={v:p for p,v in stage.labels.items()}
    final=receipt['last_menu']; clipped=0; same_size=set(); all_sizes=defaultdict(int)
    archive=HERE.parent/'language/active_language.json.gz'
    with gzopen(archive,'rt') as stream:
        donor=json.load(stream)['allowed_third_images']
    for h in donor:
        n,ts=decoded(h);same_size.add((n,len(ts)))
    rows=[]
    for act in final:
        payer=side(*(all_positions[v] for v in act['payer'])); before.remove(payer)
        names,local=stage.view(payer); key=stage.key(payer)
        assert act['status']=='absent_from_complete_active_language'
        n,ts=decoded(act['view_key_hex'])
        assert (len(names),len(local))==(n,len(ts))
        assert key==signatures(ts,(0,1),n)[0] and key not in language.keys
        is_clipped=len(names)<len(stage.counts); clipped+=is_clipped
        all_sizes['size_equal_to_some_positive' if (n,len(ts)) in same_size else 'impossible_size']+=1
        rows.append({'payer':act['payer'],'visible_names':n,'visible_knots':len(ts),
                     'physical_comparison_shape':key.hex()})
    assert not before and not stage.menu(language)
    true_roster=sorted(tuple(sorted(stage.labels[v] for v in t)) for t in stage.rows)
    fingerprint=sha256(json.dumps(true_roster,separators=(',',':')).encode()).hexdigest()
    assert fingerprint==receipt['last_roster_sha256']
    nv,nt,nb,cycles=support[-1]; assert (nv,nt,nb,cycles)==tuple(receipt['whole_gate'][k] for k in ('names','knots','singly_held','old_cycles_at_six'))
    return {'verified_writes':len(support),'verified_oldest_choices_after_fork':len(future),
            'written':nt,'names':nv,'closed_sixes':cycles,'singly_held_all_silent':nb,'clipped_payer_views':clipped,
            'coarse_exclusions':dict(all_sizes),'all_faithful_and_injective':True,
            'terminal_roster_sha256':fingerprint,'exact_terminal_views':rows}


def main():
    full=Language(full=True); reports={}
    path=HERE.parents[1]/'GROWN-ORDER-20261206-001A/full_search.json.gz'
    with gzopen(path,'rt') as stream:
        data=json.load(stream)
    for c in data['four_children']:
        start=Patch.reference(c['common_written'])
        assert sorted(sorted(start.labels[v] for v in t) for t in start.rows)==c['common_rows']
        reports[c['case']]=[audit(start,o,full) for o in c['oldest_schedules']]
    print(json.dumps({'complete_donor_count':len(full.keys),'archived_donor_count':full.archive_size,
                      'terminal_source_sha256':sha256(path.read_bytes()).hexdigest(),'cases':reports},indent=2))


if __name__=='__main__':
    main()
