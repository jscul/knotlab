"""Literal replay of both histories; exact factorization certificates in Boolean diagrams."""

import argparse
from functools import cache
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / 'PAIR-FORECAST-20261215-001'
sys.path.insert(0,str(BASE))
from words import Diagram


def parity(d,names,target):
    yes,no = 1,0
    for x in sorted(names,reverse=True):
        yes,no = d.make(x,yes,no),d.make(x,no,yes)
    return (yes,no)[target]


def mixed(d,names):
    has_one,has_zero = 0,0
    for x in sorted(names,reverse=True):
        has_one = d.make(x,has_one,1)
        has_zero = d.make(x,1,has_zero)
    return d.op(has_one,has_zero)


def negate(d,h):
    @cache
    def visit(u):
        if u<2:
            return 1-u
        i,lo,hi = d.nodes[u]
        return d.make(i,visit(lo),visit(hi))
    return visit(h)


def xor(d,a,b):
    return d.op(d.op(a,negate(d,b)),d.op(negate(d,a),b),True)


def restrict(d,h,setting):
    @cache
    def visit(k):
        if k<2:
            return k
        i,lo,hi = d.nodes[k]
        if i in setting:
            return visit(hi if setting[i] else lo)
        return d.make(i,visit(lo),visit(hi))
    return visit(h)


def cofactor_payment(d,h,x,y,fresh):
    h00,h10,h01,h11 = d.sections(h,(x,y))
    opposite = d.op(h10,h01)
    equal = d.op(h00,h11)
    even = d.op(mixed(d,fresh),parity(d,fresh,0))
    odd = parity(d,fresh,1)
    return d.op(d.op(opposite,even),d.op(equal,odd),True)


def variables(d,h):
    seen = set()
    names = set()
    def visit(k):
        if k>1 and k not in seen:
            seen.add(k)
            i,l,r = d.nodes[k]
            names.add(i)
            visit(l)
            visit(r)
    visit(h)
    return sorted(names)


def compact(d,h):
    new = Diagram()
    @cache
    def visit(k):
        if k<2:
            return k
        i,lo,hi = d.nodes[k]
        return new.make(i,visit(lo),visit(hi))
    r = visit(h)
    d.clear()
    return new,r


def names(part):
    return part['free']+[i for g in part['mixed'] for i in g]


def factor(d,part):
    h = parity(d,names(part),part['parity'])
    for g in part['mixed']:
        h = d.op(h,mixed(d,g))
    return h


def trial(part):
    s = {i:0 for i in names(part)}
    for g in part['mixed']:
        s[g[0]]=1
    if sum(s.values())%2 != part['parity']:
        x = part['free'][0] if part['free'] else part['mixed'][0][1]
        s[x] ^= 1
    return s


def independent(d,full,part):
    s = trial(part)
    f = factor(d,part)
    assert restrict(d,f,s)==1
    g = restrict(d,full,s)
    return g if d.op(f,g)==full else None


def right_terminal(d,t):
    if t['type']=='mixed':
        g = t['names']
        return mixed(d,g),parity(d,g,0)
    assert t['type']=='T'
    condition,some,port = 1,0,1
    for child in t['children']:
        valid,b = right_terminal(d,child)
        condition = d.op(condition,valid)
        some = d.op(some,b,True)
        port = xor(d,port,b)
    return d.op(condition,some),port


def central(d,groups):
    valid = 1
    # Each high pair supplies its parity. Zero or one outward zero can be filled.
    no_zero,one_zero = 1,0
    for pair in groups['high']:
        assert not pair['mixed'] and len(pair['free'])==2 and pair['port_offset']==0
        one = parity(d,pair['free'],1)
        zero = parity(d,pair['free'],0)
        one_zero = d.op(d.op(one_zero,one),d.op(no_zero,zero),True)
        no_zero = d.op(no_zero,one)
    valid = d.op(no_zero,one_zero,True)
    total = one_zero
    for key in ('left','right'):
        side = groups[key]
        arm = side['balanced']
        assert arm['port_offset']==0 and not arm['free'] and len(arm['mixed'])==4
        for g in arm['mixed']:
            valid = d.op(valid,mixed(d,g))
        b = parity(d,names(arm),1)
        t = side['terminal']
        if t['type']=='loose':
            a = parity(d,t['names'],1)
        else:
            allowed,a = right_terminal(d,t)
            valid = d.op(valid,allowed)
        valid = d.op(valid,d.op(a,b,True))
        total = xor(d,total,xor(d,a,b))
    return d.op(valid,xor(d,1,total))


def replay(tape,prefix=None):
    d = Diagram()
    all_names = set(range(1,9))
    h = factor(d,{'free':[],'mixed':[list(all_names)],'parity':0})
    assert negate(d,h)==d.law(tuple(sorted(all_names)))
    pending = sorted(tape['spectators'],key=lambda p:max(names(p)))
    split = []
    peak = 0
    for j,(x,y) in enumerate(tape['pairs'][:prefix],1):
        assert x!=y and x in all_names and y in all_names
        fresh = list(range(3+6*j,9+6*j))
        all_names.remove(x)
        all_names.remove(y)
        all_names.update(fresh)
        direct = negate(d,d.pay(negate(d,h),x,y,tuple(fresh)))
        assert direct==cofactor_payment(d,h,x,y,fresh) and direct!=0
        h = direct
        for p in pending[:]:
            if max(names(p))>fresh[-1]:
                break
            g = independent(d,h,p)
            if g is not None:
                h = g
                split.append((j,p))
                pending.remove(p)
        peak = max(peak,len(d.nodes))
        if len(d.nodes)>40000:
            d,h = compact(d,h)
    done = prefix is None
    if done:
        assert not pending
        assert len(variables(d,h)) == 88 + 2*len(tape['groups']['high'])
        assert set(variables(d,h)).union(*(names(p) for _,p in split)) == all_names
        assert h == central(d,tape['groups']), 'tape differs from the specified central truth function'
    d,h = compact(d,h)
    return d,h,{'meetings':len(tape['pairs'][:prefix]),'rank_complete':done,'living':len(all_names),
                'spectators_removed':len(split),'core_nodes':len(d.nodes),'peak_nodes_before_cleanup':peak,
                'direct_joins_and_projections_checked':len(tape['pairs'][:prefix])}


def inputs(high):
    if high==20:
        return json.loads((HERE.parent/'arms'/'histories.json').read_text())
    sys.path.insert(0,str(HERE.parent/'arms'))
    from recipe import candidate
    a,b,m = candidate(high)
    return {'A':a,'B':b,'correspondence':m}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prefix',type=int)
    p.add_argument('--case',choices=('A','B','both'),default='both')
    p.add_argument('--high',type=int,choices=(20,21),default=20)
    a = p.parse_args()
    book = inputs(a.high)
    result = {}
    for key in ('A','B') if a.case=='both' else (a.case,):
        t = perf_counter()
        d,h,info = replay(book[key],a.prefix)
        if a.prefix is None:
            info['main_mass'] = str(int(d.size(h)*(1<<len(variables(d,h)))))
        info['seconds'] = perf_counter()-t
        result[key] = info
        d.clear()
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
