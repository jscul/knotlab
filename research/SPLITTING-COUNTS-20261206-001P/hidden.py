"""Check all named hidden splits with disjoint named routes and recompute the fits."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
from subprocess import run
from tempfile import TemporaryDirectory
from time import perf_counter
import argparse, gzip, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
B = next((ROOT/'artifacts/SPLITTING-COUNTS-20261206-001B').iterdir())
OLD = next((ROOT/'artifacts/LAST-TWENTY-TWO-20261206-001B').iterdir())
sys.path.insert(0,str(ROOT/'research/LAST-TWENTY-TWO-20261206-001P/controls'))
from archive_check import roster, side, frozen, art, SIXTEEN


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def series(items):
    return ' '.join(map(str,[len(items),*items]))


def sides_key(values):
    return tuple(sorted(tuple(sorted(side)) for side in values))


def exact_spool(packet,names):
    # Replay the *earlier* public signed-variant order; it has no split computation.
    sys.path.insert(0,str(ROOT/'research/GROWN-LOWER-SUPPLY-20261206-001D/referee'))
    import target_context_39 as prev
    import numpy as np
    rows=prev.lower_roster(packet['base']); parents,_,_=prev.build(rows,True)
    assert prev.parents_digest(parents)==packet['parents_sha256']
    variants=prev.variant_rows(parents,packet['physical_variants_in_canonical_order']); del parents
    measured=variants[:,0]|variants[:,1]; tape,= [r for r in packet['payloads'] if r['path'].endswith('_spellings.bin.gz')]
    tape_path=ROOT/tape['path']; assert sha256(tape_path.read_bytes()).hexdigest()==tape['sha256']
    counts=Counter(); look={}
    with gzip.open(tape_path,'rb') as stream:
        for blob in iter(lambda:stream.read(prev.DTYPE.itemsize*131072),b''):
            chunk=np.frombuffer(blob,dtype=prev.DTYPE); assert np.all(chunk['obstruction']>0)
            a,b=measured[chunk['i']],measured[chunk['j']]; assert np.all((a&b)==np.left_shift(np.uint64(1),chunk['shared'].astype('uint64')))
            keys,ct=np.unique(np.stack((np.minimum(a,b),np.maximum(a,b)),axis=1),axis=0,return_counts=True)
            for (x,y),n in zip(keys,ct): counts[int(x),int(y)]+=int(n)
    def physical(mask):
        if mask not in look: look[mask]=tuple(names[i] for i in prev.indices(mask))
        return look[mask]
    return {sides_key([physical(x),physical(y)]):n for (x,y),n in counts.items()}


def check_occurrences(cell,packet,names,old,occ,sigs):
    def physical(parts): return sides_key([[names[i] for i in sect] for sect in parts])
    total=Counter(); grades=Counter(); signed=Counter()
    if cell=='d3-2-39':
        assert occ is None
        return
    if cell.startswith('d3'):
        prec=old['results']['records']; assert len(prec)==len(occ)
        for record,(identity,signature,grade,ref,paid,_) in zip(prec,occ):
            assert (identity,grade,ref)==(record['identity'],record['grade'],record['archive_ref'])
            assert physical(record['retained_indices'])==sides_key(sigs[signature]['measured_physical'])
            total[signature]+=1; grades[signature,'full' if grade=='full' else 'blocked']+=1
            if paid: signed[paid['disposition']]+=1; assert grade=='full'
    else:
        if cell.endswith('additions'):
            bank,_=frozen(art(SIXTEEN,'sixteen_roles','enrollment.json.gz'))
            parents={a:(b,c) for a,b,c in (side(r['proof']) for r in bank['old_roles']+bank['new_roles'])}
            scan,_=frozen(art(SIXTEEN,'sixteen_roles','scan.json.gz'))
            records=((tuple(r[2]),tuple(r[3])) for r in scan['eligible_pairs'])
        else:
            parents={a:(b,c) for a,b,c in (side(r) for r in packet['native_paid_candidates'])}
            records=((a,b) for a,b in combinations(parents,2) if len(parents[a][0]&parents[b][0])==1 and not parents[a][1]&parents[b][1])
        for (a,b),(identity,signature,grade,ref,paid,_) in zip(records,occ,strict=True):
            assert [list(a),list(b)]==identity and grade in ('two','direct')
            assert (not parents[a][1]&parents[b][1]) and physical([parents[a][0],parents[b][0]])==sides_key(sigs[signature]['measured_physical'])
            total[signature]+=1; grades[signature,'blocked']+=1
    for i,r in enumerate(sigs): assert total[i]==sum(r['outcomes'].values()) and all(grades[i,g]==n for g,n in r['outcomes'].items())
    return signed


def compute(path,binary,pilot=None,with_tape=False):
    raw=read(path); cell=raw['cell']; _,hist,target,*_=cell.split('-'); result=raw['results']; all_sigs=result['signature_inventory']
    packet,source_sha,source,rows,names,_,_,origin=roster(hist,target)
    sigs=all_sigs[:pilot] if pilot else all_sigs
    shape=[f'{max(names)+1} {len(rows)} {len(sigs)}',*(series(row) for row in rows)]
    keep={0,len(sigs)//2,len(sigs)-1}; seen=set()
    for i,sig in enumerate(sigs):
        vals=sig['measured_physical']; cut=sig['minimum_separator_physical']; direct=sig['direct_measured_knot_rows0']
        l,r=map(set,vals); common,=l&r; assert l|r<=set(names); l.remove(common);r.remove(common)
        pairs={tuple(sorted((a,b))) for j in direct for a in l.intersection(rows[j]) for b in r.intersection(rows[j])}
        assert pairs==set(map(tuple,sig['direct_measured_pairs_physical']))
        label=(sig['minimum_hidden'],bool(direct),'full' in sig['outcomes'])
        if label not in seen:keep.add(i);seen.add(label)
        shape.append(' '.join((series(vals[0]),series(vals[1]),series(cut),series(direct),str(int(i in keep)))))
    result_lines=run([binary],input='\n'.join(shape)+'\n',text=True,capture_output=True,check=True).stdout.splitlines()
    assert len(result_lines)==len(sigs)
    cases=[]; histograms=Counter(); fits=[Counter(),Counter()]; paidfits=[Counter(),Counter()]; paidm=Counter()
    for i,(r,line) in enumerate(zip(sigs,result_lines)):
        it=iter(map(int,line.split())); h,force,direct=next(it),next(it),bool(next(it)); p='infinite' if direct else h
        assert (h,p,force,h-force)==(r['minimum_hidden'],r['protected_endpoints'],len(r['forced_hidden_physical']),r['additional_maxflow'])
        if i in keep:
            paths=[[next(it) for _ in range(next(it))] for k in range(h)]; assert next(it,None) is None
            cases.append({'index':i,'hidden':h,'protected':p,'measured':r['measured_physical'],'cut':r['minimum_separator_physical'],'paths':paths})
        for grade,n in r['outcomes'].items():
            histograms[h,p,grade]+=n; y=grade=='full';fits[0][str(min(h,3)),y]+=n;fits[1]['infinite' if direct else str(min(h,3)),y]+=n
    if not pilot:
        assert histograms==Counter({(h,p,g):n for h,p,g,n in result['strata_hidden_protected_outcome_encounters']})
        old=read(OLD/(cell+'.json.gz')); occ=result['occurrences']; check_occurrences(cell,packet,names,old,occ,sigs)
        if with_tape and cell=='d3-2-39':
            reconstructed=exact_spool(packet,names)
            assert reconstructed=={sides_key(r['measured_physical']):r['outcomes']['blocked'] for r in sigs}
        for _,i,grade,_,paid,_ in occ or []:
            if not paid:continue
            disposition=paid['disposition'];paidm[disposition]+=1
            if disposition.startswith('bounded'): continue
            y=disposition=='existence_witness'; r=sigs[i]; h=r['minimum_hidden']; p=r['protected_endpoints']
            paidfits[0][str(min(h,3)),y]+=1;paidfits[1]['infinite' if p=='infinite' else str(min(p,3)),y]+=1
    return {'cell':cell,'history':hist,'names':len(names),'target':target,'frame_sha256':sha256(path.read_bytes()).hexdigest(), 'lower_sha256':source_sha,
            'source_path':origin,'signatures':len(sigs),'count':sum(histograms.values()),'full':sum(n for (h,p,g),n in histograms.items() if g=='full'),
            'range':list(map(lambda f:f(h for h,p,g in histograms),(min,max))),'paid_dispositions':paidm,'saved_routes':cases},fits,paidfits


def compare(rows, which):
    histories=sorted({h for h,_,_ in rows}); briers=[]; frame_errors=[]
    for withheld in histories:
        effective=defaultdict(lambda: [F(0),F(0)]); scores=[[],[]]
        for h in histories:
            if h==withheld:continue
            frames=[(n,m) for k,n,m in rows if k==h]
            for n,m in frames:
                for (cat,y),v in m.items(): effective[cat][y]+=F(v,n*len(frames))
        baseline=sum(x[1] for x in effective.values())/sum(sum(x) for x in effective.values())
        for k,n,m in rows:
            if k!=withheld:continue
            predict=lambda c:effective[c][1]/sum(effective[c]) if sum(effective[c]) and which else baseline
            signed_bias=sum(v*(predict(c)-y) for (c,y),v in m.items())/n
            scores[0].append(sum(v*(predict(c)-y)**2 for (c,y),v in m.items())/n);scores[1].append(signed_bias**2)
        briers.append(mean(scores[0]));frame_errors.append(mean(scores[1]))
    return [mean(briers),mean(frame_errors)]


def main(pilot,with_tape):
    start=perf_counter(); cells=[]; allfits=[[],[]]; pay=[[],[]]; official=read(B/'summary.json.gz')
    with TemporaryDirectory() as tmp:
        binary=Path(tmp)/'routes'; run(['g++','-std=c++17','-O2',str(HERE/'paths.cpp'),'-o',str(binary)],check=True)
        paths=sorted(B.glob('d*.gz')); paths=[p for p in paths if 'd4-2-thinned-additions' in p.name] if pilot else paths
        for path in paths:
            clock=perf_counter(); a,ff,pf=compute(path,binary,pilot,with_tape); cells.append(a)
            if a['cell'].startswith('d3'):
                for i in (0,1):
                    allfits[i].append((a['history'],a['count'],ff[i]));
                    if sum(pf[i].values()):pay[i].append((a['history'],sum(pf[i].values()),pf[i]))
            print(a['cell'],a['signatures'],round(perf_counter()-clock,2),flush=True)
    if pilot:return
    metrics={}
    for cohort,indices in [('all_seven',set(range(7))),('native_only',{i for i,a in enumerate(cells[:7]) if a['target']!='thinned'}),('thinned_only',{i for i,a in enumerate(cells[:7]) if a['target']=='thinned'}),('paid',None)]:
        fits=official['paid_secondary']['comparison']['fits'] if indices is None else official['original_word_fits'][cohort]['fits']; measured={}
        for i,key in enumerate(('hidden_count','protected_count')):
            sample=pay[i] if indices is None else [p for j,p in enumerate(allfits[i]) if j in indices]
            baseline=compare(sample,False); exact=compare(sample,True)
            for feature,loss in [('history_mean',baseline),(key,exact)]:
                assert loss==[F(fits[feature][field]['fraction']) for field in ('role_brier','open_fraction_squared_error')]
                measured[feature]=list(map(str,loss))
            measured[key+'_minus_baseline']=list(map(str,[x-y for x,y in zip(exact,baseline)]))
        metrics[cohort]=measured
    output={'design':official['design_seal'],'d3_exact_signed_tape_replayed':with_tape,'all_named_cuts_and_disjoint_routes_checked':True,'cells':cells,'metrics':metrics,'seconds':perf_counter()-start}
    (HERE/'hidden.json').write_text(json.dumps(output,separators=(',',':'))+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--pilot',type=int);p.add_argument('--with-tape',action='store_true');a=p.parse_args();main(a.pilot,a.with_tape)
