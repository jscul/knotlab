"""Price every payment orbit on the literally replayed missing functions."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
from math import comb
from time import perf_counter

from trade_words import Diagram, cofactor_payment, compact, factor, inputs, names, negate, replay


def role_core(groups):
    role = {}
    for i,p in enumerate(groups['high']):
        for j in p['free']:
            role[j] = ('high',i)
    for side in ('left','right'):
        block = groups[side]['balanced']['mixed']
        for i,g in enumerate(block):
            for j in g:
                role[j] = (f'mixed-{len(g)}',i)
        t = groups[side]['terminal']
        if t['type']=='loose':
            for x in t['names']:
                role[x] = ('loose',)
        else:
            for i,child in enumerate(t['children']):
                for j,unit in enumerate(child['children']):
                    for x in unit['names']:
                        role[x] = ('deep',i,j)
    return role


def role_spec(p):
    role = {i:('free',) for i in p['free']}
    origins = Counter()
    for g in p['mixed']:
        size = len(g)
        for x in g:
            role[x] = (f'size-{size}',origins[size])
        origins[size] += 1
    return role


def overlap(a,b):
    if a[0]!=b[0]:
        return 0
    return next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),len(a))


def twin_key(a,b):
    return (*sorted((a[0],b[0])),overlap(a,b))


def mass(d,h,n):
    z = d.size(h)*(1<<n)
    assert z.denominator==1 and z>0
    return int(z)


def offer(d,h,x,y):
    h00,h10,h01,h11 = d.sections(h,(x,y))
    return bool(d.op(h00,h11) or d.op(h10,h01))


def marked_example(d,h,role):
    x,y = 19,86
    assert x in role and y in role
    n = len(role)
    m = mass(d,h,n)
    loss = F(d.exchange(h,x,y,n),m)
    fresh = tuple(range(9000,9006))
    post = negate(d,d.pay(negate(d,h),x,y,fresh))
    size = 6+sum(offer(d,post,k,fresh[0]) for k in role if k not in (x,y))
    return {'pair':[x,y],'loss':str(loss),'new_to_old_missing_mass':str(F(mass(d,post,n+4),m)),
            'new_six_part_size':size}


def part(d,h,role,limit=None):
    n = len(role)
    z = mass(d,h,n)
    result = {}
    orbits = defaultdict(list)
    for x,y in combinations(sorted(role),2):
        orbits[twin_key(role[x],role[y])].append((x,y))
    fresh = list(range(9000,9006))
    for idx,(key,ps) in enumerate(orbits.items()):
        if limit is not None and idx>=limit:
            break
        x,y = ps[0]
        u,diff = F(d.unequal(h,x,y,n),z),F(d.exchange(h,x,y,n),z)
        assert diff < F(1,2)
        post = cofactor_payment(d,h,x,y,fresh)
        postz = mass(d,post,n+4)
        flags = defaultdict(list)
        for k,r in role.items():
            if k not in (x,y):
                flags[r[0],overlap(role[x],r),overlap(role[y],r)].append(k)
        size = 6+sum(len(g) for g in flags.values() if offer(d,post,g[0],fresh[0]))
        result[key] = z,u,diff,postz,size,len(ps),[x,y]
        d,h = compact(d,h)
    if limit is None:
        assert comb(n,2)==sum(v[5] for v in result.values())
    d.clear()
    return z,result


def policy(d,h,item,limit=None):
    allparts = [('core',d,h,role_core(item['groups']),1)]
    classes = defaultdict(list)
    for p in item['spectators']:
        classes[(p['parity'],len(p['free']),tuple(sorted(map(len,p['mixed']))))].append(p)
    loc = {x:'core' for x in allparts[0][3]}
    for label,members in classes.items():
        ref = members[0]
        diag = Diagram()
        allparts.append((label,diag,factor(diag,ref),role_spec(ref),len(members)))
        for p in members:
            for x in names(p):
                loc[x] = label
    N = sum(len(r)*k for _,_,_,r,k in allparts)
    z = 1
    table = {}
    histogram = Counter()
    sdist = Counter()
    weights = Counter()
    offer_count = 0
    for label,d,h,role,k in allparts:
        n = len(role)
        ws,rows = part(d,h,role,limit)
        z *= ws**k
        offer_count += k*comb(n,2)
        for key,(m,u,diff,postz,s,count,pair) in rows.items():
            histogram[s] += k*count
            sdist[s] += F(2*k*count,N*(n-1))
            table[label,key] = (u,diff,F(postz,m),s,k*count,pair)
            weights[label,key] = k*count
    if limit is None:
        assert sum(sdist.values())==1
    odds = sum(f*F(30,(N+4)*(s-1)) for s,f in sdist.items())
    return dict(population=N,mass=z,table=table,roles=loc,prob=odds,legal=offer_count,
                histogram=histogram,weights=weights)


def correspondence(book,ra,rb,res):
    f = {int(i):j for i,j in book['correspondence'].items()}
    assert len(f)==len(set(f.values()))==ra['population']==rb['population']
    def places(case):
        tape = book[case]
        root = role_core(tape['groups'])
        p = {i:(-1,root) for i in root}
        for ix,sp in enumerate(tape['spectators']):
            r = role_spec(sp)
            p.update({i:(ix,r) for i in r})
        return p
    rows_a,rows_b = places('A'),places('B')
    for x in f:
        assert ra['roles'][x] == rb['roles'][f[x]]
    # Check the actual proposed map preserves every factor and orbit, including its incidences.
    parts = defaultdict(list)
    images = defaultdict(set)
    for i,j in f.items():
        parts[rows_a[i][0]].append(i)
        images[rows_a[i][0]].add(rows_b[j][0])
    assert all(len(dest)==1 for dest in images.values())
    assert len({next(iter(dest)) for dest in images.values()})==len(parts)
    order = {F(1,2):F(1,2)}
    weights = Counter()
    witness = None
    for members in parts.values():
        for i,j in combinations(members,2):
            u,v = f[i],f[j]
            a,b = rows_a[i][1],rows_b[u][1]
            key = ra['roles'][i],twin_key(a[i],a[j])
            assert key == (rb['roles'][u],twin_key(b[u],b[v]))
            weights[key] += 1
            aa,bb = ra['table'][key],rb['table'][key]
            assert aa[0]==bb[0]
            assert order.setdefault(aa[1],bb[1])==bb[1]
            if aa[2]!=bb[2] and aa[3]!=bb[3] and witness is None:
                witness = {'named_pairs':[(i,j),(u,v)],'u':str(aa[0]),
                           'losses':[str(aa[1]),str(bb[1])],
                           'new_to_old_missing_mass':[str(aa[2]),str(bb[2])],
                           'new_six_part_sizes':[aa[3],bb[3]]}
    assert weights==ra['weights']==rb['weights'] and sum(weights.values())==ra['legal']==rb['legal']
    assert ra['mass']==rb['mass']
    levels=sorted(order)
    assert all(order[x]<order[y] for x,y in zip(levels,levels[1:]))
    assert witness and ra['prob']!=rb['prob']
    res.update({'price_difference':str(ra['prob']-rb['prob']),'common_mass':str(ra['mass']),
                'rank_correspondence':[[str(x),str(order[x])] for x in levels],
                'named_marked_witness':witness,'all_pairs':comb(len(f),2)})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit',type=int)
    parser.add_argument('--high',type=int,choices=(20,21),default=20)
    args=parser.parse_args()
    book=inputs(args.high)
    vals=[]
    out={}
    for key in ('A','B'):
        t=perf_counter()
        d,h,_=replay(book[key])
        marked = None
        if args.high==20 and args.limit is None:
            marked = marked_example(d,h,role_core(book[key]['groups']))
            d,h = compact(d,h)
        value=policy(d,h,book[key],args.limit)
        vals.append(value)
        out[key]={'orbits':len(value['table']),'population':value['population'],
                  'within_part_payments':value['legal'],'full_orbit_run':args.limit is None,
                  'first_pair_counts_by_new_part':dict(sorted(value['histogram'].items())),
                  'unconditional_D':str(value['prob']) if args.limit is None else None,
                  'seconds':perf_counter()-t}
        if marked is not None:
            out[key]['marked_same_price_control'] = marked
    if args.limit is None:
        correspondence(book,*vals,out)
        if args.high==20:
            a,b=(out[k]['marked_same_price_control'] for k in ('A','B'))
            assert a['loss']==b['loss']=='95555/206249'
            assert a['new_to_old_missing_mass']==b['new_to_old_missing_mass']
            assert [a['new_six_part_size'],b['new_six_part_size']]==[82,74]
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
