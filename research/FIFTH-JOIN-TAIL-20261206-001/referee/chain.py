"""Replay the single-seed lower and test both upper signs and interventions on the whole physical roster."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import sys

from boundary import HERE, ROOT, N, X, PORTS, bit, clauses, pin, test_state, native_paid
sys.path.insert(0,str(ROOT/'research/ROUGH-WEAVE-20261206-001/referee'))
from local_check import Words
sys.path.insert(0,str(ROOT/'research/ROUGH-CLOSING-WEIGHTS-20261206-001/referee'))
sys.path.insert(0,str(ROOT/'research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/referee'))
from literal_cover import cover
from pysat.solvers import Cadical195

C=next((ROOT/'artifacts/FIFTH-JOIN-TAIL-20261206-001C').glob('*E001*'))


def digest(obj): return sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest()


def lower_history(rows, moves):
    physical=Words(); recorded=Counter(); old_centers=[]
    for i,(t,m) in enumerate(zip(rows,moves,strict=True)):
        assert tuple(sorted(set(t)))==t and len(t)==3
        if i==0:
            assert t==(0,1,2) and m['kind']=='seed'
        else:
            assert physical.offered(t,True), (i,t)
            vv=set(t)-set(physical.incident)
            if vv:
                assert vv=={max(physical.incident)+1} and m['kind']=='fresh' and vv=={m['third']}
                assert {tuple(sorted(set(t)-vv))}==set(map(tuple,m['paying_pairs']))
            else:
                singles=[p for p in combinations(t,2) if physical.pairs[p]==1]
                assert len(singles)==2 and set(singles)==set(map(tuple,m['paying_pairs']))
                center,=set(singles[0])&set(singles[1]); assert m['kind']=='old' and m['center']==center
                assert {k for k in physical.neighbors[center] if physical.pairs[tuple(sorted((k,center)))]==1}==set(t)-{center}
                old_centers.append((i,center))
        physical.add(t); recorded[m['kind']]+=1
    return physical,recorded,old_centers


def held(stage,pair): return any(set(pair)<=set(row) for row in stage)


def trace(base,tape):
    stage=list(base);active=set().union(*map(set,base)); history=[]
    for age,(pair,third,fresh) in enumerate(tape,1):
        row=tuple(sorted((*pair,third)))
        assert len(set(row))==3 and row not in stage and held(stage,pair)
        if fresh: assert third==max(active)+1
        else: assert third in active
        active.add(third); stage.append(row);history.append(row)
    return tuple(history)


def solve(board, axes, word):return board.solve(assumptions=[pin(v,c) for v,c in zip(axes,word,strict=True)])


def mask_original(local, modules, seams):
    pins={}
    for m in modules:
        for i,v in enumerate(m['original_map']):
            s=bit(local,i);assert pins.get(v,s)==s; pins[v]=s
    for e in seams:pins[e['separator']]=1-pins[X]
    assert sorted(pins)==list(range(len(pins)))
    return sum(1<<i for i,t in pins.items() if t)


def signed_physical(base,tape,tree,modules,seams,leaf_originals,free,full):
    all_upper=trace(base,tape);after=base+all_upper;before=after[:-1];m=len(modules)
    n=len({v for q in base for v in q});top=tree[-1];l,r=[tree[t] for t in top['children']]; ports=top['child_outputs'];g=top['output'];axes=top['axes'];ws=[top['hole_x0'],''.join(str(1-int(s))for s in top['hole_x0'])];all_data=[]
    assert top['cause_indices']==l['cause_indices']+r['cause_indices'] and set(l['cause_indices']).isdisjoint(r['cause_indices'])
    receipts=[]
    for flip,w in enumerate(ws):
        s=int(w[-1]);full_orig=mask_original(leaf_originals[flip],modules,seams);sq=mask_original(free if flip==0 else free^((1<<N)-1),modules,seams)
        assert full_orig!=sq and test_state(full_orig,base) and test_state(sq,base)
        assert all(bit(full_orig,v)==int(c) for v,c in zip(axes[:-1],w[:-1],strict=True))
        fixed=[pin(i,bit(full_orig,i))for i in range(n)];other=[pin(i,bit(sq,i))for i in range(n)];target=[pin(i,c) for i,c in zip(axes,w,strict=True)]
        result={'word':w,'intact_original':hex(full_orig),'square_original':hex(sq),'omissions':[]}
        with Cadical195(bootstrap_with=clauses(before)) as pre, Cadical195(bootstrap_with=clauses(after)) as post:
            assert pre.solve(assumptions=fixed+target) and not post.solve(assumptions=target)
            assert post.solve(assumptions=fixed+target[:-1]+[-target[-1]])
            for board,tag in ((pre,'before'),(post,'after')):
                found=[a for a in product((0,1),repeat=2) if board.solve(assumptions=other+[pin(g,s)]+[pin(v,a[i])for i,v in enumerate(ports)])]
                assert len(found)==(4 if tag=='before' else 3) and (tag=='before' or (s,s) not in found)
                result['square_'+tag]=found
        for side,own in enumerate((l,r)):
            opp=(r,l)[side]
            targets=[('lower',c)for c in own['cause_indices']]+[('parent',own['closing_index'])]
            for kind,i in targets:
                omitted_index=i if kind=='lower' else len(base)+i
                target_row=after[omitted_index];stage=after[:omitted_index]+after[omitted_index+1:];p=target+ (fixed if kind=='parent' else [])
                assert all(held(stage[:len(base)-(kind=='lower')+offset],pay) for offset,(pay,_,_) in enumerate(tape) if kind=='lower' or offset!=i) if kind=='lower' else True
                with Cadical195(bootstrap_with=clauses(stage)) as board:
                    assert board.solve(assumptions=p)
                    state=sum(1<<(v-1) for v in board.get_model() if v>0)
                    assert test_state(state,stage) and not test_state(state,(target_row,))
                    assert [bit(state,v)for v in ports]==[s^(j==side) for j in range(2)]
                    # For the cross comparison retain the other parents' two forbidden words,
                    # then strengthen by putting back the affected parent's two forbidden words.
                    for parent,test in ((opp,True),(own,False)):
                        hole=parent['hole_x0']
                        d=[-pin(v,c) for v,c in zip(parent['axes'],hole,strict=True)]
                        board.add_clause(d);board.add_clause([-i for i in d]);assert board.solve(assumptions=p)==test
                result['omissions'].append([kind,i,side,hex(state)])
        receipts.append(result)
    for i,(p,third,fresh) in enumerate(tape):
        if not fresh:
            with Cadical195(bootstrap_with=clauses(base+all_upper[:i]))as b:
                assert all(solve(b,all_upper[i],(s,)*3)for s in (0,1))
    with Cadical195(bootstrap_with=clauses(after)) as b, Cadical195(bootstrap_with=clauses(before)) as prior:
        if len(axes)<=12:
            for w in product('01',repeat=len(axes)):
                assert solve(b,axes,w)==(''.join(w) not in ws) and solve(prior,axes,w)
        else:
            for w in ws:
                for i in range(len(w)):
                    mate=w[:i]+str(1-int(w[i]))+w[i+1:];assert solve(b,axes,mate)
    return {'individual_lower_omissions':len(top['cause_indices']),'immediate_parent_omissions':2,'signed_returns':2*(len(top['cause_indices'])+2),
            'paid_old_preclose_rows_both_constants':sum(not f for _,_,f in tape),'outcomes':receipts,
            'direct_complete_before_and_after_truth_tables':len(axes)<=12,'other_all_word_verification':'finite local tables plus two-birth composition',
            'whole_terminal_physical_triple_cover':cover(after) if full else None}


def run(k,full=True):
    src=C/f'depth{k}.json';doc=json.loads(src.read_bytes());n=doc['lower_names'];base=tuple(map(tuple,doc['lower']));tape=[(tuple(p),v,f)for p,v,f in doc['upper']];idxs=doc['lower_steps'];mods=doc['modules'];seams=doc['separators'];tree=doc['tree'];m=len(mods)
    archived,old,jobs=native_paid.bind(native_paid.DEFAULT); _,template,axes,raw,_,_,_=jobs[0]
    checker=json.loads((HERE/'boundary.json').read_text());free=int(checker['common_complete_original_port_freedom']['original'],16)
    order=doc['rooted_source_order']; assert sorted(order)==list(range(54))
    assert digest(base)==doc['lower_sha256'] and digest(tape)==doc['upper_sha256']
    physical,forms,centers=lower_history(base,idxs)
    assert len(physical.incident)==n==47*m and len(base)==56*m-2 and physical.incident[X]==14*m-2
    assert physical.neighbors[X]==set.union(*(set(q)-{X} for q in base if X in q))
    assert tuple(sorted([p[0] if p[1]==X else p[1] for p,w in physical.pairs.items() if X in p and w==1]))==tuple(sorted((mods[0]['original_map'][33],mods[-1]['original_map'][45])))
    masks=[];seen=set(); visit=[];upper=trace(base,tape);leafnums=set()
    for i,mod in enumerate(mods):
        names=mod['all_names_map'];rows=mod['lower_indices'];assert len(set(names))==54 and names[:N]==mod['original_map'] and names[X]==X
        assert (set(names)&seen)==({X} if i else set());seen.update(names)
        oo=tuple(tuple(sorted(names[v] for v in row))for row in old); assert oo==tuple(base[j]for j in rows)
        assert set(mod['upper_indices']).isdisjoint(leafnums);leafnums.update(mod['upper_indices']);masks.append(set(mod['original_map']))
        for source,actual in zip(template,mod['upper_indices'],strict=True):
            p,v,f=source;assert tape[actual]==(tuple(sorted(names[vv] for vv in p)),names[v],f)
        assert [names[v] for v in axes]==mod['axes'];assert mod['cause_indices']==[rows[j]for j in (5,2,15,14)]
        if i:
            assert [idxs[j]['source_index']for j in sorted(rows)]==order
            assert len([c for j,c in centers if j in rows and c in {X,names[33]}])==0
        leaf=tree[i];assert leaf['hole_x0']==raw['table']['after_missing'][0] and leaf['output']==names[53] and leaf['companion']==names[49]
    for i,link in enumerate(seams):
        a,b,t=link['exit'],link['entry'],link['separator'];assert a==mods[i]['original_map'][45] and b==mods[i+1]['original_map'][33]
        rr=[tuple(sorted([X,a,t])),tuple(sorted([X,b,t]))]; ids=link['rows']; assert [base[j]for j in ids]==rr and [j for j,q in enumerate(base) if t in q]==ids
    for j,node in enumerate(tree[m:],m):
        left,right=[tree[i] for i in node['children']];u,v=node['child_outputs'];p,g=node['paying_companion'],node['output'];i,z=node['upper_indices']; assert z==i+1
        assert (p,u,v)==(left['companion'],left['output'],right['output']) and node['companion']==u
        assert tape[i]==(tuple(sorted([p,u])),g,True) and tape[z]==(tuple(sorted([u,g])),v,False)
        stage=base+upper[:i];assert all(p in row for row in stage if u in row) and not held(stage,(p,v))
        original={}
        for ch in (left,right):
            for a,c in zip(ch['axes'][:-1],ch['hole_x0'][:-1],strict=True):assert original.get(a,c)==c;original[a]=c
        assert left['hole_x0'][-1]==right['hole_x0'][-1]; true=''.join(original[v] for v in node['axes'][:-1])+str(1-int(left['hole_x0'][-1]));assert true==node['hole_x0']
        assert node['cause_indices']==left['cause_indices']+right['cause_indices'] and set(left['cause_indices']).isdisjoint(right['cause_indices'])
        visit.append([j,p,u,v,g]);assert {i,z}.isdisjoint(leafnums);leafnums.update([i,z])
    assert leafnums==set(range(len(tape))) and len(tape)==12*m-2 and len(doc['axes'])==5*m+2
    signed=signed_physical(base,tape,tree,mods,seams,[int(a['original'],16)for a in raw['signs']],free,full)
    return {'whole_source':str(src.relative_to(ROOT)),'source_sha256':sha256(src.read_bytes()).hexdigest(),'lower_names':n,'lower_steps':forms,'physical_grown_knots':len(base),'x_incident':physical.incident[X],'x_neighbors':len(physical.neighbors[X]), 'local_original_masks_share_x_only':True,'separators_with_exactly_two_physical_rows':len(seams),'old_closes_centered_at_x_or_repeated_entry_during_extension':0,'two_birth_private_controls_by_node':visit,'upper_births':len(tape),'measured_width':len(doc['axes']),'signed':signed}

if __name__=='__main__':
    a=ArgumentParser();a.add_argument('depth',type=int);a.add_argument('--skip-cover',action='store_true');v=a.parse_args();print(json.dumps(run(v.depth,not v.skip_cover),indent=2))
