"""Re-root the archived physical lower at one of its singly held pairs and concatenate copies."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TICKET='FIFTH-JOIN-TAIL-20261206-001C'
FAMILY=TICKET+'-E001_native_modules'
OUT=ROOT/'artifacts'/TICKET/FAMILY
J=ROOT/'artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json'
BANK=ROOT/'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A/roles/rough-01-47.json.gz'
SOURCE=ROOT/'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A/paid/rough-01-47/01.json.gz'
RAW=ROOT/'research/ROUGH-WEAVE-20261206-001A/samples/seed_01.json.gz'
sys.path.insert(0,str(ROOT/'research/ROUGH-WEAVE-20261206-001A'))
from accretion import Growth, audit

X,ENTRY,EXIT=4,33,45


def digest(value):
    return sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()


def read(path):
    data=path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix=='.gz' else data)


def edges(q):
    return tuple(combinations(q,2))


def row(a,b,c):
    return tuple(sorted((a,b,c)))


def shell_at(base, entry):
    """Reverse-delete only 1-name ears or rows exposing an even closed name; preserve the entry row."""
    by_pair=Counter(e for q in base for e in edges(q))
    by_name=Counter(v for q in base for v in q)
    anchor,=[i for i,q in enumerate(base)if set(entry)<=set(q)]
    active=set(range(len(base)));removed=[]
    while len(active)>1:
        boundary={v for p,n in by_pair.items()if n==1 for v in p}
        found=False
        for i in sorted(active-{anchor}):
            q=base[i]
            singles=[p for p in edges(q)if by_pair[p]==1]
            if len(singles)==2:
                v,=set(singles[0])&set(singles[1])
                if by_name[v]!=1:continue
                kind='erase_fresh'
            elif len(singles)==1:
                v,=set(q)-set(singles[0])
                if v in boundary or by_name[v]<4 or by_name[v]%2:continue
                kind='reverse_old'
            else:continue
            removed.append({'source_index':i,'role':kind,'name':v})
            active.remove(i)
            for e in edges(q):by_pair[e]-=1
            for v in q:by_name[v]-=1
            found=True;break
        if not found:raise ValueError(f'no remaining legal reverse step with {len(active)} rows')
    return [anchor]+[r['source_index'] for r in reversed(removed)],removed


def check_present(g,q):
    """Resolve actual payers from the current physical roster and verify the complete old admission."""
    keys=edges(q)
    if q[-1]==len(g.incident):
        p=q[:2]
        assert p in g.fresh.index and g.holders[p]==1
        a={'kind':'fresh','third':q[-1],'paying_pairs':[p]}
    else:
        assert q in g.close.index
        centers=[v for v in q if g.closing_at.get(v)==q]
        assert len(centers)==1
        z=centers[0];other=sorted(set(q)-{z});p=tuple(other)
        assert g.incident[z]>=3 and g.incident[z]%2==1 and len(g.singly[z])==2
        assert not g.holders.get(p) and g.neighbors[p[0]]&g.neighbors[p[1]]=={z}
        a={'kind':'old','center':z,'third':None,'paying_pairs':[e for e in keys if z in e]}
        assert all(g.holders[e]==1 for e in a['paying_pairs'])
    return a


def check_source():
    s=read(SOURCE)
    parent=s['results'][0]['top']['winner']['both_paid_parents'][0]
    base=list(map(tuple,read(BANK)['base']))
    lower=list(map(tuple,read(RAW)['knots'][:len(base)]))
    assert lower==base and digest(base)==s['base_sha256']
    assert parent['paid']['literal']['intact']['stage'][:len(base)]==[list(q) for q in base]
    named=parent['physical_parent'];assert named['output']==53 and named['axes']==[3,4,7,13,19,21,53]
    return base,parent


def j_obstruction():
    rows=list(map(tuple,read(J)['base']))
    hold=defaultdict(list)
    for i,q in enumerate(rows):
        for e in edges(q):hold[e].append(i)
    names=sorted({v for q in rows for v in q})
    over=[{'pair':list(p),'source_indices':ids,'knots':[rows[i]for i in ids]}for p,ids in hold.items()if len(ids)>2]
    assert len(over)==1 and over[0]['pair']==[2,9]
    return {'source_sha256':sha256(J.read_bytes()).hexdigest(),'names':len(names),'pairs':len(hold),'knots':len(rows),
            'euler':len(names)-len(hold)+len(rows),'overfull':over,
            'conclusion':'An injective renaming preserves this three-holder pair in every ordering and any ambient roster.'}


def seam_guard(base,parent):
    paid=parent['paid']
    union=set(base);seen=Counter()
    def visit(obj):
        if isinstance(obj,list):
            for v in obj:visit(v)
        elif isinstance(obj,dict):
            for key,val in obj.items():
                if key=='knot' and isinstance(val,list) and len(val)==3:
                    union.add(tuple(sorted(val)));seen[key]+=1
                elif key=='stage' and isinstance(val,list):
                    union.update(tuple(sorted(q))for q in val);seen[key]+=1
                else:visit(val)
    visit(paid)
    def link(x):return {tuple(v for v in q if v!=x)for q in union if x in q}
    pair_lists={str(v):sorted(link(v))for v in (X,ENTRY,EXIT)}
    for v in (ENTRY,EXIT):
        assert not link(X)&link(v)
        assert all(v not in q for q in union-set(base))
    return {'source_parent':0,'literals':list(paid['literal']),'fork_counts':{k:len(paid[k])for k in ('final_forks','earlier_forks','nested_forks')},
            'record_entries':dict(seen),'union_size':len(union),'union':sorted(union),'union_sha256':digest(sorted(union)),
            'opposite_pairs':pair_lists,'extra_knots_at_shared':[q for q in sorted(union-set(base))if X in q],
            'alternative_third_pair_intersections':{str(v):sorted(link(v)&link(X))for v in (ENTRY,EXIT)}}


def lower(base,m,entry=ENTRY,exit=EXIT,x=X):
    order,removed=shell_at(base,(x,entry))
    n=len({v for q in base for v in q})
    grow=Growth();records=[{'kind':'seed','paying_pairs':[],'module':0,'source_index':0}]
    modules=[{'original_map':list(range(n)),'lower_indices':list(range(len(base)))}]
    seams=[]
    def write(q,info):
        vv=check_present(grow,q);records.append(dict(vv,**info));grow.write(q)
        return len(grow.knots)-1
    for j,q in enumerate(base[1:],1):write(q,{'module':0,'source_index':j})
    for k in range(1,m):
        previous=modules[-1]['original_map']
        a=previous[exit];t=len(grow.incident);mat={x:x,entry:t+1}
        first=write(row(x,a,t),{'connector':k-1,'position':0})
        b=mat[entry];second=write(row(x,t,b),{'connector':k-1,'position':1})
        seams.append({'separator':t,'exit':a,'entry':b,'rows':[first,second]})
        indices=[None]*len(base)
        for j in order:
            source=base[j];new=[v for v in source if v not in mat];assert len(new)<=1
            if new:mat[new[0]]=len(grow.incident)
            q=tuple(sorted(mat[v]for v in source))
            indices[j]=write(q,{'module':k,'source_index':j})
        modules.append({'original_map':[mat[v] for v in range(n)],'lower_indices':indices})
    second=Growth.replay(grow.knots)
    assert second.knots==grow.knots and second.holders==grow.holders
    checked=audit(grow.knots)
    assert grow.offered_knots()==checked['offered_knots']
    expected=len(base)*m+2*(m-1)
    assert len(grow.knots)==expected
    for seam in seams:
        t=seam['separator'];assert [i for i,q in enumerate(grow.knots)if t in q]==seam['rows']
    return {'lower':grow.knots,'lower_steps':records,'modules':modules,'separators':seams,
            'shared_original':x,'shared_incident_knots':grow.incident[x],'shared_neighbors':len(grow.neighbors[x]),
            'final_singleton_partners_at_shared':sorted(grow.singly[x]),'lower_names':len(grow.incident),'lower_knots':len(grow.knots),
            'selvage':len(grow.fresh),'singly_held_source_entry':list(sorted((x,entry))),
            'singly_held_source_exit':list(sorted((x,exit))),'rooted_source_order':order,'reverse_certificate':removed,
            'lower_sha256':digest(grow.knots)}


def add_upper(receipt,parent):
    template=parent['physical_parent'];fresh=receipt['lower_names'];moves=[];tree=[]
    pairhold=Counter(p for q in receipt['lower'] for p in edges(q))
    used=set(receipt['lower'])
    def offer(pair,third,isfresh):
        nonlocal fresh
        pair=sorted(pair);q=row(*pair,third)
        assert pairhold[tuple(pair)]>0 and q not in used
        if isfresh:assert third==fresh;fresh+=1
        else:assert third<fresh
        moves.append([pair,third,isfresh]);used.add(q)
        pairhold.update(edges(q));return len(moves)-1
    for j,mod in enumerate(receipt['modules']):
        mapping=list(mod['original_map'])
        positions=[]
        for p,v,isfresh in template['moves']:
            if isfresh:
                assert v==len(mapping)
                mapping.append(fresh)
            positions.append(offer([mapping[a] for a in p],mapping[v],isfresh))
        axes=[mapping[a]for a in template['axes']]
        hole=template['losses'][0]
        assert hole[axes.index(receipt['shared_original'])]=='0'
        local_causes=[mod['lower_indices'][i]for i in template['cuts']]
        mod.update(all_names_map=mapping,upper_names_map=mapping[47:],local_cause_indices=template['cuts'],
                   cause_indices=local_causes,upper_indices=positions,closing_index=positions[-1],
                   axes=axes,output=mapping[53],companion=mapping[49],lost_words=template['losses'])
        tree.append({'node':j,'module':j,'axes':axes,'output':mapping[53],'companion':mapping[49],
                     'cause_indices':local_causes,'upper_indices':positions,'closing_index':positions[-1],'hole_x0':hole})
    layer=tree.copy()
    while len(layer)>1:
        nxt=[]
        for l,r in zip(layer[::2],layer[1::2],strict=True):
            x=receipt['shared_original'];a=l['output'];b=r['output'];p=l['companion'];h=fresh
            i=offer((p,a),h,True);k=offer((a,h),b,False)
            both=[a for a in l['axes'][:-1]]+[a for a in r['axes'][:-1]if a!=x]
            val=dict(zip(l['axes'],l['hole_x0'],strict=True));val.update(dict(zip(r['axes'],r['hole_x0'],strict=True)))
            assert len(set(l['axes'])&set(r['axes']))==1 and val[x]=='0' and val[a]==val[b]
            hole=''.join(val[y]for y in both)+('0' if val[a]=='1' else '1')
            new={'node':len(tree),'children':[l['node'],r['node']],'child_outputs':[a,b],'paying_companion':p,
                 'axes':both+[h],'output':h,'companion':a,'cause_indices':l['cause_indices']+r['cause_indices'],
                 'upper_indices':[i,k],'closing_index':k,'hole_x0':hole}
            tree.append(new);nxt.append(new)
        layer=nxt
    end=layer[0];m=len(receipt['modules'])
    assert len(end['axes'])==5*m+2 and len(set(end['cause_indices']))==4*m and len(moves)==12*m-2
    receipt.update(upper=moves,tree=tree,axes=end['axes'],lost_words=[end['hole_x0'],''.join('1' if v=='0' else '0' for v in end['hole_x0'])],
                   upper_sha256=digest(moves),cause_indices=end['cause_indices'],index_basis=0,
                   upper_grade='Candidate for full paying and signed validation; all renamed payers are held and every row fresh as a knot.')
    return receipt
