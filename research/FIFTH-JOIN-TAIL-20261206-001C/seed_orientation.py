"""Construct two literal-seed alternatives; distinguish original support and only projected agreement."""
from collections import Counter
from itertools import chain
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[2]
TICKET='FIFTH-JOIN-TAIL-20261206-001C'
sys.path.insert(0,str(ROOT/'experiments'/TICKET/(TICKET+'-E001_native_modules')))
from module import OUT,Growth,audit,check_present,check_source,digest,row,shell_at


def oriented(base,m,left_port):
    g=Growth();roles=[{'kind':'seed'}];maps=[];seams=[]
    def write(q,extra):
        pay=check_present(g,q);g.write(q);roles.append({**pay,**extra});return len(g.knots)-1
    def attach(slot,port,seed_already=False):
        order,_=shell_at(base,(4,port));anchor=base[order[0]];proj={4:0,port:slot}
        idx=[None]*len(base)
        if seed_already:
            third,=set(anchor)-{4,port};proj[third]=2;idx[order[0]]=0
            order=order[1:]
        for j in order:
            q=base[j];new=[v for v in q if v not in proj];assert len(new)<=1
            if new:proj[new[0]]=len(g.incident)
            idx[j]=write(tuple(sorted(proj[v]for v in q)),{'module':len(maps),'source_index':j})
        maps.append({'original_map':[proj[i]for i in range(47)],'source_row_to_global':idx})
    if m==1:
        attach(1,33,True)
    else:
        write((0,2,3),{'connector':0,'position':1})
        seams.append({'separator':2,'left':1,'right':3,'rows':[0,1]})
        attach(1,left_port);attach(3,33)
        for i in range(2,m):
            left=maps[-1]['original_map'][45];t=len(g.incident);right=t+1
            k=write(row(0,left,t),{'connector':i-1,'position':0})
            j=write(row(0,t,right),{'connector':i-1,'position':1})
            seams.append({'separator':t,'left':left,'right':right,'rows':[k,j]})
            attach(right,33)
    second=Growth.replay(g.knots);checks=audit(g.knots)
    assert second.holders==g.holders and checks['offered_knots']==g.offered_knots()
    assert all([j for j,q in enumerate(g.knots)if t['separator'] in q]==t['rows'] for t in seams)
    if m>1:assert g.knots[:2]==[(0,1,2),(0,2,3)]
    return {'copies':m,'left_port':left_port,'lower':g.knots,'lower_steps':roles,'modules':maps,'separators':seams,
            'x':0,'shared_incident':g.incident[0],'shared_neighbors':len(g.neighbors[0]),'roster_sha256':digest(g.knots),
            'incident_histogram':dict(sorted(Counter(g.incident).items()))}


def compare(original,new):
    maps={}
    for src,dst in zip(original['modules'],new['modules'],strict=True):
        for old,fresh in zip(src['original_map'],dst['original_map'],strict=True):assert maps.setdefault(old,fresh)==fresh
    for s,t in zip(original['separators'],new['separators'],strict=True):maps[s['separator']]=t['separator']
    assert len(set(maps.values()))==len(maps)==original['lower_names']
    transported={tuple(sorted(maps[v]for v in q))for q in original['lower']}
    target=set(map(tuple,new['lower']))
    old_incident=Counter(Counter(v for q in original['lower']for v in q).values())
    delta=Counter(new['incident_histogram']);delta.subtract(old_incident)
    return {'map_from_original':[maps[i]for i in range(len(maps))],'maps_whole_roster':transported==target,
            'old_only':sorted(transported-target),'new_only':sorted(target-transported),
            'global_incident_histogram_difference':{d:c for d,c in sorted(delta.items())if c}}


def main():
    base,_=check_source();data={}
    singleton=oriented(base,1,33)
    original={'modules':[{'original_map':list(range(47))}],'separators':[],'lower_names':47,'lower':base}
    singleton['comparison']=compare(original,singleton);assert singleton['comparison']['maps_whole_roster']
    data['single_entry33']=singleton
    for depth,m in ((3,2),(5,8)):
        original=json.loads((OUT/f'depth{depth}.json').read_text())
        for left in (33,45):
            v=oriented(base,m,left)
            cmp=compare(original,v);v['comparison']=cmp
            if left==33:
                assert cmp['global_incident_histogram_difference']=={1:1,2:-2,3:1}
                assert len(cmp['old_only'])==len(cmp['new_only'])==1
            else:
                assert cmp['maps_whole_roster'] and not cmp['global_incident_histogram_difference']
            data[f'depth{depth}_left{left}']=v
    (OUT/'seed_orientation.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    for k,v in data.items():print(k,len(v['lower']),v['roster_sha256'][:16],v['comparison']['maps_whole_roster'],v['comparison']['global_incident_histogram_difference'])


if __name__=='__main__':main()
