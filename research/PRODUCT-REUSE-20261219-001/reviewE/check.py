"""Independent short word checks for the one-payer mean and its matched control."""

from fractions import Fraction
from itertools import combinations_with_replacement,product
from pathlib import Path
import argparse
import json
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2] / 'NEEDED-CHOICES-20261219-001' / 'referee'))
from check_matched import Family,Section,schedule


def pay(f,a,i,b,j,g):
    f.pay((a,i),(b,j),g)


def open_r():
    f=Family('R')
    pay(f,'R',0,'R',1,'X')
    return f


def late_double(placement):
    f=open_r()
    jobs=[('R',2,'R',3,'Y')]
    if placement=='X-first':
        jobs.insert(0,('X',0,'X',1,'Z'))
    elif placement:
        jobs.append((placement,0,placement,1,'Z'))
    for job in jobs:
        pay(f,*job)
    return f


def short_zero():
    result={}
    sections={}
    private=open_r()
    pay(private,'X',0,'X',1,'Z')
    cut=Section(private)
    assert sum(cut.sizes)==14
    assert all(0 in cut.two(i,j) for i,j in combinations_with_replacement(range(len(cut.labels)),2))
    for placement in ('','X','Y','X-first'):
        f=late_double(placement)
        sec=Section(f)
        sections[placement]=sec
        n=sum(sec.sizes)
        for i,j in combinations_with_replacement(range(len(sec.labels)),2):
            assert 0 in sec.two(i,j)
        entry={'live':n,'pairs':n*(n-1)//2,'Rtouch':2*(n-2)+1}
        rs={}
        for partner in sec.labels:
            fresh=late_double(placement)
            other=fresh.groups[partner][-1]
            fresh.pay(('R',4),other,'W')
            cut=Section(fresh)
            rs[partner]=[bool(cut.by_source[0]&cut.supported('W',p)) for p in (0,1)]
            assert all(rs[partner])
            if partner!='R':
                a,b=(cut.labels.index(g) for g in ('R','W'))
                assert 0 in cut.two(a,b)
                if not placement:
                    # A single survivor, free except for total, M5 and M6
                    # form a complete twelve. The other six is fixed even.
                    spare='X' if partner=='Y' else 'Y'
                    c=cut.labels.index(spare)
                    assert cut.by_source[0]&cut.supported(spare,1)==0
                    assert cut.two(a,c)==set() or 0 not in cut.two(a,c)
                    assert 0 in cut.two(a,cut.labels.index(partner))
        entry['child_even_and_odd']=rs
        result[placement or 'no_private']=entry
    assert sections['X'].names==sections['X-first'].names
    assert sections['X'].by_source==sections['X-first'].by_source
    return result


def reader(f,group,n):
    jobs=[(group,0,group,1,'P'),(group,2,group,3,'Q'),
          (group,4,'P',0,'L'),(group,5,'Q',0,'M')]
    for pair in jobs[:n]:
        pay(f,*pair)


def selector(within):
    f=Family('G')
    for step in schedule(not within)[:5]:
        f.pay(*step)
    reader(f,'D',4)
    s=Section(f)
    assert [bool(row) for row in s.by_source]==[within,True]
    return s


def parent(read=-1,companion=None):
    f=open_r()
    pay(f,'R',2,'X',0,'U')
    pay(f,'X',1,'X',2,'T')
    if read>=0:
        pay(f,'R',3,'X',3,'D')
        reader(f,'D',read)
    if companion:
        pay(f,companion,4,companion,5,'W')
    return Section(f)


def both(s,rows,a,b):
    if a==b:
        return s.sizes[a]>=2 and bool(rows&s.flip(a,2,rows))
    return bool(rows&s.flip(a,1,s.flip(b,1,rows)))


def supported(s,children,h):
    rows=s.by_source[h]
    for group,c in children.items():
        rows &= sum(s.supported(group,p) for p in (0,1) if c.by_source[p])
    return rows


def price(s,children,labels):
    rows=supported(s,children,0)
    actual=[i for i,g in enumerate(s.labels) if g not in children]
    count=26+sum(s.sizes[i] for i in actual)+sum(sum(c.sizes) for c in children.values())
    targets=[s.labels.index(g) for g in labels]
    degrees=[]
    for a in targets:
        degree=sum(s.sizes[j]-(a==j) for j in actual if both(s,rows,a,j))
        for g,c in children.items():
            if both(s,rows,a,s.labels.index(g)):
                degree+=sum(n for j,n in enumerate(c.sizes)
                            if c.by_source[0]&c.flip(j,1,c.by_source[1]))
        degrees.append(degree)
    p=Fraction(0)
    if both(s,rows,*targets):
        p=sum(Fraction(1,d) for d in degrees)/count
    return {'eligible':count,'partners':degrees,'price':str(p)}


def matched():
    local={p:selector(p) for p in (False,True)}
    pre,child,last=(parent(read) for read in (-1,0,3))
    siblings={group:parent(0,group) for group in ('R','X')}
    out={}
    for u,t in product((False,True),repeat=2):
        subs={'U':local[u],'T':local[t]}
        ans=[]
        for h in (0,1):
            rows=supported(child,subs,h)
            assert rows&child.supported('D',0)
            yes=bool(rows&child.supported('D',1))
            assert yes==(h or u or t)
            ans.append(yes)
        target=price(pre,subs,('R','X'))
        reading=price(last,subs,('D','Q'))
        assert target['price']!='0' and (reading['price']!='0')==ans[0]
        intact_total=4  # Four exterior sixes of odd combined total, each individually open
        for group,c in subs.items():
            rows=supported(child,subs,0)
            for local_group,n in zip(c.labels,c.sizes):
                if n==6:
                    assert any(rows&child.supported(group,h) and c.by_source[h]&c.supported(local_group,1)
                               for h in (0,1))
                    intact_total+=1
        assert intact_total==12
        other={g:bool(supported(s,subs,0)&s.supported('W',1)) for g,s in siblings.items()}
        assert other=={'R':False,'X':t}
        out[str((u,t))]={'odd_at_entrances':ans,'target':target,'last_read':reading,
                         'intact_odd':intact_total,'remaining_pair_child_odd':other}
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    start=time.perf_counter()
    out={'early_rows':short_zero()}
    if not parser.parse_args().pilot:
        out['matched']=matched()
    out['seconds']=round(time.perf_counter()-start,6)
    print(json.dumps(out,indent=2))
