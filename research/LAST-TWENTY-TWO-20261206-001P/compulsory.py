"""A compulsory-row proof avoids branching whenever its necessary laws already forbid one measured word."""
from collections import Counter
from itertools import combinations
from hashlib import sha256
from time import process_time
import argparse
import gzip
import json

from pysat.solvers import Cadical195

from physical import HERE, check_state, coarse_definition, nae, phys_state, pin_lits, recover, selector_oracle


def marks(board,terms):
    flags=[]
    for i,clauses in enumerate(terms):
        flag=800+i; flags.append(flag)
        for clause in clauses:
            board.add_clause([-flag,*clause])
    board.add_clause(flags)
    return flags


def witnesses(raw,coarse,case):
    axes=set(case.measured)
    active=set(i for i,row in enumerate(raw,1) if not axes.issuperset(row))
    assert set(case.cuts)<=active
    physical=selector_oracle(raw)
    coarse_marks=marks(physical,([(-x,-y) for g in row for x,y in combinations(range(3*g+1,3*g+4),2)] for row in coarse))
    source=selector_oracle(raw)
    signed=sorted({f.wrong for f in case.feeds})
    source_marks=marks(source,([tuple([x]) for x in pin_lits(pins)] for pins in signed))
    def ask(board,selected):
        if not board.solve(assumptions=[200+i for i in sorted(selected)]): return None,None
        return phys_state(board),set(v for v in board.get_model() if v>0)
    assert ask(physical,active)[0] is None and ask(source,active)[0] is None
    mandatory={i:{'required':i} for i in case.cuts}
    for i in sorted(active-set(case.cuts)):
        less=active-{i}
        val,model=ask(physical,less)
        if val is not None:
            j=next(j for j,v in enumerate(coarse_marks) if v in model)
            check_state(raw,less,val,coarse=[(g,0) for g in coarse[j]])
            assert len({(val>>n)&1 for n in raw[i-1]})==1
            mandatory[i]={'coarse':j,'state':hex(val)}
            continue
        val,model=ask(source,less)
        if val is not None:
            j=next(j for j,v in enumerate(source_marks) if v in model)
            check_state(raw,less,val,pins=signed[j])
            assert len({(val>>n)&1 for n in raw[i-1]})==1
            mandatory[i]={'wrong_source':signed[j],'state':hex(val)}
    physical.delete(); source.delete()
    for pay in {f.payer for f in case.feeds}:
        donors={i for i in active if set(pay).issubset(raw[i-1])}
        for lost in (*case.cuts,None):
            keep=donors-{lost}
            assert keep
            if len(keep)==1:
                k,=keep
                mandatory.setdefault(k,{'payer':pay,'after_cut':lost})
    pure=sorted(i for i,e in mandatory.items() if 'coarse' in e or 'required' in e)
    return sorted(active),mandatory,pure,signed


class Necessary:
    def __init__(self,raw,coarse,raw_ids,roles):
        self.b=Cadical195(bootstrap_with=coarse_definition())
        self.types={}
        for k in raw_ids: self.add(('raw',k),nae(raw[k-1]))
        for j,row in enumerate(coarse):
            self.add(('coarse',j),[tuple(s*(82+g) for g in row) for s in (-1,1)])
        for wrong in roles:
            self.add(('source',wrong),[tuple(-v for v in pin_lits(wrong,flip)) for flip in (0,1)])
        self.gates=sorted(self.types)

    def add(self,key,clauses):
        gate=500+len(self.types)
        self.types[gate]=key
        for c in clauses:self.b.add_clause([-gate,*c])

    def certify(self,test):
        requests=self.gates+pin_lits(test)
        if self.b.solve(assumptions=requests): return None
        core=sorted(self.b.get_core(),key=lambda s:(abs(s)<=81,abs(s)))
        for lit in core[:]:
            trial=[v for v in core if v!=lit]
            if not self.b.solve(assumptions=trial):core=trial
        native=[self.types[v] for v in core if v>=500]
        pins=[(abs(v)-1,int(v>0)) for v in core if abs(v)<=81]
        assert set(pins)<=set(test)
        active=[v for v in core if v>=500]
        for flip in (0,1):
            lits=pin_lits(pins,flip)
            assert not self.b.solve(assumptions=active+lits)
            for lit in active+lits:
                assert self.b.solve(assumptions=[v for v in active+lits if v!=lit])
        return dict(necessary=native,missing=pins)

    def close(self): self.b.delete()


def words(case,limit):
    yield case.oldpins
    yield tuple(zip(case.measured,map(int,case.oldword)))
    # Freeze a deterministic bounded scan; complement covers the opposite orientations.
    width=len(case.measured)
    for j in range(min(limit,1<<(width-1))):
        key=j^(j>>1)
        yield tuple((n,(key>>(width-i-1))&1) for i,n in enumerate(case.measured))


def classify(raw,coarse,c,limit):
    active,must,pure,roles=witnesses(raw,coarse,c)
    oracles=[Necessary(raw,coarse,pure,()),Necessary(raw,coarse,sorted(must),roles)]
    try:
        found=[None,None]
        for j,w in enumerate(words(c,limit)):
            for k,b in enumerate(oracles):
                if found[k] is None:
                    got=b.certify(w)
                    if got is not None:
                        found[k]={'tested_word_number':j+1,**got}
            if all(found):break
    finally:
        for b in oracles:b.close()
    # Store only the compulsory row witnesses actually needed for a certificate.
    cited=set(i for proof in found if proof for kind,i in proof['necessary'] if kind=='raw')
    return dict(eligible_rank=c.rank,physical_spellings=c.ids,measured=c.measured,cuts=c.cuts,
                maximum_raw_physical_positions=active,all_compulsory_counts=Counter(next(iter(v)) for v in must.values()),
                certified_compulsory={t:must[t] for t in sorted(cited)},original=found[0],same_source=found[1])


def run(first,words_per):
    start=process_time()
    raw,coarse,cases=recover()
    ranked=list(cases.values())[:first]
    rows=[classify(raw,coarse,c,words_per) for c in ranked]
    return dict(first=first,gray_cap=words_per,rows=rows,independent_counts={name:sum(r[name] is not None for r in rows)
                for name in ('original','same_source')},elapsed_cpu=round(process_time()-start,5))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--first',type=int,default=22);p.add_argument('--words',type=int,default=1024)
    a=p.parse_args(); result=run(a.first,a.words)
    if a.first==22:
        output=HERE/'compulsory.json.gz'
        output.write_bytes(gzip.compress(json.dumps(result,separators=(',',':')).encode(),mtime=0))
    print(result['independent_counts'],result['elapsed_cpu'])
