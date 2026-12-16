"""B524 exact finite classification, including one-payer changes with a common suffix.
Number the starting six 1..6 and each issue by the next six consecutive integers.
"""
import json,sys
from collections import Counter
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'COMBINE-AGAIN-20261215-001'))
import words as w

def seed(b):
    return w.place(tuple(int(i%2==b and 0<i<6) for i in range(7)),6)

def classify(weights):
    if not all(weights):return 'failed'
    if tuple(weights[0])!=(2,4):return 'even_entrance_positive'
    if tuple(weights[1])==(2,4):return 'forced_even'
    if tuple(weights[1])==(1,2,3,4,5):return 'copy'
    return 'other'

def records(maximum):
    rows={}
    def walk(tape,live,h,weight):
        k=len(tape)
        if k:
            wt=[w.weights(t,6*k+1) if t else [] for t in h]
            rows[tape]=dict(steps=tape,survivors=list(map(len,live)),outputs=wt,
                            kind=classify(wt),multiplicity=weight)
        if k==maximum:return
        for i,j in combinations_with_replacement(range(k+1),2):
            a,c=live[i],live[j]
            n=comb(len(a),2) if i==j else len(a)*len(c)
            if n==0:continue
            x,y=a[0],c[int(i==j)]
            out=tuple(w.pay(t,x,y,6*k+7) if t else 0 for t in h)
            left=tuple(tuple(p for p in group if p not in (x,y)) for group in live)
            walk(tape+((i,j),),left+(tuple(range(6*k+7,6*k+13)),),out,n*weight)
    walk((),(tuple(range(1,7)),),(seed(0),seed(1)),1)
    return rows

def run(n):
    rows=records(n)
    levels=[]
    for k in range(1,n+1):
        group={t:r for t,r in rows.items() if len(t)==k}
        single=Counter()
        comparisons=Counter()
        examples=[]
        def add(c,key,m):
            c[key+'.roles']+=1
            c[key+'.named']+=m
        for t,r in group.items():
            slots=r['survivors']
            mult=r['multiplicity']
            add(single,'all',mult)
            add(single,r['kind'],mult)
            if slots[0]==0:add(single,'full.'+r['kind'],mult)
            if not any(v%2 for v in r['outputs'][1]):add(single,'odd_entrance_without_odd',mult)
            # A different partner at step j must have been born before j
            # and must still be live at the end of this very tape.
            for j,(a,b) in enumerate(t[:-1]):
                for payer,old in sorted({(a,b),(b,a)}):
                    for z,left in enumerate(slots[:j+1]):
                        if not left:continue
                        u=t[:j]+(tuple(sorted((payer,z))),)+t[j+1:]
                        s=group[u]
                        cnt=mult*left*(1+int(a==b))
                        same=(old==z)
                        full=slots[0]==s['survivors'][0]==0
                        assert full==(slots[0]==0 and old!=0)
                        add(comparisons,'all',cnt)
                        if full:add(comparisons,'all_full',cnt)
                        if r['kind']=='failed' or s['kind']=='failed':continue
                        add(comparisons,'legal',cnt)
                        if full:add(comparisons,'full',cnt)
                        if same:continue
                        add(comparisons,'different_origins',cnt)
                        if full:add(comparisons,'full_different_origins',cnt)
                        if r['kind']=='copy':
                            add(comparisons,'copy_to_'+s['kind'],cnt)
                            if full:add(comparisons,'full_copy_to_'+s['kind'],cnt)
                            if s['kind']=='forced_even':
                                examples.append(dict(tape=t,step=j+1,payer=payer,partner=z,full=full))
        total=1
        for j in range(k):total*=comb(6+4*j,2)
        assert single['all.named']==total
        levels.append(dict(length=k,single=single,paired=comparisons,qualifying=examples))
    return dict(counts=levels,tapes=list(rows.values()))

if __name__=='__main__':
    print(json.dumps(run(3 if '--pilot' in sys.argv else 4),indent=1,sort_keys=True))
