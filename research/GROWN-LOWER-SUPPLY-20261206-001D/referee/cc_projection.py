"""The largest top projection of the frozen two C parents, checked on every actual C/C survivor."""
from hashlib import sha256
from itertools import product
import gzip
import json

from pysat.solvers import Glucose4
from survivors import inventory
from verify_physical import HERE, cnf, decoded, literals, read

BITS=(0,1)
N=lambda x,y,z: x!=y or y!=z


def local_truth():
    leaf={}
    for u in product(BITS,repeat=4):
        x,y,p,q=u
        for orientation in (False,True):
            xx,yy,pp,qq=(p,q,x,y) if orientation else (x,y,p,q)
            for anchor in (xx,yy):
                allowed=[(a,b,o) for a,b,o in product(BITS,repeat=3)
                         if N(xx,yy,a) and N(pp,qq,b) and N(anchor,a,o) and N(a,o,b)]
                assert {o for a,b,o in allowed}==set(u)
                if not orientation and anchor==x:
                    leaf[u]=allowed
    cs={}
    for u,v in product(leaf,repeat=2):
        c={(g,o) for a,b,o in leaf[u] for pp,qq,e in leaf[v] for g in BITS if N(o,a,g) and N(o,g,e)}
        assert {g for g,o in c}=={1-t for t in (*u,*v)}
        cs[u+v]=c
    unique=sorted({(tuple(sorted(o)),tuple(sorted(set(s)))) for s,o in cs.items()})
    patterns=0
    for (lc,xs),(rc,ys) in product(unique,repeat=2):
        before={h for g,o in lc for h in BITS if N(g,o,h)}
        after={h for g,o in lc for r,_ in rc for h in BITS if N(g,o,h) and N(g,h,r)}
        assert before=={0,1} and after==set(xs)|set(ys)
        patterns+=1
    return {'four_input_vectors':len(leaf),'eight_input_vectors':len(cs),'sixteen_input_vectors_covered':len(cs)**2,
            'different_top_local_relations_and_input_supports':patterns}


def tape(parents, first):
    moves=[]
    current=first
    terms=[]
    for p in parents:
        leaves=[]
        for leaf in p['leaves_in_order']:
            (m,h),(n,k)=leaf['ordered_measured_hidden']
            a,b,o=range(current,current+3)
            current+=3
            moves.extend((((m,h),a),((n,k),b),((m,a),o),((a,o),b)))
            leaves.append((o,a))
        (o,a),(r,_)=leaves
        g=current
        current+=1
        moves.extend((((o,a),g),((o,g),r)))
        terms.append((g,o))
    (x,ox),(y,_)=terms
    moves.extend((((x,ox),current),((x,current),y)))
    return moves,current,(x,y)


def projection_ok(rows,axes,h,inputs,history):
    wanted={}
    literal_rows=[tuple(sorted((*payer,third))) for payer,third in history]
    with Glucose4(bootstrap_with=cnf(rows+literal_rows,None)) as lit, Glucose4(bootstrap_with=cnf(rows,None)) as base:
        for t in BITS:
            # Select the measured sign h=t, encoded after eliminating every grown name.
            with Glucose4(bootstrap_with=cnf(rows,None)+[literals((v,t) for v in inputs)]) as reduced:
                for bits in product(BITS,repeat=len(axes)):
                    if bits[0]: continue
                    fixed=literals(zip(axes,bits,strict=True))
                    small=reduced.solve(assumptions=fixed)
                    actual=lit.solve(assumptions=fixed+literals(((h,t),)))
                    assert small==actual
                    if not small:
                        assert base.solve(assumptions=fixed)
                        word=''.join(map(str,(*bits,t)))
                        other=''.join(str(1-int(x)) for x in word)
                        wanted[word]=True
                        wanted[other]=True
    missing=sorted(wanted)
    holes=[]
    for w in missing:
        for i in range(len(w)):
            sibling=w[:i]+str(1-int(w[i]))+w[i+1:]
            if w<sibling and sibling in wanted:
                holes.append((i,w,sibling))
    return {'E_width':len(axes),'before_count':2**(len(axes)+1),'after_count':2**(len(axes)+1)-len(missing),
            'missing_signed_words':missing,'all_one_name_projections_full':not holes,'failed_one_name_projections':holes}


def run():
    cases=[]
    local=local_truth()
    for hist,summary,digest,ids,rows,receipts in inventory():
        for rec in receipts:
            q,sh=read(__import__('pathlib').Path(rec['path']))
            assert sh==rec['sha256']
            offered,=q['passing_candidates']
            if offered['family']!='CC': continue
            ps=decoded({'source_receipt':q['base_source']},offered)
            fixed=dict(ps[0]['pins']+ps[1]['pins'])
            axes=sorted(fixed)
            feeders={v for p in ps for k in p['leaves_in_order'] for f in k['ordered_measured_hidden'] for v in f}
            history,h,outputs=tape(ps,max(ids)+1)
            terms=list(rows)
            payers=[]
            for payer,z in history:
                sponsors=[i for i,old in enumerate(terms) if set(payer)<=set(old)]
                assert sponsors
                new=tuple(sorted((*payer,z)))
                assert new not in terms
                payers.append(sponsors[0]); terms.append(new)
            result=projection_ok(rows,axes,h,feeders,history)
            sign=''.join(str(fixed[n]) for n in axes)+'0'
            assert sign in result['missing_signed_words']
            # All eight own original lower omissions keep the base role payers (including the cross parent).
            cuts=ps[0]['cuts0']+ps[1]['cuts0']
            all_payers_survive=all(any(i!=d and set(pair)<=set(k) for i,k in enumerate(rows))
                 for p in ps for leaf in p['leaves_in_order'] for pair in leaf['ordered_measured_hidden'] for d in cuts)
            results=[]
            for i,d in enumerate(cuts):
                crossing=[(outputs[0],int(i<4)),(outputs[1],int(i>=4)),(h,0)]
                with Glucose4(bootstrap_with=cnf(rows+[tuple(sorted((*pay,z))) for pay,z in history],d)) as solver:
                    val=solver.solve(assumptions=literals([*fixed.items(),*crossing]))
                    results.append(val)
            cases.append({'roster':hist,'file':rec['path'].split('/')[-1],'sample_receipt_sha':sh,'axes_physical':axes,
                          'physical_original_feeders':sorted(feeders),'target':sign,'canonical_physical_payer_and_thirds':history,
                          'witnessed_payer_index0_at_each_step':payers,'all_payers_survive_every_original_deletion':all_payers_survive,
                          'all_eight_literal_crossed_signed_returns':results,'canonical_maximum_projection':result})
            print(cases[-1]['file'],result['before_count'],result['after_count'],result['all_one_name_projections_full'],all_payers_survive,results,flush=True)
    return {'local':local,'cases':cases}


if __name__=='__main__':
    outcomes=run()
    b=gzip.compress(json.dumps(outcomes,separators=(',',':')).encode(),mtime=0)
    (HERE/'cc_maximal.json.gz').write_bytes(b)
    print('sha256',sha256(b).hexdigest())
